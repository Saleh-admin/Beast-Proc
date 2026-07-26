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


@tagged('post_install', '-at_install', 'beast_proc')
class TestVendorExcelImport(TestVendorCatalogue):
    """P3.2 (§9.2) — the structured Excel import: staging, full-file
    validation, create/update preview, atomic import, immutable receipt,
    unsafe-file and duplicate-key rejection."""

    def _workbook(self, rows, mutate=None):
        """The CURRENT template with ``rows`` appended (each a dict of
        column key → value), returned as base64 bytes."""
        import base64
        import io
        import openpyxl
        from odoo.addons.beast_proc_vendor.models.vendor_import import (
            TEMPLATE_COLUMNS,
        )
        Batch = self.env['beast.vendor.import.batch']
        book = openpyxl.load_workbook(
            io.BytesIO(Batch.generate_template()))
        sheet = book['Catalogue']
        col_of = {key: i + 1 for i, (key, *_r)
                  in enumerate(TEMPLATE_COLUMNS)}
        target = 3   # row 2 is the example
        for row in rows:
            for key, value in row.items():
                sheet.cell(row=target, column=col_of[key], value=value)
            target += 1
        if mutate:
            mutate(book, sheet, col_of)
        output = io.BytesIO()
        book.save(output)
        return base64.b64encode(output.getvalue())

    def _row(self, key='K-100', **overrides):
        row = {'external_key': key, 'name': 'Imported Rig',
               'uom': 'unit', 'currency': 'EUR', 'unit_price': 55.0,
               'status': 'active'}
        row.update(overrides)
        return row

    def _batch(self, data):
        return self.env['beast.vendor.import.batch'].create({
            'vendor_profile_id': self.profile_a.id,
            'file': data, 'file_name': 'upload.xlsx'})

    def test_happy_path_create_import_receipt_immutable(self):
        batch = self._batch(self._workbook([
            self._row('K-100'),
            self._row('K-101', name='Imported Cabling',
                      country='France', lead_time_days=7,
                      price_from='2026-01-01')]))
        batch.action_parse()
        self.assertEqual(batch.state, 'validated')
        self.assertEqual(batch.create_count, 2)
        self.assertEqual(batch.error_count, 0)
        batch.action_import()
        self.assertEqual(batch.state, 'imported')
        item = self.Item.search([
            ('vendor_profile_id', '=', self.profile_a.id),
            ('external_key', '=', 'K-101')])
        self.assertEqual(item.name, 'Imported Cabling')
        self.assertEqual(item.country_id.code, 'FR')
        price = item.price_ids
        self.assertEqual(price.state, 'submitted')     # frozen at import
        self.assertEqual(price.source, 'excel_import')
        self.assertEqual(price.source_ref, batch.reference)
        self.assertIn('created: 2', batch.receipt)
        # the imported batch (and its receipt) is immutable
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            batch.write({'receipt': 'tampered'})
        # the example row never imports
        self.assertFalse(self.Item.search_count(
            [('external_key', '=like', 'EXAMPLE-%')]))

    def test_update_vs_create_and_atomic_error(self):
        # existing key (A-001 from the base fixture) previews UPDATE
        batch = self._batch(self._workbook([
            self._row('A-001', name='A Rig Kit v2'),
            self._row('K-200', name='')]))       # missing name → error
        batch.action_parse()
        update_row = batch.row_ids.filtered(
            lambda r: r.external_key == 'A-001')
        self.assertEqual(update_row.state, 'update')
        self.assertEqual(update_row.item_id, self.item_a)
        error_row = batch.row_ids.filtered(
            lambda r: r.external_key == 'K-200')
        self.assertEqual(error_row.state, 'error')
        # all-or-nothing: the error blocks the WHOLE import
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            batch.action_import()
        self.assertEqual(self.item_a.name, 'A Rig Kit')   # untouched
        self.assertFalse(self.Item.search_count(
            [('external_key', '=', 'K-200')]))

    def test_duplicate_key_ambiguity_rejected(self):
        batch = self._batch(self._workbook([
            self._row('K-300'), self._row('K-300', name='Twin')]))
        batch.action_parse()
        dupes = batch.row_ids.filtered(
            lambda r: r.external_key == 'K-300')
        self.assertEqual(set(dupes.mapped('state')), {'error'})
        self.assertIn('duplicate-key', dupes[0].message)

    def test_formula_and_schema_rejection(self):
        def inject_formula(book, sheet, col_of):
            sheet.cell(row=3, column=col_of['unit_price'],
                       value='=1+1')
        batch = self._batch(self._workbook(
            [self._row('K-400')], mutate=inject_formula))
        batch.action_parse()
        self.assertEqual(batch.state, 'rejected')
        self.assertIn('Formula', batch.reject_reason)

        def wrong_schema(book, sheet, col_of):
            book['Instructions'].cell(row=1, column=2,
                                      value='OTHER-9')
        batch2 = self._batch(self._workbook(
            [self._row('K-401')], mutate=wrong_schema))
        batch2.action_parse()
        self.assertEqual(batch2.state, 'rejected')
        self.assertIn('schema', batch2.reject_reason)

    def test_cross_vendor_update_impossible(self):
        """A key owned by ANOTHER vendor previews CREATE for this one —
        the batch scope makes a cross-vendor update structurally
        impossible."""
        self.Item.create({
            'vendor_profile_id': self.profile_b.id,
            'external_key': 'B-777', 'name': 'B-only item'})
        batch = self._batch(self._workbook([self._row('B-777')]))
        batch.action_parse()
        row = batch.row_ids
        self.assertEqual(row.state, 'create')
        batch.action_import()
        mine = self.Item.search([
            ('vendor_profile_id', '=', self.profile_a.id),
            ('external_key', '=', 'B-777')])
        theirs = self.Item.search([
            ('vendor_profile_id', '=', self.profile_b.id),
            ('external_key', '=', 'B-777')])
        self.assertTrue(mine)
        self.assertEqual(theirs.name, 'B-only item')   # untouched
