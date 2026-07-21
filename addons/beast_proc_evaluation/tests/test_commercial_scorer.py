# -*- coding: utf-8 -*-
"""Batch E2 — the commercial-criteria scorer (policy §3.4.2 C1–C5).

Before E2 the ranking scored commercial as price-only (C1 = 100% of the
commercial component); the seeded C2–C5 contributed nothing. E2 adds a
weighted commercial scorer: C1 (is_price) is auto-scored from the
normalized/true cost, C2.. are committee-scored, each at its own weight.
"""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCommercialScorer(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].sudo().create({'context_type': 'corporate'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'CS Tender', 'sourcing_case_id': case.id})
        self.ev = env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        partner = env['res.partner'].sudo().create({'name': 'CS Vendor'})
        profile = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        profile.sudo().write({'qualification_status': 'qualified'})
        self.inv = env['beast.vendor.invitation'].sudo().create({
            'tender_id': self.tender.id, 'vendor_profile_id': profile.id})

    def _crit(self, name, kind, weight, is_price=False):
        return self.env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': name, 'kind': kind,
            'weight': weight, 'is_price': is_price})

    def test_backward_compat_price_only_when_no_commercial_criteria(self):
        # no commercial criteria configured → legacy price-only commercial
        score = self.ev._commercial_score(self.inv, price=100.0, lowest=80.0)
        self.assertAlmostEqual(score, 80.0, places=2)  # 80/100*100

    def test_c1_price_is_weighted_not_100pct(self):
        # the core E2 fix: C1 price is one weighted criterion (60%), not the
        # whole commercial score; unscored C2 (40%) contributes 0.
        self._crit('C1 Price Competitiveness', 'commercial', 60.0, is_price=True)
        self._crit('C2 Commercial Terms', 'commercial', 40.0)
        score = self.ev._commercial_score(self.inv, price=100.0, lowest=80.0)
        # price ratio 80 * 0.60 + C2 (unscored=0) * 0.40 = 48.0
        self.assertAlmostEqual(score, 48.0, places=2)

    def test_lead_time_criterion_participates(self):
        # lead time as its own weighted commercial criterion (user requirement)
        self._crit('C1 Price', 'commercial', 70.0, is_price=True)
        self._crit('Lead Time', 'commercial', 30.0)
        score = self.ev._commercial_score(self.inv, price=100.0, lowest=100.0)
        # price ratio 100 * 0.70 + lead time (unscored=0) * 0.30 = 70.0
        self.assertAlmostEqual(score, 70.0, places=2)

    def test_is_price_copied_by_apply_template(self):
        tmpl = self.env['beast.evaluation.template'].sudo().create({
            'code': 'CS-TMPL', 'name': 'CS Template',
            'criterion_ids': [
                (0, 0, {'name': 'T1', 'kind': 'technical', 'weight': 100.0}),
                (0, 0, {'name': 'C1 Price', 'kind': 'commercial',
                        'weight': 100.0, 'is_price': True})]})
        self.ev._apply_template(tmpl)
        priced = self.tender.criteria_ids.filtered(
            lambda c: c.kind == 'commercial')
        self.assertTrue(priced)
        self.assertTrue(priced[0].is_price)
