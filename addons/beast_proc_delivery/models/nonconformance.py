# -*- coding: utf-8 -*-
"""Non-Conformance & Corrective Action — flow 9.15.

The NCR carries the canonical NCR status set (Ticket §18.2) end to end:
Open → Vendor Responded → Correction in Progress → Ready for
Reinspection → Accepted / Rejected (→ Closed), with Escalated available
from any live state. Controls:

* Severity drives the Guardian alert (flow 9.15 AC): a CRITICAL NCR
  audits NCR-OPEN with the guardian flag and lands in the exception
  register (defensive call — the register ships with
  ``beast_proc_fasttrack``, which is not a dependency).
* Closure evidence is MANDATORY (ATT-001 'closure evidence mandatory').
* A serious NCR (major/critical) closing spawns a vendor scorecard
  (trigger 'serious_ncr') plus a Vendor Performance Owner task —
  flow 9.16 trigger wiring.
* Every lifecycle transition is audited NCR-*.

PO amendment (the other half of flow 9.15) is owned by
``beast_proc_po`` (amendment tolerance vs the award-line baseline).
"""
from odoo import api, fields, models, _

#: Canonical NCR status set (Ticket §18.2) — EXACT.
NCR_STATES = [
    ('open', 'Open'),
    ('vendor_responded', 'Vendor Responded'),
    ('correction_in_progress', 'Correction in Progress'),
    ('ready_reinspection', 'Ready for Reinspection'),
    ('accepted', 'Accepted'),
    ('rejected', 'Rejected'),
    ('escalated', 'Escalated'),
    ('closed', 'Closed'),
]

SERIOUS_SEVERITIES = ('major', 'critical')


