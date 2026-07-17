# -*- coding: utf-8 -*-
"""One-page flow item 8: targeted refusal (Ticket 9.2 targeted-return).

Refusing a BEAST approval demands the CORRECTION INSTRUCTION and the stage
to return to — unrelated content is not reopened and the requester knows
exactly what to fix, instead of a generic bounce to the start.
"""
from odoo import api, fields, models, _


class BeastApprovalRefuseWizard(models.TransientModel):
    _name = 'beast.approval.refuse.wizard'
    _description = 'BEAST PROC Targeted Refusal'

    request_id = fields.Many2one(
        'approval.request', required=True, readonly=True)
    instruction = fields.Text(
        required=True, string='Correction Instruction',
        help="What must be corrected before resubmission — the requester "
             "sees this verbatim (Ticket 9.2).")
    return_stage_id = fields.Many2one(
        'beast.workflow.stage', required=True, string='Return To',
        domain="[('id', 'in', allowed_stage_ids)]",
        help="The stage the request reopens at; only stages BEFORE the "
             "current one qualify.")
    allowed_stage_ids = fields.Many2many(
        'beast.workflow.stage', compute='_compute_allowed_stages')

    @api.depends('request_id')
    def _compute_allowed_stages(self):
        for wizard in self:
            instance = wizard.request_id.beast_instance_id
            stages = self.env['beast.workflow.stage']
            if instance and instance.current_stage_id:
                stages = instance.workflow_id.stage_ids.filtered(
                    lambda s: s.sequence <
                    instance.current_stage_id.sequence
                    and not s.auto_advance)
            wizard.allowed_stage_ids = stages

    @api.onchange('request_id')
    def _onchange_request_id(self):
        for wizard in self:
            if wizard.allowed_stage_ids and not wizard.return_stage_id:
                wizard.return_stage_id = wizard.allowed_stage_ids.sorted(
                    'sequence')[:1]

    def _refusal_context(self):
        self.ensure_one()
        return {
            'beast_return_stage_code': self.return_stage_id.code,
            'beast_refusal_instruction': self.instruction,
        }

    def action_refuse(self):
        self.ensure_one()
        self.request_id.with_context(
            **self._refusal_context()).action_refuse()
        return {'type': 'ir.actions.act_window_close'}
