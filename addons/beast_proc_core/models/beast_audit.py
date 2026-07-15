# -*- coding: utf-8 -*-
"""Immutable, hash-chained audit trail (Ticket §7.1/§2.1, Spec v3 §3, directive 6).

Protected invariant — hard-coded, never configurable off:

* ``beast.audit.event`` is append-only. ``write``/``unlink`` ALWAYS raise,
  including under ``sudo()``.
* Every event is chained per object: ``hash = SHA-256(prev_hash + canonical
  payload)``. Tampering with any stored row breaks verification of every
  later row of that object's chain.
* A daily cron re-verifies chains and raises a Guardian alert on mismatch
  (until Phase 10 ships the Guardian register, the alert is an activity to
  the BEAST administrators group — re-routed by ``beast_proc_fasttrack``).
"""
import hashlib
import json

from odoo import api, fields, models, _
from odoo.exceptions import UserError

# Audit event families per Ticket Part-3A §D (AUD-<family>-nnn)
AUDIT_FAMILIES = [
    'AUTH', 'SEC', 'CFG', 'MD', 'CAT', 'PR', 'CTRL', 'FD', 'BUD', 'WF', 'APR',
    'TASK', 'COMM', 'DOC', 'SRC', 'VND', 'TND', 'SUB', 'OPEN', 'EVA', 'COM',
    'AWD', 'CTR', 'PO', 'EXEC', 'REC', 'NCR', 'PERF', 'ODOO', 'CLOSE', 'FT',
    'GDN', 'NOT', 'REP', 'INT',
]


