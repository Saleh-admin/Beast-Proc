# -*- coding: utf-8 -*-
"""Goods Receipt / Service Entry — flow 9.14 (ZGRN01 / ZSCC01).

CLIENT DECISION D10: the ``stock`` module is optional — the GRN is a pure
CONTROL record. It never creates stock moves; PO open quantity/value are
operational balances only, accounting remains Odoo's alone (D3).

Controls implemented here (flow 9.14 blocking validations):

* Receiver authorization — only the Goods Receiver role may submit
  (APR-001).
* Quantity not above permitted — received ≤ ordered minus what prior
  accepted receipts of the same control already consumed (THR-001
  'quantity exceeds permitted'); accepted + rejected must equal received.
* Rejection reason mandatory on every rejected quantity (ATT-001).
* Receiver ≠ certifier — the SoD dual-control guard
  (``beast.sod.rule.assert_different_user``, APR-001).
* Evidence mandatory at certification when inspection is required
  (ATT-001).
* Capex asset reference carried per line (plain reference per A10).

Service entry = ``receipt_type='service'``: certification requires the
completion note and generates the Service Completion Certificate as a
controlled document (flow 9.14 acceptance criterion).
"""
import base64

from odoo import api, fields, models, _
from odoo.tools import float_compare

#: Canonical Receipt status set (Ticket §18.2) — EXACT.
RECEIPT_STATES = [
    ('pending', 'Pending'),
    ('partial', 'Partial'),
    ('accepted', 'Accepted'),
    ('rejected', 'Rejected'),
    ('conditional', 'Conditional'),
]

#: Quantity precision for the receipt arithmetic.
QTY_DIGITS = 3


