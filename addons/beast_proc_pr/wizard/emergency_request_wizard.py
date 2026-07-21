# -*- coding: utf-8 -*-
"""Procurement-initiated Emergency Request (policy §8.3, Batch F).

Lets Procurement (buyer / Head of Procurement) raise an emergency PR directly
— for a time-critical need where waiting for a business-unit requester is not
operationally feasible. The created PR is flagged emergency (business_continuity
+ emergency_initiated), which makes the routing engine recommend the
``direct_urgent`` route, and it stamps the policy's 24-hour written-HoP-approval
deadline. The emergency is retro-documented and, at event close, folds into the
Emergency Recovery Review like any other EPA.
"""
from datetime import timedelta

from odoo import api, fields, models, _


class BeastEmergencyRequestWizard(models.TransientModel):
    _name = 'beast.emergency.request.wizard'
    _description = 'BEAST PROC Raise Emergency Request (Procurement)'

    description = fields.Text(
        string='Requirement', required=True,
        help="What is urgently required.")
    context_type = fields.Selection(
        [('corporate', 'Corporate (day-to-day operations)'),
         ('event', 'Event production')],
        default='corporate', required=True, string='Business Line')
    department_id = fields.Many2one('hr.department', string='Department')
    event_id = fields.Many2one('beast.event', string='Event')
    need_date = fields.Date(string='Need By', required=True)
    reason = fields.Text(
        string='Emergency Reason', required=True,
        help="Why this is an emergency raised by Procurement (policy §8.3) — "
             "recorded on the PR and reviewed at the Emergency Recovery "
             "Review.")

    def _assert_procurement(self):
        u = self.env.user
        if not (u.has_group('beast_proc_core.group_role_buyer')
                or u.has_group('beast_proc_core.group_role_head_procurement')
                or u.has_group('beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('raising an Emergency Request from the Procurement '
                         'side is a Buyer / Head-of-Procurement action.'),
                required_action=_('Route the emergency initiation to '
                                  'Procurement.'),
                owner=_('Procurement Buyer'))

    def action_create_emergency_pr(self):
        self.ensure_one()
        self._assert_procurement()
        PR = self.env['beast.proc.request']
        vals = {
            'description': self.description,
            'context_type': self.context_type,
            'need_date': self.need_date,
            'business_continuity': True,
            'emergency_initiated': True,
            'emergency_reason': self.reason,
            'emergency_hop_deadline':
                fields.Datetime.now() + timedelta(hours=24),
        }
        if self.department_id:
            vals['department_id'] = self.department_id.id
        if self.event_id:
            vals['event_id'] = self.event_id.id
        pr = PR.create(vals)
        pr.beast_audit(
            'PR-EMERGENCY-INIT', new_value=pr.reference,
            reason=_('Emergency Request raised by Procurement (%s): %s. '
                     'Written Head-of-Procurement approval due by %s '
                     '(policy §8.3).')
                   % (self.env.user.name, self.reason,
                      vals['emergency_hop_deadline']),
            guardian_flag=True)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Emergency Request'),
            'res_model': 'beast.proc.request',
            'res_id': pr.id,
            'view_mode': 'form',
        }
