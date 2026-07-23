# -*- coding: utf-8 -*-
"""Workflow ↔ allocation-ledger wiring (R1.5).

The budget stage cannot complete while a request's allocation ledger is
unbalanced (handoff §8.2 strategy 7: "prohibit release while allocation
totals are unbalanced"). The gate self-triggers on ledger PRESENCE — a
legacy request with no allocations keeps the historic single-reservation
behaviour byte-identical.
"""
from odoo import models

from odoo.addons.beast_proc_budget.models.workflow_ext import (
    BUDGET_STAGE_CODE,
)


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    def advance(self, reason=None, fast_track=None):
        for instance in self:
            stage = instance.current_stage_id
            if (stage and stage.code == BUDGET_STAGE_CODE
                    and instance.model_name == 'beast.proc.request'):
                record = self.env['beast.proc.request'].browse(
                    instance.res_id)
                if record.exists():
                    record._assert_allocations_balanced()
        return super().advance(reason=reason, fast_track=fast_track)
