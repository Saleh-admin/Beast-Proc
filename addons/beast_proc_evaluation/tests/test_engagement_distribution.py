# -*- coding: utf-8 -*-
"""Committee-survey native-score feedback.

Track E6 removed the vendor-facing engagement-survey DISTRIBUTION from the
bid path (``action_distribute_engagement`` and the portal fill page): a
vendor's qualitative input is now captured via the operational-addendum
questions on the cost sheet, not vendor-fill surveys. What remains valid — and
is exercised here — is the generic survey-line score feedback used by the
committee ``self``-scoring surveys: a completed native response's scoring
percentage is read back onto the committee survey line.
"""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEngagementDistribution(TransactionCase):

    def setUp(self):
        super().setUp()
        self.survey = self.env['survey.survey'].create(
            {'title': 'Committee survey', 'scoring_success_min': 60.0})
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
            'kind': 'self', 'weight': 100.0})

    def test_record_result_reads_native_score(self):
        ui = self.env['survey.user_input'].sudo().create(
            {'survey_id': self.survey.id})
        ui.write({'state': 'done'})
        self.line.record_result(ui)
        self.assertEqual(self.line.result_score, ui.scoring_percentage)
