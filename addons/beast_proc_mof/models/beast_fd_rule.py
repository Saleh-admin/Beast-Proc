# -*- coding: utf-8 -*-
"""Dimension resolution — GL-first (2026-07 redesign).

A dimension derives SOLELY from the GL account's GL Account Defaults
(``account.analytic.default``, the native multi-level-AA best-match engine)
crossed with the registry flags, plus the governed per-GL L2 override layer
(``beast.fd.gl.dimension`` curated lines).

The former L1 (context/department/category) / L3 (AA-group-sequence) RULE
LAYER is retired: its record fields, stricter-wins merge and specificity
ordering were removed once ``resolve_line`` stopped reading them. This model
remains as the resolution SERVICE (``resolve_line`` / ``validate_configuration``
and the Simulate wizard below); it holds no configuration records.

Every resolved rule set is snapshotted onto the transaction at submission
(version preservation): later config changes never mutate in-flight PRs.
"""
from odoo import api, fields, models, _

LAYER3_FLAG = 'beast_mof.enable_layer3'


class BeastFdRule(models.Model):
    _name = 'beast.fd.rule'
    _description = 'BEAST PROC Dimension Resolution (GL-first)'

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
