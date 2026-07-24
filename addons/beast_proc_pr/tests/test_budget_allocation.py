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


@tagged('post_install', '-at_install', 'beast_proc')
class TestAllocationReservation(TestBudgetAllocation):
    """R1.5 — atomic/idempotent reservation + the balancing gate."""

    def setUp(self):
        super().setUp()
        self.budget_line.write({'amount': 1000.0})

    def test_reserve_is_atomic_and_idempotent(self):
        alloc = self._alloc(amount=600.0)
        alloc.action_reserve()
        self.assertEqual(alloc.state, 'reserved')
        self.assertEqual(alloc.reservation_id.state, 'cleared')
        self.assertEqual(alloc.reservation_id.amount, 600.0)
        reservation = alloc.reservation_id
        alloc.action_reserve()          # idempotent — nothing changes
        self.assertEqual(alloc.reservation_id, reservation)
        self.assertEqual(self.budget_line.available_amount, 400.0)

    def test_parallel_overdraft_is_impossible(self):
        """The race the handoff §8.2 forbids: two allocations that each
        fit alone but not together — the second reservation must fail
        against the committed balance (the FOR UPDATE row lock serializes
        genuinely parallel transactions onto this same arithmetic)."""
        first = self._alloc(amount=600.0)
        second = self._alloc(amount=600.0)
        first.action_reserve()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            second.action_reserve()
        self.assertEqual(second.state, 'draft')
        self.assertEqual(self.budget_line.available_amount, 400.0)

    def test_release_returns_the_funds(self):
        alloc = self._alloc(amount=600.0)
        alloc.action_reserve()
        self.assertEqual(self.budget_line.available_amount, 400.0)
        alloc.action_release(reason='quantity reduced')
        self.assertEqual(alloc.state, 'released')
        self.assertEqual(alloc.released_amount, 600.0)
        self.assertEqual(self.budget_line.available_amount, 1000.0)

    def test_balancing_gate(self):
        # line subtotal = 1000 (qty 1 × estimate 1000)
        pr = self.pr
        # no allocations → legacy path, gate silent
        pr._assert_allocations_balanced()
        # partial funding → unbalanced line
        self._alloc(amount=400.0)
        with self.assertRaises(BeastProcError) as err, \
                self.env.cr.savepoint():
            pr._assert_allocations_balanced()
        self.assertIn('unbalanced', str(err.exception))
        # exact funding across TWO allocations → balanced
        self._alloc(amount=600.0)
        pr._assert_allocations_balanced()

    def test_unlined_intake_allocation_blocks(self):
        alloc = self._alloc(amount=1000.0)
        alloc.write({'request_line_id': False})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.pr._assert_allocations_balanced()
        # a migrated legacy allocation is exempt (historic reservations
        # were PR-level)
        alloc.write({'source': 'migration'})
        self.pr._assert_allocations_balanced()


@tagged('post_install', '-at_install', 'beast_proc')
class TestLegacyMigration(TestBudgetAllocation):
    """R1.6 — one historic reservation → one migration allocation;
    deterministic-only classification backfill (decision D3)."""

    def _legacy_reservation(self, state='cleared', with_line=True):
        vals = {'model_name': self.pr._name, 'res_id': self.pr.id,
                'amount': 1000.0, 'state': state}
        if with_line:
            vals.update({'budget_version_id': self.version.id,
                         'budget_line_id': self.budget_line.id})
        return self.env['beast.budget.reservation'].create(vals)

    def test_migration_is_one_to_one_and_idempotent(self):
        reservation = self._legacy_reservation()
        migrated = self.Allocation._migrate_legacy_reservations()
        mine = migrated.filtered(
            lambda a: a.reservation_id == reservation)
        self.assertEqual(len(mine), 1)
        self.assertEqual(mine.source, 'migration')
        self.assertEqual(mine.state, 'reserved')
        self.assertEqual(mine.amount, 1000.0)
        self.assertFalse(mine.request_line_id)   # legacy = PR-level
        # idempotent: the second run creates nothing for this reservation
        again = self.Allocation._migrate_legacy_reservations()
        self.assertFalse(again.filtered(
            lambda a: a.reservation_id == reservation))
        # and the migrated ledger passes the balancing gate (legacy shape)
        self.pr._assert_allocations_balanced()

    def test_consumed_reservation_migrates_consumed(self):
        reservation = self._legacy_reservation(state='consumed')
        migrated = self.Allocation._migrate_legacy_reservations()
        mine = migrated.filtered(
            lambda a: a.reservation_id == reservation)
        self.assertEqual(mine.state, 'consumed')
        self.assertEqual(mine.consumed_amount, 1000.0)

    def test_lineless_and_inactive_reservations_stay_legacy(self):
        external = self._legacy_reservation(with_line=False)
        released = self._legacy_reservation()
        released.write({'state': 'released'})
        migrated = self.Allocation._migrate_legacy_reservations()
        self.assertFalse(migrated.filtered(
            lambda a: a.reservation_id in (external | released)))

    def test_classification_backfill_is_deterministic_only(self):
        pool = self.env.ref('beast_proc_core.spend_pool_high')
        item = self.env['beast.catalogue.item'].sudo().create({
            'name': 'R16 Item', 'suggested_spend_pool_id': pool.id})
        catalogued = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {'name': 'catalogued', 'quantity': 1.0})]})
        # bypass the R1.2 server-side supply to simulate a legacy line
        self.env.cr.execute(
            'UPDATE beast_proc_request_line SET catalogue_item_id = %s '
            'WHERE id = %s', (item.id, catalogued.line_ids.id))
        catalogued.line_ids.invalidate_cache()
        described = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {'name': 'described', 'quantity': 1.0})]})
        backfilled, review = self.env[
            'beast.proc.request.line']._backfill_line_classification()
        self.assertIn(catalogued.line_ids, backfilled)
        self.assertEqual(catalogued.line_ids.spend_pool_id, pool)
        self.assertIn(described.line_ids, review)   # never guessed
        self.assertFalse(described.line_ids.spend_pool_id)


@tagged('post_install', '-at_install', 'beast_proc')
class TestAllocationFollowsReservation(TestBudgetAllocation):
    """R1.7 — the ledger follows the existing reservation lifecycle:
    PO consumption consumes the allocation; a release returns reserved
    funds but NEVER un-consumes spend history."""

    def setUp(self):
        super().setUp()
        self.budget_line.write({'amount': 5000.0})

    def test_consume_flows_to_the_allocation(self):
        alloc = self._alloc(amount=1000.0)
        alloc.action_reserve()
        alloc.reservation_id.action_consume()
        self.assertEqual(alloc.state, 'consumed')
        self.assertEqual(alloc.consumed_amount, 1000.0)

    def test_release_frees_reserved_but_keeps_consumed_history(self):
        reserved = self._alloc(amount=1000.0)
        reserved.action_reserve()
        reserved.reservation_id.action_release()
        self.assertEqual(reserved.state, 'released')
        self.assertEqual(reserved.released_amount, 1000.0)
        spent = self._alloc(amount=800.0)
        spent.action_reserve()
        spent.reservation_id.action_consume()
        # closure-time availability release: ledger history stays consumed
        spent.reservation_id.action_release()
        self.assertEqual(spent.state, 'consumed')
        self.assertEqual(spent.consumed_amount, 800.0)
