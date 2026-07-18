# -*- coding: utf-8 -*-
"""PR-as-hub: the Evaluation stage surfaces ON the request (phase 2A)."""
from odoo import api, fields, models


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    evaluation_ids = fields.One2many(
        'beast.evaluation', 'pr_id', string='Evaluations', readonly=True)
    evaluation_count = fields.Integer(compute='_compute_evaluation_count')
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
