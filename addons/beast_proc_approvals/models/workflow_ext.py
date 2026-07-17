# -*- coding: utf-8 -*-
"""Workflow ↔ Approvals wiring (flows 9.2/9.11, D9).

When the engine enters a stage marked ``is_approval``, an Approvals-app
request is opened automatically, its approvers resolved from
``beast.approval.matrix`` at request time. The transaction then waits: the
stage completes only through the request's decision callback
(``approval_bridge.ApprovalRequest._beast_callback``), which re-validates SoD
and matrix authority before advancing.

The transaction record supplies the resolution context through a light
protocol — fields read if present: ``amount_total`` (or ``amount_sar``),
``context_type``, ``org_unit_ref``, ``company_id``.
"""
from odoo import api, fields, models, _


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    approval_request_ids = fields.One2many(
        'approval.request', 'beast_instance_id', string='Approval Requests')

    def _enter_stage(self, stage, note=None, fast_track=None):
        res = super()._enter_stage(stage, note=note, fast_track=fast_track)
        if stage.is_approval and not self.env.context.get(
                'beast_workflow_returning'):
            # a targeted return hands the record to the REQUESTER first —
            # the fronting approval (re)opens at resume_after_return(),
            # resolved against the CORRECTED amounts, not the stale ones
            self._open_stage_approval(stage)
        return res

    def resume_after_return(self, note=None):
        res = super().resume_after_return(note=note)
        if self.current_stage_id.is_approval:
            self._open_stage_approval(self.current_stage_id)
        return res

    def _open_stage_approval(self, stage):
        """Open the fronting approval request for an approval stage (idempotent:
        one live request per instance+stage)."""
        self.ensure_one()
        # sudo: the idempotency check must see EVERY live request for the
        # stage — the Approvals app's record rules scope visibility to the
        # owner/approvers, and the engine may enter the stage as a user who
        # can see neither (a requester whose approval was just decided);
        # without sudo that user would open a DUPLICATE fronting request.
        existing = self.sudo().approval_request_ids.filtered(
            lambda r: r.beast_stage_code == stage.code
            and r.request_status in ('new', 'pending', 'under_approval'))
        if existing:
            return existing
        record = self._record()
        amount = 0.0
        for field in ('amount_sar', 'amount_total'):
            if field in record._fields and record[field]:
                amount = record[field]
                break
        return self.env['beast.approval.matrix'].create_request_for(
            self,
            stage.code,
            amount_sar=amount,
            context_applicability=('context_type' in record._fields
                                   and record.context_type or None),
            org_unit_ref=('org_unit_ref' in record._fields
                          and record.org_unit_ref or None),
            department=('department_id' in record._fields
                        and record.department_id or None),
        )
