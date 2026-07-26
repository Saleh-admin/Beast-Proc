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

    def test_coverage_hint_reads_categories_field(self):
        """Regression (user-caught): beast.framework.coverage carries
        COMMA-SEPARATED ``categories`` — the review step crashed with
        AttributeError('category') once coverage rows existed."""
        partner = self.env['res.partner'].create({'name': 'Cov Vendor'})
        profile = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id, 'qualification_status': 'qualified'})
        today = fields.Date.context_today(self.Wizard)
        self.env['beast.framework.coverage'].create({
            'name': 'R24 Frame', 'vendor_profile_id': profile.id,
            'date_from': today, 'date_to': fields.Date.add(today, days=90),
            'categories': 'CLEAN, R24CAT'})
        self.item.sudo().write({'category': 'R24CAT'})
        wiz = self._wizard()
        wiz.action_next()
        wiz.action_next()          # crashed before the fix
        self.assertIn('framework agreement', wiz.preview_coverage or '')

    def test_multi_supplier_recommendations_and_add_vendor_request(self):
        """User ask 2026-07-26: SEVERAL supplier recommendations at
        intake; an unknown one (name + info only) becomes an add-vendor
        request routed to the procurement team."""
        partner = self.env['res.partner'].create({'name': 'Known Vendor'})
        known = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id, 'qualification_status': 'qualified'})
        wiz = self._wizard(supplier_rec_ids=[
            (0, 0, {'vendor_profile_id': known.id,
                    'note': 'did last year well'}),
            (0, 0, {'vendor_name': 'Brand New Rigging LLC',
                    'contact_name': 'Sara', 'email': 'sara@bnr.example',
                    'note': 'local, fast mobilization'}),
        ])
        # a nameless free-text row blocks with a clear message
        bad = self._wizard(supplier_rec_ids=[(0, 0, {'note': 'no name'})])
        bad.action_next()          # cart -> supplier
        with self.assertRaises(UserError):
            bad.action_next()      # supplier -> review validates rows
        wiz.action_next()
        wiz.action_next()
        res = wiz.action_create_request()
        pr = self.env['beast.proc.request'].browse(res['res_id'])
        # both recommendations recorded ON the request (buyer's surface)
        recs = self.env['beast.pr.vendor.recommendation'].search(
            [('request_id', '=', pr.id)])
        self.assertEqual(len(recs), 2)
        by_name = {r.vendor_name: r for r in recs}
        self.assertIn(known.display_name, by_name,
                      'keys=%r wiz_rows=%r' % (
                          list(by_name),
                          [(r.vendor_profile_id.id, r.vendor_name)
                           for r in wiz.supplier_rec_ids]))
        self.assertEqual(by_name[known.display_name].vendor_profile_id,
                         known)
        self.assertFalse(
            by_name['Brand New Rigging LLC'].vendor_profile_id)
        # the UNKNOWN one routed the add-vendor task to Procurement —
        # and no vendor master data was created by the requester
        task = self.env['beast.task'].sudo().search([
            ('name', 'like', 'Brand New Rigging LLC')], limit=1)
        self.assertTrue(task)
        self.assertIn('sara@bnr.example', task.description)
        self.assertIn(pr.reference, task.description)
        self.assertFalse(self.env['beast.vendor.profile'].sudo().search(
            [('partner_id.name', '=', 'Brand New Rigging LLC')]))
        # digest on the PR names both, flagging the new one
        digest = pr.message_ids.filtered(
            lambda m: 'supplier context' in (m.body or ''))
        self.assertTrue(digest)
        self.assertIn('Brand New Rigging LLC', digest[0].body)
        self.assertIn('NEW', digest[0].body)
