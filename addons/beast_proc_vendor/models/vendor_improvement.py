# -*- coding: utf-8 -*-
"""Vendor improvement plans (merge plan 6.1, flow 9.16 / SA.83).

A LOW score soft-flags the vendor (D10) — the improvement plan is the
governed follow-through: concrete actions with owners and milestone
dates, the vendor's acknowledgement, monitoring, and a REVIEW OUTCOME
(resolved / extended / escalate-to-restriction). Restriction itself
remains the Head of Procurement's independent decision — the plan can
only ESCALATE, never restrict.
"""
from odoo import api, fields, models, _

REVIEW_OUTCOMES = [
    ('resolved', 'Resolved — performance recovered'),
    ('extended', 'Extended — more time, milestones revised'),
    ('escalate_restriction', 'Escalate — restriction proposed'),
]


class BeastVendorImprovementPlan(models.Model):
    _name = 'beast.vendor.improvement.plan'
    _description = 'BEAST PROC Vendor Improvement Plan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', required=True, ondelete='restrict',
        index=True, tracking=True)
    scorecard_id = fields.Many2one(
        'beast.vendor.scorecard', string='Triggering Scorecard',
        ondelete='set null',
        help="The approved low-score scorecard that opened this plan.")
    reason = fields.Text(
        required=True,
        help="The performance gap the plan addresses.")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active (monitoring)'),
        ('review', 'Under Review'),
        ('completed', 'Completed'),
        ('failed', 'Failed / Escalated'),
    ], default='draft', required=True, tracking=True, index=True)
    action_ids = fields.One2many(
        'beast.vendor.improvement.action', 'plan_id',
        string='Improvement Actions')
    vendor_acknowledged = fields.Boolean(readonly=True, copy=False,
                                         tracking=True)
    vendor_acknowledged_at = fields.Datetime(readonly=True, copy=False)
    vendor_ack_note = fields.Text(copy=False)
    review_outcome = fields.Selection(REVIEW_OUTCOMES, copy=False,
                                      tracking=True)
    review_note = fields.Text(copy=False)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    def name_get(self):
        return [(p.id, _('Improvement Plan — %s')
                 % p.vendor_profile_id.partner_id.display_name)
                for p in self]

    def _assert_owner(self, what):
        # hop: this model has no transaction mixin — resolve via the profile
        if not self.vendor_profile_id._beast_user_in_authority(
                'beast_proc_core.group_role_vendor_performance_owner',
                param_key='vendor.improvement'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('%s is the Vendor Performance Owner role '
                         'decision.') % what,
                required_action=_('Route the step to the Vendor '
                                  'Performance Owner.'),
                owner=_('Vendor Performance Owner'))

    def action_activate(self):
        for rec in self:
            rec._assert_owner(_('Activating an improvement plan'))
            if rec.state != 'draft':
                continue
            if not rec.action_ids:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('the plan carries no improvement actions — '
                             'there is nothing to monitor.'),
                    required_action=_('Add at least one action with an '
                                      'owner and a milestone date.'),
                    reference=rec.display_name)
            missing = rec.action_ids.filtered(
                lambda a: not a.milestone_date)
            if missing:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('%d action(s) carry no milestone date.')
                           % len(missing),
                    required_action=_('Date every milestone before '
                                      'activation.'),
                    reference=rec.display_name)
            rec.write({'state': 'active'})
            rec.vendor_profile_id.message_post(
                body=_('Improvement plan activated (%d action(s)) — '
                       'vendor acknowledgement requested.')
                % len(rec.action_ids),
                partner_ids=rec.vendor_profile_id.partner_id.ids)
            rec._audit('VIP-ACTIVATE',
                       _('Improvement plan activated by %s: %s')
                       % (self.env.user.name, rec.reason))
        return True

    def action_vendor_acknowledge(self, note=None):
        for rec in self:
            if rec.state != 'active':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('acknowledgement applies to an ACTIVE plan '
                             '(state: %s).') % rec.state,
                    required_action=_('Activate the plan first.'),
                    reference=rec.display_name)
            rec.write({'vendor_acknowledged': True,
                       'vendor_acknowledged_at': fields.Datetime.now(),
                       'vendor_ack_note': note or rec.vendor_ack_note})
            rec._audit('VIP-VENDOR-ACK',
                       _('Vendor acknowledged the improvement plan.%s')
                       % (rec.vendor_ack_note
                          and _(' Note: %s') % rec.vendor_ack_note or ''))
        return True

    def action_start_review(self):
        for rec in self:
            rec._assert_owner(_('Reviewing an improvement plan'))
            if rec.state != 'active':
                continue
            rec.write({'state': 'review'})
            rec._audit('VIP-REVIEW-START',
                       _('Review opened: %d/%d action(s) done.')
                       % (len(rec.action_ids.filtered(
                           lambda a: a.state == 'done')),
                          len(rec.action_ids)))
        return True

    def action_conclude_review(self):
        """The review OUTCOME drives the vendor's fate — restriction is
        only ever PROPOSED (Head of Procurement decides independently)."""
        for rec in self:
            rec._assert_owner(_('Concluding an improvement-plan review'))
            if rec.state != 'review':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the plan is not under review (state: %s).')
                           % rec.state,
                    required_action=_('Start the review first.'),
                    reference=rec.display_name)
            if not rec.review_outcome:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('the review outcome is not selected.'),
                    required_action=_('Pick resolved / extended / '
                                      'escalate, with the review note.'),
                    reference=rec.display_name)
            if not (rec.review_note or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('the review carries no note — the outcome '
                             'must be explainable.'),
                    required_action=_('Record the review note.'),
                    reference=rec.display_name)
            profile = rec.vendor_profile_id.sudo()
            if rec.review_outcome == 'resolved':
                open_actions = rec.action_ids.filtered(
                    lambda a: a.state != 'done')
                if open_actions:
                    self.env['beast.error.code'].raise_error(
                        'ATT-001',
                        reason=_('%d improvement action(s) are still '
                                 'open — a plan never resolves with '
                                 'undone actions.') % len(open_actions),
                        required_action=_('Complete every action (with '
                                          'evidence), or extend/escalate '
                                          'instead.'),
                        reference=rec.display_name)
                rec.write({'state': 'completed'})
                if profile.classification == 'improvement_plan':
                    profile.write({'classification': 'approved'})
                rec._audit('VIP-RESOLVED',
                           _('Plan RESOLVED: %s') % rec.review_note)
            elif rec.review_outcome == 'extended':
                rec.write({'state': 'active', 'review_outcome': False})
                rec._audit('VIP-EXTENDED',
                           _('Plan EXTENDED: %s') % rec.review_note)
            else:
                rec.write({'state': 'failed'})
                head = self.env.ref(
                    'beast_proc_core.group_role_head_procurement',
                    raise_if_not_found=False)
                Task = self.env['beast.task'].sudo()
                Task.create({
                    'name': _('Restriction PROPOSED for vendor %s '
                              '(failed improvement plan)')
                            % profile.partner_id.name,
                    'model_name': profile._name, 'res_id': profile.id,
                    'role_group_id': head and head.id or False,
                    'sla_hours': 40,
                    'deadline': Task.add_working_hours(
                        fields.Datetime.now(), 40),
                    'evidence_required': True,
                    'description': rec.review_note,
                })
                rec._audit('VIP-ESCALATE',
                           _('Plan FAILED — restriction PROPOSED to the '
                             'Head of Procurement (independent decision): '
                             '%s') % rec.review_note, guardian=True)
        return True

    def _audit(self, code, reason, guardian=False):
        self.ensure_one()
        self.env['beast.audit.event'].sudo().log(
            self.vendor_profile_id._name, self.vendor_profile_id.id, code,
            reason=reason, guardian_flag=guardian)
        self.message_post(body=reason)


class BeastVendorImprovementAction(models.Model):
    _name = 'beast.vendor.improvement.action'
    _description = 'BEAST PROC Vendor Improvement Action'
    _order = 'milestone_date, id'

    plan_id = fields.Many2one(
        'beast.vendor.improvement.plan', required=True, ondelete='cascade',
        index=True)
    name = fields.Char(required=True, string='Action')
    owner_user_id = fields.Many2one(
        'res.users', string='Owner (internal)',
        help="The internal monitor of this action; the vendor executes.")
    milestone_date = fields.Date(
        help="When the action must be demonstrably done.")
    state = fields.Selection([
        ('open', 'Open'),
        ('done', 'Done'),
    ], default='open', required=True, index=True)
    evidence_ref = fields.Char(
        help="Document reference evidencing completion — mandatory to "
             "mark done.")

    def action_mark_done(self):
        for rec in self:
            if not (rec.evidence_ref or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('action "%s" carries no completion '
                             'evidence.') % rec.name,
                    required_action=_('Record the evidence reference, '
                                      'then mark done.'),
                    reference=rec.plan_id.display_name)
            rec.write({'state': 'done'})
        return True
