# -*- coding: utf-8 -*-
"""R2.4 — Buy Something guided intake: orchestration over the existing
PR machinery; never a second engine."""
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

    def _wizard(self, **vals):
        base = {'entry_choice': 'goods', 'description': 'R24 need',
                'need_date': self.tomorrow, 'quantity': 2.0,
                'price_estimate': 150.0}
        base.update(vals)
        return self.Wizard.create(base)

    def test_catalogue_flow_creates_classified_draft(self):
        wiz = self._wizard(catalogue_item_id=self.item.id)
        wiz.action_next()          # need -> supplier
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

    def test_descriptive_flow_flags_cataloguing(self):
        wiz = self._wizard(entry_choice='new_item',
                           spend_pool_id=self.cat.id)
        wiz.action_next()
        wiz.action_next()
        res = wiz.action_create_request()
        pr = self.env['beast.proc.request'].browse(res['res_id'])
        self.assertTrue(pr.line_ids.needs_cataloguing)
        self.assertIn('cataloguing', wiz.preview_notes)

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
        wiz = self._wizard(catalogue_item_id=self.item.id,
                           single_capable=True,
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
        wiz = self._wizard(catalogue_item_id=self.item.id)
        wiz._onchange_item()
        wiz.action_next()
        wiz.action_next()
        self.assertIn('R24 Domain', wiz.preview_pool)
        self.assertTrue(wiz.preview_playbook)
