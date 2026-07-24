# -*- coding: utf-8 -*-
"""R3.1 — per-item MSA coverage: one live resolver, never a stale
checkbox (MSA spec §3; acceptance #5)."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestItemCoverage(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Coverage = self.env['beast.framework.coverage']
        self.item = self.env['beast.catalogue.item'].sudo().create(
            {'name': 'R31 Cleaning Crew Shift'})
        self.vendor = self.env['beast.vendor.profile'].search([], limit=1)
        if not self.vendor:
            partner = self.env['res.partner'].create({'name': 'R31 Vendor'})
            self.vendor = self.env['beast.vendor.profile'].sudo().create(
                {'partner_id': partner.id})
        today = fields.Date.context_today(self.Coverage)
        self.coverage = self.Coverage.create({
            'name': 'R31 Cleaning MSA',
            'vendor_profile_id': self.vendor.id,
            'date_from': fields.Date.subtract(today, days=10),
            'date_to': fields.Date.add(today, days=100),
            'ceiling_amount': 10000.0,
            'item_line_ids': [(0, 0, {
                'catalogue_item_id': self.item.id,
                'unit_price': 100.0,
                'min_qty': 2.0, 'max_qty': 50.0,
                'lead_time_days': 5})],
        })
        self.coverage.action_activate()

    def test_valid_item_resolves_with_contract_terms(self):
        line, reasons = self.Coverage.resolve_item_coverage(
            self.item, qty=10.0)
        self.assertTrue(line)
        self.assertFalse(reasons)
        self.assertEqual(line.unit_price, 100.0)
        # the computed status agrees — no checkbox anywhere
        self.assertTrue(self.item.msa_covered)
        self.assertIn('R31 Cleaning MSA', self.item.msa_coverage_hint)

    def test_quantity_bounds_refuse_with_reasons(self):
        line, reasons = self.Coverage.resolve_item_coverage(
            self.item, qty=1.0)
        self.assertFalse(line)
        self.assertTrue(any('at least' in r for r in reasons))
        line, reasons = self.Coverage.resolve_item_coverage(
            self.item, qty=60.0)
        self.assertFalse(line)
        self.assertTrue(any('caps call-offs' in r for r in reasons))

    def test_headroom_and_expiry_invalidate_live(self):
        # exhaust the ceiling: 60 * 100 = 6000 > 10000 - 5000 remaining
        self.coverage.sudo().write({'consumed_amount': 9500.0})
        line, reasons = self.Coverage.resolve_item_coverage(
            self.item, qty=10.0)   # 1000 > 500 remaining
        self.assertFalse(line)
        self.assertTrue(any('headroom' in r for r in reasons))
        # expiry flips the computed status the moment state changes
        self.coverage.sudo().write({'consumed_amount': 0.0,
                                    'state': 'expired'})
        self.assertFalse(self.item.msa_covered)

    def test_context_applicability(self):
        self.coverage.sudo().context_applicability = 'event'
        event = self.env['beast.event'].create({
            'name': 'R31 Event',
            'date_start': fields.Date.context_today(self.Coverage),
            'date_end': fields.Date.context_today(self.Coverage)})
        line, _reasons = self.Coverage.resolve_item_coverage(
            self.item, qty=10.0, event=event)
        self.assertTrue(line)
        line, reasons = self.Coverage.resolve_item_coverage(
            self.item, qty=10.0, event=self.env['beast.event'])
        self.assertFalse(line)
        self.assertTrue(any('event procurement only' in r
                            for r in reasons))

    def test_uncovered_item_reports_why(self):
        other = self.env['beast.catalogue.item'].sudo().create(
            {'name': 'R31 Uncovered'})
        line, reasons = self.Coverage.resolve_item_coverage(other)
        self.assertFalse(line)
        self.assertTrue(any('no active framework' in r for r in reasons))
        self.assertFalse(other.msa_covered)
