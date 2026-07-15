# -*- coding: utf-8 -*-
"""Flow 9.3 wiring: the budget_check stage cannot complete without a cleared
reservation (all-or-nothing, both modes → same gate)."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetStageWiring(TransactionCase):

    def setUp(self):
        super().setUp()
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.BUDWIRE', 'name': 'Budget Wire Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'budget_check', 'name': 'Budget Check',
                        'protected': True}),
                (0, 0, {'sequence': 2, 'code': 'approved', 'name': 'Approved'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'Budget Wire Target'})

    def test_advance_blocked_without_clearance(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.BUDWIRE')
        self.assertEqual(instance.current_stage_id.code, 'budget_check')
        with self.assertRaises(BeastProcError) as cm:
            instance.advance(reason='try to skip funding')
        self.assertEqual(cm.exception.beast_code, 'BUD-001')
        self.assertEqual(instance.current_stage_id.code, 'budget_check')  # unmoved

    def test_advance_passes_with_external_clearance(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.BUDWIRE')
        # external mode is the Day-1 default (D10)
        self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='ERP-REF-77', attestation='Confirmed against FY26 budget')
        instance.advance(reason='funded')
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_released_reservation_does_not_satisfy_gate(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.BUDWIRE')
        reservation = self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='ERP-REF-78', attestation='Confirmed')
        reservation.action_release()
        with self.assertRaises(BeastProcError):
            instance.advance(reason='funding was released')
