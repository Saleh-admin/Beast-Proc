# -*- coding: utf-8 -*-
"""Budget Allocation Ledger (R1.4 — master handoff §8.2).

One PR line funds through ONE OR MORE allocations; each allocation carries
exactly one reservation. The ledger is what a loose many-to-many between PRs
and budget lines can never be: proof of how much was charged to each budget
line, that allocations equal the approved totals, which reservation was
released or consumed, what changed after approval, and how PO changes and
cancellations return funds.

Shape:  PR line → beast.budget.allocation (n) → beast.budget.reservation (1:1)

Invariants owned here (model-level):
* amount > 0 (SQL);
* one reservation never backs two allocations (SQL unique);
* consumed + released never exceed the allocated amount;
* an allocation is immutable once its reservation is consumed.

The balancing invariant (Σ line allocations = line subtotal; Σ lines = PR
total) is enforced at the BUDGET-CLEARANCE GATE (R1.5) — a draft ledger may
be legitimately unbalanced while the requester works. Historic
single-reservation records migrate one-reservation → one-allocation with
``source='migration'`` (R1.6); those may carry no line (legacy PR-level
reservations), which is why ``request_line_id`` is not required at the
schema level — the R1.5 gate requires it for NEW intake.
"""
from odoo import api, fields, models, _

ALLOCATION_STATES = [
    ('draft', 'Draft'),
    ('reserved', 'Reserved'),
    ('consumed', 'Consumed'),
    ('released', 'Released'),
]

ALLOCATION_SOURCES = [
    ('intake', 'Request Intake'),
    ('amendment', 'Amendment'),
    ('po', 'PO Consumption'),
    ('cancellation', 'Cancellation / Release'),
    ('migration', 'Historic Migration'),
]


