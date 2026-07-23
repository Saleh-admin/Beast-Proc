# -*- coding: utf-8 -*-
"""R1.4 — the budget allocation ledger (master handoff §8.2).

PR line → allocations (n) → one reservation each. These tests pin the
model-level invariants; the balancing gate + atomic reservation land in
R1.5, the historic migration in R1.6."""
from psycopg2 import IntegrityError

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetAllocation(TransactionCase):

    def setUp(self):
        super().setUp()
        self.version = self.env['beast.budget.version'].create({
            'code': 'R14CHAR', 'name': 'R14 Allocation FY'})
        self.budget_line = self.env['beast.budget.line'].create({
            'version_id': self.version.id, 'name': 'R14 line'})
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {'name': 'funded need', 'quantity': 1.0,
                                 'price_estimate': 1000.0})]})
        self.pr_line = self.pr.line_ids
        self.Allocation = self.env['beast.budget.allocation']

    def _alloc(self, **overrides):
        vals = {'request_id': self.pr.id,
                'request_line_id': self.pr_line.id,
                'budget_version_id': self.version.id,
                'budget_line_id': self.budget_line.id,
                'amount': 1000.0}
        vals.update(overrides)
        return self.Allocation.create(vals)

    def test_allocation_shape_and_sequence(self):
        alloc = self._alloc()
        self.assertTrue(alloc.reference.startswith('ALLOC/'))
        self.assertEqual(alloc.state, 'draft')
        self.assertEqual(alloc.source, 'intake')

    @mute_logger('odoo.sql_db')
    def test_amount_must_be_positive(self):
        with self.assertRaises(IntegrityError), self.env.cr.savepoint():
            self._alloc(amount=0.0)

    @mute_logger('odoo.sql_db')
    def test_one_reservation_backs_one_allocation(self):
        reservation = self.env['beast.budget.reservation'].create({
            'model_name': self.pr._name, 'res_id': self.pr.id,
            'amount': 1000.0, 'budget_version_id': self.version.id,
            'budget_line_id': self.budget_line.id})
        self._alloc(reservation_id=reservation.id)
        with self.assertRaises(IntegrityError), self.env.cr.savepoint():
            self._alloc(reservation_id=reservation.id)

    def test_consumption_never_exceeds_the_allocation(self):
        alloc = self._alloc()
        alloc.write({'consumed_amount': 600.0, 'released_amount': 400.0})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            alloc.write({'consumed_amount': 700.0})

    def test_line_must_belong_to_the_request(self):
        other = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {'name': 'other', 'quantity': 1.0})]})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._alloc(request_line_id=other.line_ids.id)

    def test_budget_line_must_match_the_version(self):
        other_version = self.env['beast.budget.version'].create({
            'code': 'R14OTH', 'name': 'R14 Other FY'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._alloc(budget_version_id=other_version.id)

    def test_consumed_allocation_is_immutable(self):
        alloc = self._alloc()
        alloc.write({'state': 'consumed', 'consumed_amount': 1000.0})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            alloc.write({'amount': 2000.0})
        alloc.write({'notes': 'lineage note stays writable'})

    def test_ledger_sums(self):
        self._alloc(amount=600.0)
        partial = self._alloc(amount=400.0)
        self.assertEqual(
            self.Allocation.line_allocated(self.pr_line), 1000.0)
        self.assertEqual(
            self.Allocation.request_allocated(self.pr), 1000.0)
        partial.write({'released_amount': 150.0})
        self.assertEqual(
            self.Allocation.line_allocated(self.pr_line), 850.0)
        released = self._alloc(amount=99.0)
        released.write({'state': 'released', 'released_amount': 99.0})
        self.assertEqual(
            self.Allocation.request_allocated(self.pr), 850.0)