class BeastAuditEvent(models.Model):
    _name = 'beast.audit.event'
    _description = 'BEAST PROC Immutable Audit Event'
    _order = 'id desc'
    _rec_name = 'action_code'

    model_name = fields.Char(required=True, index=True)
    res_id = fields.Integer(required=True, index=True)
    action_code = fields.Char(
        required=True, index=True,
        help="Catalogue code, e.g. PR-001 or WF-TRANSITION. Family prefix per Ticket §D.")
    family = fields.Char(compute='_compute_family', store=True, index=True)
    stage_code = fields.Char()
    old_value = fields.Char()
    new_value = fields.Char()
    user_id = fields.Many2one('res.users', required=True,
                              default=lambda self: self.env.uid, index=True)
    active_role = fields.Char(help="The role the user acted under (attribution).")
    portal_identity = fields.Char(
        help="portal.vendor reference when the actor is a vendor portal user (R-002/D5).")
    event_at = fields.Datetime(required=True, default=fields.Datetime.now, index=True)
    reason = fields.Text()
    evidence_ref = fields.Char(help="beast.document reference(s) supporting the event.")
    config_version_ref = fields.Char(
        help="Configuration version(s) in force for the transaction (version preservation).")
    fast_track = fields.Boolean(default=False)
    guardian_flag = fields.Boolean(default=False)
    payload = fields.Text(readonly=True, help="Canonical JSON payload included in the hash.")
    chain_sequence = fields.Integer(readonly=True, help="Position in the per-object chain.")
    prev_hash = fields.Char(readonly=True)
    hash = fields.Char(readonly=True, index=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    _sql_constraints = [
        ('hash_uniq', 'unique(hash)', 'Audit hash collision — event rejected.'),
    ]

    @api.depends('action_code')
    def _compute_family(self):
        for rec in self:
            rec.family = (rec.action_code or '').split('-')[0]

    # ------------------------------------------------------------------
    # Chain construction
    # ------------------------------------------------------------------
    GENESIS = '0' * 64

    def _canonical_payload(self, vals):
        """Deterministic JSON of the audited content (sorted keys, no volatile ids)."""
        content = {
            'model_name': vals.get('model_name'),
            'res_id': vals.get('res_id'),
            'action_code': vals.get('action_code'),
            'stage_code': vals.get('stage_code') or '',
            'old_value': vals.get('old_value') or '',
            'new_value': vals.get('new_value') or '',
            'user_id': vals.get('user_id') or self.env.uid,
            'active_role': vals.get('active_role') or '',
            'portal_identity': vals.get('portal_identity') or '',
            'event_at': str(vals.get('event_at') or ''),
            'reason': vals.get('reason') or '',
            'evidence_ref': vals.get('evidence_ref') or '',
            'config_version_ref': vals.get('config_version_ref') or '',
            'fast_track': bool(vals.get('fast_track')),
            'guardian_flag': bool(vals.get('guardian_flag')),
        }
        return json.dumps(content, sort_keys=True, ensure_ascii=False)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('event_at'):
                vals['event_at'] = fields.Datetime.now()
            last = self.sudo().search([
                ('model_name', '=', vals.get('model_name')),
                ('res_id', '=', vals.get('res_id')),
            ], order='chain_sequence desc, id desc', limit=1)
            prev_hash = last.hash if last else self.GENESIS
            payload = self._canonical_payload(vals)
            vals.update(
                payload=payload,
                prev_hash=prev_hash,
                chain_sequence=(last.chain_sequence + 1) if last else 1,
                hash=hashlib.sha256((prev_hash + payload).encode('utf-8')).hexdigest(),
            )
        return super().create(vals_list)

    # ------------------------------------------------------------------
    # Immutability — protected invariant, applies to sudo as well
    # ------------------------------------------------------------------
    def write(self, vals):
        raise UserError(_(
            'BEAST PROC Error AUD — Audit events are immutable.\n'
            'Reason: The audit trail is append-only; no user or administrator may edit it.\n'
            'Required Action: Corrections are made by appending a new event.\n'
            'Owner: Auditor'))

    def unlink(self):
        raise UserError(_(
            'BEAST PROC Error AUD — Audit events are immutable.\n'
            'Reason: The audit trail is append-only; no user or administrator may delete it.\n'
            'Required Action: None — deletion is never permitted.\n'
            'Owner: Auditor'))

    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------
    @api.model
    def log(self, model_name, res_id, action_code, **kw):
        """Single entry point used by the workflow engine and all modules."""
        vals = dict(model_name=model_name, res_id=res_id, action_code=action_code)
        vals.update({k: v for k, v in kw.items() if k in self._fields})
        return self.sudo().create([vals])

    @api.model
    def verify_chain(self, model_name, res_id):
        """Recompute the full chain for one object; True iff untampered."""
        events = self.sudo().search(
            [('model_name', '=', model_name), ('res_id', '=', res_id)],
            order='chain_sequence asc, id asc')
        prev_hash = self.GENESIS
        for ev in events:
            if ev.prev_hash != prev_hash:
                return False
            expected = hashlib.sha256((prev_hash + (ev.payload or '')).encode('utf-8')).hexdigest()
            if ev.hash != expected:
                return False
            prev_hash = ev.hash
        return True

    @api.model
    def _cron_verify_chains(self):
        """Daily integrity verification (directive 6). Mismatch → Guardian alert."""
        self.env.cr.execute(
            "SELECT DISTINCT model_name, res_id FROM beast_audit_event")
        failures = []
        for model_name, res_id in self.env.cr.fetchall():
            if not self.verify_chain(model_name, res_id):
                failures.append((model_name, res_id))
        if failures:
            self._raise_guardian_alert(failures)
        return failures

    def _raise_guardian_alert(self, failures):
        """Alert on chain corruption. beast_proc_fasttrack overrides this to feed
        the Guardian register; the core fallback puts an SLA-tracked task on
        every BEAST administrator's worklist (beast.task is a mail.thread —
        activities on res.users would break, it is not one)."""
        admin_group = self.env.ref('beast_proc_core.group_beast_admin')
        detail = ', '.join('%s#%s' % f for f in failures[:20])
        for user in admin_group.users:
            self.env['beast.task'].sudo().create({
                'name': _('AUDIT CHAIN VERIFICATION FAILED'),
                'assignee_id': user.id,
                'model_name': 'beast.audit.event',
                'res_id': 0,
                'description': _('Hash-chain verification failed for: %s. '
                                 'Investigate immediately — possible tampering.') % detail,
            })
        self.log('beast.audit.event', 0, 'GDN-CHAIN-FAIL',
                 reason='Chain verification failures: %s' % detail, guardian_flag=True)
