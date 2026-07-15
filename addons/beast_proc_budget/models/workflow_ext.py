# -*- coding: utf-8 -*-
"""Workflow ↔ Budget wiring (flow 9.3).

The ``budget_check`` stage cannot complete without a cleared budget
reservation for the transaction — full amount, all-or-nothing (BUD-001).
Both operating modes satisfy the same gate: an official reservation
(internal mode) or a provisional reservation with external confirmation
(external mode, the Day-1 default per D10).
"""
from odoo import models, _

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
        reservation = self.env['beast.budget.reservation'].search([
            ('model_name', '=', self.model_name),
            ('res_id', '=', self.res_id),
            ('state', '=', 'cleared'),
        ], limit=1)
        if not reservation:
            amount = ('amount_total' in record._fields and record.amount_total) or 0.0
            self.env['beast.error.code'].raise_error(
                'BUD-001',
                reason=_('No cleared budget reservation exists for %s '
                         '(full amount required: %s). Partial clearance is '
                         'never permitted.') % (record.display_name, amount),
                required_action=_('Run the funding clearance (ZFUND01) — internal '
                                  'reservation or external confirmation with '
                                  'reference and attestation.'),
                reference=record.display_name)
        # The stage may complete; the reservation reference joins the audit
        # trail through the engine's WF-COMPLETE event reason.
        return reservation
