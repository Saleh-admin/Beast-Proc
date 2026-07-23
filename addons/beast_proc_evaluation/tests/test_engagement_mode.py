# -*- coding: utf-8 -*-
"""E3 — non-scoring ENGAGEMENT committee mode.

Engagement committees (weight 0) capture information rather than driving
the weighted score: scoring committee weights still total 100, but
engagement committees are excluded from that discipline and from the
weighted aggregation. (The survey-level weight discipline this file also
covered was retired with the committee-survey scoring layer — Track C1.)
"""
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEngagementMode(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Template = self.env['beast.evaluation.template']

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
