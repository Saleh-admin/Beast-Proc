# -*- coding: utf-8 -*-
"""PR-as-hub: the Contract stage surfaces ON the request (phase 2A)."""
from odoo import api, fields, models


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    contract_ids = fields.One2many(
        'beast.contract.index', 'pr_id', string='Contracts', readonly=True)
    contract_count = fields.Integer(compute='_compute_contract_count')

    @api.depends('contract_ids')
    def _compute_contract_count(self):
        for rec in self:
            rec.contract_count = len(rec.contract_ids)
