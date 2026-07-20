# -*- coding: utf-8 -*-
"""Dimension applicability rules — three layers, stricter-wins (Spec v3 §5.3).

* **L1 — global** (this model, layer='l1'): company-wide visible/hidden,
  mandatory/optional, defaults; optionally conditioned on PR context
  (Corporate/Event), entity, category. Evaluated first.
* **L2 — GL account**: the EXISTING ``account.analytic.default`` best-match
  engine, completely unchanged — surfaced read/write in ZMOF01. Its per-level
  group types imply mandate+domain; its static accounts imply defaults.
* **L3 — AA-group-sequence** (this model, layer='l3'): behind feature flag
  ``beast_mof.enable_layer3`` (default OFF — client: "we can do without it").
  After GL resolution, dimension 0's analytic account group refines the set.

Conflicts resolve to the STRICTER outcome: mandatory beats optional; hidden
beats visible — unless that leaves a dimension mandatory+hidden, which is a
configuration validation error surfaced in Simulate, never at runtime.

Every resolved rule set is snapshotted onto the transaction at submission
(version preservation): later rule changes never mutate in-flight PRs.
"""
from odoo import api, fields, models, _

LAYER3_FLAG = 'beast_mof.enable_layer3'


class BeastFdRule(models.Model):
    _name = 'beast.fd.rule'
    _description = 'BEAST PROC Dimension Rule (L1 global / L3 refinement)'
    _order = 'layer, sequence, id'

    layer = fields.Selection([
        ('l1', 'Layer 1 — Global'),
        ('l3', 'Layer 3 — AA Group Sequence (flagged)'),
    ], default='l1', required=True, index=True)
    sequence = fields.Integer(default=10)
    dimension_id = fields.Many2one('beast.fd.dimension', required=True, ondelete='cascade')
    company_id = fields.Many2one('res.company', help="Empty = all companies.")
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    category = fields.Char(help="Procurement category condition; empty = always.")
    department_id = fields.Many2one(
        'hr.department', string='Department',
        help="Condition: the rule applies only to requests of this "
             "department; empty = all departments. A department-scoped "
             "rule is MORE SPECIFIC — its value/default outranks a rule "
             "conditioned on applicability alone.")
    value_mode = fields.Selection([
        ('dynamic', 'Dynamic — any value of the value group'),
        ('static', 'Static — one fixed analytic account of the group'),
    ], default='dynamic', required=True,
        help="Dynamic: the user picks any account of the value group (the "
             "domain narrows to it). Static: the configured account is "
             "AUTO-SET on the request when this rule's conditions match.")
    value_group_id = fields.Many2one(
        'account.analytic.group', string='Value Group',
        help="The analytic value group this rule resolves the dimension "
             "to; empty keeps the dimension registry's own domain.")
    static_account_id = fields.Many2one(
        'account.analytic.account', string='Static Value',
        domain="[('group_id', '=', value_group_id)]",
        help="Static mode: the fixed analytic account (must belong to the "
             "value group when one is set) auto-set on matching requests.")
    trigger_group_id = fields.Many2one(
        'account.analytic.group', string='Trigger AA Group (L3)',
        help="L3 only: applies when dimension 0's analytic account belongs to this group.")
    visible = fields.Selection([
        ('inherit', 'Inherit'), ('visible', 'Visible'), ('hidden', 'Hidden')],
        default='inherit', required=True)
    mandatory = fields.Selection([
        ('inherit', 'Inherit'), ('mandatory', 'Mandatory'), ('optional', 'Optional')],
        default='inherit', required=True)
    default_account_id = fields.Many2one('account.analytic.account', string='Default Value')
    active = fields.Boolean(default=True)
    version_id = fields.Many2one('beast.config.version', string='Configuration Version')

    @api.constrains('value_mode', 'static_account_id', 'value_group_id')
    def _check_static_value(self):
        for rule in self:
            if rule.value_mode == 'static' and not rule.static_account_id:
                self.env['beast.error.code'].raise_error(
                    'FD-001',
                    reason=_('A STATIC rule needs its fixed analytic '
                             'account (dimension "%s").')
                    % rule.dimension_id.name,
                    required_action=_('Pick the Static Value (an account '
                                      'of the value group), or switch the '
                                      'rule to Dynamic.'),
                    owner=_('Finance (Dimension Owner)'))
            if rule.static_account_id and rule.value_group_id and \
                    rule.static_account_id.group_id != rule.value_group_id:
                self.env['beast.error.code'].raise_error(
                    'FD-001',
                    reason=_('The static value "%s" does not belong to the '
                             'value group "%s".')
                    % (rule.static_account_id.display_name,
                       rule.value_group_id.display_name),
                    required_action=_('Pick an analytic account inside the '
                                      'configured value group.'),
                    owner=_('Finance (Dimension Owner)'))

    # ------------------------------------------------------------------
    # Resolution
    # ------------------------------------------------------------------
    @api.model
    def _layer3_enabled(self):
        return self.env['ir.config_parameter'].sudo().get_param(LAYER3_FLAG, 'False') \
            in ('True', 'true', '1')

    @api.model
    def resolve_line(self, company=None, context_applicability='corporate',
                     gl_account=None, category=None, product=None, partner=None,
                     date=None, dim0_account=None, department=None):
        """GL-FIRST resolution (2026-07 redesign — Spec: GL Account Defaults +
        registry unified). A dimension derives SOLELY from the GL account's
        GL Account Defaults (``account.analytic.default``, the native
        multi-level-AA best-match engine) crossed with the registry flags.

        The former L1 (context/department/category) and L3 (AA-group-sequence)
        layers are removed; their parameters (``context_applicability``,
        ``category``, ``dim0_account``, ``department``) are accepted but
        IGNORED so existing callers keep working unchanged.

        Returns ``{level_index: {'label','field','visible','mandatory',
        'default','domain','applicable'}}`` for the ENABLED dimensions. A
        dimension is ``applicable`` when the GL activates its level (a per-level
        analytic GROUP TYPE = the AAG/dynamic domain, or a STATIC account =
        fixed value). Only applicable dimensions are visible; whether an
        applicable dimension is mandatory is the REGISTRY's flag. No GL (or a
        GL with no defaults) ⇒ nothing applies.
        """
        company = company or self.env.company
        Dimension = self.env['beast.fd.dimension']
        result = {}
        # the GL's best-match defaults record. sudo: resolving dimension CONFIG
        # is not user data (Ticket §8.2 — requesters hold no analytic ACLs).
        # The dimension config (per-level group types + our curated lines) may
        # live on EITHER an auto-assign default (is_default_domain=False) OR a
        # "default domain" record (is_default_domain=True — the native home for
        # per-level domain config). account_get filters on that flag, so we try
        # BOTH and keep the match that actually carries dimension config.
        default = False
        if gl_account:
            Default = self.env['account.analytic.default'].sudo()
            date = date or fields.Date.context_today(self)
            candidates = self.env['account.analytic.default']
            for as_domain in (False, True):
                rec = Default.account_get(
                    product.id if product else None,
                    partner.id if partner else None,
                    gl_account.id, self.env.uid, date, company.id,
                    as_domain=as_domain)
                if rec:
                    candidates |= rec
            # prefer a candidate that carries dimension config
            def _has_config(rec):
                if rec.beast_dimension_line_ids:
                    return True
                return any(
                    getattr(rec, 'analytic_group_type_id_%d' % i, False)
                    or getattr(rec, 'boolean_account_%d' % i, False)
                    for i in range(1, 11))
            default = (candidates.filtered(_has_config)[:1]
                       or candidates[:1])

        def _blank(dim):
            lvl = dim.level_index
            return lvl, {
                'label': dim.name,
                'field': dim.field_name or 'analytic_account_ids_level_%d' % lvl,
                'visible': False, 'mandatory': False, 'default': False,
                'domain': dim.value_domain(), 'applicable': False,
            }

        # No GL (or no matching GL rule) ⇒ nothing applies.
        if not default:
            for dim in Dimension.get_enabled(company):
                lvl, spec = _blank(dim)
                result[lvl] = spec
            return result

        curated = default.sudo().beast_dimension_line_ids
        if curated:
            # L2 GOVERNED SET: the per-GL curated dimension lines (auto-seeded
            # from the tree, then overridden by FP&A) drive the resolution.
            # Every applicable line's dimension applies — mandatory + value list
            # come from the line (overrides win over the tree). A line the buyer
            # removed (applicable=False) still emits a blank (not-applicable)
            # spec so callers see the level.
            covered = curated.mapped('dimension_id')
            for line in curated:
                dim = line.dimension_id
                lvl, spec = _blank(dim)
                if line.applicable:
                    spec['applicable'] = True
                    spec['visible'] = True
                    # mandatory: the L2 override, else inherit the tree (live).
                    spec['mandatory'] = line.mandatory_effective
                    # domain: the per-GL value-list override, else the registry
                    # group link (the tree's value set).
                    if line.value_group_id:
                        spec['domain'] = [
                            ('group_id', '=', line.value_group_id.id)]
                    # default: the line's static override, else the GL rule's
                    # native per-level static account (keeps the existing
                    # GL-defaults static-value mechanism working).
                    if line.default_account_id:
                        spec['default'] = line.default_account_id.id
                    elif getattr(default, 'boolean_account_%d' % lvl, False):
                        static_value = getattr(
                            default, 'analytic_account_ids_level_%d' % lvl,
                            False)
                        if static_value:
                            spec['default'] = static_value.id
                result[lvl] = spec
            # enabled tree dimensions the GL has no line for still appear.
            for dim in Dimension.get_enabled(company):
                if dim not in covered:
                    lvl, spec = _blank(dim)
                    result[lvl] = spec
            return result

        # FALLBACK — a legacy GL rule with no curated lines: the whole tree
        # applies (pre-curation behaviour). Domain from the GL rule's native
        # per-level group type (else the registry group link); default from the
        # GL rule's native per-level static account; mandatory from the registry
        # flag OR the GL rule's is_tag_required.
        require_all = bool(getattr(default, 'is_tag_required', False))
        for dim in Dimension.get_enabled(company):
            lvl, spec = _blank(dim)
            spec['applicable'] = True
            spec['visible'] = True
            spec['mandatory'] = dim.mandatory_default or require_all
            group_type = getattr(
                default, 'analytic_group_type_id_%d' % lvl, False)
            if group_type:
                spec['domain'] = [
                    ('group_id.analytical_group_type_id', '=', group_type.id)]
            if getattr(default, 'boolean_account_%d' % lvl, False):
                static_value = getattr(
                    default, 'analytic_account_ids_level_%d' % lvl, False)
                if static_value:
                    spec['default'] = static_value.id
            result[lvl] = spec
        return result

    @api.model
    def _matching_rules(self, layer, dimension, company,
                        context_applicability, category, department=None):
        dept_id = department.id if hasattr(department, 'id') else department
        rules = self.search([
            ('layer', '=', layer),
            ('dimension_id', '=', dimension.id),
            ('active', '=', True),
        ])
        return rules.filtered(
            lambda r: (not r.company_id or r.company_id == company)
            and r.context_applicability in ('both', context_applicability)
            and (not r.category or r.category == (category or ''))
            and (not r.department_id or (dept_id
                                         and r.department_id.id == dept_id)))

    @api.model
    def _rule_specificity(self, rule):
        """How many conditions the rule carries — global 0, applicability
        1, applicability + department 2, etc. The MOST specific matching
        rule supplies the value group / default."""
        return sum((
            bool(rule.company_id),
            rule.context_applicability != 'both',
            bool(rule.category),
            bool(rule.department_id),
        ))

    @api.model
    def _apply_rule(self, spec, rule, best=None):
        """Merge one rule into a level spec: visible/mandatory keep the
        stricter-wins merge; the VALUE (group domain / static or default
        account) goes to the most specific rule (ties: later in sequence
        order wins)."""
        if rule.visible == 'hidden':
            spec['visible'] = False
        elif rule.visible == 'visible' and not spec['visible']:
            spec['visible'] = True
        if rule.mandatory == 'mandatory':
            spec['mandatory'] = True
        elif rule.mandatory == 'optional' and not spec['mandatory']:
            spec['mandatory'] = False
        if best is None:
            best = {'default': -1, 'domain': -1}
        score = self._rule_specificity(rule)
        if rule.value_group_id and score >= best['domain']:
            spec['domain'] = [('group_id', '=', rule.value_group_id.id)]
            best['domain'] = score
        static_value = (rule.value_mode == 'static'
                        and rule.static_account_id)
        if static_value and score >= best['default']:
            spec['default'] = rule.static_account_id.id
            best['default'] = score
        elif rule.default_account_id and score >= best['default']:
            spec['default'] = rule.default_account_id.id
            best['default'] = score

    @api.model
    def validate_configuration(self, company=None, context_applicability='corporate',
                               category=None):
        """Simulate-stage validation: a dimension resolving mandatory+hidden is
        a configuration error (must never surface at runtime)."""
        resolved = self.resolve_line(company=company,
                                     context_applicability=context_applicability,
                                     category=category)
        conflicts = [spec['label'] for spec in resolved.values()
                     if spec['mandatory'] and not spec['visible']]
        if conflicts:
            self.env['beast.error.code'].raise_error(
                'FD-001',
                reason=_('Configuration conflict: dimension(s) %s resolve to mandatory '
                         'AND hidden.') % ', '.join(conflicts),
                required_action=_('Adjust the rule layers so no mandatory dimension is '
                                  'hidden, then re-run Simulate.'),
                owner=_('Finance (Dimension Owner)'))
        return resolved


