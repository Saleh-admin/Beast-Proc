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

    def test_r1_top_domain_and_selectable(self):
        """R1.1: every node resolves its L1 anchor; requester
        selectability defaults on and is a plain config flag."""
        dom = self.Pool.create(
            {'code': 'R1-DOM', 'name': 'R1 Domain', 'level': 'domain'})
        cat = self.Pool.create(
            {'code': 'R1-CAT', 'name': 'R1 Category', 'level': 'category',
             'parent_id': dom.id})
        sub = self.Pool.create(
            {'code': 'R1-SUB', 'name': 'R1 Sub', 'level': 'subcategory',
             'parent_id': cat.id})
        self.assertEqual(sub.top_domain(), dom)
        self.assertEqual(cat.top_domain(), dom)
        self.assertEqual(dom.top_domain(), dom)
        self.assertTrue(sub.selectable)
        cat.selectable = False   # grouping-only node — plain config
        self.assertFalse(cat.selectable)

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
        # default competitive scorecard repointed to the policy-compliant
        # PP-TENDER-STD (Batch E2 follow-up); the playbook still carries a
        # STRATEGY template code, not a route.
        self.assertEqual(pb.evaluation_template_code, 'PP-TENDER-STD')
        self.assertTrue(pb.committee_required)
        self.assertIn('scope_of_work', pb.required_doc_type_list())
        # a playbook has NO route field — route stays with the sourcing engine
        self.assertNotIn('default_route', self.Playbook._fields)
        self.assertNotIn('route_is_mandatory', self.Playbook._fields)

    def test_mdlbeast_taxonomy_seeded(self):
        """The approved 15-domain MDLBEAST taxonomy is seeded and well-formed."""
        domains = self.Pool.search([('level', '=', 'domain'),
                                    ('code', '=like', 'D%')])
        self.assertEqual(len(domains), 15)
        # spot-check a full chain: Event Production > Audio > PA & line-array
        pa = self.env.ref('beast_proc_core.sp_d01_c1_s1')
        self.assertEqual(pa.level, 'subcategory')
        self.assertEqual(pa.parent_id.name, 'Staging & Rigging')
        self.assertEqual(pa.parent_id.parent_id.code, 'D01')
        self.assertIn('Event Production', pa.complete_name)
        # domains carry a UNSPSC reference; a catalogue item may classify to
        # a subcategory node
        d01 = self.env.ref('beast_proc_core.sp_d01')
        self.assertTrue(d01.unspsc_segment)
        # every category sits under a domain, every subcategory under a category
        cats = self.Pool.search([('level', '=', 'category'),
                                 ('code', '=like', 'D%')])
        self.assertTrue(all(c.parent_id.level == 'domain' for c in cats))
        subs = self.Pool.search([('level', '=', 'subcategory'),
                                 ('code', '=like', 'D%')])
        self.assertTrue(subs)
        self.assertTrue(all(s.parent_id.level == 'category' for s in subs))

    def test_code_unique(self):
        from psycopg2 import IntegrityError
        from odoo.tools import mute_logger
        with self.assertRaises(IntegrityError), mute_logger('odoo.sql_db'):
            with self.env.cr.savepoint():
                self.Pool.create(
                    {'code': 'LOW', 'name': 'dup', 'level': 'domain'})
