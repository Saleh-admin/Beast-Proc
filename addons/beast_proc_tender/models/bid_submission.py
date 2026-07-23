# -*- coding: utf-8 -*-
"""Sealed bid submissions (flow 9.7, ZBID01 + vendor portal).

One submission per envelope per version. The portal is TRANSPORT ONLY
(PORTAL_CONTRACT): sealing, hashing, versioning and the late flag are ALL
enforced here, on the BEAST server clock (``fields.Datetime.now()``).

* ``action_vendor_submit`` validates (released tender, all addenda
  acknowledged, mandatory template fields, locked buyer values unchanged),
  stamps ``submitted_at``, stores the SHA-256 ``payload_hash`` (sorted-JSON
  payload + attachment binary) and audits ``SUB-RECEIVED`` with the
  ``portal.vendor`` identity.
* Late submissions (BEAST clock past the deadline) are STORED and flagged
  ``late`` — recorded per policy, excluded at opening; they are NEVER
  sealed/opened.
* ``action_seal`` (driven by the tender close) seals submitted bids —
  sealed submissions are immutable; unsealing/opening is Phase 7's Bid
  Opener ceremony, not this module.
* Envelope separation: ``check_envelope_access`` blocks (TND-001) a
  technical evaluator from browsing a commercial submission and logs the
  attempt (``SEC-ENVELOPE-ATTEMPT``, guardian-flagged — SoD-03 flavor);
  the record rules additionally hide commercial rows from that role
  entirely (Phase 7 refines with the technical-lock nuance).
"""
import base64
import hashlib
import json

from odoo import api, fields, models, _

from .response_template import ENVELOPES

SUBMISSION_STATES = [
    ('draft', 'Draft'),
    ('submitted', 'Submitted'),
    ('validated', 'Validated'),
    ('sealed', 'Sealed'),
    ('late', 'Late'),
    ('rejected', 'Rejected'),
    ('withdrawn', 'Withdrawn'),
]

#: Roles that legitimately see every envelope (baseline; Phase 7 refines).
#: Resolved config-first through ``beast.authority.mixin`` — one
#: ``beast_authority.tender.envelope_full_access`` param overrides the set
#: (admin/su are honoured by the resolver itself, so only the two shipped
#: roles are listed).
FULL_ACCESS_GROUPS = (
    'beast_proc_core.group_role_tender_admin',
    'beast_proc_core.group_role_bid_opener',
)
FULL_ACCESS_PARAM_KEY = 'tender.envelope_full_access'


