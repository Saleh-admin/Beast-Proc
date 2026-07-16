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
        """Resolve the applicable dimension set for one line.

        Returns ``{level_index: {'label', 'field', 'visible', 'mandatory',
        'default', 'domain'}}`` for the ENABLED dimensions. The caller
        snapshots this dict on the transaction at submission.

        Value/default conflicts resolve MOST-SPECIFIC-WINS: a rule with
        more matching conditions (global < applicability <
        applicability + department) supplies the value group / static
        default; visible/mandatory keep the historical stricter-wins merge.
        """
        company = company or self.env.company
        Dimension = self.env['beast.fd.dimension']
        result = {}
        specificity = {}
        for dim in Dimension.get_enabled(company, context_applicability):
            result[dim.level_index] = {
                'label': dim.name,
                'field': dim.field_name,
                'visible': True,
                'mandatory': dim.mandatory_default,
                'default': False,
                'domain': dim.value_domain(),
            }
            specificity[dim.level_index] = {'default': -1, 'domain': -1}
            # L1 global rules
            for rule in self._matching_rules('l1', dim, company,
                                             context_applicability,
                                             category, department):
                self._apply_rule(result[dim.level_index], rule,
                                 specificity[dim.level_index])

        # L2 — the existing engine, UNCHANGED (best-match analytic default).
        # sudo: requesters resolve dimension RULES without holding accounting
        # ACLs (they never see raw analytic administration — Ticket §8.2);
        # the engine read is configuration lookup, not user data.
        default = self.env['account.analytic.default'].sudo().account_get(
            product.id if product else None,
            partner.id if partner else None,
            gl_account.id if gl_account else None,
            self.env.uid,
            date or fields.Date.context_today(self),
            company.id,
        )
        if default:
            for level, spec in result.items():
                static = getattr(default, 'boolean_account_%d' % level, False)
                group_type = getattr(default, 'analytic_group_type_id_%d' % level, False)
                static_value = getattr(default, 'analytic_account_ids_level_%d' % level, False)
                if static and static_value:
                    spec['default'] = static_value.id
                if group_type:
                    # a configured group type on the matched GL rule = the
                    # dimension applies here (stricter: mandatory) with its
                    # domain narrowed to that type's groups
                    spec['mandatory'] = True
                    spec['visible'] = True
                    spec['domain'] = [('group_id.analytical_group_type_id', '=', group_type.id)]

        # L3 — flagged OFF by default
        if self._layer3_enabled() and dim0_account and dim0_account.group_id:
            for dim in Dimension.get_enabled(company, context_applicability):
                for rule in self._matching_rules('l3', dim, company,
                                                 context_applicability,
                                                 category, department):
                    if rule.trigger_group_id and rule.trigger_group_id == dim0_account.group_id:
                        self._apply_rule(result[dim.level_index], rule,
                                         specificity[dim.level_index])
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
