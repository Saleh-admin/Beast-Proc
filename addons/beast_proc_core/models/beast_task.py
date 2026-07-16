# -*- coding: utf-8 -*-
"""Tasks, SLA engine and notification rules (Ticket §7.2/§14, Spec v3 §10).

``beast.task`` extends what ``mail.activity`` cannot express: SLA deadlines
on the Sun–Thu working calendar (D10), escalation, and evidence requirements.
The SLA cron marks overdue tasks and escalates.

Vendor-document expiry reminders stay on the existing
``dashboard_reminder_activity`` engine (R-014) — BEAST never double-reminds
on those; this engine covers BEAST workflow tasks only.
"""
from datetime import timedelta

from odoo import api, fields, models, _

# Sun–Thu working week (D10): Python weekday() Mon=0 … Sun=6
WORKING_WEEKDAYS = {6, 0, 1, 2, 3}   # Sun, Mon, Tue, Wed, Thu
WORKDAY_START_HOUR = 9
WORKDAY_HOURS = 8


class BeastTask(models.Model):
    _name = 'beast.task'
    _description = 'BEAST PROC Task'
    _inherit = ['mail.thread']
    _order = 'deadline asc, id desc'

    name = fields.Char(required=True)
    model_name = fields.Char(index=True)
    res_id = fields.Integer(index=True)
    instance_id = fields.Many2one('beast.workflow.instance', ondelete='set null')
    stage_code = fields.Char()
    assignee_id = fields.Many2one('res.users', tracking=True, index=True)
    role_group_id = fields.Many2one(
        'res.groups', string='Owner Role',
        help="Unclaimed tasks are visible to every member of the role; claiming sets the assignee.")
    status = fields.Selection([
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ], default='open', required=True, tracking=True, index=True)
    deadline = fields.Datetime(index=True)
    sla_hours = fields.Float()
    escalated = fields.Boolean(default=False, readonly=True)
    escalation_group_id = fields.Many2one('res.groups', string='Escalate To')
    evidence_required = fields.Boolean(default=False)
    evidence_ref = fields.Char(help="beast.document reference completing the evidence mandate.")
    description = fields.Text()
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def action_claim(self):
        for rec in self:
            rec.write({'assignee_id': self.env.uid, 'status': 'in_progress'})

    def action_open_record(self):
        """Deep-link into the governed record — the workspace is a WORKLIST,
        the work itself happens on the transaction."""
        self.ensure_one()
        if not (self.model_name and self.model_name in self.env
                and self.res_id):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Task "%s" carries no linked record.') % self.name,
                required_action=_('Standalone tasks are completed here '
                                  'directly.'),
                reference=self.name)
        return {
            'type': 'ir.actions.act_window',
            'name': self.env[self.model_name].browse(
                self.res_id).display_name,
            'res_model': self.model_name,
            'res_id': self.res_id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_complete(self, evidence_ref=None):
        for rec in self:
            # workflow-stage mirrors complete THEMSELVES when the stage
            # completes — the human acts on the record, never on the mirror
            # (evidence-mandated tasks stay manual: the evidence IS the work)
            if rec.instance_id and not rec.evidence_required \
                    and rec.status not in ('completed', 'cancelled') \
                    and not self.env.context.get('beast_engine_close'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Task "%s" mirrors the "%s" stage of %s — it '
                             'completes automatically when the stage '
                             'completes.')
                    % (rec.name, rec.stage_code or '?',
                       rec.model_name or '?'),
                    required_action=_('Use "Open Record" and act there '
                                      '(approve, clear budget, advance); '
                                      'this worklist entry then closes '
                                      'itself.'),
                    reference=rec.name)
            if rec.evidence_required and not (evidence_ref or rec.evidence_ref):
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('Task "%s" requires evidence before completion.') % rec.name,
                    required_action=_('Attach the required evidence document.'),
                    reference=rec.name)
            rec.write({'status': 'completed',
                       'evidence_ref': evidence_ref or rec.evidence_ref})
            self.env['beast.audit.event'].log(
                rec.model_name or rec._name, rec.res_id or rec.id, 'TASK-COMPLETE',
                reason=rec.name, evidence_ref=rec.evidence_ref)

    def action_cancel(self):
        self.write({'status': 'cancelled'})

    # ------------------------------------------------------------------
    # Sun–Thu SLA calendar (D10)
    # ------------------------------------------------------------------
    @api.model
    def add_working_hours(self, start_dt, hours):
        """Add ``hours`` working hours to ``start_dt`` on the Sun–Thu calendar
        (8h/day, 09:00 start). Fridays/Saturdays never consume SLA."""
        remaining = hours
        current = fields.Datetime.to_datetime(start_dt)
        # normalize into a working window
        while remaining > 0:
            if current.weekday() not in WORKING_WEEKDAYS:
                current = current.replace(hour=WORKDAY_START_HOUR, minute=0, second=0,
                                          microsecond=0) + timedelta(days=1)
                continue
            day_start = current.replace(hour=WORKDAY_START_HOUR, minute=0, second=0,
                                        microsecond=0)
            day_end = day_start + timedelta(hours=WORKDAY_HOURS)
            if current < day_start:
                current = day_start
            if current >= day_end:
                current = day_start + timedelta(days=1)
                continue
            available = (day_end - current).total_seconds() / 3600.0
            step = min(available, remaining)
            current += timedelta(hours=step)
            remaining -= step
        return current

    @api.model
    def _cron_check_sla(self):
        """Mark overdue tasks and escalate once (activity to the escalation
        group, or the owner role's members when none is configured)."""
        now = fields.Datetime.now()
        overdue = self.search([
            ('status', 'in', ('open', 'in_progress')),
            ('deadline', '!=', False),
            ('deadline', '<', now),
        ])
        overdue.write({'status': 'overdue'})
        for task in overdue.filtered(lambda t: not t.escalated):
            group = task.escalation_group_id or task.role_group_id
            for user in (group.users if group else task.assignee_id):
                self.env['mail.activity'].sudo().create({
                    'res_model_id': self.env['ir.model']._get_id('beast.task'),
                    'res_id': task.id,
                    'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                    'user_id': user.id,
                    'summary': _('SLA BREACH: %s') % task.name,
                    'note': _('Task passed its SLA deadline (%s).') % task.deadline,
                })
            task.escalated = True
            self.env['beast.audit.event'].log(
                task.model_name or task._name, task.res_id or task.id, 'TASK-SLA-BREACH',
                reason=task.name, guardian_flag=False)