class BeastBidSubmission(models.Model):
    _name = 'beast.bid.submission'
    _description = 'BEAST PROC Bid Submission'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    invitation_id = fields.Many2one(
        'beast.vendor.invitation', required=True, ondelete='cascade',
        index=True)
    tender_id = fields.Many2one(
        related='invitation_id.tender_id', store=True, readonly=True,
        index=True, string='Tender')
    vendor_profile_id = fields.Many2one(
        related='invitation_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)
    envelope = fields.Selection(ENVELOPES, required=True, index=True)
    version = fields.Integer(
        default=1, readonly=True, copy=False,
        help="Resubmission before the deadline creates the next version; "
             "the prior one is marked superseded (versioned revisions, "
             "flow 9.7 AC).")
    superseded = fields.Boolean(readonly=True, copy=False, index=True)
    latest = fields.Boolean(
        compute='_compute_latest',
        help="The current (non-superseded) version of this envelope.")
    state = fields.Selection(
        SUBMISSION_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False,
        help="Ticket §18.2 submission status set.")
    submitted_at = fields.Datetime(readonly=True, copy=False)
    sealed_at = fields.Datetime(readonly=True, copy=False)
    payload_hash = fields.Char(
        readonly=True, copy=False, string='Payload Hash (SHA-256)',
        help="SHA-256 over the sorted-JSON structured answers plus the "
             "attachment binary — recorded at submit, reconciled at opening.")
    attachment_id = fields.Many2one(
        'ir.attachment', readonly=True, copy=False, string='Uploaded File')
    beast_document_id = fields.Many2one(
        'beast.document', readonly=True, copy=False,
        string='Controlled Document',
        help="Envelope-tagged, restricted-confidentiality wrapper of the "
             "uploaded file (sealed-bid separation).")
    is_late = fields.Boolean(
        readonly=True, copy=False,
        help="BEAST server clock past the submission deadline at submit — "
             "stored + flagged per policy, excluded at opening.")
    response_json = fields.Text(
        readonly=True, copy=False,
        help="Structured answers against the frozen template fields of this "
             "envelope (sorted JSON).")

    def name_get(self):
        return [(rec.id, '%s / %s / %s v%s' % (
            rec.tender_id.reference,
            rec.vendor_profile_id.partner_id.display_name or '?',
            dict(ENVELOPES).get(rec.envelope, rec.envelope),
            rec.version)) for rec in self]

    @api.depends('superseded')
    def _compute_latest(self):
        for rec in self:
            rec.latest = not rec.superseded

    # ------------------------------------------------------------------
    # Sealed immutability
    # ------------------------------------------------------------------
    def write(self, vals):
        for rec in self:
            if rec.state == 'sealed' and not self.env.context.get(
                    'beast_bid_opening'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('submission %s is SEALED and immutable — '
                             'opening is the Bid Opener ceremony (Phase 7), '
                             'never an edit.') % rec.display_name,
                    required_action=_('No action — sealed submissions are '
                                      'only touched by the authorized '
                                      'bid-opening flow.'),
                    owner=_('Bid Opener'))
        return super().write(vals)

    # ------------------------------------------------------------------
    # Vendor submit (portal controller entry point; flow 9.7 steps 4–5)
    # ------------------------------------------------------------------
    def action_vendor_submit(self, payload, attachment_vals=None):
        """Validate, hash, timestamp and lock a vendor submission.

        :param payload: dict of structured answers keyed by template field
            name (this envelope only)
        :param attachment_vals: optional ``ir.attachment`` values
            (``name`` + base64 ``datas``) of the uploaded file
        """
        self.ensure_one()
        tender = self.tender_id
        invitation = self.invitation_id
        payload = dict(payload or {})
        if self.state != 'draft':
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('this submission is already %s — a resubmission '
                         'creates a new version instead.') % self.state,
                required_action=_('Submit again from the portal; the new '
                                  'version supersedes this one.'),
                reference=tender.reference)
        if tender.state != 'released':
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('submissions are only accepted while the tender is '
                         'released (tender %s is %s).')
                       % (tender.reference, tender.state),
                required_action=_('Wait for the tender to be released / '
                                  'reopened; contact procurement through '
                                  'the clarification channel.'),
                owner=_('Vendor'), reference=tender.reference)
        # Every issued addendum must be acknowledged before submitting
        for addendum in tender.addendum_ids.filtered(
                lambda a: a.state == 'issued'):
            if not addendum.is_acknowledged_by(invitation):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('acknowledge addendum "%s" before submitting.')
                           % addendum.name,
                    required_action=_('Open the tender addenda page in the '
                                      'portal and acknowledge every issued '
                                      'addendum, then submit again.'),
                    owner=_('Vendor'), reference=tender.reference)
        self._validate_payload(payload, attachment_vals)

        now = fields.Datetime.now()  # BEAST server clock — never the portal
        is_late = bool(tender.submission_deadline
                       and now > tender.submission_deadline)

        attachment = self.env['ir.attachment']
        binary = b''
        if attachment_vals:
            attachment = attachment.create(dict(
                attachment_vals, res_model=self._name, res_id=self.id))
            binary = base64.b64decode(attachment.datas or b'')
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        payload_hash = hashlib.sha256(
            canonical.encode('utf-8') + binary).hexdigest()

        # Version chain: supersede the prior non-withdrawn version of this
        # envelope (resubmission before the deadline, flow 9.7 AC).
        prior = self.search([
            ('invitation_id', '=', invitation.id),
            ('envelope', '=', self.envelope),
            ('id', '!=', self.id),
            ('superseded', '=', False),
            ('state', 'in', ('submitted', 'late')),
        ])
        version = max(prior.mapped('version') or [0]) + 1
        prior.write({'superseded': True})

        vals = {
            'state': 'late' if is_late else 'submitted',
            'submitted_at': now,
            'is_late': is_late,
            'payload_hash': payload_hash,
            'response_json': canonical,
            'version': version,
        }
        if attachment:
            vals['attachment_id'] = attachment.id
            # Controlled document on the SUBMISSION itself: envelope-tagged,
            # restricted — the sealed-bid separation record rules key on it.
            doc = self.env['beast.document'].create({
                'name': _('%s — %s envelope v%s')
                        % (tender.reference, self.envelope, version),
                'attachment_id': attachment.id,
                'res_model': self._name,
                'res_id': self.id,
                'doc_type': 'submission',
                'envelope': self.envelope,
                'confidentiality': 'restricted',
            })
            vals['beast_document_id'] = doc.id
        self.write(vals)
        self.beast_audit(
            'SUB-RECEIVED', new_value=payload_hash,
            portal_identity=invitation._portal_identity(),
            guardian_flag=False,
            reason=_('Submission received (%s envelope, v%s) at %s BEAST '
                     'server time — deadline %s%s.')
                   % (self.envelope, version, now,
                      tender.submission_deadline,
                      _(' — LATE (stored + flagged per policy, excluded at '
                        'opening)') if is_late else ''))
        return self

    validation_report = fields.Text(
        readonly=True, copy=False,
        help="Latest FAILED submission validation — every violation "
             "listed (merge plan 4.3), downloadable by the vendor; "
             "cleared by a successful submit.")

    def _validate_payload(self, payload, attachment_vals):
        """Flow 9.7 blocking validations (merge plan 4.3: ALL violations
        collected into one report — the vendor fixes everything in one
        pass): mandatory fields/files (ATT-001), numeric fields must be
        numbers (ATT-001), locked buyer values unchanged (TND-001)."""
        self.ensure_one()
        template_fields = self.tender_id.template_id.field_ids.filtered(
            lambda f: f.envelope == self.envelope)
        violations = []
        for field in template_fields:
            value = payload.get(field.name)
            empty = value is None or (isinstance(value, str)
                                      and not value.strip())
            if field.mandatory and field.field_type == 'file'                     and not attachment_vals:
                violations.append(('ATT-001', _(
                    'Mandatory file "%s" (%s envelope) is missing.')
                    % (field.name, self.envelope)))
            if field.mandatory and field.field_type != 'file' and empty:
                violations.append(('ATT-001', _(
                    'Mandatory response field "%s" (%s envelope) is '
                    'missing or empty.') % (field.name, self.envelope)))
            if field.field_type == 'number' and not empty:
                try:
                    float(str(value).replace(',', ''))
                except (TypeError, ValueError):
                    violations.append(('ATT-001', _(
                        'Field "%s" must be a NUMBER — received "%s".')
                        % (field.name, value)))
            if field.is_locked_value:
                submitted = '' if value is None else str(value)
                if submitted != (field.locked_value or ''):
                    violations.append(('TND-001', _(
                        'Buyer-locked value of field "%s" was changed '
                        '(expected "%s", received "%s") — locked values '
                        'cannot be modified by vendors.')
                        % (field.name, field.locked_value or '',
                           submitted)))
        if violations:
            report = '\n'.join(
                '%d. [%s] %s' % (i + 1, code, message)
                for i, (code, message) in enumerate(violations))
            self._store_validation_report(report)
            self.env['beast.error.code'].raise_error(
                violations[0][0],
                reason=_('the submission failed %d validation(s):\n%s')
                       % (len(violations), report),
                required_action=_('Correct EVERY listed violation and '
                                  'submit again — no data was committed; '
                                  'the full report is stored on your '
                                  'submission for download.'),
                owner=_('Vendor'), reference=self.tender_id.reference)
        if self.validation_report:
            self.validation_report = False
        return True

    def _store_validation_report(self, report):
        """The raise that follows rolls the transaction back — the report
        survives through a fresh cursor (skipped under tests, where the
        raised message carries the same content)."""
        import threading
        if getattr(threading.current_thread(), 'testing', False):
            self.validation_report = report   # visible until the rollback
            return
        try:
            with self.env.registry.cursor() as new_cr:
                self.with_env(self.env(cr=new_cr)).sudo().write(
                    {'validation_report': report})
        except Exception:  # noqa: BLE001 — reporting never masks the error
            pass

    # ------------------------------------------------------------------
    # Seal (driven by the tender close)
    # ------------------------------------------------------------------
    def action_seal(self):
        now = fields.Datetime.now()
        for rec in self:
            if rec.state != 'submitted':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('only submitted bids are sealed at close — %s '
                             'is %s (late bids are NEVER sealed/opened).')
                           % (rec.display_name, rec.state),
                    required_action=_('No action needed.'),
                    reference=rec.tender_id.reference)
            rec.write({'state': 'sealed', 'sealed_at': now})
            if rec.beast_document_id:
                rec.beast_document_id.write({'stage_locked': True})
            rec.beast_audit(
                'SUB-SEALED', new_value=rec.payload_hash,
                reason=_('Submission sealed at close; the recorded hash is '
                         'reconciled at the bid-opening ceremony.'))
        return True

    def verify_seal(self):
        """Merge plan 4.2: recompute the checksum from the STORED content
        (response JSON + attachment binary) and reconcile it against the
        hash sealed at close. The opening ceremony aborts on a mismatch."""
        self.ensure_one()
        binary = b''
        if self.attachment_id:
            binary = base64.b64decode(
                self.attachment_id.sudo().datas or b'')
        recomputed = hashlib.sha256(
            (self.response_json or '').encode('utf-8') + binary).hexdigest()
        return recomputed == self.payload_hash

    def action_withdraw(self):
        """Vendor withdrawal before close (Ticket §18.2 'Withdrawn')."""
        for rec in self:
            if rec.state not in ('submitted', 'late'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('only submitted bids can be withdrawn '
                             '(current state: %s).') % rec.state,
                    required_action=_('No action needed.'),
                    reference=rec.tender_id.reference)
            if rec.tender_id.state not in ('released', 'clarification'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('withdrawal is only possible before the '
                             'submission window closes.'),
                    required_action=_('Contact procurement through the '
                                      'clarification channel.'),
                    reference=rec.tender_id.reference)
            rec.write({'state': 'withdrawn'})
            rec.beast_audit(
                'SUB-WITHDRAW',
                portal_identity=rec.invitation_id._portal_identity())
        return True

    # ------------------------------------------------------------------
    # Envelope separation (SoD-03 flavor; Phase 7 owns the full
    # technical-lock / bid-opening nuance)
    # ------------------------------------------------------------------
    def check_envelope_access(self):
        """TND-001 + guardian-flagged SEC-ENVELOPE-ATTEMPT audit when a
        technical evaluator tries to browse a commercial submission.

        Inspects the rows under ``sudo()`` (which keeps ``env.uid``, so the
        audit attribution stays on the acting user): the evaluator's record
        rule already hides commercial rows, and the refused ATTEMPT must
        still be loggable when a form action reaches a hidden row."""
        user = self.env.user
        full_access = any(
            self._beast_user_in_authority(g, param_key=FULL_ACCESS_PARAM_KEY)
            for g in FULL_ACCESS_GROUPS)
        for rec in self.sudo():
            if (rec.envelope == 'commercial' and not full_access
                    and user.has_group(
                        'beast_proc_core.group_role_technical_evaluator')):
                rec.action_attempt_access_log(
                    _('Technical evaluator %s attempted to access the '
                      'commercial envelope of %s before the authorized '
                      'opening stage.') % (user.name, rec.display_name))
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('commercial-envelope content is hidden from '
                             'technical evaluators until the authorized '
                             'opening stage — the attempt has been logged.'),
                    required_action=_('Evaluate the technical envelope only; '
                                      'commercial opening is the Bid '
                                      'Opener\'s ceremony.'),
                    owner=_('Bid Opener'),
                    reference=rec.tender_id.reference)
        return True

    def action_attempt_access_log(self, detail=None):
        """Append a guardian-flagged audit event (and a document access-log
        row) for a refused envelope access attempt. Runs under sudo (uid is
        preserved — attribution stays on the acting user) because the denied
        row is typically hidden from the actor by the record rules."""
        for rec in self.sudo():
            rec.beast_audit(
                'SEC-ENVELOPE-ATTEMPT', new_value=rec.envelope,
                guardian_flag=True,
                reason=detail or _('Refused envelope access attempt.'))
            if rec.beast_document_id:
                rec.beast_document_id.log_access('attempt', detail)
        return True

    def action_open_content(self):
        """Form button: open the controlled document(s) of this submission —
        gated by the envelope-separation check (denials are logged)."""
        self.ensure_one()
        self.check_envelope_access()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Submission Content'),
            'res_model': 'beast.document',
            'view_mode': 'tree,form',
            'domain': [('res_model', '=', self._name),
                       ('res_id', '=', self.id)],
        }
