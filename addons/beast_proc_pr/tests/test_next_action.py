# -*- coding: utf-8 -*-
"""Contextual next-action (re-engineering batch 7): the generic Advance Stage
is replaced by state-driven business actions that validate preconditions,
gate on authorisation and explain why they are blocked."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestNextAction(TransactionCase):

    def setUp(self):
        super().setUp()
        self.wf = self.env.ref('beast_proc_pr.workflow_beast_pr')
        base = self.env.ref('base.group_user').id
        beast = self.env.ref('beast_proc_core.group_beast_user').id
        buyer = self.env.ref('beast_proc_core.group_role_buyer').id
        self.buyer = self.env['res.users'].create({
            'name': 'NA Buyer', 'login': 'na_buyer', 'email': 'nb@beast.test',
            'groups_id': [(6, 0, [base, beast, buyer])]})
        self.plain = self.env['res.users'].create({
            'name': 'NA Plain', 'login': 'na_plain', 'email': 'np@beast.test',
            'groups_id': [(6, 0, [base, beast])]})

    def _pr_at(self, stage_code):
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        inst = self.env['beast.workflow.instance'].create({
            'workflow_id': self.wf.id, 'model_name': pr._name,
            'res_id': pr.id})
        inst._enter_stage(self.wf.get_stage(stage_code))
        return pr

    def test_draft_next_action_is_submit(self):
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        self.assertEqual(pr.next_action_code, 'submit')

    def test_submitted_handoff_authorized_vs_blocked(self):
        pr = self._pr_at('submitted')
        pr_b = pr.with_user(self.buyer)
        self.assertEqual(pr_b.next_action_code, 'start_business_review')
        self.assertTrue(pr_b.next_action_ready)
        self.assertFalse(pr_b.next_action_block_reason)
        # a non-buyer sees the action but it is blocked, with a reason
        pr_p = pr.with_user(self.plain)
        self.assertFalse(pr_p.next_action_ready)
        self.assertTrue(pr_p.next_action_block_reason)
        # dispatching when not ready raises rather than transitioning
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            pr_p.action_do_next()

    def test_sourcing_action_is_informational(self):
        pr = self._pr_at('sourcing')
        self.assertEqual(pr.next_action_code, 'work_sourcing')
        self.assertFalse(pr.next_action_ready)
        self.assertTrue(pr.next_action_block_reason)
