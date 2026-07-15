# -*- coding: utf-8 -*-
"""PR 'awarded'-stage approval → award lock wiring (flow 9.11 step 8, D9).

The DoA approval is the PR-level ``awarded`` stage request opened by the
Phase 4 wiring (``beast_proc_approvals``): the Approvals app is UX only, the
matrix is the rule authority, and ``_beast_callback`` re-validates SoD and
matrix authority before advancing the PR. THIS additive override runs AFTER
that engine callback and freezes the award record — vendors, basis, scores,
values, reasons and approvals — making it immutable, and marks the tender
awarded (system consequence of the human DoA decision — never auto-award:
the request itself was raised by an endorsed human recommendation).
"""
from odoo import models


class ApprovalRequest(models.Model):
    _inherit = 'approval.request'

    def _beast_callback(self):
        res = super()._beast_callback()
        if (self.beast_instance_id
                and self.request_status == 'approved'
                and self.beast_stage_code == 'awarded'
                and self.beast_instance_id.model_name == 'beast.proc.request'):
            award = self.env['beast.award'].sudo().search([
                ('pr_id', '=', self.beast_instance_id.res_id),
                ('state', '=', 'endorsed'),
            ], limit=1)
            if award:
                award._lock_approved(self)
        return res
