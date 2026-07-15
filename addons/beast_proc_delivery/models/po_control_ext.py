# -*- coding: utf-8 -*-
"""Odoo invoice-status visibility — flow 9.17 (additive inherit).

CLIENT DECISION D3: BEAST NEVER writes accounting. This panel READS
``account.move`` (state / payment_state / origin) and summarizes it per
the Ticket categories: no invoice · under review · partially invoiced ·
fully invoiced · blocked. No invoice action exists anywhere in BEAST.

R-010: the existing ``wt_invoice_approval_workflow`` field
``approved_for_payment`` is part of the integration subset but may be
absent on a local dev database — it is therefore read DEFENSIVELY
(``'approved_for_payment' in move._fields``), never depended on.
"""
from odoo import api, fields, models, _

INVOICE_MOVE_TYPES = ('in_invoice', 'in_refund')


class BeastPoControl(models.Model):
    _inherit = 'beast.po.control'

    invoice_status_summary = fields.Text(
        compute='_compute_invoice_status', string='Odoo Invoice Status',
        help="READ-ONLY mirror of the Odoo invoice landscape for this PO "
             "(D3: no invoice processing in BEAST).")
    invoice_block_note = fields.Char(
        compute='_compute_invoice_status', string='Invoice Blocker')
    last_status_refresh = fields.Datetime(
        readonly=True, copy=False, string='Status Read At',
        help="When the read-only Odoo status was last refreshed "
             "(audited ODOO-STATUS-READ).")

    # ------------------------------------------------------------------
    # Read-only accounting reads (D3)
    # ------------------------------------------------------------------
    def _linked_invoices(self):
        """Vendor bills/refunds linked to the generated PO — via the
        purchase module's ``invoice_ids`` when present, else by origin.
        None-guarded: controls without a purchase order read as 'no
        invoice'."""
        self.ensure_one()
        Move = self.env['account.move'].sudo()
        po = self.purchase_order_id
        if not po:
            return Move.browse()
        if 'invoice_ids' in po._fields:
            moves = po.invoice_ids
        else:  # pragma: no cover — purchase always provides invoice_ids
            moves = Move.search([('invoice_origin', '=', po.name)])
        return moves.filtered(lambda m: m.move_type in INVOICE_MOVE_TYPES)

    @api.model
    def _move_blocked(self, move):
        """A posted, unpaid bill explicitly NOT approved for payment by
        the existing wt_invoice_approval_workflow (R-010, defensive)."""
        return ('approved_for_payment' in move._fields
                and move.state == 'posted'
                and move.payment_state not in ('paid', 'in_payment')
                and not move.approved_for_payment)

    def _invoice_category(self, moves):
        """Ticket flow 9.17 step 2 categories."""
        self.ensure_one()
        live = moves.filtered(lambda m: m.state != 'cancel')
        if not live:
            return 'no invoice'
        if any(self._move_blocked(m) for m in live):
            return 'blocked'
        if any(m.state == 'draft' for m in live):
            return 'under review'
        po_total = self.purchase_order_id.amount_total or 0.0
        invoiced = sum(m.amount_total * (-1 if m.move_type == 'in_refund'
                                         else 1)
                       for m in live if m.state == 'posted')
        if po_total and invoiced < po_total:
            return 'partially invoiced'
        return 'fully invoiced'

    def _compute_invoice_status(self):
        for rec in self:
            moves = rec._linked_invoices()
            category = rec._invoice_category(moves)
            lines = [_('Category: %s') % category]
            for move in moves:
                approved = ''
                if 'approved_for_payment' in move._fields:
                    approved = _(' · approved for payment: %s') % (
                        _('yes') if move.approved_for_payment else _('no'))
                lines.append('%s — %s / %s%s' % (
                    move.name or move.display_name, move.state,
                    move.payment_state or '-', approved))
            if not moves:
                lines.append(_('No Odoo invoice references this PO.'))
            rec.invoice_status_summary = '\n'.join(lines)
            blocked = moves.filtered(lambda m: rec._move_blocked(m))
            rec.invoice_block_note = blocked and _(
                'Blocked in Odoo (not approved for payment): %s'
            ) % ', '.join(m.name or str(m.id) for m in blocked) or False

    def action_refresh_invoice_status(self):
        """Refresh + timestamp the read-only status (flow 9.17 AC:
        'Read-only status is refreshed and timestamped'). Audited
        ODOO-STATUS-READ — a read event, never a write to accounting."""
        for rec in self:
            rec.invalidate_cache(
                ['invoice_status_summary', 'invoice_block_note'], rec.ids)
            rec.write({'last_status_refresh': fields.Datetime.now()})
            rec.beast_audit(
                'ODOO-STATUS-READ',
                new_value=rec._invoice_category(rec._linked_invoices()),
                reason=_('Odoo invoice status read (read-only, D3): %s')
                       % (rec.invoice_status_summary or '').replace('\n', ' | '))
        return True
