# -*- coding: utf-8 -*-
"""P3.1/P3.3 (§9.1/§9.3) — the complete vendor catalogue: per-vendor
isolation, suggestion-only mapping under category governance, and
versioned immutable prices that never touch product cost."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)


@tagged('post_install', '-at_install', 'beast_proc')
class TestVendorCatalogue(TransactionCase):

    def _vendor(self, name, login):
        env = self.env
        user = env['res.users'].create({
            'name': name, 'login': login,
            'email': '%s@vendor.test' % login,
            'groups_id': [(6, 0, [env.ref('base.group_portal').id])]})
        partner = user.partner_id
        partner.write({'vat': '3%s' % str(abs(hash(login)))[:14]})
        profile = env['beast.vendor.profile'].sudo().create({
            'partner_id': partner.id,
            'qualification_status': 'qualified'})
        return user, profile

    def setUp(self):
        super().setUp()
        self.user_a, self.profile_a = self._vendor(
            'Cat Vendor A', 'cat_vendor_a')
        self.user_b, self.profile_b = self._vendor(
            'Cat Vendor B', 'cat_vendor_b')
        self.Item = self.env['beast.vendor.catalogue.item']
        self.item_a = self.Item.create({
            'vendor_profile_id': self.profile_a.id,
            'external_key': 'A-001', 'name': 'A Rig Kit',
            'uom_name': 'kit'})

    def test_isolation_vendor_sees_only_own(self):
        item_b = self.Item.create({
            'vendor_profile_id': self.profile_b.id,
            'external_key': 'B-001', 'name': 'B Cabling'})
        visible_a = self.Item.with_user(self.user_a).search([])
        self.assertIn(self.item_a, visible_a)
        self.assertNotIn(item_b, visible_a)
        visible_b = self.Item.with_user(self.user_b).search([])
        self.assertIn(item_b, visible_b)
        self.assertNotIn(self.item_a, visible_b)

    def test_stable_key_unique_per_vendor(self):
        from psycopg2 import IntegrityError
        from odoo.tools import mute_logger
        # the SAME key on ANOTHER vendor is fine (isolation)
        self.Item.create({
            'vendor_profile_id': self.profile_b.id,
            'external_key': 'A-001', 'name': 'B item, same key'})
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError), \
                    self.env.cr.savepoint():
                self.Item.create({
                    'vendor_profile_id': self.profile_a.id,
                    'external_key': 'A-001', 'name': 'duplicate'})

    def test_price_versions_freeze_and_supersede(self):
        Price = self.env['beast.vendor.item.price']
        price = Price.create({
            'item_id': self.item_a.id, 'unit_price': 100.0,
            'date_from': fields.Date.today()})
        price.write({'unit_price': 120.0})    # draft stays editable
        price.action_submit()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            price.write({'unit_price': 90.0})
        # correction without a reason refuses
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            price.supersede({'unit_price': 90.0}, '')
        replacement = price.supersede(
            {'unit_price': 90.0}, 'negotiated discount')
        self.assertEqual(price.state, 'superseded')
        self.assertEqual(price.superseded_by_id, replacement)
        self.assertEqual(replacement.source, 'correction')
        self.assertEqual(replacement.correction_reason,
                         'negotiated discount')
        replacement.action_submit()
        self.assertEqual(self.item_a.current_price_id, replacement)
        # §9.3: the vendor price NEVER touches product cost — no product
        # linkage exists on the vendor item at all
        self.assertNotIn('product_id', self.Item._fields)

    def test_mapping_is_category_governance(self):
        internal = self.env['beast.catalogue.item'].sudo().create(
            {'name': 'Internal Rig Kit'})
        plain = self.env['res.users'].create({
            'name': 'Cat Plain', 'login': 'cat_plain',
            'email': 'cat_plain@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])]})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.item_a.with_user(plain).action_map_to_internal(internal)
        manager = self.env['res.users'].create({
            'name': 'Cat CM', 'login': 'cat_cm',
            'email': 'cat_cm@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_category_manager').id])]})
        self.item_a.with_user(manager).action_map_to_internal(internal)
        self.assertEqual(self.item_a.mapped_item_id, internal)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.item_a._name),
            ('res_id', '=', self.item_a.id),
            ('action_code', '=', 'VND-CAT-MAP')]))
