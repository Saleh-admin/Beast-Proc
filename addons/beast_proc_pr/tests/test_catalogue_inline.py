# -*- coding: utf-8 -*-
"""Inline catalogue create — the simple requester flow: search wizard,
'create new item' auto-creates a usable provisional item; the Category
Manager reclassifies / adds / marks one-time after the fact."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestCatalogueInline(TransactionCase):

    def setUp(self):
        super().setUp()
        self.cat_manager = self.env['res.users'].create({
            'name': 'IN Manager', 'login': 'beast_in_manager',
            'email': 'beast_in_manager@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_category_manager').id])]})
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'BU-IN'})
        self.line = self.env['beast.proc.request.line'].create({
            'request_id': self.pr.id, 'name': 'Custom LED ribbon', 'quantity': 1})

    def _wizard(self, **vals):
        return self.env['beast.catalogue.search.wizard'].with_context(
            active_id=self.line.id).create(dict({'line_id': self.line.id},
                                                **vals))

    def test_create_new_auto_creates_usable_provisional_and_attaches(self):
        wiz = self._wizard(new_name='Custom LED ribbon 5m',
                           new_description='Flexible 5m LED ribbon',
                           new_category='AV')
        wiz.action_create_new()
        item = self.line.catalogue_item_id
        self.assertTrue(item, 'the new item is attached to the line')
        self.assertEqual(item.item_class, 'provisional')
        self.assertEqual(item.state, 'published')          # usable NOW
        self.assertTrue(item.is_available_for(self.pr.company_id, 'corporate'))
        # submitted wording became a searchable keyword
        self.assertIn('Custom LED ribbon 5m',
                      item.synonym_ids.mapped('name'))
        # a Category-Manager classify task exists
        self.assertTrue(self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id)]))
        # audit
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id),
            ('action_code', '=', 'CAT-PROVISIONAL')]))

    def test_one_time_flag(self):
        wiz = self._wizard(new_name='One-off banner', one_time=True)
        wiz.action_create_new()
        self.assertEqual(self.line.catalogue_item_id.item_class, 'one_time')

    def test_manager_classifies_standard_and_one_time(self):
        item = self.env['beast.catalogue.item'].create_provisional(
            name='Prov item', category='AV')
        self.assertEqual(item.item_class, 'provisional')
        item.with_user(self.cat_manager).action_classify_standard()
        self.assertEqual(item.item_class, 'standard')
        # classify task closed
        self.assertFalse(self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id),
            ('status', 'not in', ('completed', 'cancelled'))]))
        item2 = self.env['beast.catalogue.item'].create_provisional(
            name='Prov two')
        item2.with_user(self.cat_manager).action_mark_one_time()
        self.assertEqual(item2.item_class, 'one_time')

    def test_classify_requires_category_manager(self):
        item = self.env['beast.catalogue.item'].create_provisional(
            name='Prov guard')
        plain = self.env['res.users'].create({
            'name': 'IN Plain', 'login': 'beast_in_plain',
            'email': 'beast_in_plain@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])]})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            item.with_user(plain).action_classify_standard()

    def test_use_selected_attaches_existing(self):
        existing = self.env['beast.catalogue.item'].create(
            {'name': 'Existing tripod', 'state': 'published'})
        wiz = self._wizard(selected_item_id=existing.id)
        wiz.action_use_selected()
        self.assertEqual(self.line.catalogue_item_id, existing)
