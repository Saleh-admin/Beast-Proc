# -*- coding: utf-8 -*-
"""Automatic evaluation generation from the route (procurement-automation
batch 2, ticket req 1)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestAutoEvaluation(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base = [ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id]
        self.buyer = self.env['res.users'].create({
            'name': 'AE Buyer', 'login': 'ae_buyer',
            'email': 'ae_buyer@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_buyer').id])]})
        # reviewers in the roles the EVT-HIGH committees reference
        self.tech_rev = self.env['res.users'].create({
            'name': 'AE Tech Rev', 'login': 'ae_tech_rev',
            'email': 'ae_tech_rev@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_technical_evaluator').id])]})
        self.com_rev = self.env['res.users'].create({
            'name': 'AE Com Rev', 'login': 'ae_com_rev',
            'email': 'ae_com_rev@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_commercial_evaluator').id])]})
        self.high_pool = ref('beast_proc_core.spend_pool_high')

    def _case(self, route='tender', pool=None):
        pr = self.env['beast.proc.request'].create({
            'spend_pool_id': (pool or self.high_pool).id if pool is not False
            else False})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.sudo().write({'state': 'strategy_approval',
                           'selected_route': route})
        return pr, case

    def test_competitive_strategy_generates_full_evaluation(self):
        pr, case = self._case(route='tender')
        case.with_user(self.buyer).action_complete_strategy()
        tender = self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)])
        self.assertEqual(len(tender), 1)
        evaluation = self.env['beast.evaluation'].search(
            [('tender_id', '=', tender.id)])
        self.assertEqual(len(evaluation), 1)
        # template resolved from the HIGH pool → EVT-HIGH (2 committees)
        self.assertEqual(len(evaluation.committee_ids), 2)
        types = evaluation.committee_ids.mapped('committee_type')
        self.assertIn('Technical', types)
        self.assertIn('Commercial', types)
        self.assertAlmostEqual(
            sum(evaluation.committee_ids.mapped('weight')), 100.0)
        # lead committee = the Technical one
        self.assertEqual(evaluation.committee_id.committee_type, 'Technical')
        # reviewers assigned from the role groups; first = chair
        tech = evaluation.committee_ids.filtered(
            lambda c: c.committee_type == 'Technical')
        self.assertIn(self.tech_rev, tech.member_ids.mapped('user_id'))
        self.assertTrue(tech.member_ids.filtered(
            lambda m: m.role == 'chair'))
        # survey propagated onto the tender + criteria copied from template
        self.assertEqual(tender.template_id.code, 'RT-STANDARD')
        self.assertTrue(tender.criteria_ids)
        tech_crit = tender.criteria_ids.filtered(
            lambda c: c.kind == 'technical')
        self.assertAlmostEqual(sum(tech_crit.mapped('weight')), 100.0)
        # audited
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', case._name), ('res_id', '=', case.id),
            ('action_code', '=', 'SRC-EVAL-AUTOGEN')]))

    def test_idempotent_no_second_evaluation(self):
        pr, case = self._case(route='rfp')
        case.with_user(self.buyer).action_complete_strategy()
        tender = self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)])
        # re-run the autogen directly — must not create a second evaluation
        case._autogenerate_evaluation()
        self.assertEqual(self.env['beast.evaluation'].search_count(
            [('tender_id', '=', tender.id)]), 1)

    def test_non_competitive_route_generates_nothing(self):
        pr, case = self._case(route='direct_low')
        case.with_user(self.buyer).action_complete_strategy()
        self.assertFalse(self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)]))
        self.assertFalse(self.env['beast.evaluation'].search(
            [('tender_id.sourcing_case_id', '=', case.id)]))
