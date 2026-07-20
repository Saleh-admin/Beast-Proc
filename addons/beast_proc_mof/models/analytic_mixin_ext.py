# -*- coding: utf-8 -*-
"""Levels 9–10 on the EXISTING dimension substrate (R-001: adopt + extend).

`multilevel_analytic_accounting` defines `analytic.account.mixin` with
levels 1–8 (`analytic_account_ids_level_N` Many2one + per-level type
Selection), mixed into `purchase.order.line`, `account.move.line`,
`account.analytic.default` and others.

BEAST adds levels 9 and 10 **on the same mixin** — no parallel fields, no
new propagation code. Every model already inheriting the mixin receives the
new columns automatically, keeping Finance's tracking a single unbroken
mechanism (D4).
"""
from odoo import api, fields, models, _

# The full BEAST dimension range: existing 1–8 + BEAST 9–10 (D4).
BEAST_LEVEL_RANGE = range(1, 11)
EXISTING_LEVEL_RANGE = range(1, 9)
NEW_LEVELS = (9, 10)


class AnalyticAccountMixin(models.AbstractModel):
    _inherit = 'analytic.account.mixin'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        """Every model carrying the dimension level fields gets DYNAMIC
        dimension labels + per-dimension value domains (the business names and
        each dimension's own analytic-group value set) — not the raw "Analytic
        account N". Applies to this model's own views; parent models with inline
        line subviews (purchase.order, account.move) relabel via their own
        override below."""
        res = super().fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar,
            submenu=submenu)
        if res.get('arch') and 'analytic_account_ids_level_' in res['arch']:
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'])
        return res

    analytic_account_ids_level_9 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 9', store=True)
    analytic_account_ids_level_10 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 10', store=True)
    # Same per-level type mechanism the existing levels use
    analytic_account_type_level_9 = fields.Selection(
        selection=[('finance', 'Finance'), ('procurement', 'Procurement')],
        string='Analytic Account Type Level 9')
    analytic_account_type_level_10 = fields.Selection(
        selection=[('finance', 'Finance'), ('procurement', 'Procurement')],
        string='Analytic Account Type Level 10')


class AccountAnalyticDefault(models.Model):
    """Extend the EXISTING L2 rule engine's per-level configuration to the
    new levels — the engine itself (best-match `account_get`) is untouched."""
    _inherit = 'account.analytic.default'

    boolean_account_9 = fields.Boolean(string='Static Account 9')
    boolean_account_10 = fields.Boolean(string='Static Account 10')
    analytic_group_type_id_9 = fields.Many2one(
        'account.analytic.group.type', string='Group Type Level 9')
    analytic_group_type_id_10 = fields.Many2one(
        'account.analytic.group.type', string='Group Type Level 10')

    # --- L2 curated dimension set (governed override layer over the tree) ---
    beast_dimension_line_ids = fields.One2many(
        'beast.fd.gl.dimension', 'default_id',
        string='Dimensions (curated for this GL)',
        help="The per-GL dimension set, auto-seeded from the registry tree and "
             "editable here. Overrides win over the tree; deviations are "
             "logged (FD-L2-DEVIATION).")
    beast_deviation_count = fields.Integer(
        compute='_compute_beast_deviations', string='Deviations from Tree')
    beast_deviation_html = fields.Html(
        compute='_compute_beast_deviations', sanitize=False,
        string='Tree Deviations')

    @api.depends('beast_dimension_line_ids.is_deviation',
                 'beast_dimension_line_ids.deviation_kind')
    def _compute_beast_deviations(self):
        from odoo.tools import html_escape as esc
        Kinds = dict(self.env['beast.fd.gl.dimension']._fields[
            'deviation_kind'].selection)
        for rec in self:
            devs = rec.beast_dimension_line_ids.filtered('is_deviation')
            rec.beast_deviation_count = len(devs)
            if not devs:
                rec.beast_deviation_html = (
                    '<span class="text-muted">%s</span>'
                    % esc(_('Aligned to the tree — no deviations.')))
                continue
            rows = ''.join(
                '<li><b>%s</b>: %s%s</li>' % (
                    esc(d.dimension_id.name),
                    esc(Kinds.get(d.deviation_kind, d.deviation_kind)),
                    esc(' — %s' % d.deviation_reason)
                    if d.deviation_reason else '')
                for d in devs)
            rec.beast_deviation_html = (
                '<div style="color:#856404;">⚠ %s</div><ul>%s</ul>'
                % (esc(_('%d deviation(s) from the tree (logged):')
                       % len(devs)), rows))

    def _beast_seed_dimensions(self):
        """Add one line per ENABLED registry dimension, applicable + mandatory
        INHERITED from the tree (mandatory_override='inherit' — it follows the
        tree live until FP&A overrides it). Idempotent: only adds dimensions not
        already present (never clobbers an existing per-GL override)."""
        Line = self.env['beast.fd.gl.dimension']
        Dimension = self.env['beast.fd.dimension']
        for rec in self:
            present = rec.beast_dimension_line_ids.mapped('dimension_id')
            for dim in Dimension.get_enabled(rec.company_id or self.env.company):
                if dim in present:
                    continue
                Line.create({
                    'default_id': rec.id,
                    'dimension_id': dim.id,
                    'applicable': True,
                    'mandatory_override': 'inherit',
                })
        return True

    def action_seed_dimensions(self):
        """Button: (re)seed the curated set from the tree."""
        self._beast_seed_dimensions()
        return True

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        # A new GL-keyed rule starts aligned to the tree — only for defaults
        # that carry a GL account (the dimension-rule records; a product- or
        # partner-only analytic default is not a GL dimension rule) and only
        # when the caller did not already provide its own dimension lines.
        for rec in records:
            if rec.account_id and not rec.beast_dimension_line_ids:
                rec._beast_seed_dimensions()
        return records
