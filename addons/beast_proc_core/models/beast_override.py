# -*- coding: utf-8 -*-
"""Super-admin / Overrider governed-override service.

The Overrider role is finally wired (it was defined but unused). An
override is never uncontrolled database editing: every override goes
through ``beast.override.log.record()`` which REQUIRES an explicit action,
a mandatory reason, the previous and new value, the acting user, a
timestamp and the affected record, and writes an append-only override log
row plus a guardian-flagged audit event.

The gate is the existing security framework: only the Overrider role (or a
BEAST administrator) may record an override; the sanctioned system path
(``env.su``) is exempt so engine-driven writes are unaffected.
"""
from odoo import api, fields, models, _


class BeastOverrideLog(models.Model):
    _name = 'beast.override.log'
    _description = 'BEAST PROC Governed Override Log'
    _order = 'id desc'

    model_name = fields.Char(required=True, index=True)
    res_id = fields.Integer(required=True, index=True)
    action_code = fields.Char(
        required=True, string='Override',
        help="What was overridden (stage skip, approver substitution, "
             "field value, gate bypass, …).")
    old_value = fields.Char()
    new_value = fields.Char()
    reason = fields.Text(required=True)
    user_id = fields.Many2one(
        'res.users', required=True, readonly=True,
        default=lambda self: self.env.uid)
    override_at = fields.Datetime(
        required=True, readonly=True, default=fields.Datetime.now)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    def write(self, vals):
        # append-only — the override log is evidence, never edited
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('The override log is append-only — override records '
                     'cannot be modified.'),
            required_action=_('Record a new override instead.'))

    def unlink(self):
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('The override log is append-only — override records '
                     'cannot be deleted.'),
            required_action=_('None — the log is permanent evidence.'))

    @api.model
    def record(self, record, action_code, reason,
               old_value=None, new_value=None):
        """Register a governed override for ``record``. Requires the
        Overrider role (or admin / sanctioned system path) and a reason;
        writes the log row + a guardian-flagged OVERRIDE audit event."""
        Error = self.env['beast.error.code']
        # NOT routed through _beast_user_in_authority: record() runs on
        # ARBITRARY target records (some without the transaction mixin, e.g.
        # beast.event), so there is no reliable mixin-carrying record to hop
        # through. The overrider gate stays explicit.
        if not (self.env.su
                or self.env.user.has_group(
                    'beast_proc_core.group_role_overrider')
                or self.env.user.has_group(
                    'beast_proc_core.group_beast_admin')):
            Error.raise_error(
                'APR-001',
                reason=_('Overriding a system restriction requires the '
                         'Overrider role.'),
                required_action=_('Route the override to an authorised '
                                  'Overrider.'),
                owner=_('Overrider'))
        if not (reason or '').strip():
            Error.raise_error(
                'THR-001',
                reason=_('An override requires a documented reason.'),
                required_action=_('State why the restriction is overridden.'),
                owner=_('Overrider'))
        entry = self.sudo().create({
            'model_name': record._name, 'res_id': record.id,
            'action_code': action_code, 'reason': reason,
            'old_value': old_value if old_value is None
            else str(old_value),
            'new_value': new_value if new_value is None
            else str(new_value),
            'user_id': self.env.uid,
        })
        self.env['beast.audit.event'].log(
            record._name, record.id, 'OVERRIDE',
            old_value=entry.old_value, new_value=entry.new_value,
            reason=_('OVERRIDE [%s] by %s: %s')
            % (action_code, self.env.user.name, reason),
            guardian_flag=True)
        return entry
