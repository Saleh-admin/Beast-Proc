# -*- coding: utf-8 -*-
"""Approval-deadlock escalation on the PR (user ruling 2026-07-27).

The live-caught impossible state: a requester submits and the matrix
resolves ONLY them as approver — SoD (V2608 §358) drops them and the
request dead-ended with APR-001. The ruling: route the approval to the
super admins AND the Head of Procurement (config-first pools), never
relaxing SoD — the requester stays excluded even when they sit inside
an escalation pool, and the escalated ticket is guardian-flagged.
"""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestPrDeadlockEscalation(TransactionCase):

    def setUp(self):
        super().setUp()
        base_groups = [self.env.ref('base.group_user').id,
                       self.env.ref('approvals.group_approval_user').id,
                       self.env.ref('purchase.group_purchase_user').id,
                       self.env.ref('beast_proc_core.group_beast_user').id]
        self.requester = self.env['res.users'].create({
            'name': 'DLK Requester', 'login': 'beast_dlk_req',
            'email': 'beast_dlk_req@beast.test',
            'groups_id': [(6, 0, base_groups)]})
        self.esc_user = self.env['res.users'].create({
            'name': 'DLK Authority', 'login': 'beast_dlk_auth',
            'email': 'beast_dlk_auth@beast.test',
            'groups_id': [(6, 0, base_groups + [self.env.ref(
                'beast_proc_core.group_role_head_procurement').id])]})
        # escalation pool DELIBERATELY contains the requester too — SoD
        # must still exclude them from the escalated ticket
        self.pool = self.env['res.groups'].create({
            'name': 'DLK PR Escalation Pool',
            'users': [(4, self.esc_user.id), (4, self.requester.id)]})
        self.env['ir.model.data'].create({
            'name': 'dlk_pr_pool', 'module': 'beast_test_dlk_pr',
            'model': 'res.groups', 'res_id': self.pool.id})
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_approvals.deadlock_escalation_groups',
            'beast_test_dlk_pr.dlk_pr_pool')
        # the engine syncs stage codes into beast.proc.request.state, so
        # the fixture stage must be a REAL PR state — park the landscape's
        # own business_review rows so the deadlock row is the only one
        self.env['beast.approval.matrix'].sudo().search(
            [('stage_code', '=', 'business_review')]).write(
            {'active': False})
        # the deadlock: the ONLY matrix authority for the band IS the
        # requester (named-user row)
        self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': self.requester.id,
        })
        self.env['beast.workflow.definition'].create({
            'code': 'TEST.DLKSOD', 'name': 'Deadlock SoD Flow',
            'model_name': 'beast.proc.request',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'business_review',
                        'name': 'Deadlock Business Review',
                        'is_approval': True}),
                (0, 0, {'sequence': 2, 'code': 'approved',
                        'name': 'Approved'}),
            ],
        })
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'requester_id': self.requester.id})

    def test_requester_only_band_escalates_without_relaxing_sod(self):
        # starting the flow enters the approval stage → the bridge opens
        # the request; a dead-end APR-001 would abort right here
        instance = self.env['beast.workflow.instance'].start(
            self.pr, 'TEST.DLKSOD')
        request = self.env['approval.request'].search(
            [('beast_instance_id', '=', instance.id)])
        self.assertEqual(len(request), 1)
        # routed to the pool MINUS the requester — SoD holds inside the
        # escalation too
        approvers = request.approver_ids.mapped('user_id')
        self.assertEqual(approvers, self.esc_user)
        self.assertNotIn(self.requester, approvers)
        # guardian-flagged audit on the PR
        audit = self.env['beast.audit.event'].search([
            ('model_name', '=', 'beast.proc.request'),
            ('res_id', '=', self.pr.id),
            ('action_code', '=', 'APR-DEADLOCK-ESCALATED')])
        self.assertEqual(len(audit), 1)
        self.assertTrue(audit.guardian_flag)
        # the requester still cannot decide the escalated ticket
        with self.assertRaises(Exception):
            request.with_user(self.requester).action_approve()
        # the escalated authority completes the stage and the flow moves
        request.with_user(self.esc_user).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_pool_of_only_the_requester_still_blocks(self):
        """An escalation pool whose only member is the requester is NOT an
        SoD bypass — the hard APR-001 stays."""
        from odoo.addons.beast_proc_core.models.beast_error_code \
            import BeastProcError
        self.pool.write({'users': [(3, self.esc_user.id)]})
        with self.assertRaises(BeastProcError):
            self.env['beast.workflow.instance'].start(
                self.pr, 'TEST.DLKSOD')
