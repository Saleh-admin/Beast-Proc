# -*- coding: utf-8 -*-
"""RFQ Health readiness (procurement-automation batch 8, Priority-1
foundation)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestRfqHealth(TransactionCase):

    def setUp(self):
        super().setUp()
        pr = self.env['beast.proc.request'].create({})
        self.case = self.env['beast.sourcing.case'].create(
            {'pr_id': pr.id, 'min_vendor_threshold': 1})
        self.tender = self.env['beast.tender.event'].sudo().create({
            'name': 'RFQ Health Tender', 'sourcing_case_id': self.case.id})

    def test_health_starts_low_and_reports_gaps(self):
        self.tender.invalidate_cache()
        pct = self.tender.rfq_health_pct
        self.assertLess(pct, 100)
        self.assertIn('RFQ Health', self.tender.rfq_health_html)
        # a known gap is surfaced
        self.assertIn('Response template', self.tender.rfq_health_html)

    def test_health_rises_as_readiness_is_met(self):
        before = self.tender.rfq_health_pct
        # add criteria totalling 100 per kind + a submission deadline
        self.env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': 'Tech', 'kind': 'technical',
            'weight': 100})
        self.env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': 'Price',
            'kind': 'commercial', 'weight': 100})
        self.tender.invalidate_cache()
        self.assertGreater(self.tender.rfq_health_pct, before)
