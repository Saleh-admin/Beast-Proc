# -*- coding: utf-8 -*-
"""Catalogue-first line entry (re-engineering batch 4): the requester supplies
only transaction-specific info per selected catalogue item; the catalogue is
authoritative for the rest. Per-line required date falls back to the header."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCatalogueLine(TransactionCase):

    def test_transaction_fields_and_effective_date(self):
        item = self.env['beast.catalogue.item'].create_provisional(
            name='B4 Test Item', origin='batch4-test')
        header_need = fields.Date.context_today(self.env.user) \
            + timedelta(days=20)
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'need_date': header_need,
            'line_ids': [(0, 0, {
                'catalogue_item_id': item.id, 'name': item.name,
                'quantity': 1.0, 'delivery_location': 'Main Stage'})],
        })
        line = pr.line_ids
        self.assertEqual(line.delivery_location, 'Main Stage')
        # inline-provisional item is immediately usable (published)
        self.assertEqual(item.state, 'published')
        self.assertFalse(line.needs_cataloguing)
        # per-line required date falls back to the header need-by date...
        self.assertEqual(line.effective_need_date(), header_need)
        # ...and overrides it when set
        line.line_need_date = header_need + timedelta(days=5)
        self.assertEqual(line.effective_need_date(),
                         header_need + timedelta(days=5))

    def test_catalogue_onchange_inherits_authoritative_fields(self):
        uom = self.env.ref('uom.product_uom_unit')
        item = self.env['beast.catalogue.item'].create({
            'name': 'B4 Onchange Item', 'uom_id': uom.id, 'state': 'published'})
        pr = self.env['beast.proc.request'].create({'context_type': 'corporate'})
        line = self.env['beast.proc.request.line'].new({
            'request_id': pr.id, 'catalogue_item_id': item.id})
        line._onchange_catalogue_item_id()
        # name + uom come from the catalogue (authoritative)
        self.assertEqual(line.name, 'B4 Onchange Item')
        self.assertEqual(line.uom_id, uom)
