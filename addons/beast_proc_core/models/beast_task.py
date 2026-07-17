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
    _order = 'priority desc, deadline asc, id desc'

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
    escalation_level = fields.Integer(
        default=0, readonly=True,
        help="SLA escalation ladder (merge plan 1.4): 0 = on time, "
             "1 = breached → owner role / Escalate-To alerted, "
             "2 = still open after the ladder delay → the level-2 group "
             "(beast_core.sla_escalation_l2_group, default BEAST admins) "
             "alerted with a guardian-flagged audit.")
    last_escalated_at = fields.Datetime(readonly=True)
    sla_reminded = fields.Boolean(
        default=False, readonly=True,
        help="A pre-breach SLA reminder was already sent (fires once when "
             "the deadline is within beast_core.sla_reminder_hours).")
    escalation_group_id = fields.Many2one('res.groups', string='Escalate To')
    priority = fields.Selection(
        [('0', 'Normal'), ('1', 'High'), ('2', 'Critical')],
        default='0', index=True,
        help="Worklist ordering. The SLA engine raises it automatically: "
             "High on breach, Critical on second-level escalation.")
    assignment_history = fields.Text(
        readonly=True, copy=False,
        help="Merge plan 8.2: every assignment change appends a line — "
             "who, when, why.")
    evidence_required = fields.Boolean(default=False)
    evidence_ref = fields.Char(help="beast.document reference completing the evidence mandate.")
    description = fields.Text()
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def _log_assignment(self, note):
        for rec in self:
            stamp = '%s | %s | %s' % (fields.Datetime.now(),
                                      self.env.user.name, note)
            rec.write({'assignment_history': '%s%s' % (
                rec.assignment_history and rec.assignment_history + chr(10)
                or '', stamp)})

    def action_claim(self):
        for rec in self:
            rec.write({'assignee_id': self.env.uid, 'status': 'in_progress'})
            rec._log_assignment(_('claimed'))

    def action_delegate_task(self, user_id, reason=None):
        """Merge plan 8.2: hand THIS task to another user — history
        appended, audited."""
        user = self.env['res.users'].browse(int(user_id))
        for rec in self:
            if rec.status in ('completed', 'cancelled'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a %s task cannot be delegated.') % rec.status,
                    required_action=_('No action needed.'),
                    reference=rec.name)
            rec.write({'assignee_id': user.id})
            rec._log_assignment(_('delegated to %s%s')
                                % (user.name,
                                   reason and ' — %s' % reason or ''))
            self.env['beast.audit.event'].sudo().log(
                rec.model_name or rec._name, rec.res_id or rec.id,
                'TASK-DELEGATE', new_value=user.login,
                reason=_('Task "%s" delegated to %s by %s.%s')
                       % (rec.name, user.name, self.env.user.name,
                          reason and ' %s' % reason or ''))
        return True

    def action_extend_deadline(self, hours, reason=None):
        """Merge plan 8.2: extend the SLA deadline — never silently;
        the extension resets the reminder, not the escalation history."""
        hours = float(hours)
        for rec in self:
            if not (reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('a deadline extension carries a mandatory '
                             'reason.'),
                    required_action=_('State why the deadline moves.'),
                    reference=rec.name)
            old = rec.deadline
            base = rec.deadline or fields.Datetime.now()
            rec.write({'deadline': self.add_working_hours(base, hours),
                       'sla_reminded': False})
            if rec.status == 'overdue':
                rec.write({'status': 'open'})
            rec._log_assignment(_('deadline extended by %sh: %s')
                                % (hours, reason))
            self.env['beast.audit.event'].sudo().log(
                rec.model_name or rec._name, rec.res_id or rec.id,
                'TASK-EXTEND', old_value=str(old),
                new_value=str(rec.deadline),
                reason=_('Deadline of "%s" extended by %s (+%sh): %s')
                       % (rec.name, self.env.user.name, hours, reason))
        return True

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
    def add_working_hours(self, start_dt, hours, company=None):
        """Add ``hours`` working hours to ``start_dt``.

        Merge plan 1.4: when the company configures a BEAST SLA calendar
        (``res.company.beast_sla_calendar_id``), that resource calendar —
        including its PUBLIC HOLIDAYS (global leaves) — governs the SLA
        clock. Without one, the built-in Sun–Thu 8h/09:00 constants apply
        (D10 default)."""
        company = company or self.env.company
        calendar = company.beast_sla_calendar_id
        if calendar:
            return calendar.plan_hours(
                hours, fields.Datetime.to_datetime(start_dt),
                compute_leaves=True)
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
        # pre-breach REMINDERS (Ticket 14.3): fire once when the deadline
        # is within the configured window (working-hours approximation)
        hours = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_core.sla_reminder_hours', '4') or 4)
        approaching = self.search([
            ('status', 'in', ('open', 'in_progress')),
            ('deadline', '!=', False),
            ('sla_reminded', '=', False),
            ('deadline', '>', now),
            ('deadline', '<=', fields.Datetime.add(now, hours=hours)),
        ])
        for task in approaching:
            self.env['beast.notification.rule'].sudo().fire(
                'SLA-APPROACHING', task,
                body=_('Task "%s" reaches its SLA deadline at %s.')
                % (task.name, task.deadline))
        approaching.write({'sla_reminded': True})
        overdue = self.search([
            ('status', 'in', ('open', 'in_progress')),
            ('deadline', '!=', False),
            ('deadline', '<', now),
        ])
        overdue.write({'status': 'overdue'})
        # ---- escalation ladder (merge plan 1.4) ----
        # L1 on breach: the Escalate-To group (or owner role) is alerted.
        for task in overdue.filtered(lambda t: t.escalation_level == 0):
            group = task.escalation_group_id or task.role_group_id
            self._notify_escalation(
                task, group, _('SLA BREACH: %s') % task.name,
                _('Task passed its SLA deadline (%s).') % task.deadline)
            task.write({'escalated': True, 'escalation_level': 1,
                        'last_escalated_at': now, 'priority': '1'})
            self.env['beast.audit.event'].log(
                task.model_name or task._name, task.res_id or task.id,
                'TASK-SLA-BREACH', reason=task.name, guardian_flag=False)
        # L2 after the ladder delay: the configured second-level group
        # (default: BEAST admins) — guardian-flagged, priority Critical.
        Param = self.env['ir.config_parameter'].sudo()
        ladder_hours = float(Param.get_param(
            'beast_core.sla_escalation_hours', '8') or 8)
        l2_group = self.env.ref(
            Param.get_param('beast_core.sla_escalation_l2_group',
                            'beast_proc_core.group_beast_admin'),
            raise_if_not_found=False)
        stale = self.search([
            ('status', '=', 'overdue'),
            ('escalation_level', '=', 1),
            ('last_escalated_at', '<=',
             fields.Datetime.subtract(now, hours=int(ladder_hours))),
        ])
        for task in stale:
            self._notify_escalation(
                task, l2_group,
                _('SLA ESCALATION (level 2): %s') % task.name,
                _('Task is still open %s working hours after the SLA '
                  'breach (deadline %s).') % (int(ladder_hours),
                                              task.deadline))
            task.write({'escalation_level': 2,
                        'last_escalated_at': now, 'priority': '2'})
            self.env['beast.audit.event'].log(
                task.model_name or task._name, task.res_id or task.id,
                'TASK-SLA-ESCALATE-2', reason=task.name, guardian_flag=True)
            self.env['beast.notification.rule'].sudo().fire(
                'SLA-ESCALATED', task,
                body=_('Task "%s" escalated to level 2 — still open after '
                       'the breach ladder delay.') % task.name)

    @api.model
    def _notify_escalation(self, task, group, summary, note):
        for user in (group.users if group else task.assignee_id):
            self.env['mail.activity'].sudo().create({
                'res_model_id': self.env['ir.model']._get_id('beast.task'),
                'res_id': task.id,
                'activity_type_id': self.env.ref(
                    'mail.mail_activity_data_todo').id,
                'user_id': user.id,
                'summary': summary,
                'note': note,
            })


