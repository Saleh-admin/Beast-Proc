# -*- coding: utf-8 -*-
"""Batch E2 — requester vendor recommendation captured ON the request.

The recommend-a-vendor permission may be granted three ways (any one opens
it): the buyer's per-PR toggle, the suggested tender template's toggle, or the
global configuration policy. When launched from a PR the recommendation is
recorded on the request — reason + supporting documents — via
``beast.pr.vendor.recommendation``, in addition to the vendor profile."""
import base64

from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestRequesterRecommendation(TransactionCase):

    def setUp(self):
        super().setUp()
        self.icp = self.env['ir.config_parameter'].sudo()
        # global policy OFF — the PR/template toggles are what we exercise
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation', 'False')
        self.pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        self.tmpl = self.env['beast.evaluation.template'].create({
            'code': 'E2-T', 'name': 'E2 Template',
            'allow_requester_recommendation': True,
            'committee_ids': [(0, 0, {
                'name': 'Tech', 'committee_type': 'Technical',
                'weight': 100.0, 'is_approving': True})]})

    def _wizard(self, **vals):
        return self.env['beast.vendor.recommendation.wizard'].create(dict({
            'request_id': self.pr.id,
            'vendor_name': 'Aurora Staging',
            'email': 'hello@aurora-staging.example',
            'justification': 'Reliable on past events.'}, **vals))

    # ------------------------------------------------------------------
    def test_blocked_when_no_gate_open(self):
        # global off, PR off, no suggested template → blocked
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._wizard().action_recommend()

    def test_pr_toggle_opens_gate_and_records_on_pr(self):
        self.pr.allow_requester_recommendation = True
        self.assertTrue(self.pr._requester_recommendation_allowed())
        self._wizard(category='AV').action_recommend()
        rec = self.pr.vendor_recommendation_ids
        self.assertEqual(len(rec), 1)
        self.assertEqual(rec.vendor_name, 'Aurora Staging')
        self.assertEqual(rec.reason, 'Reliable on past events.')
        self.assertEqual(rec.recommended_by_id, self.env.user)
        self.assertTrue(rec.vendor_profile_id)
        self.assertEqual(self.pr.vendor_recommendation_count, 1)

    def test_template_toggle_opens_gate(self):
        # only the suggested tender template grants it
        self.pr.suggested_evaluation_template_id = self.tmpl
        self.assertTrue(self.pr._requester_recommendation_allowed())
        self._wizard().action_recommend()
        self.assertEqual(len(self.pr.vendor_recommendation_ids), 1)

    def test_global_config_still_works(self):
        self.icp.set_param(
            'beast_vendor.allow_requester_recommendation', 'True')
        self.assertTrue(self.pr._requester_recommendation_allowed())
        self._wizard().action_recommend()
        self.assertEqual(len(self.pr.vendor_recommendation_ids), 1)

    def test_documents_are_stored_on_the_request(self):
        self.pr.allow_requester_recommendation = True
        att = self.env['ir.attachment'].create({
            'name': 'quote.pdf',
            'datas': base64.b64encode(b'quote-bytes'),
        })
        self._wizard(attachment_ids=[(6, 0, [att.id])]).action_recommend()
        rec = self.pr.vendor_recommendation_ids
        self.assertIn(att, rec.attachment_ids)
        # re-parented onto the request so it surfaces in the PR attachments
        self.assertEqual(att.res_model, 'beast.proc.request')
        self.assertEqual(att.res_id, self.pr.id)