class BeastNonconformance(models.Model):
    _name = 'beast.nonconformance'
    _description = 'BEAST PROC Non-Conformance Report (NCR)'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        readonly=True, copy=False, index=True,
        help="Assigned from the NCR/ sequence at creation.")
    po_control_id = fields.Many2one(
        'beast.po.control', string='PO Control', required=True,
        ondelete='restrict', index=True, tracking=True)
    pr_id = fields.Many2one(
        related='po_control_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    vendor_profile_id = fields.Many2one(
        related='po_control_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    receipt_id = fields.Many2one(
        'beast.receipt', string='Source Receipt', ondelete='set null',
        domain="[('po_control_id', '=', po_control_id)]",
        help="The receipt that surfaced the defect (optional — an NCR can "
             "also be raised directly by the technical owner).")
    severity = fields.Selection([
        ('minor', 'Minor'),
        ('major', 'Major'),
        ('critical', 'Critical'),
    ], default='minor', required=True, index=True, tracking=True,
        help="Severity drives the Guardian alert (critical) and the "
             "serious-NCR scorecard trigger at closure (major/critical).")
    state = fields.Selection(
        NCR_STATES, default='open', required=True, index=True, tracking=True,
        copy=False,
        help="Canonical NCR status set — managed exclusively by the "
             "audited NCR-* actions of this model.")
    description = fields.Text(
        required=True,
        help="Type, defect and context — mandatory at creation (flow 9.15 "
             "step 1).")
    affected_ref = fields.Char(
        string='Affected Line/Item',
        help="Reference of the affected PO line / receipt line / asset.")
    qty_affected = fields.Float(digits=(16, 3))
    deadline = fields.Date(
        help="Corrective-action deadline agreed with the vendor.")
    vendor_response = fields.Text(
        copy=False,
        help="The vendor's answer (root cause, proposed correction, "
             "dates) — recorded here, then confirmed with Record Vendor "
             "Response (portal-callable later).")
    correction_note = fields.Text(
        help="Rework / replacement / corrective-action tracking.")
    reinspection_receipt_id = fields.Many2one(
        'beast.receipt', string='Reinspection Receipt', ondelete='set null',
        domain="[('po_control_id', '=', po_control_id)]",
        help="The receipt recorded at reinspection of the corrected "
             "delivery.")
    closure_evidence_document_id = fields.Many2one(
        'beast.document', string='Closure Evidence', copy=False,
        help="MANDATORY to close (ATT-001): evidence that the issue was "
             "resolved (or formally rejected and settled).")
    escalation_reason = fields.Text(
        copy=False,
        help="Mandatory when escalating — the escalation is "
             "Guardian-flagged.")
    company_id = fields.Many2one(
        related='po_control_id.company_id', store=True, readonly=True)

    # ------------------------------------------------------------------
    # ORM
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.nonconformance') or '/'
        records = super().create(vals_list)
        for rec in records:
            critical = rec.severity == 'critical'
            rec.beast_audit(
                'NCR-OPEN', new_value=rec.severity,
                guardian_flag=critical,
                reason=_('NCR %s opened against %s (severity %s): %s')
                       % (rec.reference, rec.po_control_id.reference,
                          rec.severity, rec.description))
            if critical:
                self.env['beast.notification.rule'].sudo().fire(
                    'NCR-CRITICAL', rec,
                    body=_('CRITICAL non-conformance %s opened against %s.')
                    % (rec.reference, rec.po_control_id.reference))
                rec._guardian_alert(
                    _('CRITICAL non-conformance %s opened against %s: %s')
                    % (rec.reference, rec.po_control_id.reference,
                       rec.description))
        return records

    def _guardian_alert(self, description, severity='high'):
        """Severity-driven Guardian alert (flow 9.15 AC) — defensive: the
        exception register ships with beast_proc_fasttrack, which is NOT
        a dependency of this module."""
        self.ensure_one()
        if 'beast.exception.register' in self.env:
            self.env['beast.exception.register'].log_exception(
                'other', self._name, self.id, description,
                severity=severity)

    # ------------------------------------------------------------------
    # Lifecycle (each transition audited NCR-*)
    # ------------------------------------------------------------------
    def _assert_state(self, expected, what):
        for rec in self:
            if rec.state not in expected:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('%s requires state %s (current state: %s).')
                           % (what, ' / '.join(expected), rec.state),
                    required_action=_('Follow the NCR lifecycle: open → '
                                      'vendor responded → correction → '
                                      'reinspection → accepted/rejected → '
                                      'closed.'),
                    reference=rec.reference)

    def action_vendor_respond(self, response=None):
        """Record the vendor's response (portal-callable later; internal
        here). Audited NCR-RESPOND."""
        self._assert_state(('open', 'escalated'),
                           _('Recording the vendor response'))
        for rec in self:
            text = (response or rec.vendor_response or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('A vendor response text is mandatory.'),
                    required_action=_('Record what the vendor answered '
                                      '(root cause, proposed correction, '
                                      'dates).'),
                    reference=rec.reference)
            rec.write({'state': 'vendor_responded', 'vendor_response': text})
            rec.beast_audit('NCR-RESPOND', new_value='vendor_responded',
                            reason=text)
        return True

    def action_start_correction(self):
        self._assert_state(('open', 'vendor_responded', 'escalated'),
                           _('Starting the correction'))
        for rec in self:
            rec.write({'state': 'correction_in_progress'})
            rec.beast_audit(
                'NCR-CORRECTION', new_value='correction_in_progress',
                reason=rec.correction_note
                       or _('Corrective action started (rework/replacement).'))
        return True

    def action_ready_reinspection(self):
        self._assert_state(('correction_in_progress',),
                           _('Marking ready for reinspection'))
        for rec in self:
            rec.write({'state': 'ready_reinspection'})
            rec.beast_audit(
                'NCR-REINSPECT', new_value='ready_reinspection',
                reason=_('Correction complete — awaiting reinspection.'))
        return True

    def action_accept(self):
        """Accept after reinspection. Audited NCR-ACCEPT."""
        self._assert_state(('ready_reinspection', 'escalated'),
                           _('Accepting the correction'))
        for rec in self:
            rec.write({'state': 'accepted'})
            rec.beast_audit(
                'NCR-ACCEPT', new_value='accepted',
                reason=_('Reinspection passed%s.')
                       % (rec.reinspection_receipt_id
                          and _(' (receipt %s)')
                          % rec.reinspection_receipt_id.reference or ''))
        return True

    def action_reject(self):
        """Reject after reinspection. Audited NCR-REJECT."""
        self._assert_state(('ready_reinspection', 'escalated'),
                           _('Rejecting the correction'))
        for rec in self:
            rec.write({'state': 'rejected'})
            rec.beast_audit(
                'NCR-REJECT', new_value='rejected',
                reason=_('Reinspection failed — correction rejected%s.')
                       % (rec.reinspection_receipt_id
                          and _(' (receipt %s)')
                          % rec.reinspection_receipt_id.reference or ''))
        return True

    def action_escalate(self, reason=None):
        """Escalate a live NCR — always guardian-flagged and registered.
        Audited NCR-ESCALATE."""
        for rec in self:
            if rec.state in ('closed',):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A closed NCR cannot be escalated.'),
                    required_action=_('Open a new NCR for a new issue.'),
                    reference=rec.reference)
            text = (reason or rec.escalation_reason or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('An escalation reason is mandatory.'),
                    required_action=_('Document why the NCR is escalated '
                                      '(record it in the Escalation Reason '
                                      'field first).'),
                    reference=rec.reference)
            rec.write({'state': 'escalated', 'escalation_reason': text})
            rec.beast_audit('NCR-ESCALATE', new_value='escalated',
                            reason=text, guardian_flag=True)
            rec._guardian_alert(
                _('NCR %s escalated: %s') % (rec.reference, text))
        return True

    def action_close(self):
        """Close the settled NCR: accepted/rejected + closure evidence
        mandatory. Serious NCR (major/critical) spawns the vendor
        scorecard + performance task (flow 9.16 trigger). Audited
        NCR-CLOSE."""
        self._assert_state(('accepted', 'rejected'), _('Closing the NCR'))
        for rec in self:
            if not rec.closure_evidence_document_id:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('closure evidence mandatory — NCR %s has no '
                             'closure evidence document linked.')
                           % rec.reference,
                    required_action=_('Attach the resolution evidence as a '
                                      'controlled document, then close.'),
                    reference=rec.reference)
            rec.write({'state': 'closed'})
            rec.beast_audit(
                'NCR-CLOSE', new_value='closed',
                reason=_('NCR %s closed (outcome recorded before closure; '
                         'severity %s).') % (rec.reference, rec.severity),
                evidence_ref=rec.closure_evidence_document_id.reference)
            if rec.severity in SERIOUS_SEVERITIES:
                rec._spawn_serious_ncr_scorecard()
        return True

    def _spawn_serious_ncr_scorecard(self):
        """Serious-NCR trigger (flow 9.16): draft scorecard for the
        vendor + Vendor Performance Owner worklist task. System-generated
        (sudo — the closer does not hold scorecard/task ACLs)."""
        self.ensure_one()
        profile = self.po_control_id.vendor_profile_id
        if not profile:
            return  # defensive: control without an award line / vendor
        scorecard = self.env['beast.vendor.scorecard'].sudo().create({
            'vendor_profile_id': profile.id,
            'trigger': 'serious_ncr',
            'notes': _('Triggered by serious NCR %s (severity %s) on %s.')
                     % (self.reference, self.severity,
                        self.po_control_id.reference),
        })
        group = self.env.ref(
            'beast_proc_core.group_role_vendor_performance_owner',
            raise_if_not_found=False)
        self.env['beast.task'].sudo().create({
            'name': _('Serious-NCR scorecard — %s (%s)')
                    % (profile.partner_id.display_name, self.reference),
            'model_name': scorecard._name,
            'res_id': scorecard.id,
            'role_group_id': group and group.id or False,
            'description': _('Complete and submit the serious-NCR '
                             'scorecard spawned by %s.') % self.reference,
        })
        self.beast_audit(
            'NCR-SCORECARD', new_value='serious_ncr',
            reason=_('Serious NCR %s spawned scorecard %s (draft) and a '
                     'Vendor Performance Owner task.')
                   % (self.reference, scorecard.display_name))
        return scorecard
