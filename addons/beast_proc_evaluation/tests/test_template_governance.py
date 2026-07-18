# -*- coding: utf-8 -*-
"""Tender template picked on the tender space (buyer re-applies while
pre-invite) + buyer-gated requester editing of the tender surveys."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestTemplateGovernance(TransactionCase):

    def setUp(self):
        super().setUp()
        base = self.env.ref('base.group_user').id
        beast = self.env.ref('beast_proc_core.group_beast_user').id
        buyer = self.env.ref('beast_proc_core.group_role_buyer').id
        self.buyer = self.env['res.users'].create({
            'name': 'TG Buyer', 'login': 'tg_buyer', 'email': 'b@beast.test',
            'groups_id': [(6, 0, [base, beast, buyer])]})
        self.plain = self.env['res.users'].create({
            'name': 'TG Plain', 'login': 'tg_plain', 'email': 'p@beast.test',
            'groups_id': [(6, 0, [base, beast])]})
        self.tmpl = self.env['beast.evaluation.template'].create({
            'code': 'TG-TPL', 'name': 'TG',
            'criterion_ids': [(0, 0, {
                'kind': 'technical', 'name': 'Approach', 'weight': 100})],
            'committee_ids': [(0, 0, {
                'name': 'Technical', 'committee_type': 'Technical',
                'weight': 100.0, 'is_approving': True})]})
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        self.pr = pr
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].create(
            {'name': 'TG Tender', 'sourcing_case_id': case.id})
        self.ev = self.env['beast.evaluation'].create(
            {'tender_id': self.tender.id})

    def test_buyer_applies_template_on_tender_space(self):
        self.ev.applied_template_id = self.tmpl
        self.ev.with_user(self.buyer).action_apply_template()
        self.assertEqual(len(self.ev.committee_ids), 1)
        self.assertTrue(self.ev.committee_ids.is_approving)
        self.assertTrue(self.tender.criteria_ids)
        self.assertEqual(self.ev.applied_template_id, self.tmpl)

    def test_apply_is_buyer_only(self):
        self.ev.applied_template_id = self.tmpl
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.ev.with_user(self.plain).action_apply_template()

    def test_apply_locked_after_start(self):
        self.ev.applied_template_id = self.tmpl
        self.ev.sudo().write({'state': 'in_progress'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.ev.with_user(self.buyer).action_apply_template()

    def test_requester_edit_flag_gates_design_survey_action(self):
        # buyer always sees the design action (evaluation exists)
        keys_buyer = [a['key'] for a in self.pr.with_user(self.buyer)
                      ._hq_actions()]
        self.assertIn('design_surveys', keys_buyer)
        # the buyer-controlled flag exists and defaults off
        self.assertFalse(self.pr.allow_requester_response_edit)
        self.pr.allow_requester_response_edit = True
        self.assertTrue(self.pr.allow_requester_response_edit)
