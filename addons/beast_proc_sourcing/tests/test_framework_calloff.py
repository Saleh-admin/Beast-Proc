# -*- coding: utf-8 -*-
"""R3.2 — framework call-off execution: consolidation per framework,
mixed-PR split, contracted-price snapshots, serialized ceiling
consumption, the named coverage exception (MSA spec §4/§5)."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestFrameworkCalloff(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Coverage = self.env['beast.framework.coverage']
        self.Calloff = self.env['beast.framework.calloff']
        Item = self.env['beast.catalogue.item'].sudo()
        self.item_a = Item.create({'name': 'R32 Crew Shift'})
        self.item_b = Item.create({'name': 'R32 Waste Run'})
        self.item_c = Item.create({'name': 'R32 Uncovered Kit'})
        partner = self.env['res.partner'].create({'name': 'R32 Vendor'})
        self.vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        today = fields.Date.context_today(self.Coverage)
        self.coverage = self.Coverage.create({
            'name': 'R32 Cleaning MSA',
            'vendor_profile_id': self.vendor.id,
            'date_from': fields.Date.subtract(today, days=5),
            'date_to': fields.Date.add(today, days=60),
            'ceiling_amount': 5000.0,
            'item_line_ids': [
                (0, 0, {'catalogue_item_id': self.item_a.id,
                        'unit_price': 100.0}),
                (0, 0, {'catalogue_item_id': self.item_b.id,
                        'unit_price': 50.0, 'max_qty': 10.0}),
            ]})
        self.coverage.action_activate()

    def _case_for(self, lines):
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, v) for v in lines]})
        case = self.env['beast.sourcing.case'].create_for_pr(pr)
        case.write({'selected_route': 'framework_calloff'})
        return pr, case

    def test_consolidation_and_split(self):
        """Two covered lines on the SAME framework consolidate into one
        call-off; the uncovered line stays on the normal route."""
        pr, case = self._case_for([
            {'name': 'shifts', 'quantity': 10.0, 'price_estimate': 999.0,
             'catalogue_item_id': self.item_a.id},
            {'name': 'runs', 'quantity': 5.0, 'price_estimate': 999.0,
             'catalogue_item_id': self.item_b.id},
            {'name': 'kit', 'quantity': 1.0, 'price_estimate': 10.0,
             'catalogue_item_id': self.item_c.id},
        ])
        calloffs = case._execute_framework_calloff()
        self.assertEqual(len(calloffs), 1)
        self.assertEqual(len(calloffs.line_ids), 2)
        # commitment from CONTRACT prices, never the 999 estimates
        self.assertEqual(calloffs.total_commitment,
                         10.0 * 100.0 + 5.0 * 50.0)
        self.assertEqual(calloffs.vendor_profile_id, self.vendor)
        covered_pr_lines = calloffs.line_ids.mapped('pr_line_id')
        self.assertNotIn(
            pr.line_ids.filtered(lambda l: l.name == 'kit'),
            covered_pr_lines)

    def test_confirm_consumes_and_overrun_refuses(self):
        pr, case = self._case_for([
            {'name': 'shifts', 'quantity': 40.0, 'price_estimate': 1.0,
             'catalogue_item_id': self.item_a.id}])
        calloff = case._execute_framework_calloff()
        calloff.action_confirm()                       # 4000 of 5000
        self.assertEqual(self.coverage.consumed_amount, 4000.0)
        pr2, case2 = self._case_for([
            {'name': 'more shifts', 'quantity': 20.0,
             'price_estimate': 1.0,
             'catalogue_item_id': self.item_a.id}])
        calloff2 = case2._execute_framework_calloff()
        # resolution refuses at creation time already (2000 > 1000)
        self.assertFalse(calloff2)
        # and a directly-built overrun refuses at confirm (row-locked)
        manual = self.Calloff.create({
            'pr_id': pr2.id, 'coverage_id': self.coverage.id,
            'line_ids': [(0, 0, {
                'pr_line_id': pr2.line_ids[0].id,
                'coverage_item_line_id':
                    self.coverage.item_line_ids[0].id,
                'quantity': 20.0, 'unit_price': 100.0})]})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            manual.action_confirm()
        # cancel returns the headroom
        calloff.action_cancel(reason='test rollback')
        self.assertEqual(self.coverage.consumed_amount, 0.0)

    def test_unresolvable_covered_item_raises_the_named_exception(self):
        """An item WITH coverage rows that no longer resolve creates the
        spec's 'MSA coverage exception' and stays on the normal route."""
        pr, case = self._case_for([
            {'name': 'too many runs', 'quantity': 99.0,   # max_qty 10
             'price_estimate': 1.0,
             'catalogue_item_id': self.item_b.id}])
        before = self.env['beast.exception.register'].search_count([])
        calloffs = case._execute_framework_calloff()
        self.assertFalse(calloffs)
        entries = self.env['beast.exception.register'].search(
            [('res_id', '=', pr.id),
             ('model_name', '=', 'beast.proc.request')],
            order='id desc', limit=1)
        self.assertTrue(entries)
        self.assertIn('MSA coverage exception', entries.description)
        self.assertGreater(
            self.env['beast.exception.register'].search_count([]), before)

    def test_strategy_completion_triggers_execution(self):
        pr, case = self._case_for([
            {'name': 'shifts', 'quantity': 3.0, 'price_estimate': 1.0,
             'catalogue_item_id': self.item_a.id}])
        case.write({'state': 'strategy_approval'})
        case.action_complete_strategy()
        calloff = self.Calloff.search([('pr_id', '=', pr.id)])
        self.assertEqual(len(calloff), 1)
        self.assertEqual(calloff.sourcing_case_id, case)
        self.assertEqual(calloff.total_commitment, 300.0)
