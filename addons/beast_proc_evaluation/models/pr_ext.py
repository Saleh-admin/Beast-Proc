# -*- coding: utf-8 -*-
"""PR-as-hub: the Evaluation stage surfaces ON the request (phase 2A)."""
from odoo import api, fields, models


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    evaluation_ids = fields.One2many(
        'beast.evaluation', 'pr_id', string='Evaluations', readonly=True)
    evaluation_count = fields.Integer(compute='_compute_evaluation_count')

    @api.depends('evaluation_ids')
    def _compute_evaluation_count(self):
        for rec in self:
            rec.evaluation_count = len(rec.evaluation_ids)
