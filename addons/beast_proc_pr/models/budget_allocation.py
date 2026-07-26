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
        # the COMPANY currency (TOTAL_AGREED §7.8: reserve/reconcile in
        # the budget/company currency) — a deliberate foreign-currency
        # allocation sets its currency + frozen fx_rate explicitly
        default=lambda self: self.env.company.currency_id)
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
    # Reservation lifecycle (R1.5 — atomic, idempotent, race-safe)
    # ------------------------------------------------------------------
    @api.constrains('request_line_id', 'state')
    def _check_one_active_per_line(self):
        """S1 (TOTAL_AGREED §7.1, user-confirmed supersession of the R1
        split-funding design): one PR line carries at most ONE active
        allocation — no combining budget balances to fund one line.
        Line-less migration rows stay exempt (PR-level legacy shape)."""
        for rec in self:
            if not rec.request_line_id \
                    or rec.state in ('released', 'rejected'):
                continue
            siblings = self.search_count([
                ('request_line_id', '=', rec.request_line_id.id),
                ('state', 'in', ('draft', 'reserved', 'consumed')),
                ('id', '!=', rec.id)])
            if siblings:
                self.env['beast.error.code'].raise_error(
                    'BUD-001',
                    reason=_('PR line "%s" already carries an active '
                             'allocation — one line funds from exactly '
                             'ONE budget (TOTAL_AGREED §7.1); a '
                             'shortfall is resolved through a governed '
                             'budget transfer, never by combining '
                             'balances.')
                    % rec.request_line_id.display_name,
                    required_action=_('Release the existing allocation '
                                      'first (amendment lineage) or '
                                      'launch the in-context budget '
                                      'transfer.'),
                    owner=_('FP&A'),
                    reference=rec.reference)

    def _reserved_company_amount(self):
        """The amount the budget actually reserves, in the BUDGET
        LINE's currency (TOTAL_AGREED §7.8): same currency → the
        amount; different currency → amount × the FROZEN dated rate.
        A cross-currency allocation without a frozen rate BLOCKS —
        never a silent unconverted reservation."""
        self.ensure_one()
        budget_currency = self.budget_line_id.currency_id \
            or self.env.company.currency_id
        if not self.currency_id or self.currency_id == budget_currency:
            return self.amount
        if not self.fx_rate:
            self.env['beast.error.code'].raise_error(
                'BUD-001',
                reason=_('allocation %s is in %s but the budget reserves '
                         'in %s and no frozen FX rate is set — a '
                         'cross-currency reservation requires the dated '
                         'conversion (D4).')
                % (self.reference, self.currency_id.name,
                   budget_currency.name),
                required_action=_('Set fx_rate/fx_date on the '
                                  'allocation, then reserve.'),
                owner=_('FP&A'),
                reference=self.reference)
        if not self.fx_date:
            self.fx_date = fields.Date.context_today(self)
        return self.amount * self.fx_rate

    def action_reserve(self):
        """Reserve THIS allocation's amount on its budget line.

        * idempotent — an already-reserved/consumed allocation returns
          untouched;
        * race-safe — the budget line row is LOCKED (FOR UPDATE) before
          availability is judged, so two parallel reservations serialize
          instead of double-spending one balance (handoff §8.2:
          "insufficient balance cannot be bypassed through parallel
          requests");
        * all-or-nothing per allocation — insufficient available balance
          raises BUD-001; no partial reservation exists."""
        Error = self.env['beast.error.code']
        Reservation = self.env['beast.budget.reservation']
        for rec in self:
            if rec.reservation_id and rec.state in ('reserved', 'consumed'):
                continue
            if rec.state != 'draft':
                Error.raise_error(
                    'BUD-001',
                    reason=_('allocation %s is %s — only a draft '
                             'allocation reserves.') % (rec.reference,
                                                        rec.state),
                    required_action=_('Create a new allocation (amendment '
                                      'lineage) instead.'),
                    reference=rec.reference)
            # serialize concurrent availability judgements on this line
            self.env.cr.execute(
                'SELECT id FROM beast_budget_line WHERE id = %s FOR UPDATE',
                (rec.budget_line_id.id,))
            rec.budget_line_id.invalidate_cache(
                ['reserved_amount', 'available_amount'],
                rec.budget_line_id.ids)
            available = rec.budget_line_id.available_amount
            # P0 fix (TOTAL_AGREED gap #5 / D4): a foreign-currency
            # allocation reserves the CONVERTED amount using a frozen
            # dated rate — never the raw foreign figure
            reserve_amount = rec._reserved_company_amount()
            if available < reserve_amount - 0.01:
                Error.raise_error(
                    'BUD-001',
                    reason=_('insufficient budget on line "%s": allocation '
                             '%s needs %s %.2f, available %s %.2f — '
                             'all-or-nothing, no partial reservation.')
                           % (rec.budget_line_id.name, rec.reference,
                              rec.currency_id.name, reserve_amount,
                              rec.currency_id.name, available),
                    required_action=_('Fund the line (budget transfer) or '
                                      'allocate against another line.'),
                    reference=rec.reference)
            reservation = Reservation.create({
                'model_name': rec.request_id._name,
                'res_id': rec.request_id.id,
                'amount': reserve_amount,
                'budget_version_id': rec.budget_version_id.id,
                'budget_line_id': rec.budget_line_id.id,
                'kind': 'official',
                'state': 'cleared',
            })
            rec.write({'reservation_id': reservation.id,
                       'state': 'reserved'})
            rec.request_id.beast_audit(
                'ALLOC-RESERVE', new_value=rec.reference,
                reason=_('Allocation %s reserved %s %.2f on budget line '
                         '"%s" (reservation %s).')
                       % (rec.reference, rec.currency_id.name, rec.amount,
                          rec.budget_line_id.name, reservation.reference))
        return True

    def action_release(self, reason=None):
        """Return this allocation's funds (amendment, quantity reduction,
        cancellation) — releases the backing reservation and closes the
        ledger row."""
        for rec in self:
            if rec.state == 'released':
                continue
            if rec.reservation_id and rec.reservation_id.state in (
                    'cleared', 'consumed'):
                rec.reservation_id.action_release()
            rec.write({'state': 'released',
                       'released_amount': rec.amount
                       - (rec.consumed_amount or 0.0)})
            rec.request_id.beast_audit(
                'ALLOC-RELEASE', new_value=rec.reference,
                reason=reason or _('Allocation %s released.')
                % rec.reference)
        return True

    # ------------------------------------------------------------------
    # Historic migration (R1.6 — handoff §8.2 strategy 5)
    # ------------------------------------------------------------------
    @api.model
    def _migrate_legacy_reservations(self):
        """One historic ACTIVE reservation → exactly one allocation
        (``source='migration'``, PR-level — legacy reservations knew no
        line). Idempotent: an already-backed reservation is skipped.

        Deliberately NOT migrated:
        * provisional/external-mode reservations (they carry no budget
          line — the ledger has nothing to anchor them to; the balancing
          gate ignores allocation-less requests, so they stay valid in
          the legacy shape);
        * draft and released reservations (no committed funding to
          ledger)."""
        Reservation = self.env['beast.budget.reservation']
        Request = self.env['beast.proc.request']
        candidates = Reservation.search([
            ('model_name', '=', 'beast.proc.request'),
            ('state', 'in', ('cleared', 'consumed')),
            ('budget_line_id', '!=', False),
        ])
        migrated = self.browse()
        for res in candidates:
            if self.search_count([('reservation_id', '=', res.id)]):
                continue
            request = Request.browse(res.res_id)
            if not request.exists():
                continue
            migrated |= self.create({
                'request_id': request.id,
                'budget_version_id': res.budget_version_id.id,
                'budget_line_id': res.budget_line_id.id,
                'company_id': res.company_id.id
                or self.env.company.id,
                'currency_id': res.currency_id.id,
                'amount': res.amount,
                'state': 'consumed' if res.state == 'consumed'
                else 'reserved',
                'consumed_amount': res.amount
                if res.state == 'consumed' else 0.0,
                'reservation_id': res.id,
                'source': 'migration',
                'notes': _('Migrated from the legacy single-reservation '
                           'shape (R1.6).'),
            })
        return migrated

    # ------------------------------------------------------------------
    # Ledger sums (the R1.5 gate + reporting consume these)
    # ------------------------------------------------------------------
    @api.model
    def _sync_from_reservations(self, reservations, event):
        """R1.7: the allocation FOLLOWS its backing reservation through
        the existing PO-consumption and release paths — one sync point,
        every caller of the reservation lifecycle covered. A consumed
        allocation never un-consumes on release (a closure-time release is
        availability housekeeping; the ledger keeps the spend history)."""
        allocations = self.sudo().search([
            ('reservation_id', 'in', reservations.ids)])
        for alloc in allocations:
            if event == 'consumed' and alloc.state == 'reserved':
                alloc.write({'state': 'consumed',
                             'consumed_amount': alloc.amount})
            elif event == 'released' and alloc.state in ('draft',
                                                         'reserved'):
                alloc.write({'state': 'released',
                             'released_amount': alloc.amount})
        return allocations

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