class BeastNotificationRule(models.Model):
    """Configurable notification catalogue (NTF-xxx, Ticket Part-3A §A).

    In-app + email are Day-1 channels; Teams is a post-go-live channel behind
    the same interface (D10)."""
    _name = 'beast.notification.rule'
    _description = 'BEAST PROC Notification Rule'
    _order = 'code'

    code = fields.Char(required=True, index=True, help="Catalogue code, e.g. NTF-002.")
    name = fields.Char(required=True)
    model_name = fields.Char(required=True)
    trigger_code = fields.Char(
        required=True, index=True,
        help="Audit/workflow action code that fires this notification (e.g. WF-ENTER:business_review).")
    channel = fields.Selection([
        ('inapp', 'In-App'),
        ('email', 'Email'),
        ('both', 'In-App + Email'),
        ('teams', 'Teams (post-go-live)'),
    ], default='both', required=True)
    template_id = fields.Many2one('mail.template')
    recipient_mode = fields.Selection([
        ('stage_owner', 'Stage Owner Role'),
        ('requester', 'Requester / Record Owner'),
        ('followers', 'Followers'),
        ('role', 'Specific Role'),
    ], default='stage_owner', required=True)
    role_group_id = fields.Many2one('res.groups')
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Notification code must be unique.'),
    ]

    @api.model
    def fire(self, trigger_code, record, context_values=None):
        """Dispatch all active rules for a trigger. Never raises — a broken
        notification must not block a transaction (it logs instead)."""
        rules = self.search([('trigger_code', '=', trigger_code), ('active', '=', True)])
        for rule in rules:
            try:
                partners = rule._resolve_recipients(record)
                if not partners:
                    continue
                if rule.channel in ('email', 'both') and rule.template_id:
                    rule.template_id.sudo().send_mail(record.id, force_send=False)
                if rule.channel in ('inapp', 'both') and hasattr(record, 'message_post'):
                    record.message_post(
                        body=_('%s') % rule.name,
                        partner_ids=partners.ids,
                        message_type='notification')
                self.env['beast.audit.event'].log(
                    record._name, record.id, 'NOT-SENT',
                    reason='%s (%s)' % (rule.code, rule.name))
            except Exception:  # noqa: BLE001 — deliberately non-blocking (logged)
                self.env['beast.audit.event'].log(
                    record._name, record.id, 'NOT-FAIL',
                    reason='Notification %s failed to dispatch' % rule.code)

    def _resolve_recipients(self, record):
        self.ensure_one()
        Partner = self.env['res.partner']
        if self.recipient_mode == 'requester':
            user = getattr(record, 'create_uid', False)
            return user.partner_id if user else Partner
        if self.recipient_mode == 'followers' and hasattr(record, 'message_partner_ids'):
            return record.message_partner_ids
        if self.recipient_mode in ('stage_owner', 'role') and self.role_group_id:
            return self.role_group_id.users.mapped('partner_id')
        return Partner
