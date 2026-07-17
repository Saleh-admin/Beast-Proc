# -*- coding: utf-8 -*-
"""BEAST PROC Guardian (Ticket §10.2, Spec v3 §8).

A Guardian rule names 1 to 3 independent users from the configured Guardian
role. When a Fast Track activates, ALL assigned Guardians are alerted
simultaneously — each with a separate notification, acknowledgement record,
SLA-tracked task and escalation path. A Guardian can acknowledge, comment,
flag concern and review, but never silently alters the transaction.
"""
from odoo import api, fields, models, _

ACK_SLA_PARAM = 'beast_fasttrack.guardian_ack_sla_hours'
ACK_SLA_DEFAULT = 4.0


class BeastGuardianRule(models.Model):
    _name = 'beast.guardian.rule'
    _description = 'BEAST PROC Guardian Rule'
    _order = 'name'

    name = fields.Char(required=True)
    guardian_user_ids = fields.Many2many(
        'res.users', 'beast_guardian_rule_users_rel', 'rule_id', 'user_id',
        string='Guardian Users',
        help="1 to 3 named users from the BEAST PROC Guardian role. All are "
             "alerted simultaneously; each is tracked individually.")
    scope_note = fields.Text(
        help="What this Guardian assignment oversees (entity, category, value band...).")
    ack_mode = fields.Selection([
        ('any', 'Any one guardian'),
        ('lead', 'Lead guardian'),
        ('all', 'All guardians'),
    ], default='any', required=True,
        help="Merge plan 7.2: when the Fast Track's acknowledgement "
             "obligation is SATISFIED — any single guardian, the "
             "designated lead, or every alerted guardian.")
    lead_guardian_id = fields.Many2one(
        'res.users', string='Lead Guardian',
        help="Mandatory when ack_mode = lead; must be one of the rule's "
             "guardian users.")
    ack_sla_hours = fields.Float(
        help="Per-rule acknowledgement SLA override (hours); empty = the "
             "global beast_fasttrack.guardian_ack_sla_hours.")
    active = fields.Boolean(default=True)

    @api.constrains('ack_mode', 'lead_guardian_id', 'guardian_user_ids')
    def _check_lead(self):
        for rule in self:
            if rule.ack_mode == 'lead':
                if not rule.lead_guardian_id:
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('ack mode LEAD requires a designated '
                                 'lead guardian.'),
                        required_action=_('Pick the lead guardian.'),
                        reference=rule.name)
                if rule.lead_guardian_id not in rule.guardian_user_ids:
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('the lead guardian must be one of the '
                                 'rule\'s guardian users.'),
                        required_action=_('Pick a lead from the assigned '
                                          'guardians.'),
                        reference=rule.name)

    @api.constrains('guardian_user_ids')
    def _check_guardian_users(self):
        """Protected invariant: 1–3 independent users, all Guardian-role members."""
        guardian_group = self.env.ref('beast_proc_core.group_role_guardian')
        for rule in self:
            count = len(rule.guardian_user_ids)
            if count < 1 or count > 3:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A Guardian rule names between 1 and 3 independent users.'),
                    required_action=_('Assign at least one and at most three Guardian users.'),
                    owner=_('System Administrator'),
                    reference=rule.name)
            outsiders = rule.guardian_user_ids.filtered(
                lambda u: guardian_group not in u.groups_id)
            if outsiders:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('User(s) %s are not members of the BEAST PROC Guardian role.')
                           % ', '.join(outsiders.mapped('name')),
                    required_action=_('Grant the Guardian role via the role assignment '
                                      'register before naming the user on a Guardian rule.'),
                    owner=_('System Administrator'),
                    reference=rule.name)