class BeastBudgetReservation(models.Model):
    _inherit = 'beast.budget.reservation'

    def action_consume(self):
        res = super().action_consume()
        self.env['beast.budget.allocation']._sync_from_reservations(
            self, 'consumed')
        return res

    def action_release(self):
        res = super().action_release()
        self.env['beast.budget.allocation']._sync_from_reservations(
            self, 'released')
        return res


class BeastProcRequestLineBudgetStatus(models.Model):
    """§4.4 cart truth: every requirement line carries its EXACT budget
    status live — the same schema-driven identity the clearance uses
    (S1 resolve_exact), never a score."""
    _inherit = 'beast.proc.request.line'

    exact_budget_status = fields.Selection([
        ('unchecked', 'No active budget version'),
        ('incomplete', 'Signature incomplete'),
        ('missing', 'No budget line'),
        ('short', 'Budget short'),
        ('transfer_pending', 'Budget transfer pending'),
        ('matched', 'Budget matched'),
    ], compute='_compute_exact_budget_status', string='Budget',
        help="The line's exact-budget identity check (§7.3): the "
             "signature (GL + budget-keyed dimensions) either resolves "
             "its ONE budget line — sufficient or short — or the line "
             "needs dimension completion / a same-GL transfer. A live "
             "draft transfer wired to this request (or funding the "
             "line's exact budget) reads 'transfer pending' (§4.4 "
             "in-context tracking). Resolved sudo for DISPLAY only; "
             "amounts stay behind FP&A ACLs.")

    @api.depends('gl_account_id', 'quantity', 'price_estimate',
                 'catalogue_item_id.gl_account_id', 'spend_pool_id',
                 'request_id.company_id')
    def _compute_exact_budget_status(self):
        Version = self.env['beast.budget.version'].sudo()
        Line = self.env['beast.budget.line'].sudo()
        versions = {}
        for line in self:
            company = line.request_id.company_id or self.env.company
            if company.id not in versions:
                versions[company.id] = Version.search([
                    ('company_id', '=', company.id),
                    ('state', '=', 'active')], limit=1)
            version = versions[company.id]
            if not version:
                line.exact_budget_status = 'unchecked'
                continue
            gl = line.effective_line_gl()   # handoff §1.3: never raw
            if not gl:
                line.exact_budget_status = 'incomplete'
                continue
            level_values = {}
            for level in Line._get_key_levels():
                field = 'analytic_account_ids_level_%d' % level
                if field in line._fields and line[field]:
                    level_values[level] = line[field]
            exact, _why = Line.resolve_exact(
                version, gl_account=gl,
                level_values=level_values or None)
            if exact is None:
                status = 'missing'
            elif exact.available_amount >= (line.subtotal or 0.0):
                status = 'matched'
            else:
                status = 'short'
            if status in ('missing', 'short') \
                    and line.request_id.id \
                    and self._line_transfer_pending(line, exact):
                status = 'transfer_pending'
            line.exact_budget_status = status

    @api.model
    def _line_transfer_pending(self, line, exact):
        """§4.4 in-context tracking: a DRAFT same-GL transfer is live for
        this line — wired to its request through the S1c re-check, or
        funding the line's exact budget line directly."""
        Transfer = self.env['beast.budget.transfer'].sudo()
        request = line.request_id
        recheck = [
            '&', ('recheck_model', '=', request._name),
            ('recheck_res_id', '=', request.id)]
        if exact:
            sub = ['|'] + recheck + [('dest_line_id', '=', exact.id)]
        else:
            sub = recheck
        return bool(Transfer.search_count(
            [('state', '=', 'draft')] + sub))
