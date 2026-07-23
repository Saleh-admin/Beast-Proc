# -*- coding: utf-8 -*-
"""Template suggest/confirm (2C.2). The committee-survey scoring layer this
file used to cover was retired (Track C1) — scoring runs solely on the
criteria engine."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestTemplateSuggestConfirm(TransactionCase):
    """2C.2: requester suggests a tender template; buyer confirms it."""

    def _buyer(self):
        return self.env['res.users'].create({
            'name': 'TS Buyer', 'login': 'ts_buyer',
            'email': 'ts_buyer@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_buyer').id])]})

    def test_suggested_template_overrides_pool_then_confirm(self):
        buyer = self._buyer()
        medium = self.env.ref('beast_proc_evaluation.evt_medium')
        pr = self.env['beast.proc.request'].create({
            # HIGH pool would default to PP-TENDER-STD, but the requester suggests EVT-MEDIUM
            'spend_pool_id': self.env.ref('beast_proc_core.spend_pool_high').id,
            'suggested_evaluation_template_id': medium.id})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.sudo().write({'state': 'strategy_approval',
                           'selected_route': 'tender'})
        case.with_user(buyer).action_complete_strategy()
        tender = self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)])
        evaluation = self.env['beast.evaluation'].search(
            [('tender_id', '=', tender.id)])
        # the requester's suggestion won over the pool default
        self.assertEqual(evaluation.applied_template_id, medium)
        # buyer confirms during tendering
        self.assertFalse(evaluation.template_confirmed)
        evaluation.with_user(buyer).action_confirm_template()
        self.assertTrue(evaluation.template_confirmed)
        self.assertEqual(evaluation.template_confirmed_by_id, buyer)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.evaluation'),
            ('res_id', '=', evaluation.id),
            ('action_code', '=', 'EVA-TEMPLATE-CONFIRM')]))