class BeastGuardianAlert(models.Model):
    _name = 'beast.guardian.alert'
    _description = 'BEAST PROC Guardian Alert'
    _order = 'id desc'

    fasttrack_id = fields.Many2one(
        'beast.fasttrack', required=True, ondelete='cascade', index=True)
    fasttrack_reference = fields.Char(
        related='fasttrack_id.reference', string='Fast Track', store=True)
    guardian_user_id = fields.Many2one('res.users', string='Guardian', required=True, index=True)
    sent_at = fields.Datetime(readonly=True, default=fields.Datetime.now)
    ack_deadline = fields.Datetime(
        readonly=True, help="Acknowledgement SLA deadline (Sun–Thu working calendar).")
    acknowledged_at = fields.Datetime(readonly=True)
    comment = fields.Text(help="Guardian comment / flagged concern.")
    task_id = fields.Many2one('beast.task', string='Acknowledgement Task', readonly=True)
    state = fields.Selection([
        ('sent', 'Sent'),
        ('acknowledged', 'Acknowledged'),
        ('escalated', 'Escalated'),
    ], default='sent', required=True, index=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def name_get(self):
        return [(rec.id, '%s / %s' % (rec.fasttrack_reference or rec.fasttrack_id.display_name,
                                      rec.guardian_user_id.name)) for rec in self]

    # ------------------------------------------------------------------
    # Alert fan-out — one record per Guardian, never silent (Ticket 10.2/10.4)
    # ------------------------------------------------------------------
    @api.model
    def _ack_sla_hours(self):
        raw = self.env['ir.config_parameter'].sudo().get_param(
            ACK_SLA_PARAM, str(ACK_SLA_DEFAULT))
        try:
            return float(raw)
        except (TypeError, ValueError):
            return ACK_SLA_DEFAULT

    @api.model
    def fire_for(self, fasttrack):
        """One alert per Guardian user of the Fast Track's rule: separate
        notification (warning activity), separate SLA task escalating to the
        BEAST administrators, and one GDN-ALERT audit event each."""
        Task = self.env['beast.task']
        sla_hours = fasttrack.guardian_rule_id.ack_sla_hours \
            or self._ack_sla_hours()
        admin_group = self.env.ref('beast_proc_core.group_beast_admin')
        warning_type = self.env.ref('mail.mail_activity_data_warning')
        ft_model_id = self.env['ir.model']._get_id('beast.fasttrack')
        now = fields.Datetime.now()
        alerts = self.browse()
        for user in fasttrack.guardian_rule_id.guardian_user_ids:
            task = Task.sudo().create({
                'name': _('GUARDIAN: acknowledge Fast Track %s') % fasttrack.reference,
                'model_name': 'beast.fasttrack',
                'res_id': fasttrack.id,
                'assignee_id': user.id,
                'role_group_id': self.env.ref('beast_proc_core.group_role_guardian').id,
                'sla_hours': sla_hours,
                'deadline': Task.add_working_hours(now, sla_hours),
                'escalation_group_id': admin_group.id,
            })
            alert = self.sudo().create({
                'fasttrack_id': fasttrack.id,
                'guardian_user_id': user.id,
                'sent_at': now,
                'ack_deadline': Task.add_working_hours(now, sla_hours),
                'task_id': task.id,
            })
            self.env['mail.activity'].sudo().create({
                'res_model_id': ft_model_id,
                'res_id': fasttrack.id,
                'activity_type_id': warning_type.id,
                'user_id': user.id,
                'summary': _('GUARDIAN ALERT: Fast Track %s activated') % fasttrack.reference,
                'note': _('Emergency Fast Track %s on %s#%s was activated. '
                          'Justification: %s — acknowledge within %s working hours.')
                        % (fasttrack.reference, fasttrack.model_name, fasttrack.res_id,
                           fasttrack.justification or '', sla_hours),
            })
            self.env['beast.audit.event'].log(
                'beast.fasttrack', fasttrack.id, 'GDN-ALERT',
                reason=_('Guardian %s alerted for Fast Track %s')
                       % (user.name, fasttrack.reference),
                fast_track=True, guardian_flag=True)
            alerts |= alert
        if alerts:
            self.env['beast.notification.rule'].sudo().fire(
                'FT-GUARDIAN-ALERT', alerts[:1],
                body=_('Fast Track %s activated — Guardian oversight '
                       'required.') % fasttrack.reference)
        return alerts

    # ------------------------------------------------------------------
    # Acknowledgement — only the Guardian themselves
    # ------------------------------------------------------------------
    def action_acknowledge(self):
        for alert in self:
            if not self.env.su and self.env.uid != alert.guardian_user_id.id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only the alerted Guardian (%s) may acknowledge this alert.')
                           % alert.guardian_user_id.name,
                    required_action=_('Each Guardian acknowledges their own alert; '
                                      'acknowledgements are tracked individually.'),
                    owner=_('BEAST PROC Guardian'),
                    reference=alert.display_name)
            if alert.state == 'acknowledged':
                continue
            alert.sudo().write({
                'state': 'acknowledged',
                'acknowledged_at': fields.Datetime.now(),
            })
            if alert.task_id and alert.task_id.status not in ('completed', 'cancelled'):
                alert.task_id.sudo().write({'status': 'completed'})
            self.env['beast.audit.event'].log(
                'beast.fasttrack', alert.fasttrack_id.id, 'GDN-ACK',
                reason=_('Guardian %s acknowledged alert for %s')
                       % (alert.guardian_user_id.name, alert.fasttrack_reference),
                guardian_flag=True)
        return True

    # ------------------------------------------------------------------
    # Escalation cron — unacknowledged past SLA
    # ------------------------------------------------------------------
    @api.model
    def _cron_escalate(self):
        now = fields.Datetime.now()
        overdue = self.sudo().search([
            ('state', '=', 'sent'),
            ('ack_deadline', '!=', False),
            ('ack_deadline', '<', now),
        ])
        admin_group = self.env.ref('beast_proc_core.group_beast_admin')
        warning_type = self.env.ref('mail.mail_activity_data_warning')
        ft_model_id = self.env['ir.model']._get_id('beast.fasttrack')
        for alert in overdue:
            alert.write({'state': 'escalated'})
            self.env['beast.audit.event'].log(
                'beast.fasttrack', alert.fasttrack_id.id, 'GDN-ESCALATE',
                reason=_('Guardian %s did not acknowledge Fast Track %s within SLA')
                       % (alert.guardian_user_id.name, alert.fasttrack_reference),
                guardian_flag=True)
            for admin in admin_group.users:
                self.env['mail.activity'].sudo().create({
                    'res_model_id': ft_model_id,
                    'res_id': alert.fasttrack_id.id,
                    'activity_type_id': warning_type.id,
                    'user_id': admin.id,
                    'summary': _('GUARDIAN ACK ESCALATION: %s') % alert.fasttrack_reference,
                    'note': _('Guardian %s has not acknowledged the Fast Track alert '
                              'within the SLA (%s). Escalated to BEAST administrators.')
                            % (alert.guardian_user_id.name, alert.ack_deadline),
                })
        return overdue
