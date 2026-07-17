# -*- coding: utf-8 -*-
"""PR-as-hub: the Award stage surfaces ON the request (phase 2A)."""
from odoo import api, fields, models


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    award_ids = fields.One2many(
        'beast.award', 'pr_id', string='Awards', readonly=True)
    award_count = fields.Integer(compute='_compute_award_count')

    @api.depends('award_ids')
    def _compute_award_count(self):
        for rec in self:
            rec.award_count = len(rec.award_ids)