class BeastFdSimulate(models.TransientModel):
    """ZMOF01 simulation: pick sample line inputs → see which dimensions
    apply, which are mandatory, and the resulting cost string."""
    _name = 'beast.fd.simulate'
    _description = 'BEAST PROC Dimension Rule Simulation'

    company_id = fields.Many2one('res.company', required=True,
                                 default=lambda self: self.env.company)
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events')],
        default='corporate', required=True)
    gl_account_id = fields.Many2one('account.account', string='GL Account')
    category = fields.Char()
    department_id = fields.Many2one('hr.department', string='Department')
    product_id = fields.Many2one('product.product')
    partner_id = fields.Many2one('res.partner')
    dim0_account_id = fields.Many2one('account.analytic.account',
                                      string='Dimension 0 (native analytic)')
    result = fields.Text(readonly=True)

    def action_simulate(self):
        self.ensure_one()
        resolved = self.env['beast.fd.rule'].validate_configuration(
            company=self.company_id,
            context_applicability=self.context_applicability,
            category=self.category)
        resolved = self.env['beast.fd.rule'].resolve_line(
            company=self.company_id,
            context_applicability=self.context_applicability,
            gl_account=self.gl_account_id,
            category=self.category,
            product=self.product_id,
            partner=self.partner_id,
            dim0_account=self.dim0_account_id,
            department=self.department_id or None)
        lines = []
        for level in sorted(resolved):
            spec = resolved[level]
            lines.append('L%-2d %-30s visible=%-5s mandatory=%-5s default=%s' % (
                level, spec['label'], spec['visible'], spec['mandatory'],
                spec['default'] or '-'))
        lines.append('')
        lines.append('Layer 3 flag: %s' % (
            'ENABLED' if self.env['beast.fd.rule']._layer3_enabled() else 'off (default)'))
        self.result = '\n'.join(lines)
        self.env['beast.audit.event'].log(
            self._name, self.id, 'FD-SIMULATE',
            reason='ZMOF01 simulation run', new_value=self.result[:500])
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
