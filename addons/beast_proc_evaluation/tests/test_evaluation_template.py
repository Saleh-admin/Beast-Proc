# -*- coding: utf-8 -*-
"""Evaluation Template config (procurement-automation batch 1)."""
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEvaluationTemplate(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Template = self.env['beast.evaluation.template']

    def test_seeded_templates_and_pool_resolution(self):
        high = self.env.ref('beast_proc_evaluation.evt_high')
        self.assertEqual(high.spend_pool_code, 'HIGH')
        self.assertEqual(len(high.committee_ids), 2)
        self.assertAlmostEqual(sum(high.committee_ids.mapped('weight')), 100.0)
        # technical criteria total 100
        tech = high.criterion_ids.filtered(lambda c: c.kind == 'technical')
        self.assertAlmostEqual(sum(tech.mapped('weight')), 100.0)
        # resolve from the spend pool
        pool = self.env.ref('beast_proc_core.spend_pool_high')
        self.assertEqual(self.Template.resolve_for_pool(pool), high)

    def test_criteria_weights_must_total_100_per_kind(self):
        with self.assertRaises(ValidationError):
            self.Template.create({
                'code': 'EVT-BAD', 'name': 'Bad',
                'criterion_ids': [
                    (0, 0, {'kind': 'technical', 'name': 'A', 'weight': 60}),
                    (0, 0, {'kind': 'technical', 'name': 'B', 'weight': 30}),
                ],
            })

    def test_committee_weights_must_total_100_when_multiple(self):
        with self.assertRaises(ValidationError):
            self.Template.create({
                'code': 'EVT-BAD2', 'name': 'Bad2',
                'committee_ids': [
                    (0, 0, {'name': 'C1', 'weight': 70}),
                    (0, 0, {'name': 'C2', 'weight': 20}),
                ],
            })

    def test_single_committee_needs_no_weight_sum(self):
        tmpl = self.Template.create({
            'code': 'EVT-ONE', 'name': 'One committee',
            'committee_ids': [(0, 0, {'name': 'Sole', 'weight': 100})],
        })
        self.assertEqual(len(tmpl.committee_ids), 1)
