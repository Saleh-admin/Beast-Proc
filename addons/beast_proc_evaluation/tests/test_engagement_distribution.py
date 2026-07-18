# -*- coding: utf-8 -*-
"""Engagement-survey distribution (re-engineering): the buyer issues the
per-committee engagement surveys to invited, APPROVED vendors; each gets a
native survey response to fill through the portal; unapproved vendors are
skipped; the native score feeds back onto the survey line."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEngagementDistribution(TransactionCase):

    def setUp(self):
        super().setUp()
        self.survey = self.env['survey.survey'].create(
            {'title': 'Engagement survey', 'scoring_success_min': 60.0})
        pr = self.env['beast.proc.request'].create({'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].sudo().create(
            {'name': 'ED Tender', 'sourcing_case_id': case.id})
        self.ev = self.env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        self.committee = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'evaluation_id': self.ev.id,
            'name': 'Technical', 'committee_type': 'Technical'})
        self.line = self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': self.survey.id,
            'kind': 'engagement', 'weight': 100.0})
        self.profile = self._vendor('ED Vendor', 'approved')
        self.inv = self.env['beast.vendor.invitation'].sudo().create(
            {'tender_id': self.tender.id,
             'vendor_profile_id': self.profile.id})
        self.inv.sudo().write({'state': 'invited'})   # released

    def _vendor(self, name, portal_state):
        partner = self.env['res.partner'].create({'name': name})
        profile = self.env['beast.vendor.profile'].create({
            'partner_id': partner.id, 'qualification_status': 'qualified',
            'restriction': 'none'})
        pv = self.env['portal.vendor'].create(
            {'partner_id': partner.id, 'state': portal_state})
        profile.portal_vendor_id = pv.id
        profile.invalidate_cache(['portal_state'])
        return profile

    def test_distribute_issues_to_approved_vendor(self):
        self.tender.sudo().action_distribute_engagement()
        eng = self.env['beast.vendor.engagement'].search([
            ('tender_id', '=', self.tender.id),
            ('vendor_profile_id', '=', self.profile.id)])
        self.assertEqual(len(eng), 1)
        self.assertEqual(eng.survey_id, self.survey)
        self.assertTrue(eng.user_input_id)      # a native response to fill

    def test_distribute_skips_unapproved_vendor(self):
        prof2 = self._vendor('ED Vendor 2', 'pending')
        inv2 = self.env['beast.vendor.invitation'].sudo().create(
            {'tender_id': self.tender.id, 'vendor_profile_id': prof2.id})
        inv2.sudo().write({'state': 'invited'})
        self.tender.sudo().action_distribute_engagement()
        eng2 = self.env['beast.vendor.engagement'].search([
            ('tender_id', '=', self.tender.id),
            ('vendor_profile_id', '=', prof2.id)])
        self.assertFalse(eng2)                   # not portal-approved → skipped

    def test_record_result_reads_native_score(self):
        ui = self.env['survey.user_input'].sudo().create(
            {'survey_id': self.survey.id})
        ui.write({'state': 'done'})
        self.line.record_result(ui)
        self.assertEqual(self.line.result_score, ui.scoring_percentage)
