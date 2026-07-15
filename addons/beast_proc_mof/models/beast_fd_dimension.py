# -*- coding: utf-8 -*-
"""Financial-dimension registry (Spec v3 §5, D4).

A governance layer OVER the existing analytic substrate — it never replaces
the type mechanism of `multilevel_analytic_accounting`, it maps onto it:

* one registry row per level (1–10); the row's analytic group / group type
  defines the dimension's value set;
* 3 rows enabled at seed (mirroring today's live levels 1–3); enabling a
  4th–10th is pure configuration — the columns pre-exist (mixin), disabled
  dimensions are invisible and never mandatory anywhere;
* business labels — requesters never see the term "Analytic Account"
  (Ticket §8.2);
* cost-string composition order; the JE always carries the individual level
  values, never the concatenated string (D10/A4);
* maker-checker through the core configuration engine (`version_id`).
"""
from odoo import api, fields, models, _

from .analytic_mixin_ext import BEAST_LEVEL_RANGE


class BeastFdDimension(models.Model):
    _name = 'beast.fd.dimension'
    _description = 'BEAST PROC Financial Dimension'
    _order = 'sequence, level_index'

    sequence = fields.Integer(default=10)
    name = fields.Char(
        string='Business Label', required=True,
        help="Label shown to requesters (never 'Analytic Account').")
    level_index = fields.Integer(
        required=True,
        help="The mixin level (1..10) this dimension governs. Levels 1–8 are the "
             "existing live fields; 9–10 were added by BEAST.")
    field_name = fields.Char(compute='_compute_field_name', store=True)
    group_type_id = fields.Many2one(
        'account.analytic.group.type', string='Group Type',
        help="Maps onto the existing type mechanism: groups of this type hold the "
             "dimension's values.")
    analytic_group_ids = fields.Many2many(
        'account.analytic.group', string='Value Groups',
        help="Explicit analytic groups whose accounts are this dimension's values "
             "(finer than, and additional to, the group type).")
    enabled = fields.Boolean(
        default=False,
        help="Disabled dimensions are hidden and never mandatory anywhere.")
    mandatory_default = fields.Boolean(
        default=False, help="Baseline mandate; refined by the rule layers (§5.3).")
    cost_string_include = fields.Boolean(default=False)
    cost_string_seq = fields.Integer(default=10)
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    company_ids = fields.Many2many('res.company', string='Companies',
                                   help="Empty = all companies.")
    effective_from = fields.Date()
    effective_to = fields.Date()
    version_id = fields.Many2one('beast.config.version', string='Configuration Version')
    notes = fields.Text()

    _sql_constraints = [
        ('level_uniq', 'unique(level_index)', 'One registry row per level.'),
        ('level_range', 'CHECK (level_index >= 1 AND level_index <= 10)',
         'Level must be between 1 and 10.'),
    ]

    @api.depends('level_index')
    def _compute_field_name(self):
        for rec in self:
            rec.field_name = 'analytic_account_ids_level_%d' % rec.level_index

    def _is_effective(self, on_date=None):
        self.ensure_one()
        on_date = on_date or fields.Date.context_today(self)
        return ((not self.effective_from or self.effective_from <= on_date)
                and (not self.effective_to or on_date <= self.effective_to))

    @api.model
    def get_enabled(self, company=None, context_applicability=None, on_date=None):
        """The active dimension set for a company/context — the single source
        every screen, validation and report uses."""
        company = company or self.env.company
        dims = self.search([('enabled', '=', True)])
        dims = dims.filtered(lambda d: d._is_effective(on_date))
        dims = dims.filtered(lambda d: not d.company_ids or company in d.company_ids)
        if context_applicability:
            dims = dims.filtered(
                lambda d: d.context_applicability in ('both', context_applicability))
        return dims

    def value_domain(self):
        """Selection domain for this dimension's values. Locked analytic
        accounts are excluded through the existing wt_analytic_lock behavior
        (R-005) — callers pass context {'hide_locked_analytic': True}."""
        self.ensure_one()
        domain = []
        if self.analytic_group_ids:
            domain = [('group_id', 'in', self.analytic_group_ids.ids)]
        elif self.group_type_id:
            domain = [('group_id.analytical_group_type_id', '=', self.group_type_id.id)]
        return domain

    # ------------------------------------------------------------------
    # Cost string (D10/A4: display & reporting only)
    # ------------------------------------------------------------------
    @api.model
    def compose_cost_string(self, record, company=None, context_applicability=None,
                            separator='-'):
        """Compose the cost string from a record carrying the level fields.

        Returns (full, short, complete): full uses code+name, short codes only;
        complete is False when an included dimension has no value.
        """
        dims = self.get_enabled(company, context_applicability).filtered(
            'cost_string_include').sorted(key=lambda d: (d.cost_string_seq, d.level_index))
        full_parts, short_parts, complete = [], [], True
        for dim in dims:
            account = record[dim.field_name] if dim.field_name in record._fields else False
            if account:
                # sudo: composing the display string must not require the
                # requester to hold analytic-accounting read ACLs (§8.2 —
                # requesters never interact with raw analytic records).
                account = account.sudo()
                code = account.code or account.name
                short_parts.append(code)
                full_parts.append('%s:%s' % (dim.name, code))
            else:
                short_parts.append('??')
                full_parts.append('%s:??' % dim.name)
                complete = False
        return separator.join(full_parts), separator.join(short_parts), complete

    # ------------------------------------------------------------------
    # PR-level mandatory enforcement (D4 — the ONLY enforcement point)
    # ------------------------------------------------------------------
    @api.model
    def check_line_dimensions(self, line_record, resolved_rules, reference=None):
        """Blocking validation used at PR submission ONLY (client note 1).
        PO and bill lines inherit values without BEAST re-enforcement, and
        non-PO bills keep today's behavior — never call this for them.

        :param resolved_rules: {level_index: {'mandatory': bool, 'visible': bool, ...}}
                               — the SNAPSHOTTED rule resolution for the line.
        """
        for level, rule in sorted(resolved_rules.items()):
            if not rule.get('mandatory'):
                continue
            field = 'analytic_account_ids_level_%d' % int(level)
            if field in line_record._fields and not line_record[field]:
                self.env['beast.error.code'].raise_error(
                    'FD-001',
                    dimension=rule.get('label', _('Level %s') % level),
                    reference=reference or line_record.display_name)
        return True
