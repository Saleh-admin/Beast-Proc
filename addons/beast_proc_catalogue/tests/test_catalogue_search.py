# -*- coding: utf-8 -*-
"""Catalogue-driven procurement (procurement-automation batch 5, reqs 4-5):
natural search + synonyms, similar items, and the merge process."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCatalogueSearch(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Item = self.env['beast.catalogue.item']
        self.cat_manager = self.env['res.users'].create({
            'name': 'CS Manager', 'login': 'beast_cs_manager',
            'email': 'beast_cs_manager@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_category_manager').id])]})
        self.requester = self.env['res.users'].create({
            'name': 'CS Requester', 'login': 'beast_cs_requester',
            'email': 'beast_cs_requester@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_requester').id])]})

    def _item(self, name, publish=True, **vals):
        item = self.Item.create(dict({'name': name}, **vals))
        if publish:
            item.sudo().action_publish()
        return item

    def test_search_matches_synonyms_and_tokens(self):
        wall = self._item('Modular LED video wall panel',
                          category='AV', item_type='goods')
        wall.add_synonym('LED wall', source='keyword')
        self._item('Forklift 3T', category='PLANT')
        # natural token search finds the wall via name tokens
        res = self.Item.search_catalogue('LED wall')
        self.assertIn(wall, res)
        self.assertEqual(res[:1], wall)
        # a query that only matches the synonym still finds it
        res2 = self.Item.search_catalogue('video')
        self.assertIn(wall, res2)

    def test_name_search_tokenised(self):
        item = self._item('Crowd control barrier steel')
        item.add_synonym('crowd barriers', source='keyword')
        found = self.Item.name_search('crowd barriers')
        self.assertIn(item.id, [i[0] for i in found])

    def test_find_similar_by_category_and_keywords(self):
        a = self._item('Stage lighting fixture', category='AV')
        b = self._item('Stage lighting controller', category='AV')
        self._item('Water truck', category='LOGISTICS')
        similar = a.find_similar()
        self.assertIn(b, similar)

    def test_merge_retains_wording_as_synonym_no_duplicate(self):
        target = self._item('LED video wall', category='AV')
        before = self.Item.search_count([])
        req = self.env['beast.catalogue.request'].with_user(
            self.requester).create({
                'name': 'Big LED screen',
                'description': 'Large outdoor LED screen for the main stage',
                'justification': 'Main stage build.'})
        req.with_user(self.cat_manager).action_merge(target_item=target)
        self.assertEqual(req.state, 'approved')
        self.assertEqual(req.merged_into_item_id, target)
        # NO new item created
        self.assertEqual(self.Item.search_count([]), before)
        # submitted wording is now a searchable synonym
        self.assertIn('Big LED screen', target.synonym_ids.mapped('name'))
        self.assertIn(target, self.Item.search_catalogue('Big LED screen'))
        # audit
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.catalogue.request'),
            ('res_id', '=', req.id),
            ('action_code', '=', 'CAT-REQUEST-MERGE')]))

    def test_merge_requires_category_manager(self):
        from odoo.addons.beast_proc_core.models.beast_error_code import \
            BeastProcError
        target = self._item('Some item')
        req = self.env['beast.catalogue.request'].with_user(
            self.requester).create({
                'name': 'dup', 'justification': 'x',
                'merge_target_item_id': target.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            req.with_user(self.requester).action_merge()

    def test_approve_carries_classification_to_item(self):
        pool = self.env.ref('beast_proc_core.spend_pool_high')
        req = self.env['beast.catalogue.request'].with_user(
            self.requester).create({
                'name': 'New AV rig', 'justification': 'x',
                'proposed_category': 'AV',
                'context_applicability': 'event',
                'suggested_spend_pool_id': pool.id})
        req.with_user(self.cat_manager).action_approve()
        item = req.created_item_id
        self.assertEqual(item.category, 'AV')
        self.assertEqual(item.context_applicability, 'event')
        self.assertEqual(item.suggested_spend_pool_id, pool)
