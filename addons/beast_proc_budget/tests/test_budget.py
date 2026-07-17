# -*- coding: utf-8 -*-
"""Budget clearance & reservation tests (flow 9.3 acceptance criteria).

Covers: full-amount internal clearance with before/after balances;
all-or-nothing (BUD-001, no reservation row on failure); external mode
(default) with attestation (ATT-001 when missing); same 'cleared' outcome
in both modes; duplicate guard; version preservation; release frees
availability.
"""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetClearance(TransactionCase):

    def setUp(self):
        super().setUp()
        self.company = self.env.company
        self.currency = self.company.currency_id
        self.fy = str(fields.Date.today().year)
        self.Param = self.env['ir.config_parameter'].sudo()
        self.Reservation = self.env['beast.budget.reservation']
        self.gl_account = self.env['account.account'].create({
            'code': '999901',
            'name': 'BEAST Budget Test Expense',
            'user_type_id': self.env.ref('account.data_account_type_expenses').id,
            'company_id': self.company.id,
        })
        # distinct target records per test avoid the duplicate guard
        self.rec_a = self.env['res.partner'].create({'name': 'BUD Target A'})
        self.rec_b = self.env['res.partner'].create({'name': 'BUD Target B'})
        self.rec_c = self.env['res.partner'].create({'name': 'BUD Target C'})

    def _make_version(self, code, line_amount=10000.0, activate=True):
        version = self.env['beast.budget.version'].create({
            'code': code,
            'name': 'Budget %s' % code,
            'fiscal_year': self.fy,
            'company_id': self.company.id,
            'line_ids': [(0, 0, {
                'name': 'Line %s' % code,
                'gl_account_id': self.gl_account.id,
                'org_unit_ref': 'OU-EVENTS',
                'amount': line_amount,
            })],
        })
        if activate:
            version.action_activate()
        return version

    def _set_mode(self, mode):
        self.Param.set_param('beast_budget.mode', mode)

    # ------------------------------------------------------------------
    # Internal mode
    # ------------------------------------------------------------------
    def test_internal_clears_full_amount_with_balances(self):
        self._set_mode('internal')
        version = self._make_version('V-INT-1')
        line = version.line_ids
        reservation = self.Reservation.clear_for(
            self.rec_a, 4000.0,
            gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        self.assertEqual(reservation.state, 'cleared')
        self.assertEqual(reservation.kind, 'official')
        self.assertEqual(reservation.budget_line_id, line)
        self.assertEqual(reservation.budget_version_id, version)
        # AC: reservation shows before/after balance and exact confirmer
        self.assertAlmostEqual(reservation.before_balance, 10000.0)
        self.assertAlmostEqual(reservation.after_balance, 6000.0)
        self.assertEqual(reservation.cleared_by_id, self.env.user)
        self.assertTrue(reservation.cleared_at)
        self.assertTrue(reservation.reference.startswith('BRES/'))
        # line availability reduced by the FULL amount
        self.assertAlmostEqual(line.reserved_amount, 4000.0)
        self.assertAlmostEqual(line.available_amount, 6000.0)

    def test_internal_insufficient_raises_bud001_no_partial(self):
        self._set_mode('internal')
        self._make_version('V-INT-2', line_amount=1000.0)
        with self.assertRaises(BeastProcError) as ctx:
            self.Reservation.clear_for(
                self.rec_a, 5000.0,
                gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        self.assertEqual(ctx.exception.beast_code, 'BUD-001')
        # the reason states required vs available
        msg = str(ctx.exception)
        self.assertIn('5000.00', msg)
        self.assertIn('1000.00', msg)
        # NO partial clearance: no reservation row exists for the record
        self.assertFalse(self.Reservation.search([
            ('model_name', '=', self.rec_a._name),
            ('res_id', '=', self.rec_a.id)]))

    def test_internal_no_matching_line_raises_bud001(self):
        self._set_mode('internal')
        self._make_version('V-INT-3')
        with self.assertRaises(BeastProcError) as ctx:
            self.Reservation.clear_for(
                self.rec_a, 100.0,
                gl_account=self.gl_account, org_unit_ref='OU-OTHER')
        self.assertEqual(ctx.exception.beast_code, 'BUD-001')

    def test_line_matches_wildcards_and_key_levels(self):
        version = self._make_version('V-INT-4', activate=False)
        line = version.line_ids
        aa = self.env['account.analytic.account'].create({'name': 'BUD-AA-1'})
        line.analytic_account_ids_level_1 = aa
        # set line value must match; empty levels are wildcards
        self.assertTrue(line.matches(self.gl_account, 'OU-EVENTS', {1: aa}))
        self.assertFalse(line.matches(self.gl_account, 'OU-EVENTS', {1: False}))
        # configured key subset: only level 2 keys the budget → level 1 ignored
        self.Param.set_param('beast_budget.key_levels', '2')
        self.assertTrue(line.matches(self.gl_account, 'OU-EVENTS', {}))
        self.Param.set_param('beast_budget.key_levels', '1,2,3')

    # ------------------------------------------------------------------
    # External mode (Day-1 default, D10)
    # ------------------------------------------------------------------
    def test_external_clears_with_reference_and_attestation(self):
        self._set_mode('external')
        reservation = self.Reservation.clear_for(
            self.rec_b, 4650000.0,
            external_reference='FIN-EMAIL-2026-0142',
            attestation='I attest the full amount is confirmed externally.')
        self.assertEqual(reservation.state, 'cleared')
        self.assertEqual(reservation.kind, 'provisional')
        self.assertFalse(reservation.budget_line_id)
        self.assertEqual(reservation.external_reference, 'FIN-EMAIL-2026-0142')
        confirmation = reservation.external_confirmation_ids
        self.assertEqual(len(confirmation), 1)
        self.assertEqual(confirmation.reference, 'FIN-EMAIL-2026-0142')
        self.assertTrue(confirmation.attestation)
        self.assertEqual(confirmation.confirmed_by_id, self.env.user)

    def test_external_missing_attestation_raises_att001(self):
        self._set_mode('external')
        with self.assertRaises(BeastProcError) as ctx:
            self.Reservation.clear_for(
                self.rec_b, 100.0, external_reference='REF-ONLY')
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        with self.assertRaises(BeastProcError) as ctx:
            self.Reservation.clear_for(
                self.rec_b, 100.0, attestation='Attestation only.')
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertFalse(self.Reservation.search([
            ('model_name', '=', self.rec_b._name),
            ('res_id', '=', self.rec_b.id)]))

    def test_both_modes_same_cleared_outcome(self):
        self._set_mode('internal')
        self._make_version('V-BOTH')
        internal = self.Reservation.clear_for(
            self.rec_a, 500.0,
            gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        self._set_mode('external')
        external = self.Reservation.clear_for(
            self.rec_b, 500.0,
            external_reference='EXT-1', attestation='Attested.')
        # SAME outcome shape: both are cleared reservations
        self.assertEqual(internal.state, 'cleared')
        self.assertEqual(external.state, 'cleared')
        self.assertEqual(internal._name, external._name)

    # ------------------------------------------------------------------
    # Duplicate guard
    # ------------------------------------------------------------------
    def test_duplicate_reservation_raises_bud001(self):
        self._set_mode('external')
        self.Reservation.clear_for(
            self.rec_c, 100.0,
            external_reference='EXT-DUP', attestation='Attested.')
        with self.assertRaises(BeastProcError) as ctx:
            self.Reservation.clear_for(
                self.rec_c, 100.0,
                external_reference='EXT-DUP-2', attestation='Attested again.')
        self.assertEqual(ctx.exception.beast_code, 'BUD-001')

    # ------------------------------------------------------------------
    # Version preservation
    # ------------------------------------------------------------------
    def test_reservation_keeps_original_version_after_new_publish(self):
        self._set_mode('internal')
        v1 = self._make_version('V-KEEP-1')
        reservation = self.Reservation.clear_for(
            self.rec_a, 1000.0,
            gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        self.assertEqual(reservation.budget_version_id, v1)
        v2 = self._make_version('V-KEEP-2')
        self.assertEqual(v1.state, 'superseded')
        self.assertEqual(v2.state, 'active')
        # AC: existing PR retains original budget version
        self.assertEqual(reservation.budget_version_id, v1)

    # ------------------------------------------------------------------
    # Release / reconcile
    # ------------------------------------------------------------------
    def test_release_frees_availability(self):
        self._set_mode('internal')
        version = self._make_version('V-REL')
        line = version.line_ids
        reservation = self.Reservation.clear_for(
            self.rec_a, 2500.0,
            gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        self.assertAlmostEqual(line.available_amount, 7500.0)
        reservation.action_release()
        self.assertEqual(reservation.state, 'released')
        self.assertAlmostEqual(line.available_amount, 10000.0)
        self.assertAlmostEqual(line.reserved_amount, 0.0)

    def test_rank_candidates_and_logged_override(self):
        """Batch 2.3 (F.11/SA.30): transparent score ranking; picking a
        non-recommended line needs a reason and is audited."""
        self._set_mode('internal')
        version = self._make_version('V-RANK')
        wildcard = self.env['beast.budget.line'].create({
            'version_id': version.id, 'name': 'Wildcard fallback',
            'amount': 50000.0})
        ranked = self.env['beast.budget.line'].rank_candidates(
            version, gl_account=self.gl_account,
            org_unit_ref='OU-EVENTS', amount=1000.0)
        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0][0].name, 'Line V-RANK')   # exact beats
        self.assertGreater(ranked[0][1], ranked[1][1])       # wildcard
        # override without a reason → THR-001
        Reservation = self.env['beast.budget.reservation']
        with self.assertRaises(BeastProcError) as cm,                 self.env.cr.savepoint():
            Reservation.with_context(
                beast_budget_override_line_id=wildcard.id).clear_for(
                self.rec_a, 1000.0, gl_account=self.gl_account,
                org_unit_ref='OU-EVENTS')
        self.assertEqual(cm.exception.beast_code, 'THR-001')
        # with a reason → clears on the override line, audited
        reservation = Reservation.with_context(
            beast_budget_override_line_id=wildcard.id,
            beast_budget_override_reason='exact line reserved for opex'
        ).clear_for(self.rec_a, 1000.0, gl_account=self.gl_account,
                    org_unit_ref='OU-EVENTS')
        self.assertEqual(reservation.budget_line_id, wildcard)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.rec_a._name),
            ('res_id', '=', self.rec_a.id),
            ('action_code', '=', 'BUD-LINE-OVERRIDE')]))

    def test_reconcile_provisional_to_real_line(self):
        self._set_mode('external')
        reservation = self.Reservation.clear_for(
            self.rec_a, 3000.0,
            external_reference='EXT-REC', attestation='Attested.')
        version = self._make_version('V-RECON')
        line = version.line_ids
        self.Reservation.reconcile_provisional(reservation, line)
        self.assertEqual(reservation.kind, 'official')
        self.assertEqual(reservation.budget_line_id, line)
        self.assertEqual(reservation.budget_version_id, version)
        self.assertAlmostEqual(reservation.before_balance, 10000.0)
        self.assertAlmostEqual(reservation.after_balance, 7000.0)
        self.assertAlmostEqual(line.available_amount, 7000.0)

    def test_consume_after_po(self):
        self._set_mode('internal')
        version = self._make_version('V-CONS')
        line = version.line_ids
        reservation = self.Reservation.clear_for(
            self.rec_a, 1500.0,
            gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        reservation.action_consume()
        self.assertEqual(reservation.state, 'consumed')
        # consumed budget stays committed (freed only at closure via release)
        self.assertAlmostEqual(line.available_amount, 8500.0)
