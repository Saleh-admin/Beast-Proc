# -*- coding: utf-8 -*-
"""Targeted return v2 (Ticket 9.2): the refusal wizard flags the exact PR
LINES to reopen — unrelated content stays frozen on the return."""
from odoo import api, fields, models


class BeastApprovalRefuseWizard(models.TransientModel):
    _inherit = 'beast.approval.refuse.wizard'

    flagged_line_ids = fields.Many2many(
        'beast.proc.request.line', string='Flag Specific Lines',
        domain="[('id', 'in', allowed_line_ids)]",
        help="ONLY the flagged lines reopen for correction; empty = the "
             "whole record reopens (historical behavior).")
    allowed_line_ids = fields.Many2many(
        'beast.proc.request.line', 'refuse_wiz_allowed_line_rel',
        compute='_compute_allowed_lines')

    @api.depends('request_id')
    def _compute_allowed_lines(self):
        for wizard in self:
            lines = self.env['beast.proc.request.line']
            instance = wizard.request_id.beast_instance_id
            if instance and instance.model_name == 'beast.proc.request':
                lines = lines.search(
                    [('request_id', '=', instance.res_id)])
            wizard.allowed_line_ids = lines

    def _refusal_context(self):
        ctx = super()._refusal_context()
        ctx['beast_refusal_flagged_line_ids'] = self.flagged_line_ids.ids
        return ctx