class BeastBudgetAllocation(models.Model):
    _name = 'beast.budget.allocation'
    _description = 'BEAST PROC Budget Allocation (ledger)'
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        default=lambda self: _('New'), readonly=True, copy=False, index=True)
    request_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request', required=True,
        ondelete='restrict', index=True)
    request_line_id = fields.Many2one(
        'beast.proc.request.line', string='Request Line',
        ondelete='restrict', index=True,
        domain="[('request_id', '=', request_id)]",
        help="The funded line. Empty only on migrated legacy allocations "
             "(historic reservations were PR-level) — the clearance gate "
             "requires it for new intake.")
    budget_version_id = fields.Many2one(
        'beast.budget.version', required=True, ondelete='restrict',
        index=True)
    budget_line_id = fields.Many2one(
        'beast.budget.line', required=True, ondelete='restrict', index=True,
        domain="[('version_id', '=', budget_version_id)]")
    company_id = fields.Many2one(
        'res.company', required=True,
        default=lambda self: self.env.company)
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.ref(
            'base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    amount = fields.Monetary(
        required=True, currency_field='currency_id',
        help="The amount this allocation charges to its budget line.")
    consumed_amount = fields.Monetary(
        readonly=True, copy=False, currency_field='currency_id',
        help="Portion consumed by PO issue / receipt / invoice lineage.")
    released_amount = fields.Monetary(
        readonly=True, copy=False, currency_field='currency_id',
        help="Portion returned by amendment, quantity reduction or "
             "cancellation.")
    fx_rate = fields.Float(
        digits=(16, 8), copy=False,
        help="Explicit conversion rate when the allocation currency "
             "differs from the company currency (decision D4).")
    fx_date = fields.Date(
        copy=False, help="Rate date backing fx_rate.")
    gl_account_id = fields.Many2one(
        'account.account', string='GL Account',
        help="The GL this allocation books against — frozen at clearance.")
    dimension_snapshot = fields.Text(
        readonly=True, copy=False,
        help="Financial-dimension coordinates (JSON) frozen at clearance.")
    state = fields.Selection(
        ALLOCATION_STATES, default='draft', required=True, index=True,
        tracking=False, copy=False)
    reservation_id = fields.Many2one(
        'beast.budget.reservation', string='Reservation', copy=False,
        ondelete='restrict', index=True,
        help="The single reservation backing this allocation (1:1).")
    source = fields.Selection(
        ALLOCATION_SOURCES, default='intake', required=True, index=True)
    parent_allocation_id = fields.Many2one(
        'beast.budget.allocation', string='Supersedes', copy=False,
        ondelete='restrict',
        help="Amendment lineage — the allocation this one supersedes or "
             "adjusts.")
    external_ref = fields.Char(
        copy=False,
        help="External clearance/confirmation reference where the budget "
             "is confirmed outside Odoo.")
    approved_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    notes = fields.Text()

    _sql_constraints = [
        ('amount_positive', 'CHECK(amount > 0)',
         'An allocation amount must be strictly positive.'),
        ('reservation_uniq', 'unique(reservation_id)',
         'A reservation can back exactly one allocation.'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', _('New')) == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.budget.allocation') or _('New')
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Invariants
    # ------------------------------------------------------------------
    @api.constrains('consumed_amount', 'released_amount', 'amount')
    def _check_consumption_within_amount(self):
        for rec in self:
            if (rec.consumed_amount or 0.0) < 0 \
                    or (rec.released_amount or 0.0) < 0:
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('allocation %s carries a negative '
                             'consumed/released amount.') % rec.reference,
                    required_action=_('Correct the amounts.'),
                    reference=rec.reference)
            if (rec.consumed_amount or 0.0) + (rec.released_amount or 0.0) \
                    > rec.amount + 0.01:
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('allocation %s: consumed (%s) + released (%s) '
                             'exceed the allocated %s.')
                           % (rec.reference, rec.consumed_amount,
                              rec.released_amount, rec.amount),
                    required_action=_('An increase is a NEW allocation '
                                      '(amendment lineage), never an '
                                      'overdraft of this one.'),
                    reference=rec.reference)

    @api.constrains('request_line_id', 'request_id')
    def _check_line_belongs_to_request(self):
        for rec in self:
            if rec.request_line_id and \
                    rec.request_line_id.request_id != rec.request_id:
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('allocation %s funds a line of a DIFFERENT '
                             'request.') % rec.reference,
                    required_action=_('Pick a line of the allocation\'s '
                                      'own request.'),
                    reference=rec.reference)

    @api.constrains('budget_line_id', 'budget_version_id')
    def _check_budget_line_version(self):
        for rec in self:
            if rec.budget_line_id.version_id != rec.budget_version_id:
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('allocation %s references budget line "%s" '
                             'outside version %s.')
                           % (rec.reference, rec.budget_line_id.name,
                              rec.budget_version_id.display_name),
                    required_action=_('Pick a line of the allocation\'s '
                                      'budget version.'),
                    reference=rec.reference)

    def write(self, vals):
        # a consumed allocation is ledger history — only the lineage and
        # notes stay writable (corrections flow through NEW allocations)
        frozen = {'amount', 'budget_line_id', 'budget_version_id',
                  'request_id', 'request_line_id', 'currency_id',
                  'gl_account_id'}
        for rec in self:
            if rec.state == 'consumed' and frozen & set(vals):
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('allocation %s is CONSUMED — the ledger entry '
                             'is immutable.') % rec.reference,
                    required_action=_('Record an amendment allocation '
                                      '(parent lineage) instead.'),
                    reference=rec.reference)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Ledger sums (the R1.5 gate + reporting consume these)
    # ------------------------------------------------------------------
    @api.model
    def line_allocated(self, request_line):
        """Σ active (non-released) allocation amounts of one PR line."""
        rows = self.search([
            ('request_line_id', '=', request_line.id),
            ('state', 'in', ('draft', 'reserved', 'consumed'))])
        return sum(rows.mapped('amount')) - sum(
            rows.mapped('released_amount'))

    @api.model
    def request_allocated(self, request):
        """Σ active allocation amounts of one PR."""
        rows = self.search([
            ('request_id', '=', request.id),
            ('state', 'in', ('draft', 'reserved', 'consumed'))])
        return sum(rows.mapped('amount')) - sum(
            rows.mapped('released_amount'))