class ResCompany(models.Model):
    _inherit = 'res.company'

    beast_sla_calendar_id = fields.Many2one(
        'resource.calendar', string='BEAST SLA Calendar',
        help="Working calendar governing every BEAST SLA clock for this "
             "company — including its public holidays (global leaves). "
             "Empty = the built-in Sun–Thu 8h/09:00 default (D10).")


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
        ('approvers', 'Pending Approvers'),
    ], default='stage_owner', required=True)
    role_group_id = fields.Many2one('res.groups')
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Notification code must be unique.'),
    ]

    @api.model
    def fire(self, trigger_code, record, context_values=None, body=None):
        """Dispatch all active rules for a trigger. Never raises — a broken
        notification must not block a transaction (it logs instead).

        LIVE since the V-2608 merge (batch 1.1): every fired rule lands an
        inbox row per recipient (``beast.notification``), chatter-pings the
        recipients, and optionally emails via the rule template. Delivery
        failures are recorded on the inbox row — never silent."""
        rules = self.search([('trigger_code', '=', trigger_code), ('active', '=', True)])
        Inbox = self.env['beast.notification'].sudo()
        for rule in rules:
            try:
                users = rule._resolve_recipient_users(record)
                if not users:
                    continue
                subject = rule.name
                text = body or _('%s — %s') % (rule.name, record.display_name)
                mail_ok, mail_note = True, False
                if rule.channel in ('email', 'both') and rule.template_id:
                    try:
                        with self.env.cr.savepoint():
                            rule.template_id.sudo().send_mail(
                                record.id, force_send=False)
                    except Exception as exc:  # noqa: BLE001
                        mail_ok, mail_note = False, str(exc)[:200]
                if rule.channel in ('inapp', 'both') and hasattr(record, 'message_post'):
                    try:
                        with self.env.cr.savepoint():
                            record.message_post(
                                body=text,
                                partner_ids=users.mapped('partner_id').ids,
                                message_type='notification')
                    except Exception:  # noqa: BLE001
                        pass
                for user in users:
                    Inbox.create({
                        'name': subject,
                        'body': text,
                        'rule_code': rule.code,
                        'trigger_code': trigger_code,
                        'model_name': record._name,
                        'res_id': record.id,
                        'record_display': record.display_name,
                        'user_id': user.id,
                        'channel': rule.channel,
                        'delivery_status': 'delivered' if mail_ok
                        else 'failed',
                        'delivery_note': mail_note or False,
                    })
                self.env['beast.audit.event'].log(
                    record._name, record.id, 'NOT-SENT',
                    reason='%s (%s) → %s' % (rule.code, rule.name,
                                             ', '.join(users.mapped('login'))))
            except Exception:  # noqa: BLE001 — deliberately non-blocking (logged)
                self.env['beast.audit.event'].log(
                    record._name, record.id, 'NOT-FAIL',
                    reason='Notification %s failed to dispatch' % rule.code)

    def _resolve_recipient_users(self, record):
        """Concrete recipient USERS for a rule (inbox rows are per user)."""
        self.ensure_one()
        Users = self.env['res.users'].sudo()
        if record._name == 'beast.task':
            # a task's audience is its assignee (or the owner role pool)
            return record.assignee_id or (
                record.role_group_id.users.filtered('active')
                if record.role_group_id else Users)
        if self.recipient_mode == 'requester':
            user = getattr(record, 'requester_id', False) or \
                getattr(record, 'create_uid', False)
            return user or Users
        if self.recipient_mode == 'followers' and hasattr(record, 'message_partner_ids'):
            return record.message_partner_ids.mapped('user_ids')
        if self.recipient_mode == 'approvers':
            instance = getattr(record, 'beast_instance_id', False)
            if not instance:
                instance = self.env['beast.workflow.instance'].sudo().search(
                    [('model_name', '=', record._name),
                     ('res_id', '=', record.id)], order='id desc', limit=1)
            if instance and 'approval_request_ids' in instance._fields:
                pending = instance.sudo().approval_request_ids.filtered(
                    lambda r: r.request_status in ('new', 'pending',
                                                   'under_approval'))
                return pending.mapped('approver_ids').filtered(
                    lambda a: a.status in ('new', 'pending')).mapped('user_id')
            return Users
        if self.recipient_mode in ('stage_owner', 'role') and self.role_group_id:
            return self.role_group_id.users.filtered('active')
        return Users

    def _resolve_recipients(self, record):
        """Legacy partner-level resolution (kept for compatibility)."""
        return self._resolve_recipient_users(record).mapped('partner_id')
