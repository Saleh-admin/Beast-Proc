# -*- coding: utf-8 -*-
"""Per-committee surveys + portal-approval gate + stored engagements
(procurement-automation phase 2C.1)."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestCommitteeSurveys(TransactionCase):

    def setUp(self):
        super().setUp()
        self.survey = self.env['survey.survey'].create(
            {'title': 'Vendor technical survey'})
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].sudo().create(
            {'name': 'CS Tender', 'sourcing_case_id': case.id})
        self.evaluation = self.env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        self.committee = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'evaluation_id': self.evaluation.id,
            'name': 'Technical Committee', 'committee_type': 'Technical'})
        self.partner = self.env['res.partner'].create({'name': 'CS Vendor'})
        self.profile = self.env['beast.vendor.profile'].create(
            {'partner_id': self.partner.id})

    def _portal(self, state):
        pv = self.env['portal.vendor'].create(
            {'partner_id': self.partner.id, 'state': state})
        self.profile.portal_vendor_id = pv.id
        return pv

    def test_vendor_survey_gate_requires_portal_approval(self):
        cs = self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': self.survey.id,
            'kind': 'vendor', 'weight': 100})
        # not approved → cannot fill
        self._portal('new')
        self.profile.invalidate_cache(['portal_state'])
        self.assertFalse(cs.can_vendor_fill(self.profile))
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            cs.assert_vendor_can_fill(self.profile)
        # approved on the portal → allowed
        self.profile.portal_vendor_id.state = 'approved'
        self.profile.invalidate_cache(['portal_state'])
        self.assertTrue(cs.can_vendor_fill(self.profile))
        cs.assert_vendor_can_fill(self.profile)

    def test_self_survey_is_not_vendor_fillable(self):
        cs = self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': self.survey.id,
            'kind': 'self', 'weight': 100})
        self._portal('approved')
        self.profile.invalidate_cache(['portal_state'])
        self.assertFalse(cs.can_vendor_fill(self.profile))

    def test_engagement_stored_on_vendor(self):
        eng = self.env['beast.vendor.engagement'].record_engagement(
            self.profile, self.survey, tender=self.tender,
            committee=self.committee, score=82.0)
        self.assertIn(eng, self.profile.engagement_ids)
        self.assertEqual(self.profile.engagement_count, 1)
        # idempotent per (vendor, survey, tender)
        eng2 = self.env['beast.vendor.engagement'].record_engagement(
            self.profile, self.survey, tender=self.tender, score=90.0)
        self.assertEqual(eng2, eng)
        self.assertEqual(self.profile.engagement_count, 1)
        self.assertAlmostEqual(eng.score, 90.0)

    def test_autogen_propagates_template_surveys_to_committee(self):
        # add a vendor survey to the HIGH-pool default template's technical
        # committee (now the policy scorecard PP-TENDER-STD)
        tmpl = self.env.ref('beast_proc_policy_pack.tpl_tender_standard')
        tech = tmpl.committee_ids.filtered(
            lambda c: c.committee_type == 'Technical')[:1]
        self.env['beast.evaluation.template.survey'].create({
            'committee_template_id': tech.id, 'survey_id': self.survey.id,
            'kind': 'vendor', 'weight': 100})
        # run the strategy → tender → evaluation auto-generation
        buyer = self.env['res.users'].create({
            'name': 'CS Buyer', 'login': 'cs_buyer',
            'email': 'cs_buyer@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_buyer').id])]})
        pr = self.env['beast.proc.request'].create(
            {'spend_pool_id':
             self.env.ref('beast_proc_core.spend_pool_high').id})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.sudo().write({'state': 'strategy_approval',
                           'selected_route': 'tender'})
        case.with_user(buyer).action_complete_strategy()
        tender = self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)])
        evaluation = self.env['beast.evaluation'].search(
            [('tender_id', '=', tender.id)])
        live_tech = evaluation.committee_ids.filtered(
            lambda c: c.committee_type == 'Technical')[:1]
        self.assertTrue(live_tech.survey_line_ids)
        self.assertEqual(live_tech.survey_line_ids[0].survey_id, self.survey)
        self.assertEqual(live_tech.survey_line_ids[0].kind, 'vendor')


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
