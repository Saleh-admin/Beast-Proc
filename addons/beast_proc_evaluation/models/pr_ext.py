# -*- coding: utf-8 -*-
"""PR-as-hub: the Evaluation stage surfaces ON the request (phase 2A)."""
from odoo import api, fields, models


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    evaluation_ids = fields.One2many(
        'beast.evaluation', 'pr_id', string='Evaluations', readonly=True)
    evaluation_count = fields.Integer(compute='_compute_evaluation_count')
    committee_count = fields.Integer(compute='_compute_committee_count')
    suggested_evaluation_template_id = fields.Many2one(
        'beast.evaluation.template', string='Suggested Tender Template',
        help="The requester may SUGGEST a tender configuration template "
             "(committees, weights, surveys). The buyer confirms it during "
             "tendering. When set, auto-generation uses it instead of the "
             "spend pool's default.")

    @api.depends('evaluation_ids')
    def _compute_evaluation_count(self):
        for rec in self:
            rec.evaluation_count = len(rec.evaluation_ids)

    @api.depends('evaluation_ids')
    def _compute_committee_count(self):
        Committee = self.env['beast.committee']
        for rec in self:
            eids = rec.evaluation_ids.ids
            rec.committee_count = Committee.search_count(
                [('evaluation_id', 'in', eids)]) if eids else 0

    def action_view_committees(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window', 'name': 'Committees',
            'res_model': 'beast.committee', 'view_mode': 'tree,form',
            'domain': [('evaluation_id', 'in', self.evaluation_ids.ids)],
        }
