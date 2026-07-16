# -*- coding: utf-8 -*-
"""One-page flow item 10 (receipt side): delivery/receipt progress ON the
PR's Post-Award tab — plans, milestone progress and their receipt states,
read-only."""
from odoo import api, fields, models, _


class BeastDeliveryPlan(models.Model):
    _inherit = 'beast.delivery.plan'

    milestone_progress = fields.Char(
        compute='_compute_milestone_progress', string='Milestones',
        help="Accepted milestones over total (partial/conditional count as "
             "in progress).")

    @api.depends('line_ids.state')
    def _compute_milestone_progress(self):
        for plan in self:
            total = len(plan.line_ids)
            done = len(plan.line_ids.filtered(
                lambda l: l.state == 'accepted'))
            plan.milestone_progress = _('%d / %d accepted') % (done, total) \
                if total else _('no milestones')


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    delivery_plan_ids = fields.One2many(
        'beast.delivery.plan', 'pr_id', string='Delivery Plans',
        readonly=True)
