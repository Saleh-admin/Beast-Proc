# -*- coding: utf-8 -*-
"""Execution / delivery plan — flow 9.14 step 1 (ZDEL01).

The plan is generated per PO control once the PO is issued and
acknowledged: delivery/service dates, milestones, locations, receiver
role, evidence and inspection mandates, SLA. Activation creates one
``beast.task`` worklist entry per milestone for the receiver role.

SUB-TRANSACTION NESTED IN THE PR ENGINE WORKFLOW: like
``beast.po.control``, the plan's own lifecycle (draft → active →
completed) is a plain selection managed by explicit, AUDITED actions
(EXEC-* events); the workflow ENGINE remains the sole state mutator of
the PR itself.
"""
from odoo import api, fields, models, _

from .receipt import RECEIPT_STATES

#: Milestone states mirror the canonical Receipt status set (Ticket §18.2)
#: — the milestone reflects the outcome of the receipts recorded against it,
#: so the selection IS the receipt one (Track C10b: the two lists used to be
#: byte-identical copies that could drift).
MILESTONE_STATES = RECEIPT_STATES


class BeastDeliveryPlan(models.Model):
    _name = 'beast.delivery.plan'
    _description = 'BEAST PROC Delivery / Execution Plan'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    po_control_id = fields.Many2one(
        'beast.po.control', string='PO Control', required=True,
        ondelete='restrict', index=True, tracking=True,
        help="The issued/acknowledged PO this plan executes (flow 9.14 "
             "entry criteria).")
    pr_id = fields.Many2one(
        related='po_control_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    vendor_profile_id = fields.Many2one(
        related='po_control_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    ], default='draft', required=True, index=True, tracking=True, copy=False,
        help="Plan lifecycle — managed exclusively by the audited EXEC-* "
             "actions of this model (sub-transaction; the PR state remains "
             "the engine's alone).")
    line_ids = fields.One2many(
        'beast.delivery.milestone', 'plan_id', string='Milestones')
    company_id = fields.Many2one(
        related='po_control_id.company_id', store=True, readonly=True)
    notes = fields.Text()

    _sql_constraints = [
        ('po_control_uniq', 'unique(po_control_id)',
         'One delivery plan per PO control — extend the existing plan '
         'instead of creating a second one.'),
    ]

    def name_get(self):
        return [(rec.id, _('Plan %s') % (rec.po_control_id.reference or rec.id))
                for rec in self]

    def action_activate(self):
        """Activate the plan: one ``beast.task`` per milestone for the
        milestone's receiver role (deadline = due date). Audited EXEC-PLAN."""
        Task = self.env['beast.task'].sudo()
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a draft plan can be activated (current '
                             'state: %s).') % rec.state,
                    required_action=_('Plans are activated once; record '
                                      'changes on the active plan.'),
                    reference=rec.display_name)
            if not rec.line_ids:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('The plan has no milestones — an execution plan '
                             'needs at least one delivery/milestone/service '
                             'period line.'),
                    required_action=_('Add the delivery or milestone lines, '
                                      'then activate.'),
                    reference=rec.display_name)
            for line in rec.line_ids:
                group = line.receiver_group and self.env.ref(
                    line.receiver_group, raise_if_not_found=False)
                Task.create({
                    'name': _('Milestone due — %s (%s)')
                            % (line.name, rec.po_control_id.reference),
                    'model_name': rec._name,
                    'res_id': rec.id,
                    'role_group_id': group and group.id or False,
                    'deadline': line.due_date and fields.Datetime.to_datetime(
                        line.due_date) or False,
                    'evidence_required': line.inspection_required,
                    'description': _('Kind: %s · Location: %s · Critical: %s')
                                   % (line.kind, line.location or '-',
                                      _('yes') if line.critical else _('no')),
                })
            rec.write({'state': 'active'})
            rec.beast_audit(
                'EXEC-PLAN', new_value='active',
                reason=_('Execution plan activated for %s: %d milestone(s), '
                         'one worklist task per milestone created for the '
                         'receiver role.')
                       % (rec.po_control_id.reference, len(rec.line_ids)))
        return True

    def _check_completion(self):
        """Mark the plan completed when every milestone is accepted —
        called by the receipt certification that updated a milestone."""
        for rec in self:
            if rec.state == 'active' and rec.line_ids and \
                    all(m.state == 'accepted' for m in rec.line_ids):
                rec.write({'state': 'completed'})
                rec.beast_audit(
                    'EXEC-COMPLETE', new_value='completed',
                    reason=_('All %d milestone(s) accepted — operational '
                             'completion of plan %s.')
                           % (len(rec.line_ids), rec.display_name))
        return True


class BeastDeliveryMilestone(models.Model):
    _name = 'beast.delivery.milestone'
    _description = 'BEAST PROC Delivery Milestone'
    _order = 'plan_id, sequence, id'

    plan_id = fields.Many2one(
        'beast.delivery.plan', required=True, ondelete='cascade', index=True)
    po_control_id = fields.Many2one(
        related='plan_id.po_control_id', store=True, readonly=True,
        string='PO Control')
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    kind = fields.Selection([
        ('delivery', 'Delivery'),
        ('milestone', 'Milestone'),
        ('service_period', 'Service Period'),
    ], default='delivery', required=True)
    due_date = fields.Date()
    location = fields.Char()
    receiver_group = fields.Char(
        string='Receiver Role (group XML id)',
        default='beast_proc_core.group_role_goods_receiver',
        help="res.groups XML id of the receiving role (a role, never a "
             "named user — Ticket §11.5). Drives the worklist task on "
             "activation.")
    inspection_required = fields.Boolean(
        help="Certification of receipts against this milestone requires "
             "linked evidence (ATT-001).")
    critical = fields.Boolean(
        help="No operational completion / closure while a critical "
             "milestone is not accepted (flow 9.14 blocking control).")
    state = fields.Selection(
        MILESTONE_STATES, default='pending', required=True, index=True,
        help="Mirrors the canonical Receipt status set; updated from the "
             "certified receipt outcome.")
    evidence_ref = fields.Char(
        help="beast.document reference of the milestone evidence "
             "(deliverable, timesheet, completion certificate, KPI result).")
