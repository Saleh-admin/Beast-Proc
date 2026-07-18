# -*- coding: utf-8 -*-
"""Spend Pool = hierarchical spend CLASSIFICATION; Procurement Playbook =
strategy resolver (re-engineering batch 1). The pool no longer owns the
route or the tender-execution strategy."""
from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestSpendPool(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Pool = self.env['beast.spend.pool']
        self.Playbook = self.env['beast.procurement.playbook']

    def test_seeded_classification_hierarchy(self):
        low = self.env.ref('beast_proc_core.spend_pool_low')
        cat = self.env.ref('beast_proc_core.spend_cat_transitional')
        dom = self.env.ref('beast_proc_core.spend_domain_transitional')
        self.assertEqual(low.level, 'subcategory')
        self.assertEqual(low.parent_id, cat)
        self.assertEqual(cat.parent_id, dom)
        self.assertFalse(dom.parent_id)
        self.assertIn('General Procurement', low.complete_name)
        self.assertIn('Low Value Procurement', low.complete_name)
        # the pool no longer owns a route or a template
        self.assertNotIn('default_route', self.Pool._fields)
        self.assertNotIn('evaluation_template_code', self.Pool._fields)

    def test_level_consistency_enforced(self):
        dom = self.Pool.create(
            {'code': 'T-DOM', 'name': 'Dom', 'level': 'domain'})
        # a subcategory directly under a domain (skips category) is invalid
        with self.assertRaises(ValidationError):
            self.Pool.create({'code': 'T-SUB', 'name': 'Sub',
                              'level': 'subcategory', 'parent_id': dom.id})
        # a category with no parent is invalid (only a domain may be a root)
        with self.assertRaises(ValidationError):
            self.Pool.create({'code': 'T-CAT', 'name': 'Cat',
                              'level': 'category'})

    def test_no_recursion(self):
        dom = self.Pool.create(
            {'code': 'R-DOM', 'name': 'Dom', 'level': 'domain'})
        cat = self.Pool.create(
            {'code': 'R-CAT', 'name': 'Cat', 'level': 'category',
             'parent_id': dom.id})
        # Odoo's _parent_store raises UserError before the constrain fires;
        # either way the cycle is rejected.
        with self.assertRaises((UserError, ValidationError)):
            dom.parent_id = cat.id
            dom.flush()

    def test_keyword_search(self):
        dom = self.Pool.create({
            'code': 'K-DOM', 'name': 'Audio Domain', 'level': 'domain',
            'keyword_ids': [(0, 0, {'name': 'loudspeaker'})]})
        found = self.Pool.name_search('loudspeaker')
        self.assertIn(dom.id, [r[0] for r in found])

    def test_playbook_carries_strategy_not_route(self):
        pb = self.env.ref('beast_proc_core.playbook_high')
        self.assertEqual(pb.evaluation_template_code, 'EVT-HIGH')
        self.assertTrue(pb.committee_required)
        self.assertIn('scope_of_work', pb.required_doc_type_list())
        # a playbook has NO route field — route stays with the sourcing engine
        self.assertNotIn('default_route', self.Playbook._fields)
        self.assertNotIn('route_is_mandatory', self.Playbook._fields)

    def test_code_unique(self):
        from psycopg2 import IntegrityError
        from odoo.tools import mute_logger
        with self.assertRaises(IntegrityError), mute_logger('odoo.sql_db'):
            with self.env.cr.savepoint():
                self.Pool.create(
                    {'code': 'LOW', 'name': 'dup', 'level': 'domain'})
