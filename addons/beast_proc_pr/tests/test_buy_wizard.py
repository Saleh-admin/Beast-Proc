# -*- coding: utf-8 -*-
"""R2.4 → §6 rework — Buy Something checkout: orchestration over the
existing PR machinery; never a second engine. The intake itself is
catalogue-FIRST (see test_buy_cart); this file covers the checkout
wizard's step flow, validation and preview."""
from odoo import fields
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestBuyWizard(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Wizard = self.env['beast.buy.wizard']
        Pool = self.env['beast.spend.pool']
        self.dom = Pool.create({
            'code': 'R24-DOM', 'name': 'R24 Domain', 'level': 'domain'})
        self.cat = Pool.create({
            'code': 'R24-CAT', 'name': 'R24 Cat', 'level': 'category',
            'parent_id': self.dom.id})
        self.item = self.env['beast.catalogue.item'].sudo().create({
            'name': 'R24 Item', 'suggested_spend_pool_id': self.cat.id})
        self.tomorrow = fields.Date.add(
            fields.Date.context_today(self.Wizard), days=7)
        self.env['beast.buy.cart.line'].my_cart().unlink()

    def _wizard(self, lines=None, **vals):
        base = {'entry_choice': 'goods',
                'justification': 'R24 business need',
                'need_date': self.tomorrow,
                'line_ids': [(0, 0, v) for v in (lines or [
                    {'catalogue_item_id': self.item.id,
                     'description': 'R24 need',
                     'quantity': 2.0, 'price_estimate': 150.0}])]}
        base.update(vals)
        return self.Wizard.create(base)

    def test_catalogue_flow_creates_classified_draft(self):
        wiz = self._wizard()
        wiz.action_next()          # cart -> supplier
        wiz.action_next()          # supplier -> review (computes preview)
        self.assertEqual(wiz.step, 'review')
        res = wiz.action_create_request()
        pr = self.env['beast.proc.request'].browse(res['res_id'])
        self.assertEqual(pr.state, 'draft')
        self.assertEqual(len(pr.line_ids), 1)
        line = pr.line_ids
        self.assertEqual(line.catalogue_item_id, self.item)
        # the ITEM supplied the classification server-side (R1.2)
        self.assertEqual(line.spend_pool_id, self.cat)
        self.assertEqual(line.quantity, 2.0)
        # the shared justification landed once, on the header
        self.assertEqual(pr.business_justification, 'R24 business need')

    def test_descriptive_flow_flags_cataloguing(self):
        wiz = self._wizard(lines=[{
            'description': 'R24 free-text requirement',
            'spend_pool_id': self.cat.id,
            'quantity': 1.0}])
        wiz.action_next()
        wiz.action_next()
        res = wiz.action_create_request()
        pr = self.env['beast.proc.request'].browse(res['res_id'])
        self.assertTrue(pr.line_ids.needs_cataloguing)
        self.assertIn('cataloguing', wiz.preview_notes)
        # the governed item request carries the REAL justification
        request = pr.line_ids.pending_catalogue_request_id
        self.assertTrue(request)
        self.assertEqual(request.justification, 'R24 business need')

    def test_event_entry_requires_the_event(self):
        wiz = self._wizard(entry_choice='event')
        with self.assertRaises(UserError):
            wiz.action_next()
        event = self.env['beast.event'].create({
            'name': 'R24 Event',
            'date_start': self.tomorrow, 'date_end': self.tomorrow})
        wiz.event_id = event.id
        wiz.action_next()
        wiz.action_next()
        res = wiz.action_create_request()
        pr = self.env['beast.proc.request'].browse(res['res_id'])
        self.assertEqual(pr.context_type, 'event')
        self.assertEqual(pr.event_id, event)

    def test_supplier_context_is_recorded_not_obeyed(self):
        wiz = self._wizard(single_capable=True,
                           supplier_helped_define=True)
        wiz.action_next()
        wiz.action_next()
        # the review warns that the claims are controls, not shortcuts
        self.assertIn('conflict-of-interest', wiz.preview_notes)
        res = wiz.action_create_request()
        pr = self.env['beast.proc.request'].browse(res['res_id'])
        digest = pr.message_ids.filtered(
            lambda m: 'supplier context' in (m.body or ''))
        self.assertTrue(digest)
        self.assertIn('only one supplier', digest[0].body)
        # no sourcing decision was taken by the wizard
        self.assertFalse(pr.sourcing_route)

    def test_review_previews_classification_and_next_steps(self):
        wiz = self._wizard()
        wiz.action_next()
        wiz.action_next()
        self.assertIn('R24', wiz.preview_lines)
        self.assertTrue(wiz.preview_playbook)
