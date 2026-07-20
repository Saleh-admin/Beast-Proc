# -*- coding: utf-8 -*-
"""E3 — non-scoring ENGAGEMENT mode.

Engagement surveys and engagement committees capture information rather
than driving the weighted score:

* self/vendor surveys must be weighted (a scoring input); engagement
  surveys may be weightless (weight 0) and are excluded from the score;
* scoring committee weights still total 100, but engagement committees
  (weight 0) are excluded from that discipline and from the weighted
  aggregation.
"""
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEngagementMode(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Template = self.env['beast.evaluation.template']
        self.survey = self.env['survey.survey'].create(
            {'title': 'Engagement survey'})
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].sudo().create(
            {'name': 'ENG Tender', 'sourcing_case_id': case.id})
        self.evaluation = self.env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        self.committee = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'evaluation_id': self.evaluation.id,
            'name': 'Technical Committee', 'committee_type': 'Technical'})

    # ------------------------------------------------------------------
    # Survey-level weight discipline
    # ------------------------------------------------------------------
    def test_engagement_survey_may_be_weightless(self):
        """A live engagement committee survey with weight 0 is valid."""
        cs = self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': self.survey.id,
            'kind': 'engagement', 'weight': 0.0})
        self.assertEqual(cs.weight, 0.0)

    def test_engagement_survey_rejects_negative_weight(self):
        with self.assertRaises(ValidationError):
            self.env['beast.committee.survey'].create({
                'committee_id': self.committee.id,
                'survey_id': self.survey.id,
                'kind': 'engagement', 'weight': -5.0})

    def test_scoring_survey_still_requires_positive_weight(self):
        for kind in ('self', 'vendor'):
            with self.assertRaises(ValidationError), self.env.cr.savepoint():
                self.env['beast.committee.survey'].create({
                    'committee_id': self.committee.id,
                    'survey_id': self.survey.id,
                    'kind': kind, 'weight': 0.0})

    def test_template_engagement_survey_may_be_weightless(self):
        tmpl = self.Template.create({
            'code': 'EVT-ENG', 'name': 'Engagement template',
            'committee_ids': [(0, 0, {'name': 'Sole', 'weight': 100})]})
        ct = tmpl.committee_ids[0]
        line = self.env['beast.evaluation.template.survey'].create({
            'committee_template_id': ct.id, 'survey_id': self.survey.id,
            'kind': 'engagement', 'weight': 0.0})
        self.assertEqual(line.weight, 0.0)

    # ------------------------------------------------------------------
    # Committee-level weight discipline
    # ------------------------------------------------------------------
    def test_scoring_committee_plus_engagement_committee_valid(self):
        """One scoring committee (100) + one engagement committee (0) is a
        valid config — the engagement committee is excluded from the total."""
        tmpl = self.Template.create({
            'code': 'EVT-MIX', 'name': 'Mixed',
            'committee_ids': [
                (0, 0, {'name': 'Scoring', 'weight': 100.0}),
                (0, 0, {'name': 'Engagement', 'weight': 0.0}),
            ]})
        self.assertEqual(len(tmpl.committee_ids), 2)

    def test_two_scoring_committees_plus_engagement_valid(self):
        tmpl = self.Template.create({
            'code': 'EVT-MIX2', 'name': 'Mixed2',
            'committee_ids': [
                (0, 0, {'name': 'Tech', 'weight': 60.0}),
                (0, 0, {'name': 'Comm', 'weight': 40.0}),
                (0, 0, {'name': 'Engagement', 'weight': 0.0}),
            ]})
        scoring = tmpl.committee_ids.filtered(lambda c: c.weight > 0)
        self.assertEqual(len(scoring), 2)

    def test_scoring_committees_still_must_total_100(self):
        with self.assertRaises(ValidationError):
            self.Template.create({
                'code': 'EVT-BADW', 'name': 'BadWeights',
                'committee_ids': [
                    (0, 0, {'name': 'Tech', 'weight': 60.0}),
                    (0, 0, {'name': 'Comm', 'weight': 30.0}),
                    (0, 0, {'name': 'Engagement', 'weight': 0.0}),
                ]})

    # ------------------------------------------------------------------
    # Zero-weight engagement survey is excluded from the committee score
    # ------------------------------------------------------------------
    def test_engagement_survey_excluded_from_committee_score(self):
        scoring = self.env['survey.survey'].create({'title': 'Scoring'})
        self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': scoring.id,
            'kind': 'self', 'weight': 100.0, 'result_score': 80.0})
        self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': self.survey.id,
            'kind': 'engagement', 'weight': 0.0, 'result_score': 10.0})
        self.committee.invalidate_cache()
        # only the scoring survey (80) drives the weighted score; the
        # weightless engagement survey (10) is ignored.
        self.assertAlmostEqual(self.committee.weighted_score, 80.0)

    def test_apply_template_preserves_engagement_zero_weight(self):
        """Auto-generation must NOT coerce a 0-weight engagement survey to
        the 100 scoring default."""
        tmpl = self.Template.create({
            'code': 'EVT-AG', 'name': 'AutoGen',
            'committee_ids': [(0, 0, {'name': 'Sole', 'weight': 100.0})]})
        ct = tmpl.committee_ids[0]
        self.env['beast.evaluation.template.survey'].create({
            'committee_template_id': ct.id, 'survey_id': self.survey.id,
            'kind': 'engagement', 'weight': 0.0})
        self.evaluation.sudo()._apply_template(tmpl, regenerate=True)
        live = self.evaluation.committee_ids.mapped('survey_line_ids').filtered(
            lambda s: s.kind == 'engagement')
        self.assertTrue(live)
        self.assertEqual(live[0].weight, 0.0)
