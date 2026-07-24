# -*- coding: utf-8 -*-
"""Weighted-score hierarchy (procurement-automation batch 3, req 14):
committee weights are the authoritative technical/commercial split; the
breakdown renders the full drill-down."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestWeightedScoring(TransactionCase):

    def setUp(self):
        super().setUp()
        pr = self.env['beast.proc.request'].create({})
        self.case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].sudo().create({
            'name': 'WS Tender', 'sourcing_case_id': self.case.id})
        self.evaluation = self.env['beast.evaluation'].sudo().create({
            'tender_id': self.tender.id})

    def _committee(self, name, ctype, weight):
        return self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id,
            'name': name, 'committee_type': ctype, 'weight': weight})

    def test_committee_weights_never_override_the_final_ratio(self):
        """R7 (amendment A1): committee weights are internal committee
        structure — the FINAL combined ratio comes from the frozen
        tender value or the policy param, never the committee split."""
        self._committee('Technical Committee', 'Technical', 90)
        self._committee('Commercial Committee', 'Commercial', 10)
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.combined_weights', '60,40')
        self.evaluation.invalidate_cache()
        tech_w, comm_w = self.evaluation._combined_weights()
        self.assertAlmostEqual(tech_w, 60.0)
        self.assertAlmostEqual(comm_w, 40.0)

    def test_policy_default_is_60_40(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.combined_weights', '')
        self.evaluation.invalidate_cache()
        self.assertEqual(self.evaluation._combined_weights(),
                         (60.0, 40.0))

    def test_falls_back_to_param_without_committees(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.combined_weights', '80,20')
        self.evaluation.invalidate_cache()
        tech_w, comm_w = self.evaluation._combined_weights()
        self.assertAlmostEqual(tech_w, 80.0)
        self.assertAlmostEqual(comm_w, 20.0)

    def test_single_kind_committees_do_not_hijack_split(self):
        # only technical committees present → no clean tech+commercial
        # split → the configured combined weighting still applies
        self._committee('Tech A', 'Technical', 50)
        self._committee('Ops', 'Operations', 50)  # classified technical
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.combined_weights', '70,30')
        self.evaluation.invalidate_cache()
        self.assertIsNone(self.evaluation._committee_weight_split())
        self.assertEqual(self.evaluation._combined_weights(), (70.0, 30.0))

    def test_breakdown_placeholder_before_ranking(self):
        self.assertIn('once the ranking is computed',
                      self.evaluation.score_breakdown_html)

    def test_committee_kind_classification(self):
        Ev = self.env['beast.evaluation']
        tech = self._committee('Safety', 'Safety', 100)
        self.assertEqual(Ev._committee_kind(tech), 'technical')
        comm = self._committee('Commercial Panel', 'Commercial', 0)
        self.assertEqual(Ev._committee_kind(comm), 'commercial')

    def test_command_centre_dashboard_renders(self):
        self._committee('Technical Committee', 'Technical', 60)
        self._committee('Commercial Committee', 'Commercial', 40)
        self.evaluation.invalidate_cache()
        html = self.evaluation.dashboard_html
        for token in ('Scoring progress', 'Committees', 'Vendor ranking',
                      'Technical Committee', 'Commercial Committee',
                      'No ranked recommendation yet'):
            self.assertIn(token, html)
