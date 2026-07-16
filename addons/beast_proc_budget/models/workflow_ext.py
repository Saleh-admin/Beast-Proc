# -*- coding: utf-8 -*-
"""Workflow ↔ Budget wiring (flow 9.3).

The ``budget_check`` stage cannot complete without the Budget Validation
Engine's verdict: the full financial context is validated (context,
mappings, Odoo budget location, availability incl. commitments and
reservations, period/fiscal year, funding source, CAPEX/OPEX, duplicates,
reservation status) and the stage advances only on PASS/WARNING — REBUDGET
and FAIL block with the engine's structured, procurement-friendly reasons.
Every check and tolerance is a ``beast.budget.policy`` row; the seeded
defaults keep the historical hard rule: a cleared reservation for the FULL
amount, all-or-nothing (BUD-001).

Rejection/cancellation releases the record's reservations through the same
engine (closure already releases through the Phase-10 chain).
"""
from odoo import models

BUDGET_STAGE_CODE = 'budget_check'


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    def advance(self, reason=None, fast_track=None):
        for instance in self:
            stage = instance.current_stage_id
            if stage and stage.code == BUDGET_STAGE_CODE:
                instance._assert_budget_cleared()
        return super().advance(reason=reason, fast_track=fast_track)

    def _assert_budget_cleared(self):
        self.ensure_one()
        record = self._record()
        engine = self.env['beast.budget.validation']
        # after Budget Approval: policy-gated auto-reservation (internal
        # mode only — external keeps FP&A's attestation, ZFUND01)
        engine.ensure_reservation(record)
        return engine.assert_valid(record, checkpoint='pr')

    def reject(self, reason):
        res = super().reject(reason)
        for instance in self:
            self.env['beast.budget.validation'].release_for(
                instance._record(), reason=reason)
        return res
