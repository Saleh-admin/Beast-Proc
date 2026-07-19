# -*- coding: utf-8 -*-
"""Tender-route stage discipline (ticket §9.4–§9.11 entry/exit chain).

Competitive routes (rfq/rfp/tender) gate the PR spine on the tender
sub-transaction's real milestones; approving a competitive strategy spawns
the draft tender + the Tender Administrator's task automatically. Direct
routes stay ungated hand-offs.
"""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestTenderRouteGates(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base_groups = [ref('base.group_user').id,
                       ref('beast_proc_core.group_beast_user').id]
        self.buyer = self.env['res.users'].create({
            'name': 'Gate Buyer', 'login': 'beast_gate_buyer',
            'email': 'beast_gate_buyer@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_buyer').id])],
        })
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.TNDGATE', 'name': 'Tender Gate Flow',
            'model_name': 'beast.proc.request',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'sourcing',
                        'name': 'Sourcing'}),
                (0, 0, {'sequence': 2, 'code': 'tendering',
                        'name': 'Tendering'}),
                (0, 0, {'sequence': 3, 'code': 'evaluation',
                        'name': 'Evaluation'}),
                (0, 0, {'sequence': 4, 'code': 'contracted',
                        'name': 'Contracted'}),
            ],
        })

    def _pr_with_instance(self):
        pr = self.env['beast.proc.request'].create({})
        pr.beast_start_workflow('TEST.TNDGATE')
        instance = self.env['beast.workflow.instance'].search(
            [('model_name', '=', pr._name), ('res_id', '=', pr.id)],
            limit=1)
        # intake hook created the case on entering 'sourcing'
        case = self.env['beast.sourcing.case'].search(
            [('pr_id', '=', pr.id)], limit=1)
        self.assertTrue(case)
        return pr, instance, case

    def test_sourcing_exit_requires_approved_strategy(self):
        pr, instance, case = self._pr_with_instance()
        with self.assertRaises(BeastProcError) as cm, \
                self.env.cr.savepoint():
            instance.advance(reason='test: no strategy yet')
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        case.sudo().write({'state': 'completed',
                           'selected_route': 'direct_low'})
        instance.advance(reason='test: strategy approved')
        self.assertEqual(pr.state, 'tendering')
        # direct route: tendering/evaluation stay ungated hand-offs
        instance.advance(reason='test: direct route passes tendering')
        instance.advance(reason='test: direct route passes evaluation')
        self.assertEqual(pr.state, 'contracted')

    def test_close_submissions_auto_advances_to_evaluation(self):
        """Phase 2B: closing submissions completes Tendering, so the PR
        auto-advances to Evaluation with no manual 'Advance Stage'."""
        pr, instance, case = self._pr_with_instance()
        case.sudo().write({'state': 'completed', 'selected_route': 'tender'})
        instance.advance(reason='test: to tendering')
        self.assertEqual(pr.state, 'tendering')
        tender = self.env['beast.tender.event'].sudo().create({
            'name': 'AA Tender', 'sourcing_case_id': case.id,
            'submission_deadline': fields.Datetime.now()
            - timedelta(hours=1)})   # deadline passed → close needs no role
        tender.sudo().write({'state': 'released'})
        tender.action_close_submissions()
        self.assertEqual(tender.state, 'submission_closed')
        self.assertEqual(pr.state, 'evaluation')   # auto-advanced

    # ---- Bidding stage (split confirmed 2026-07-19) ------------------------
    def _bidding_workflow(self):
        return self.env['beast.workflow.definition'].create({
            'code': 'TEST.BIDGATE', 'name': 'Bidding Gate Flow',
            'model_name': 'beast.proc.request',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'sourcing',
                        'name': 'Sourcing'}),
                (0, 0, {'sequence': 2, 'code': 'tendering',
                        'name': 'Tendering'}),
                (0, 0, {'sequence': 3, 'code': 'bidding', 'name': 'Bidding'}),
                (0, 0, {'sequence': 4, 'code': 'evaluation',
                        'name': 'Evaluation'}),
                (0, 0, {'sequence': 5, 'code': 'contracted',
                        'name': 'Contracted'}),
            ],
        })

    def _bidding_pr_at_tendering(self):
        self._bidding_workflow()
        pr = self.env['beast.proc.request'].create({})
        pr.beast_start_workflow('TEST.BIDGATE')
        instance = self.env['beast.workflow.instance'].search(
            [('model_name', '=', pr._name), ('res_id', '=', pr.id)], limit=1)
        case = self.env['beast.sourcing.case'].search(
            [('pr_id', '=', pr.id)], limit=1)
        case.sudo().write({'state': 'completed', 'selected_route': 'tender'})
        instance.advance(reason='test: to tendering')
        self.assertEqual(pr.state, 'tendering')
        return pr, instance, case

    def test_bidding_gate_release_opens_then_close_proceeds(self):
        pr, instance, case = self._bidding_pr_at_tendering()
        tender = self.env['beast.tender.event'].sudo().create({
            'name': 'BID Tender', 'sourcing_case_id': case.id})
        # Tendering exits into Bidding only when the tender is RELEASED
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            instance.advance(reason='test: tender not released')
        tender.write({'state': 'released'})
        instance.advance(reason='test: released -> bidding')
        self.assertEqual(pr.state, 'bidding')
        # Bidding exits only when the buyer closes bidding
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            instance.advance(reason='test: still bidding')
        tender.write({'state': 'submission_closed'})
        instance.advance(reason='test: closed -> evaluation')
        self.assertEqual(pr.state, 'evaluation')

    def test_close_submissions_auto_advances_from_bidding(self):
        pr, instance, case = self._bidding_pr_at_tendering()
        tender = self.env['beast.tender.event'].sudo().create({
            'name': 'BID Tender 2', 'sourcing_case_id': case.id,
            'submission_deadline': fields.Datetime.now()
            - timedelta(hours=1)})
        tender.sudo().write({'state': 'released'})
        instance.advance(reason='test: released -> bidding')
        self.assertEqual(pr.state, 'bidding')
        tender.action_close_submissions()
        self.assertEqual(tender.state, 'submission_closed')
        self.assertEqual(pr.state, 'evaluation')   # auto-advanced from bidding

    def test_competitive_route_gates_tendering_and_evaluation(self):
        pr, instance, case = self._pr_with_instance()
        case.sudo().write({'state': 'completed',
                           'selected_route': 'tender'})
        instance.advance(reason='test: to tendering')
        # no tender event at all → blocked
        with self.assertRaises(BeastProcError) as cm, \
                self.env.cr.savepoint():
            instance.advance(reason='test: no tender event')
        self.assertEqual(cm.exception.beast_code, 'TND-001')
        tender = self.env['beast.tender.event'].sudo().create({
            'name': 'Gate Tender', 'sourcing_case_id': case.id})
        # tender exists but submissions not closed → still blocked
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            instance.advance(reason='test: submissions open')
        tender.write({'state': 'submission_closed'})
        instance.advance(reason='test: submissions closed')
        self.assertEqual(pr.state, 'evaluation')
        # evaluation stage: no evaluation record → blocked
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            instance.advance(reason='test: no evaluation')
        evaluation = self.env['beast.evaluation'].sudo().create({
            'tender_id': tender.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            instance.advance(reason='test: evaluation not completed')
        evaluation.write({'state': 'completed'})
        # committee (when appointed) must be CLOSED too
        committee = self.env['beast.committee'].sudo().create({
            'tender_id': tender.id})
        evaluation.write({'committee_id': committee.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            instance.advance(reason='test: committee open')
        committee.sudo().write({'state': 'closed'})
        instance.advance(reason='test: evaluation + committee closed')
        self.assertEqual(pr.state, 'contracted')

    def test_competitive_strategy_spawns_tender_and_task(self):
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.sudo().write({'state': 'strategy_approval',
                           'selected_route': 'tender'})
        case.with_user(self.buyer).action_complete_strategy()
        tender = self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)])
        self.assertEqual(len(tender), 1)
        self.assertEqual(tender.state, 'draft')
        self.assertIn(pr.reference or case.reference, tender.name)
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.tender.event'),
            ('res_id', '=', tender.id)])
        self.assertTrue(task)
        self.assertEqual(
            task[0].role_group_id,
            self.env.ref('beast_proc_core.group_role_tender_admin'))
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', case._name), ('res_id', '=', case.id),
            ('action_code', '=', 'SRC-TENDER-SPAWN')])
        self.assertTrue(audit)

    def test_direct_strategy_spawns_nothing_and_existing_tender_reused(self):
        # direct route: no tender chain
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.sudo().write({'state': 'strategy_approval',
                           'selected_route': 'direct_low'})
        case.with_user(self.buyer).action_complete_strategy()
        self.assertFalse(self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)]))
        # competitive route with a PRE-EXISTING live tender: no duplicate
        pr2 = self.env['beast.proc.request'].create({})
        case2 = self.env['beast.sourcing.case'].create({'pr_id': pr2.id})
        case2.sudo().write({'state': 'strategy_approval',
                            'selected_route': 'rfq'})
        self.env['beast.tender.event'].sudo().create({
            'name': 'Pre-existing', 'sourcing_case_id': case2.id})
        case2.with_user(self.buyer).action_complete_strategy()
        self.assertEqual(self.env['beast.tender.event'].search_count(
            [('sourcing_case_id', '=', case2.id)]), 1)