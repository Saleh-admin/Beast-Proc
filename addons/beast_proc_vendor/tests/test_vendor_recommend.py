# -*- coding: utf-8 -*-
"""Config-gated requester vendor recommendation."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestVendorRecommend(TransactionCase):

    def setUp(self):
        super().setUp()
        self.icp = self.env['ir.config_parameter'].sudo()

    def _wizard(self, **vals):
        return self.env['beast.vendor.recommendation.wizard'].create(dict({
            'vendor_name': 'Acme Staging Co',
            'email': 'sales@acme-staging.example',
            'justification': 'Strong local staging vendor.'}, **vals))

    def test_blocked_when_disabled(self):
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation', 'False')
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._wizard().action_recommend()

    def test_recommend_creates_considered_vendor(self):
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation', 'True')
        action = self._wizard(category='AV').action_recommend()
        profile = self.env['beast.vendor.profile'].browse(action['res_id'])
        self.assertTrue(profile.is_requester_recommended)
        self.assertEqual(profile.recommended_by_id, self.env.user)
        # considered only: unqualified + portal invited (state 'new')
        self.assertEqual(profile.qualification_status, 'unqualified')
        self.assertTrue(profile.portal_vendor_id)
        self.assertEqual(profile.portal_vendor_id.state, 'new')
        self.assertEqual(profile.categories, 'AV')
        # audited
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.vendor.profile'),
            ('res_id', '=', profile.id),
            ('action_code', '=', 'VEN-RECOMMEND')]))

    def test_context_specific_gating_overrides_global(self):
        # global disabled, but the event context is explicitly enabled
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation', 'False')
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation_event', 'True')
        action = self._wizard(context_type='event').action_recommend()
        self.assertTrue(action['res_id'])
        # corporate has no context-specific policy → falls back to global (off)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._wizard(context_type='corporate').action_recommend()

    def test_reuses_existing_partner_and_profile(self):
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation', 'True')
        a = self._wizard().action_recommend()
        b = self._wizard().action_recommend()
        self.assertEqual(a['res_id'], b['res_id'])   # same profile, no dup
