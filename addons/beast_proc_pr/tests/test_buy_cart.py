# -*- coding: utf-8 -*-
"""Catalogue-first Buy Something (corrective handoff §6 / §9.4 — B6).

Proves through the underlying records (the rendered-UI half of §9.4 is
the arch assertions + live validation): Buy Something opens the
catalogue FIRST; multiple existing items enter the persistent cart; the
"can't find item" path adds first-class free-text lines (spend pool
mandatory per unmatched line, catalogue item optional — NO forced
product creation); both line types coexist; the shared justification is
entered once; the created PR preserves every line and classification.
"""
from odoo import fields
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestBuySomethingCatalogueFirst(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.Cart = env['beast.buy.cart.line']
        self.Wizard = env['beast.buy.wizard']
        self.pool = env['beast.spend.pool'].create({
            'code': 'BUY-DOM', 'name': 'Buy Domain', 'level': 'domain'})
        self.cat = env['beast.spend.pool'].create({
            'code': 'BUY-CAT', 'name': 'Buy Category',
            'level': 'category', 'parent_id': self.pool.id})
        self.sub = env['beast.spend.pool'].create({
            'code': 'BUY-SUB', 'name': 'Buy Subcategory',
            'level': 'subcategory', 'parent_id': self.cat.id})
        self.item_a = env['beast.catalogue.item'].create({
            'name': 'Buy Item A', 'state': 'published',
            'suggested_spend_pool_id': self.sub.id})
        self.item_b = env['beast.catalogue.item'].create({
            'name': 'Buy Item B', 'state': 'published',
            'suggested_spend_pool_id': self.sub.id})
        self.Cart.my_cart().unlink()   # test isolation

    def test_buy_something_opens_catalogue_first(self):
        """§6.1: the Buy Something entry point IS the browsable
        catalogue — kanban cards with Add to Cart + the persistent cart
        banner — not a dropdown form."""
        action = self.env.ref('beast_proc_pr.action_beast_buy_wizard')
        self.assertEqual(action.res_model, 'beast.catalogue.item')
        self.assertIn('kanban', action.view_mode)
        arch = self.env['beast.catalogue.item'].with_context(
        ).fields_view_get(
            view_id=self.env.ref(
                'beast_proc_pr.view_beast_catalogue_item_buy_kanban').id,
            view_type='kanban')['arch']
        self.assertIn('action_add_to_buy_cart', arch)
        self.assertIn('banner_route', arch)
        search_arch = self.env['beast.catalogue.item'].fields_view_get(
            view_id=self.env.ref(
                'beast_proc_pr.view_beast_catalogue_item_buy_search').id,
            view_type='search')['arch']
        self.assertIn('searchpanel', search_arch)

    def test_add_unclassified_item_to_cart(self):
        """An item WITHOUT a suggested spend pool still enters the cart
        (live finding: `.id` on the False pool crashed Add to Cart) —
        the classification is derived or demanded at checkout/PR level."""
        loose = self.env['beast.catalogue.item'].create({
            'name': 'Unclassified Item', 'state': 'published'})
        loose.action_add_to_buy_cart()
        line = self.Cart.my_cart().filtered(
            lambda l: l.catalogue_item_id == loose)
        self.assertEqual(line.quantity, 1.0)
        self.assertFalse(line.spend_pool_id)

    def test_multi_item_cart_and_mixed_checkout(self):
        """§9.4 items 2-8: multiple items enter the cart; free-text lines
        join them; the PR preserves everything."""
        # 2. multiple existing items enter the cart (Add to Cart twice
        #    on A → quantity accumulates)
        self.item_a.action_add_to_buy_cart()
        self.item_a.action_add_to_buy_cart()
        self.item_b.action_add_to_buy_cart()
        cart = self.Cart.my_cart()
        self.assertEqual(len(cart), 2)
        self.assertAlmostEqual(self.item_a.buy_cart_qty, 2.0)
        # the checkout wizard loads the PERSISTENT cart
        wizard = self.Wizard.create(
            self.Wizard.default_get(list(self.Wizard.fields_get())))
        self.assertEqual(len(wizard.line_ids), 2)
        # 3-5. "can't find item": free-text lines are first-class —
        #    catalogue item OPTIONAL, spend pool MANDATORY per line
        wizard.write({
            'justification': 'Stage build needs rigging and crew.',
            'need_date': fields.Date.context_today(wizard),
            'line_ids': [
                (0, 0, {'description': 'Custom stage rigging',
                        'spend_pool_id': self.sub.id,
                        'quantity': 3.0, 'price_estimate': 800.0}),
                (0, 0, {'description': 'Unclassified thing',
                        'quantity': 1.0}),
            ]})
        with self.assertRaises(UserError) as cm:
            wizard.action_next()
        self.assertIn('spend classification', str(cm.exception))
        bad = wizard.line_ids.filtered(
            lambda l: l.description == 'Unclassified thing')
        bad.spend_pool_id = self.sub
        # 7. shared justification is entered ONCE (already on the header)
        wizard.action_next()               # cart → supplier
        wizard.action_next()               # supplier → review
        self.assertIn('to catalogue', wizard.preview_lines)
        result = wizard.action_create_request()
        pr = self.env['beast.proc.request'].browse(result['res_id'])
        # 8. every line and classification preserved; both types coexist
        self.assertEqual(len(pr.line_ids), 4)
        catalogued = pr.line_ids.filtered('catalogue_item_id')
        free = pr.line_ids - catalogued
        self.assertEqual(catalogued.mapped('catalogue_item_id'),
                         self.item_a | self.item_b)
        self.assertEqual(len(free), 2)
        self.assertTrue(all(l.needs_cataloguing for l in free))
        self.assertTrue(all(l.spend_pool_id == self.sub for l in free))
        # NO forced product creation (§6.2) — the free lines carry no item
        self.assertFalse(free.mapped('catalogue_item_id'))
        # ... but each opened its GOVERNED item request with the REAL
        # justification, routed via the pool
        requests = free.mapped('pending_catalogue_request_id')
        self.assertEqual(len(requests), 2)
        for req in requests:
            self.assertEqual(req.justification,
                             'Stage build needs rigging and crew.')
            self.assertEqual(req.suggested_spend_pool_id, self.sub)
        # the shared justification landed ONCE on the header
        self.assertEqual(pr.business_justification,
                         'Stage build needs rigging and crew.')
        # the cart was consumed
        self.assertFalse(self.Cart.my_cart())
        # §4.6 default: the PR is NOT blocked by the pending requests
        qty_a = catalogued.filtered(
            lambda l: l.catalogue_item_id == self.item_a)
        self.assertAlmostEqual(qty_a.quantity, 2.0)

    def test_requester_creates_request_without_accounting_acls(self):
        """Regression (user-caught): a plain requester creating a PR hit
        an AccessError on account.account.type — _compute_is_capex now
        resolves the EFFECTIVE GL (config-derived), so its asset/expense
        classification must read as config (sudo), never demand
        accounting ACLs from the requester."""
        env = self.env
        expense = env.ref('account.data_account_type_expenses').id
        gl = env['account.account'].sudo().create({
            'code': 'REQ62X', 'name': 'Requester Domain GL',
            'user_type_id': expense, 'company_id': env.company.id})
        self.pool.sudo().write({'default_gl_account_id': gl.id})
        requester = env['res.users'].create({
            'name': 'Plain Requester', 'login': 'buy_plain_requester',
            'email': 'buy_plain_requester@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('beast_proc_core.group_beast_user').id])]})
        pr = env['beast.proc.request'].with_user(requester).create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {
                'name': 'requester line', 'quantity': 1.0,
                'price_estimate': 100.0,
                'spend_pool_id': self.sub.id})]})
        line = pr.with_user(requester).line_ids
        # the compute chain resolves the inherited GL without demanding
        # accounting ACLs from the requester
        self.assertFalse(line.is_capex)
        self.assertEqual(line.effective_line_gl(), gl)

    def test_checkout_requires_cart_and_shared_context(self):
        wizard = self.Wizard.create(
            self.Wizard.default_get(list(self.Wizard.fields_get())))
        with self.assertRaises(UserError) as cm:
            wizard.action_next()
        message = str(cm.exception)
        self.assertIn('at least one item', message)
        self.assertIn('justification', message)
