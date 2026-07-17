# -*- coding: utf-8 -*-
"""Spend Pool config spine (procurement-automation batch 1)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestSpendPool(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Pool = self.env['beast.spend.pool']

    def test_seeded_pools_present_and_banded(self):
        low = self.env.ref('beast_proc_core.spend_pool_low')
        high = self.env.ref('beast_proc_core.spend_pool_high')
        self.assertEqual(low.default_route, 'rfq')
        self.assertFalse(low.committee_required)
        self.assertEqual(high.default_route, 'tender')
        self.assertTrue(high.route_is_mandatory)
        self.assertEqual(high.value_to, 0)  # unbounded top band
        self.assertIn('scope_of_work', high.required_doc_type_list())

    def test_suggest_for_picks_tightest_covering_band(self):
        low = self.env.ref('beast_proc_core.spend_pool_low')
        medium = self.env.ref('beast_proc_core.spend_pool_medium')
        high = self.env.ref('beast_proc_core.spend_pool_high')
        self.assertEqual(self.Pool.suggest_for(amount=50000.0), low)
        self.assertEqual(self.Pool.suggest_for(amount=500000.0), medium)
        self.assertEqual(self.Pool.suggest_for(amount=9000000.0), high)

    def test_code_unique(self):
        from psycopg2 import IntegrityError
        from odoo.tools import mute_logger
        with self.assertRaises(IntegrityError), mute_logger('odoo.sql_db'):
            with self.env.cr.savepoint():
                self.Pool.create({'code': 'LOW', 'name': 'dup'})
