# -*- coding: utf-8 -*-
"""Flow 9.2 wiring: approval stages auto-open matrix-resolved requests
(TESTPLAN T-APR-1 slice)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestApprovalStageWiring(TransactionCase):

    def setUp(self):
        super().setUp()
        self.approver = self.env['res.users'].create({
            'name': 'Wire Approver', 'login': 'beast_wire_appr', 'email': 'beast_wire_appr@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('approvals.group_approval_user').id,
                                  self.env.ref('purchase.group_purchase_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'business_case': 'normal',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': self.approver.id,
        })
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.WIRE', 'name': 'Wire Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted', 'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'business_review', 'name': 'Business Review',
                        'is_approval': True, 'protected': True}),
                (0, 0, {'sequence': 3, 'code': 'approved', 'name': 'Approved'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'Wire Target'})

    def test_entering_approval_stage_opens_request(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        self.assertFalse(instance.approval_request_ids)   # submitted: not an approval stage
        instance.advance(reason='to review')
        self.assertEqual(instance.current_stage_id.code, 'business_review')
        request = instance.approval_request_ids
        self.assertEqual(len(request), 1)
        self.assertEqual(request.beast_stage_code, 'business_review')
        self.assertEqual(request.approver_ids.mapped('user_id'), self.approver)
        # decision drives the transaction forward (engine callback)
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_idempotent_no_duplicate_requests(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        instance._open_stage_approval(instance.current_stage_id)
        self.assertEqual(len(instance.approval_request_ids), 1)

    def test_refusal_returns_to_first_stage(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.WIRE')
        instance.advance()
        request = instance.approval_request_ids
        request.with_user(self.approver).action_refuse()
        self.assertEqual(instance.current_stage_id.code, 'submitted')