class BeastReceipt(models.Model):
    _name = 'beast.receipt'
    _description = 'BEAST PROC Goods Receipt / Service Entry (GRN)'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        readonly=True, copy=False, index=True,
        help="Assigned from the GRN/ sequence at creation.")
    po_control_id = fields.Many2one(
        'beast.po.control', string='PO Control', required=True,
        ondelete='restrict', index=True, tracking=True)
    pr_id = fields.Many2one(
        related='po_control_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    vendor_profile_id = fields.Many2one(
        related='po_control_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    milestone_id = fields.Many2one(
        'beast.delivery.milestone', string='Milestone', ondelete='set null',
        domain="[('po_control_id', '=', po_control_id)]",
        help="Optional execution-plan milestone this receipt fulfils; its "
             "state is updated from the certified receipt outcome.")
    receipt_type = fields.Selection([
        ('goods', 'Goods Receipt'),
        ('service', 'Service Entry'),
    ], default='goods', required=True, index=True)
    state = fields.Selection(
        RECEIPT_STATES, default='pending', required=True, index=True,
        tracking=True, copy=False,
        help="Canonical Receipt status set — outcome computed at submit "
             "from the line quantities (partial while cumulative accepted "
             "is below ordered; conditional = accepted with reservation).")
    line_ids = fields.One2many(
        'beast.receipt.line', 'receipt_id', string='Lines')
    received_by_id = fields.Many2one(
        'res.users', string='Received By', readonly=True,
        default=lambda self: self.env.uid)
    certified_by_id = fields.Many2one(
        'res.users', string='Certified By', readonly=True, copy=False)
    with_reservation = fields.Boolean(
        string='Accept with Reservation',
        help="Accepted-with-reservation receipt: the outcome state becomes "
             "Conditional (flow 9.14 step 2).")
    inspection_required = fields.Boolean(
        help="Certification requires linked evidence (in addition to any "
             "inspection mandate on the milestone).")
    inspection_note = fields.Text()
    service_completion_note = fields.Text(
        help="Mandatory for service entries at certification; feeds the "
             "generated Service Completion Certificate.")
    evidence_document_id = fields.Many2one(
        'beast.document', string='Evidence Document', copy=False,
        help="Inspection/receipt evidence (photos, reports…) — mandatory "
             "at certification when inspection is required (ATT-001).")
    company_id = fields.Many2one(
        related='po_control_id.company_id', store=True, readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.receipt') or '/'
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _assert_receiver_group(self, what):
        """Receiver authorization (flow 9.14 blocking control, APR-001)."""
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_goods_receiver',
                param_key='receipt.receive'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('%s requires the Goods Receiver / Service Entry '
                         'Owner role.') % what,
                required_action=_('Route the receipt to an authorized '
                                  'receiver.'),
                owner=_('Goods Receiver'),
                reference=self.reference if len(self) == 1 else None)

    def _prior_accepted_qty(self, po_line_ref, exclude_lines=None):
        """Cumulative quantity already accepted for one PO line reference
        across the submitted receipts of the same control."""
        self.ensure_one()
        lines = self.env['beast.receipt.line'].search([
            ('receipt_id.po_control_id', '=', self.po_control_id.id),
            ('receipt_id.state', 'in', ('partial', 'accepted', 'conditional')),
            ('receipt_id', '!=', self.id),
            ('po_line_ref', '=', po_line_ref),
        ])
        if exclude_lines:
            lines -= exclude_lines
        return sum(lines.mapped('qty_accepted'))

    # ------------------------------------------------------------------
    # Step 2/3 — submit the receipt (receiver)
    # ------------------------------------------------------------------
    def action_submit_receipt(self):
        """Validate and submit: receiver authorization, quantity controls,
        rejection reasons; outcome state computed from the lines. Audited
        REC-SUBMIT."""
        Error = self.env['beast.error.code']
        self._assert_receiver_group(_('Submitting a receipt'))
        for rec in self:
            if rec.state != 'pending':
                Error.raise_error(
                    'APR-001',
                    reason=_('Only a pending receipt can be submitted '
                             '(current state: %s).') % rec.state,
                    required_action=_('Record corrections on a NEW receipt '
                                      '— submitted receipts are preserved '
                                      'as-is (append-only history).'),
                    reference=rec.reference)
            if not rec.line_ids:
                Error.raise_error(
                    'ATT-001',
                    reason=_('The receipt has no lines — partial receipt is '
                             'line-level (flow 9.14).'),
                    required_action=_('Add at least one receipt line.'),
                    reference=rec.reference)
            any_accepted = any_rejected = False
            for line in rec.line_ids:
                # rejected + accepted must equal received
                if float_compare(line.qty_accepted + line.qty_rejected,
                                 line.qty_received,
                                 precision_digits=QTY_DIGITS) != 0:
                    Error.raise_error(
                        'THR-001',
                        reason=_('Line "%s": accepted (%.3f) + rejected '
                                 '(%.3f) must equal received (%.3f).')
                               % (line.po_line_ref, line.qty_accepted,
                                  line.qty_rejected, line.qty_received),
                        required_action=_('Split the received quantity '
                                          'fully between accepted and '
                                          'rejected.'),
                        reference=rec.reference)
                # rejection reason mandatory (ATT-001)
                if float_compare(line.qty_rejected, 0.0,
                                 precision_digits=QTY_DIGITS) > 0 \
                        and not (line.rejection_reason
                                 and line.rejection_reason.strip()):
                    Error.raise_error(
                        'ATT-001',
                        reason=_('Line "%s" rejects %.3f unit(s) without a '
                                 'documented rejection reason.')
                               % (line.po_line_ref, line.qty_rejected),
                        required_action=_('Record the rejection reason '
                                          '(and evidence) on every '
                                          'rejected quantity.'),
                        reference=rec.reference)
                # quantity not above permitted (THR-001) — cumulative
                remaining = line.qty_ordered - rec._prior_accepted_qty(
                    line.po_line_ref)
                if float_compare(line.qty_received, remaining,
                                 precision_digits=QTY_DIGITS) > 0:
                    Error.raise_error(
                        'THR-001',
                        reason=_('Line "%s": quantity exceeds permitted — '
                                 'received %.3f but only %.3f remain(s) '
                                 'open (ordered %.3f minus prior accepted '
                                 'receipts of %s).')
                               % (line.po_line_ref, line.qty_received,
                                  remaining, line.qty_ordered,
                                  rec.po_control_id.reference),
                        required_action=_('Receive at most the open '
                                          'quantity; excess deliveries '
                                          'require a PO amendment (flow '
                                          '9.15).'),
                        reference=rec.reference)
                any_accepted = any_accepted or float_compare(
                    line.qty_accepted, 0.0, precision_digits=QTY_DIGITS) > 0
                any_rejected = any_rejected or float_compare(
                    line.qty_rejected, 0.0, precision_digits=QTY_DIGITS) > 0

            # outcome — canonical Receipt status set
            total_ordered = sum(rec.line_ids.mapped('qty_ordered'))
            accepted_to_date = sum(
                rec._prior_accepted_qty(line.po_line_ref) + line.qty_accepted
                for line in rec.line_ids)
            if not any_accepted and any_rejected:
                outcome = 'rejected'
            elif rec.with_reservation and any_accepted:
                outcome = 'conditional'
            elif float_compare(accepted_to_date, total_ordered,
                               precision_digits=QTY_DIGITS) < 0:
                outcome = 'partial'
            else:
                outcome = 'accepted'
            rec.write({'state': outcome,
                       'received_by_id': self.env.uid})
            rec.beast_audit(
                'REC-SUBMIT', new_value=outcome,
                reason=_('%s receipt %s submitted against %s: %d line(s), '
                         'accepted-to-date %.3f of %.3f ordered → %s.')
                       % (dict(rec._fields['receipt_type'].selection)
                          [rec.receipt_type],
                          rec.reference, rec.po_control_id.reference,
                          len(rec.line_ids), accepted_to_date,
                          total_ordered, outcome))
        return True

    # ------------------------------------------------------------------
    # Certification (SoD: receiver ≠ certifier)
    # ------------------------------------------------------------------
    def _assert_certifier_group(self):
        if not (self._beast_user_in_authority(
                    'beast_proc_core.group_role_goods_receiver',
                    param_key='receipt.certify')
                or self._beast_user_in_authority(
                    'beast_proc_core.group_role_buyer',
                    param_key='receipt.certify')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Certifying a receipt requires the Goods Receiver '
                         'or Procurement Buyer role.'),
                required_action=_('Route the certification to an '
                                  'authorized user.'),
                owner=_('Goods Receiver / Procurement Buyer'),
                reference=self.reference if len(self) == 1 else None)

    def _requires_asset_refs(self):
        """CAPEX determination for the certification mandate: the governing
        PR carries at least one line booking to an asset-group GL account
        (goods receipts only — services never register assets)."""
        self.ensure_one()
        pr = self.po_control_id.pr_id
        if not pr or self.receipt_type == 'service':
            return False
        # sudo: an engine-side control — the certifier needs no read access
        # to the chart of accounts to be held to the mandate
        lines = pr.sudo().line_ids
        if 'is_capex' not in lines._fields:
            return False
        return bool(lines.filtered('is_capex'))

    def action_certify(self):
        """Certify the submitted receipt. THE SoD control of the flow:
        the receiver can never certify their own receipt. Evidence is
        mandatory when inspection is required; service entries generate
        the Service Completion Certificate. Audited REC-CERTIFY."""
        Error = self.env['beast.error.code']
        self._assert_certifier_group()
        for rec in self:
            if rec.state == 'pending':
                Error.raise_error(
                    'APR-001',
                    reason=_('The receipt has not been submitted yet — '
                             'there is nothing to certify.'),
                    required_action=_('Submit the receipt first.'),
                    reference=rec.reference)
            if rec.certified_by_id:
                Error.raise_error(
                    'APR-001',
                    reason=_('Receipt %s is already certified by %s.')
                           % (rec.reference, rec.certified_by_id.name),
                    required_action=_('Certification happens once; record '
                                      'corrections on a new receipt.'),
                    reference=rec.reference)
            # THE SoD — receiver ≠ certifier
            self.env['beast.sod.rule'].assert_different_user(
                rec, rec.received_by_id, 'SOD-REC',
                _('Receipt certification'))
            # evidence mandate (ATT-001)
            inspection = rec.inspection_required or (
                rec.milestone_id and rec.milestone_id.inspection_required)
            if inspection and not rec.evidence_document_id:
                Error.raise_error(
                    'ATT-001',
                    reason=_('Inspection is required for this receipt/'
                             'milestone but no evidence document is '
                             'linked.'),
                    required_action=_('Attach the inspection evidence '
                                      '(photos, report, certificate) as a '
                                      'controlled document, then certify.'),
                    reference=rec.reference)
            # service entry — completion note + generated certificate
            if rec.receipt_type == 'service':
                if not (rec.service_completion_note
                        and rec.service_completion_note.strip()):
                    Error.raise_error(
                        'ATT-001',
                        reason=_('A service entry cannot be certified '
                                 'without the service completion note.'),
                        required_action=_('Describe the completed service/'
                                          'milestone, then certify.'),
                        reference=rec.reference)
            # capex asset-reference mandate (merge plan 2.5): a CAPEX
            # receipt certifies the asset EXISTS — every accepted line
            # must carry the asset reference (client decision A10)
            if rec._requires_asset_refs():
                missing = rec.line_ids.filtered(
                    lambda l: l.qty_accepted > 0
                    and not (l.asset_ref or '').strip())
                if missing:
                    Error.raise_error(
                        'ATT-001',
                        reason=_('CAPEX receipt: accepted line(s) %s carry '
                                 'no asset reference — the asset register '
                                 'cannot be updated from this '
                                 'certification.')
                        % ', '.join(missing.mapped('po_line_ref')),
                        required_action=_('Enter the asset reference on '
                                          'every accepted line, then '
                                          'certify.'),
                        owner=_('Goods Receiver'),
                        reference=rec.reference)
            rec.write({'certified_by_id': self.env.uid})
            if rec.receipt_type == 'service':
                rec._generate_completion_certificate()
            if rec.po_control_id.pr_id:
                self.env['beast.notification.rule'].sudo().fire(
                    'REC-CERTIFIED', rec.po_control_id.pr_id,
                    body=_('Receipt %s certified (%s).')
                    % (rec.reference, rec.state))
            rec.beast_audit(
                'REC-CERTIFY', new_value=rec.state,
                reason=_('Receipt %s certified (%s) by %s — received by %s '
                         '(SoD receiver ≠ certifier verified).')
                       % (rec.reference, rec.state, self.env.user.name,
                          rec.received_by_id.name),
                evidence_ref=rec.evidence_document_id.reference or False)
            rec._apply_to_milestone()
        return True

    def _generate_completion_certificate(self):
        """Flow 9.14 AC: 'Service completion certificate can be generated
        and approved' — a frozen text certificate wrapped as a controlled
        document (doc_type report)."""
        self.ensure_one()
        body = _(
            'SERVICE COMPLETION CERTIFICATE\n'
            '==============================\n'
            'Receipt:        %(ref)s\n'
            'PO Control:     %(po)s\n'
            'Vendor:         %(vendor)s\n'
            'Milestone:      %(milestone)s\n'
            'Outcome:        %(state)s\n'
            'Received by:    %(receiver)s\n'
            'Certified by:   %(certifier)s\n'
            'Certified at:   %(when)s\n'
            '\nCompletion note:\n%(note)s\n'
        ) % {
            'ref': self.reference,
            'po': self.po_control_id.reference,
            'vendor': self.vendor_profile_id.partner_id.display_name or '-',
            'milestone': self.milestone_id.name or '-',
            'state': self.state,
            'receiver': self.received_by_id.name,
            'certifier': self.env.user.name,
            'when': fields.Datetime.now(),
            'note': self.service_completion_note or '',
        }
        attachment = self.env['ir.attachment'].create({
            'name': 'COC-%s.txt' % self.reference,
            'datas': base64.b64encode(body.encode('utf-8')),
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'text/plain',
        })
        return self.beast_attach_document(
            attachment,
            name=_('Service Completion Certificate — %s') % self.reference,
            doc_type='report')

    def _apply_to_milestone(self):
        """Update the linked milestone from the certified receipt outcome
        (milestone states mirror the Receipt status set)."""
        self.ensure_one()
        if not self.milestone_id:
            return
        self.milestone_id.write({
            'state': self.state,
            'evidence_ref': self.evidence_document_id.reference
                            or self.milestone_id.evidence_ref,
        })
        self.milestone_id.plan_id._check_completion()


class BeastReceiptLine(models.Model):
    _name = 'beast.receipt.line'
    _description = 'BEAST PROC Receipt Line'
    _order = 'receipt_id, id'

    receipt_id = fields.Many2one(
        'beast.receipt', required=True, ondelete='cascade', index=True)
    po_line_ref = fields.Char(
        string='PO Line', required=True,
        help="Description/reference of the PO line being received (the GRN "
             "is a control record — D10: no stock moves).")
    qty_ordered = fields.Float(digits=(16, QTY_DIGITS))
    qty_received = fields.Float(digits=(16, QTY_DIGITS))
    qty_accepted = fields.Float(digits=(16, QTY_DIGITS))
    qty_rejected = fields.Float(digits=(16, QTY_DIGITS))
    rejection_reason = fields.Text(
        help="Mandatory whenever a quantity is rejected (ATT-001).")
    asset_ref = fields.Char(
        string='Asset Reference',
        help="Capex asset reference per client decision A10 — a plain "
             "reference; the asset master stays in Odoo.")
