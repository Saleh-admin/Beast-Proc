# -*- coding: utf-8 -*-
"""Integration event backbone (Ticket §13.1 / SA.105 / F.34 — merge plan
batch 1.3).

Every inbound/outbound integration touchpoint records ONE event row with
an idempotency key, payload hash, attempt counter and retry schedule —
Queued → Sent / Failed → (after max attempts) Dead Letter. Failures are
never silent: they stay visible on the monitor, retriable one by one or
through the cron, assignable to an owner, and resolvable WITHOUT deletion
(evidence preserved).

Modules register handlers per event_type via ``_get_handler`` extension —
the retry machinery is generic."""
import hashlib
import json

from datetime import timedelta

from odoo import api, fields, models, _

RETRY_BACKOFF_MINUTES = [5, 15, 60, 240, 720]   # per attempt
MAX_ATTEMPTS = 5

EVENT_STATES = [
    ('queued', 'Queued'),
    ('sent', 'Sent / Processed'),
    ('failed', 'Failed (retrying)'),
    ('dead_letter', 'Dead Letter'),
    ('resolved', 'Resolved'),
]


class BeastIntegrationEvent(models.Model):
    _name = 'beast.integration.event'
    _description = 'BEAST PROC Integration Event'
    _order = 'id desc'

    name = fields.Char(compute='_compute_name', store=True)
    direction = fields.Selection([
        ('in', 'Inbound'), ('out', 'Outbound')], required=True,
        default='out', index=True)
    source_system = fields.Char(required=True, default='BEAST')
    target_system = fields.Char(required=True)
    event_type = fields.Char(required=True, index=True,
                             help="Handler key, e.g. 'juro.sync', "
                                  "'mail.dispatch'.")
    event_key = fields.Char(
        required=True, index=True, copy=False,
        help="Idempotency key: logging the same key returns the existing "
             "event instead of creating a duplicate.")
    payload = fields.Text()
    payload_hash = fields.Char(readonly=True)
    model_name = fields.Char(index=True, string='Business Object Model')
    res_id = fields.Integer(index=True, string='Business Object Id')
    state = fields.Selection(EVENT_STATES, default='queued', required=True,
                             index=True, tracking=False)
    attempt_count = fields.Integer(default=0, readonly=True)
    max_attempts = fields.Integer(default=MAX_ATTEMPTS)
    next_retry_at = fields.Datetime(index=True, readonly=True)
    last_error = fields.Text(readonly=True)
    request_meta = fields.Text()
    response_meta = fields.Text()
    owner_id = fields.Many2one('res.users', string='Assigned Owner',
                               index=True)
    resolution_note = fields.Text(readonly=True)
    company_id = fields.Many2one('res.company',
                                 default=lambda self: self.env.company)

    _sql_constraints = [
        ('event_key_uniq', 'unique(event_key)',
         'Integration events are idempotent: this event key already '
         'exists.'),
    ]

    @api.depends('event_type', 'event_key')
    def _compute_name(self):
        for rec in self:
            rec.name = '%s [%s]' % (rec.event_type or '?',
                                    rec.event_key or '?')

    # ------------------------------------------------------------------
    # Logging API (modules call this — never silent, always idempotent)
    # ------------------------------------------------------------------
    @api.model
    def log_event(self, event_type, event_key, target_system,
                  direction='out', payload=None, model_name=None,
                  res_id=None, request_meta=None):
        existing = self.sudo().search(
            [('event_key', '=', event_key)], limit=1)
        if existing:
            return existing
        payload_str = payload if isinstance(payload, str) else \
            json.dumps(payload or {}, default=str, sort_keys=True)
        event = self.sudo().create({
            'event_type': event_type,
            'event_key': event_key,
            'target_system': target_system,
            'direction': direction,
            'payload': payload_str,
            'payload_hash': hashlib.sha256(
                payload_str.encode('utf-8')).hexdigest(),
            'model_name': model_name,
            'res_id': res_id,
            'request_meta': request_meta,
        })
        self.env['beast.audit.event'].log(
            model_name or event._name, res_id or event.id, 'INT-EVENT',
            reason=_('Integration event %s queued (%s → %s).')
            % (event_type, event.source_system, target_system))
        return event

    def mark_sent(self, response_meta=None):
        self.sudo().write({'state': 'sent',
                           'response_meta': response_meta or False})
        return True

    def mark_failed(self, error, response_meta=None):
        for rec in self.sudo():
            attempt = rec.attempt_count + 1
            dead = attempt >= (rec.max_attempts or MAX_ATTEMPTS)
            backoff = RETRY_BACKOFF_MINUTES[
                min(attempt, len(RETRY_BACKOFF_MINUTES)) - 1]
            rec.write({
                'state': 'dead_letter' if dead else 'failed',
                'attempt_count': attempt,
                'last_error': (error or '')[:2000],
                'response_meta': response_meta or rec.response_meta,
                'next_retry_at': False if dead else
                fields.Datetime.now() + timedelta(minutes=backoff),
            })
            self.env['beast.audit.event'].log(
                rec.model_name or rec._name, rec.res_id or rec.id,
                'INT-FAIL' if not dead else 'INT-DEAD',
                reason=_('Integration event %s attempt %d failed: %s')
                % (rec.event_type, attempt, (error or '')[:200]),
                guardian_flag=dead)
        return True

    # ------------------------------------------------------------------
    # Dispatch / retry
    # ------------------------------------------------------------------
    def _get_handler(self):
        """Return a callable(event) → (ok, note) for this event_type.
        Modules override to register handlers; None = manual-only event."""
        self.ensure_one()
        return None

    def action_retry(self):
        """Idempotent retry: re-dispatch through the registered handler.
        Without a handler the event stays for manual resolution."""
        for rec in self:
            if rec.state not in ('failed', 'dead_letter', 'queued'):
                continue
            handler = rec._get_handler()
            if handler is None:
                rec.mark_failed(_('no automatic handler registered for '
                                  '"%s" — resolve manually') % rec.event_type)
                continue
            try:
                with self.env.cr.savepoint():
                    ok, note = handler(rec)
                if ok:
                    rec.mark_sent(response_meta=note)
                else:
                    rec.mark_failed(note)
            except Exception as exc:  # noqa: BLE001 — recorded, never silent
                rec.mark_failed(str(exc))
        return True

    def action_assign_me(self):
        self.sudo().write({'owner_id': self.env.uid})
        return True

    def action_resolve(self, note=None):
        """Resolve WITHOUT deletion — the event row is evidence."""
        for rec in self:
            rec.sudo().write({
                'state': 'resolved',
                'resolution_note': note or _('Resolved manually by %s')
                % self.env.user.name,
            })
            self.env['beast.audit.event'].log(
                rec.model_name or rec._name, rec.res_id or rec.id,
                'INT-RESOLVE', reason=rec.resolution_note)
        return True

    @api.model
    def _cron_retry_failed(self):
        now = fields.Datetime.now()
        self.sudo().search([
            ('state', '=', 'failed'),
            ('next_retry_at', '!=', False),
            ('next_retry_at', '<=', now),
        ], limit=50).action_retry()

    def unlink(self):
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('Integration events are evidence — they are resolved, '
                     'never deleted.'),
            required_action=_('Use Resolve (with a note) instead.'))
