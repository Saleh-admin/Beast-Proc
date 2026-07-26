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


class TestBudgetBase(TransactionCase):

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


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetClearance(TestBudgetBase):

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
        # GL-PRIMARY (default): budgets are keyed by GL — an analytic account
        # on the line does NOT gate the match (AAs record actuals). A GL match
        # holds regardless of the given analytic value.
        self.assertTrue(line.matches(self.gl_account, 'OU-EVENTS', {1: aa}))
        self.assertTrue(line.matches(self.gl_account, 'OU-EVENTS', {1: False}))
        # a different GL never matches (GL is the gate)
        other_gl = self.env['account.account'].create({
            'code': 'OTHERGL', 'name': 'Other GL',
            'user_type_id': self.gl_account.user_type_id.id,
            'company_id': self.env.company.id})
        self.assertFalse(line.matches(other_gl, 'OU-EVENTS', {1: aa}))
        # "otherwise specified": with aa_gating ON, the analytic account gates
        self.Param.set_param('beast_budget.aa_gating', 'True')
        self.assertFalse(line.matches(self.gl_account, 'OU-EVENTS', {1: False}))
        self.assertTrue(line.matches(self.gl_account, 'OU-EVENTS', {1: aa}))
        self.Param.set_param('beast_budget.aa_gating', 'False')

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

    def test_exact_identity_no_candidate_choice(self):
        """S1 rewrite (2026-07-25, TOTAL_AGREED §7.3): the financial
        signature IS the budget — scoring-as-identity and the audited
        override are retired. A GL-wildcard line is never borrowed and the
        old override context is inert."""
        self._set_mode('internal')
        version = self._make_version('V-RANK')
        exact = version.line_ids
        wildcard = self.env['beast.budget.line'].create({
            'version_id': version.id, 'name': 'Wildcard fallback',
            'amount': 50000.0})
        line, why = self.env['beast.budget.line'].resolve_exact(
            version, gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        self.assertEqual(line, exact)
        self.assertIsNone(why)
        # no GL → incomplete signature, never the wildcard
        line2, why2 = self.env['beast.budget.line'].resolve_exact(version)
        self.assertIsNone(line2)
        self.assertIn('GL', why2)
        # the retired override context has NO effect: clearance lands on
        # the exact line regardless
        reservation = self.Reservation.with_context(
            beast_budget_override_line_id=wildcard.id,
            beast_budget_override_reason='overrides are retired'
        ).clear_for(self.rec_a, 1000.0, gl_account=self.gl_account,
                    org_unit_ref='OU-EVENTS')
        self.assertEqual(reservation.budget_line_id, exact)
        self.assertFalse(self.env['beast.audit.event'].sudo().search([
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


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetNamingPartialsTransfers(TestBudgetBase):
    """Automated line naming, partial-match ranking, governed line-to-line
    transfers, and the readable verdict dialog."""

    def test_line_name_composes_from_fields(self):
        """Fill the fields first — the visible name string is ALWAYS the
        automated naming convention, and recomputes when fields change."""
        version = self._make_version('V-NAME', activate=False)
        line = version.line_ids
        self.assertEqual(
            line.name,
            '%s / OU-EVENTS / FY%s' % (self.gl_account.code, self.fy))
        aa = self.env['account.analytic.account'].create(
            {'name': 'Name AA', 'code': 'NAME-AA'})
        line.write({'analytic_account_ids_level_1': aa.id})
        self.assertEqual(
            line.name,
            '%s / NAME-AA / OU-EVENTS / FY%s'
            % (self.gl_account.code, self.fy))
        bare = self.env['beast.budget.line'].create(
            {'version_id': version.id, 'amount': 1.0})
        self.assertEqual(bare.name, 'General / FY%s' % self.fy)

    def test_rank_with_partials_shows_near_misses(self):
        """A line mismatching one AA but matching another EXACTLY is no
        longer invisible: it ranks as a PARTIAL (transfer target) below
        the full matches."""
        version = self._make_version('V-PART')
        aa_match = self.env['account.analytic.account'].create(
            {'name': 'Part Match', 'code': 'PART-M'})
        aa_other = self.env['account.analytic.account'].create(
            {'name': 'Part Other', 'code': 'PART-O'})
        partial = self.env['beast.budget.line'].create({
            'version_id': version.id,
            'analytic_account_ids_level_1': aa_match.id,
            'analytic_account_ids_level_2': aa_other.id,
            'amount': 99000.0,
        })
        aa_requested = self.env['account.analytic.account'].create(
            {'name': 'Part Requested', 'code': 'PART-R'})
        entries = self.env['beast.budget.line'].rank_with_partials(
            version, gl_account=self.gl_account, org_unit_ref='OU-EVENTS',
            level_values={1: aa_match, 2: aa_requested}, amount=1000.0)
        kinds = {e['line'].id: e for e in entries}
        self.assertEqual(kinds[partial.id]['kind'], 'partial')
        self.assertEqual(kinds[partial.id]['exact'], 1)
        self.assertEqual(kinds[partial.id]['mismatch'], 1)
        # full matches always rank before partials
        self.assertEqual(entries[-1]['line'], partial)
        self.assertTrue(all(e['kind'] == 'full' for e in entries[:-1]))
        detail = dict(kinds[partial.id]['detail'])
        self.assertEqual(detail['L1'], 'exact')
        self.assertEqual(detail['L2'], 'mismatch')

    def test_transfer_moves_free_budget_with_guards(self):
        """Line-to-line transfer: FP&A/admin only, same version, positive
        amount, reason mandatory, only FREE budget moves; both lines
        audited. S1c rewrite (2026-07-25): the destination carries the
        SAME GL (a different dimension signature) — different-GL movement
        is no longer this flow."""
        self._set_mode('internal')
        version = self._make_version('V-TRF')
        source = version.line_ids
        aa = self.env['account.analytic.account'].create(
            {'name': 'TRF Dest AA', 'code': 'TRF-AA'})
        dest = self.env['beast.budget.line'].create(
            {'version_id': version.id, 'amount': 500.0,
             'gl_account_id': self.gl_account.id,
             'analytic_account_ids_level_1': aa.id})
        # commit part of the source: 10000 - 7000 = 3000 free
        self.Reservation.clear_for(
            self.rec_a, 7000.0,
            gl_account=self.gl_account, org_unit_ref='OU-EVENTS')
        admin = self.env.ref('base.user_admin')
        Transfer = self.env['beast.budget.transfer'].with_user(admin)
        transfer = Transfer.create({
            'version_id': version.id,
            'source_line_id': source.id,
            'dest_line_id': dest.id,
            'amount': 4000.0,
            'reason': 'Cover the partially matched line.',
        })
        self.assertNotEqual(transfer.reference, 'New')
        # free budget is only 3000 — committed funds never move
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            transfer.action_execute()
        transfer.write({'amount': 2000.0})
        transfer.action_execute()
        self.assertEqual(transfer.state, 'done')
        self.assertAlmostEqual(source.amount, 8000.0)
        self.assertAlmostEqual(source.available_amount, 1000.0)
        self.assertAlmostEqual(dest.amount, 2500.0)
        audits = self.env['beast.audit.event'].sudo().search([
            ('action_code', 'in',
             ('BUD-TRANSFER', 'BUD-TRANSFER-OUT', 'BUD-TRANSFER-IN')),
            ('evidence_ref', '=', transfer.reference)])
        self.assertEqual(len(audits), 3)
        # executed transfers reverse by a NEW transfer, never cancel
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            transfer.action_cancel()
        # a plain BEAST user has no transfer authority
        plain = self.env['res.users'].create({
            'name': 'TRF Plain', 'login': 'beast_trf_plain',
            'email': 'beast_trf_plain@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        blocked = Transfer.create({
            'version_id': version.id,
            'source_line_id': source.id,
            'dest_line_id': dest.id,
            'amount': 100.0,
            'reason': 'Should not run.',
        })
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            blocked.with_user(plain).action_execute()

    def test_verdict_dialog_renders(self):
        """The verdict popup is a readable modal: colored banner + one row
        per check."""
        action = self.env['beast.budget.verdict.dialog'].open_for({
            'status': 'warning',
            'amount': 123456.78,
            'currency': 'SAR',
            'checks': [
                {'name': 'Availability', 'status': 'pass',
                 'message': 'Line covers the amount.'},
                {'name': 'Dimension completeness', 'status': 'warning',
                 'message': 'Level 3 missing.'},
            ],
        }, reference='PR/TEST/1')
        self.assertEqual(action['res_model'], 'beast.budget.verdict.dialog')
        dialog = self.env['beast.budget.verdict.dialog'].browse(
            action['res_id'])
        self.assertEqual(dialog.status, 'warning')
        for token in ('Budget Validation', 'PR/TEST/1', '123,456.78',
                      'Availability', 'Dimension completeness', 'WARNING'):
            self.assertIn(token, dialog.verdict_html)


@tagged('post_install', '-at_install', 'beast_proc')
class TestExactBudgetIdentity(TestBudgetBase):
    """S1 (TOTAL_AGREED §7.3): schema-driven budget identity — the
    signature (company + exact GL + effective budget-keyed dimensions +
    period) resolves THE line; funds never promote a neighbour."""

    def setUp(self):
        super().setUp()
        self._set_mode('internal')
        self.Line = self.env['beast.budget.line']
        self.version = self._make_version('V-EXACT', line_amount=8000.0)
        self.base_line = self.version.line_ids   # GL + OU-EVENTS, no AAs
        self.aa_a = self.env['account.analytic.account'].create(
            {'name': 'SIG-A', 'code': 'SIG-A'})
        self.aa_b = self.env['account.analytic.account'].create(
            {'name': 'SIG-B', 'code': 'SIG-B'})
        self.line_a = self.Line.create({
            'version_id': self.version.id,
            'gl_account_id': self.gl_account.id,
            'org_unit_ref': 'OU-EVENTS',
            'analytic_account_ids_level_1': self.aa_a.id,
            'amount': 3000.0})
        self.line_b = self.Line.create({
            'version_id': self.version.id,
            'gl_account_id': self.gl_account.id,
            'org_unit_ref': 'OU-EVENTS',
            'analytic_account_ids_level_1': self.aa_b.id,
            'amount': 90000.0})

    def test_signature_resolves_its_own_line(self):
        """L1=A clears against line A even though line B holds 30x the
        funds — availability never picks the budget."""
        reservation = self.Reservation.clear_for(
            self.rec_a, 1000.0, gl_account=self.gl_account,
            org_unit_ref='OU-EVENTS', level_values={1: self.aa_a})
        self.assertEqual(reservation.budget_line_id, self.line_a)

    def test_empty_signature_matches_empty_line_only(self):
        """No dimension values → the AA-less line, never a dimensioned
        one (empty matches only empty; wildcards carry nothing)."""
        reservation = self.Reservation.clear_for(
            self.rec_b, 1000.0, gl_account=self.gl_account,
            org_unit_ref='OU-EVENTS')
        self.assertEqual(reservation.budget_line_id, self.base_line)

    def test_shortfall_keeps_the_fixed_destination(self):
        """Insufficient exact line → BUD-001 names IT as the fixed
        destination with the same-GL transfer remedy; the flush
        same-GL sibling is never borrowed."""
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Reservation.clear_for(
                self.rec_c, 5000.0, gl_account=self.gl_account,
                org_unit_ref='OU-EVENTS', level_values={1: self.aa_a})
        msg = str(ctx.exception)
        self.assertEqual(ctx.exception.beast_code, 'BUD-001')
        self.assertIn(self.line_a.name, msg)
        self.assertIn('same-GL', msg)
        self.assertIn('2000.00', msg)   # the shortfall
        self.assertFalse(self.Reservation.search([
            ('model_name', '=', self.rec_c._name),
            ('res_id', '=', self.rec_c.id)]))

    def test_unknown_signature_blocks_with_remedies(self):
        """A signature no line carries → BUD-001 offering exactly the two
        governed remedies (correct dimensions / same-GL transfer)."""
        aa_new = self.env['account.analytic.account'].create(
            {'name': 'SIG-NEW', 'code': 'SIG-NEW'})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Reservation.clear_for(
                self.rec_c, 100.0, gl_account=self.gl_account,
                org_unit_ref='OU-EVENTS',
                level_values={1: self.aa_a, 2: aa_new})
        msg = str(ctx.exception)
        self.assertEqual(ctx.exception.beast_code, 'BUD-001')
        self.assertIn('correct', msg)
        self.assertIn('same-GL', msg)

    def test_l2_exception_governs_budget_key(self):
        """A governed GL exception that removes a dimension drops it from
        the budget key: the request's L1 value stops keying the match."""
        if 'beast.fd.gl.dimension' not in self.env:
            self.skipTest('MoF L2 layer not installed')
        version2 = self.env['beast.budget.version'].create({
            'code': 'V-L2KEY', 'name': 'Budget V-L2KEY',
            'fiscal_year': self.fy, 'company_id': self.company.id,
            'line_ids': [(0, 0, {
                'gl_account_id': self.gl_account.id,
                'analytic_account_ids_level_1': self.aa_a.id,
                'amount': 500.0})]})
        keyed_line = version2.line_ids
        # without the exception: L1=B is a different signature → no line
        line, _why = self.Line.resolve_exact(
            version2, gl_account=self.gl_account,
            level_values={1: self.aa_b})
        self.assertIsNone(line)
        # governed exception: L1 not applicable for this GL → not keyed
        dim = self.env['beast.fd.dimension'].search(
            [('level_index', '=', 1)], limit=1)
        if not dim:
            dim = self.env['beast.fd.dimension'].create(
                {'name': 'L2X Level 1', 'level_index': 1})
        default = self.env['account.analytic.default'].create(
            {'account_id': self.gl_account.id})
        seeded = self.env['beast.fd.gl.dimension'].search([
            ('default_id', '=', default.id),
            ('dimension_id', '=', dim.id)])
        if seeded:
            seeded.write({'applicable': False})
        else:
            self.env['beast.fd.gl.dimension'].create({
                'default_id': default.id, 'dimension_id': dim.id,
                'applicable': False})
        line, _why = self.Line.resolve_exact(
            version2, gl_account=self.gl_account,
            level_values={1: self.aa_b})
        self.assertEqual(line, keyed_line)


@tagged('post_install', '-at_install', 'beast_proc')
class TestInContextTransfer(TestBudgetBase):
    """S1c (TOTAL_AGREED §7.6 / P0.3): the in-context same-GL transfer —
    fixed destination, zero-balance materialization, atomic post +
    automatic re-check + single reservation, frozen posting evidence."""

    def setUp(self):
        super().setUp()
        self._set_mode('internal')
        self.admin = self.env.ref('base.user_admin')
        self.Line = self.env['beast.budget.line']
        self.Transfer = self.env['beast.budget.transfer'].with_user(
            self.admin)
        self.version = self._make_version('V-CTX', line_amount=9000.0)
        self.source = self.version.line_ids       # GL + OU-EVENTS, no AAs
        self.aa = self.env['account.analytic.account'].create(
            {'name': 'CTX-A', 'code': 'CTX-A'})
        # the exact line for signature {GL, OU-EVENTS, L1=CTX-A}: short
        self.dest = self.Line.create({
            'version_id': self.version.id,
            'gl_account_id': self.gl_account.id,
            'org_unit_ref': 'OU-EVENTS',
            'analytic_account_ids_level_1': self.aa.id,
            'amount': 1000.0})

    def test_cross_gl_reforms_under_destination_rules(self):
        """S1g rewrite (user ruling 2026-07-26): budget MAY cross GLs,
        but the destination re-forms under the DESTINATION GL's
        mandated dimensions — missing ones block by name; a compliant
        posting carries the guardian-flagged BUD-TRANSFER-XGL audit."""
        if 'beast.fd.gl.dimension' not in self.env:
            self.skipTest('MoF L2 layer not installed')
        other_gl = self.env['account.account'].create({
            'code': 'CTXGL2', 'name': 'CTX Other GL',
            'user_type_id': self.gl_account.user_type_id.id,
            'company_id': self.company.id})
        # the destination GL's configuration mandates dims 1 AND 4
        default = self.env['account.analytic.default'].create(
            {'account_id': other_gl.id})
        Dim = self.env['beast.fd.dimension']
        for level in (1, 4):
            dim = Dim.search([('level_index', '=', level)], limit=1) \
                or Dim.create({'name': 'XGL L%d' % level,
                               'level_index': level})
            row = self.env['beast.fd.gl.dimension'].search([
                ('default_id', '=', default.id),
                ('dimension_id', '=', dim.id)])
            vals = {'applicable': True,
                    'mandatory_override': 'mandatory'}
            if row:
                row.write(vals)
            else:
                self.env['beast.fd.gl.dimension'].create(dict(
                    vals, default_id=default.id,
                    dimension_id=dim.id))
        stranger = self.Line.create({
            'version_id': self.version.id,
            'gl_account_id': other_gl.id, 'amount': 0.0})
        # §5.4 / §9.3 case 13: the STANDARD flow blocks cross-GL movement
        # — it is a separately governed class, never silent. (An
        # UNSPECIFIED type auto-classifies from the facts, so the
        # standard-flow attempt is explicit here.)
        standard = self.Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_line_id': stranger.id,
            'transfer_type': 'standard',
            'amount': 100.0, 'reason': 'attempted standard cross-GL'})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            standard.action_execute()
        self.assertIn('SEPARATELY GOVERNED', str(ctx.exception))
        standard.action_cancel()
        # the governed class: explicit opt-in + evidence + elevated
        # authority (defaults to the Budget Approver key)
        transfer = self.Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_line_id': stranger.id,
            'transfer_type': 'cross_gl',
            'amount': 100.0, 'reason': 'governed cross-GL move'})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            transfer.action_execute()
        self.assertIn('EVIDENCE', str(ctx.exception))
        transfer.write({'evidence_ref': 'FPA-REVIEW-XGL-1'})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            transfer.action_execute()
        self.assertIn('CROSS-GL', str(ctx.exception))
        self.assertIn('2 dimension(s)', str(ctx.exception))
        # set the mandated dimensions per the destination GL's rules —
        # with DOMAIN-VALID values (§5.2: a value is copied/kept only
        # when the receiving GL's schema permits it)
        def _valid_value(level, name):
            dim = Dim.search([('level_index', '=', level)], limit=1)
            group = dim.analytic_group_ids[:1]
            if not group and dim.group_type_id:
                group = self.env['account.analytic.group'].create({
                    'name': 'XGL G%d' % level,
                    'analytical_group_type_id': dim.group_type_id.id})
            return self.env['account.analytic.account'].create(
                {'name': name, 'group_id': group.id if group else False})
        aa1 = _valid_value(1, 'XGL-A1')
        aa4 = _valid_value(4, 'XGL-A4')
        stranger.write({'analytic_account_ids_level_1': aa1.id,
                        'analytic_account_ids_level_4': aa4.id})
        transfer.action_execute()
        self.assertEqual(transfer.state, 'done')
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', transfer._name),
            ('res_id', '=', transfer.id),
            ('action_code', '=', 'BUD-TRANSFER-XGL')])
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)
        self.assertAlmostEqual(stranger.available_amount, 100.0)

    def test_post_rechecks_and_reserves(self):
        """The posted transfer funds the fixed destination, then the SAME
        blocked transaction re-clears automatically — one reservation,
        immutable before/after balances, frozen record."""
        # the clearance is short: needs 3000, exact line holds 1000
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.Reservation.clear_for(
                self.rec_a, 3000.0, gl_account=self.gl_account,
                org_unit_ref='OU-EVENTS', level_values={1: self.aa})
        transfer = self.Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_line_id': self.dest.id,
            'amount': 2000.0, 'reason': 'fund the exact line',
            'recheck_model': self.rec_a._name,
            'recheck_res_id': self.rec_a.id,
            'recheck_amount': 3000.0})
        transfer.action_execute()
        self.assertEqual(transfer.state, 'done')
        # immutable posting evidence
        self.assertAlmostEqual(transfer.source_before, 9000.0)
        self.assertAlmostEqual(transfer.source_after, 7000.0)
        self.assertAlmostEqual(transfer.dest_before, 1000.0)
        self.assertAlmostEqual(transfer.dest_after, 3000.0)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            transfer.write({'amount': 1.0})
        # the automatic re-check created THE single reservation
        reservation = self.Reservation.search([
            ('model_name', '=', self.rec_a._name),
            ('res_id', '=', self.rec_a.id)])
        self.assertEqual(len(reservation), 1)
        self.assertEqual(reservation.state, 'cleared')
        self.assertEqual(reservation.budget_line_id, self.dest)
        self.assertAlmostEqual(reservation.amount, 3000.0)
        self.assertAlmostEqual(self.dest.available_amount, 0.0)
        recheck = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.rec_a._name),
            ('res_id', '=', self.rec_a.id),
            ('action_code', '=', 'BUD-RECHECK')])
        self.assertTrue(recheck)
        self.assertEqual(recheck.new_value, 'cleared')

    def test_insufficient_transfer_audits_blocked_recheck(self):
        """A transfer smaller than the shortfall posts, but the re-check
        stays blocked (all-or-nothing) and says so on the audit trail."""
        transfer = self.Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_line_id': self.dest.id,
            'amount': 500.0, 'reason': 'partial funding',
            'recheck_model': self.rec_b._name,
            'recheck_res_id': self.rec_b.id,
            'recheck_amount': 3000.0})
        transfer.action_execute()
        self.assertEqual(transfer.state, 'done')     # the posting stands
        self.assertFalse(self.Reservation.search([
            ('model_name', '=', self.rec_b._name),
            ('res_id', '=', self.rec_b.id)]))
        recheck = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.rec_b._name),
            ('res_id', '=', self.rec_b.id),
            ('action_code', '=', 'BUD-RECHECK')])
        self.assertEqual(recheck.new_value, 'blocked')

    def test_transfer_materializes_destination_in_form(self):
        """§5.1/§5.3 + §9.3 cases 8-11: the destination is materialized
        IN-FORM at zero balance from the signature; a second transfer
        with the same signature REUSES it (duplicate prevention)."""
        aa_new = self.env['account.analytic.account'].create(
            {'name': 'CTX-MAT', 'code': 'CTX-MAT'})
        transfer = self.Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_mode': 'materialize',
            'dest_gl_account_id': self.gl_account.id,
            'analytic_account_ids_level_1': aa_new.id,
            'amount': 500.0, 'reason': 'fund a new signature in-form'})
        transfer.action_execute()
        dest = transfer.dest_line_id
        self.assertTrue(dest)
        self.assertEqual(dest.gl_account_id, self.gl_account)
        self.assertEqual(dest.analytic_account_ids_level_1, aa_new)
        self.assertAlmostEqual(transfer.dest_before, 0.0)   # zero-balance
        self.assertAlmostEqual(dest.amount, 500.0)
        # duplicate prevention: the same signature reuses THE line
        again = self.Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_mode': 'materialize',
            'dest_gl_account_id': self.gl_account.id,
            'analytic_account_ids_level_1': aa_new.id,
            'amount': 200.0, 'reason': 'top up the same signature'})
        again.action_execute()
        self.assertEqual(again.dest_line_id, dest)
        self.assertAlmostEqual(dest.amount, 700.0)

    def test_destination_schema_status(self):
        """User ruling 2026-07-27: a transfer moves budget between
        SELF-CONTAINED signatures — nothing transports from the source.
        The panel reports only the DESTINATION's own schema status:
        config STATICS as fixed, destination-mandated dims as missing,
        source values NEVER appearing."""
        if 'beast.fd.rule' not in self.env:
            self.skipTest('resolver service not installed')
        Dim = self.env['beast.fd.dimension']
        gtype = self.env['account.analytic.group.type'].create(
            {'name': 'XMAP Type'})
        agroup = self.env['account.analytic.group'].create(
            {'name': 'XMAP Group', 'analytical_group_type_id': gtype.id})
        dim1 = self.env.ref('beast_proc_mof.fd_dimension_1')
        dim1.write({'enabled': True, 'group_type_id': gtype.id,
                    'analytic_group_ids': [(5, 0, 0)],
                    'company_ids': [(5, 0, 0)],
                    'effective_from': False, 'effective_to': False})
        aa1 = self.env['account.analytic.account'].create(
            {'name': 'XMAP-A1', 'code': 'XMAP-A1',
             'group_id': agroup.id})
        self.source.write({'analytic_account_ids_level_1': aa1.id})
        other_gl = self.env['account.account'].create({
            'code': 'XMAPGL', 'name': 'XMAP GL',
            'user_type_id': self.gl_account.user_type_id.id,
            'company_id': self.company.id})
        static_acc = self.env['account.analytic.account'].create(
            {'name': 'XMAP-STATIC', 'code': 'XMAP-ST',
             'group_id': agroup.id})
        # the destination GL: dim1 STATIC (config-fixed), dim4 mandated
        default = self.env['account.analytic.default'].create(
            {'account_id': other_gl.id})
        dim4 = Dim.search([('level_index', '=', 4)], limit=1)
        row4 = self.env['beast.fd.gl.dimension'].search([
            ('default_id', '=', default.id),
            ('dimension_id', '=', dim4.id)])
        vals = {'applicable': True, 'mandatory_override': 'mandatory'}
        if row4:
            row4.write(vals)
        else:
            self.env['beast.fd.gl.dimension'].create(dict(
                vals, default_id=default.id, dimension_id=dim4.id))
        row1 = self.env['beast.fd.gl.dimension'].search([
            ('default_id', '=', default.id),
            ('dimension_id', '=', dim1.id)])
        if not row1:
            row1 = self.env['beast.fd.gl.dimension'].create({
                'default_id': default.id, 'dimension_id': dim1.id,
                'applicable': True})
        row1.write({'default_account_id': static_acc.id})
        transfer = self.Transfer.new({
            'version_id': self.version.id,
            'source_line_id': self.source.id,
            'dest_mode': 'materialize',
            'dest_gl_account_id': other_gl.id})
        rows, statics = transfer._destination_schema_rows(other_gl, {})
        by_label = {label: (value, status)
                    for label, value, status in rows}
        value1, status1 = by_label[dim1.name]
        self.assertEqual(status1, 'static')     # config-fixed, NOT aa1
        self.assertEqual(value1, static_acc)
        self.assertEqual(statics[1], static_acc.id)
        _value4, status4 = by_label[dim4.name]
        self.assertEqual(status4, 'missing')    # destination mandate
        # the SOURCE's value never transports into the destination panel
        self.assertNotIn(aa1, [v for v, _s in by_label.values() if v])

    def test_wizard_materializes_zero_balance_destination(self):
        """No line carries the signature → the wizard materializes the
        destination with ZERO balance (audited) and opens the transfer
        with it fixed + the re-check context wired."""
        aa_new = self.env['account.analytic.account'].create(
            {'name': 'CTX-NEW', 'code': 'CTX-NEW'})
        wizard = self.env['beast.budget.clear.wizard'].with_user(
            self.admin).create({
                'model_name': self.rec_c._name,
                'res_id': self.rec_c.id,
                'amount': 700.0,
                'gl_account_id': self.gl_account.id,
                'analytic_account_ids_level_1': aa_new.id})
        action = wizard.action_open_transfer()
        dest = wizard.exact_line_id
        self.assertTrue(dest)
        self.assertAlmostEqual(dest.amount, 0.0)
        self.assertEqual(dest.gl_account_id, self.gl_account)
        self.assertEqual(dest.analytic_account_ids_level_1, aa_new)
        ctx = action['context']
        self.assertEqual(ctx['default_dest_line_id'], dest.id)
        self.assertEqual(ctx['default_recheck_model'], self.rec_c._name)
        self.assertEqual(ctx['default_recheck_res_id'], self.rec_c.id)
        self.assertAlmostEqual(ctx['default_recheck_amount'], 700.0)
        self.assertAlmostEqual(ctx['default_amount'], 700.0)
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', dest._name), ('res_id', '=', dest.id),
            ('action_code', '=', 'BUD-LINE-AUTOCREATE')])
        self.assertTrue(audit)


@tagged('post_install', '-at_install', 'beast_proc')
class TestPerLineClearance(TestBudgetBase):
    """S1d (rule 5 / P0.2.3, user-caught): a PR with lines on TWO GLs
    can never clear everything through one account — every line checks
    and reserves independently against ITS OWN exact budget line."""

    def setUp(self):
        super().setUp()
        self._set_mode('internal')
        env = self.env
        self.gl2 = env['account.account'].create({
            'code': '999902', 'name': 'BEAST Budget Test Expense 2',
            'user_type_id': env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.company.id})
        self.version = env['beast.budget.version'].create({
            'code': 'V-PLC', 'name': 'Per-line FY',
            'fiscal_year': self.fy, 'company_id': self.company.id,
            'line_ids': [
                (0, 0, {'gl_account_id': self.gl_account.id,
                        'amount': 40000.0}),
                (0, 0, {'gl_account_id': self.gl2.id,
                        'amount': 200000.0}),
            ]})
        self.version.action_activate()
        self.bline1 = self.version.line_ids.filtered(
            lambda l: l.gl_account_id == self.gl_account)
        self.bline2 = self.version.line_ids - self.bline1
        self.pr = env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'PLC-BU',
            'line_ids': [
                (0, 0, {'name': 'Cleaners', 'quantity': 10.0,
                        'price_estimate': 2000.0,
                        'gl_account_id': self.gl_account.id}),
                (0, 0, {'name': 'Deep clean', 'quantity': 1.0,
                        'price_estimate': 15000.0,
                        'gl_account_id': self.gl_account.id}),
                (0, 0, {'name': 'Radios', 'quantity': 40.0,
                        'price_estimate': 120.0,
                        'gl_account_id': self.gl2.id}),
            ]})

    def test_each_line_reserves_its_own_budget(self):
        reservations = self.Reservation.clear_for(
            self.pr, self.pr.amount_total)
        self.assertEqual(len(reservations), 3)
        by_line = {r.line_res_id: r for r in reservations}
        l1, l2, l3 = self.pr.line_ids
        self.assertEqual(by_line[l1.id].budget_line_id, self.bline1)
        self.assertEqual(by_line[l2.id].budget_line_id, self.bline1)
        self.assertEqual(by_line[l3.id].budget_line_id, self.bline2)
        self.assertAlmostEqual(by_line[l1.id].amount, 20000.0)
        self.assertAlmostEqual(by_line[l3.id].amount, 4800.0)
        # shared budget line: running before/after balances
        self.assertAlmostEqual(by_line[l1.id].before_balance, 40000.0)
        self.assertAlmostEqual(by_line[l2.id].before_balance, 20000.0)
        self.assertAlmostEqual(by_line[l2.id].after_balance, 5000.0)
        self.assertAlmostEqual(self.bline2.available_amount, 195200.0)
        # idempotent: a re-clear creates nothing new
        again = self.Reservation.clear_for(
            self.pr, self.pr.amount_total)
        self.assertEqual(again, reservations)

    def test_one_account_can_never_fund_the_rest(self):
        """The user-caught violation: even with 200k free on GL2, the
        GL1 lines must clear against GL1 — a GL1 shortfall blocks the
        WHOLE clearance naming the line, and nothing persists."""
        self.bline1.write({'amount': 30000.0})   # 35k needed on GL1
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Reservation.clear_for(self.pr, self.pr.amount_total)
        msg = str(ctx.exception)
        self.assertIn('Deep clean', msg)          # the failing line
        self.assertIn('sibling', msg)             # cumulative math
        self.assertFalse(self.Reservation.search([
            ('model_name', '=', self.pr._name),
            ('res_id', '=', self.pr.id)]))

    def test_gl_less_line_blocks_naming_it(self):
        self.pr.line_ids[2].write({'gl_account_id': False})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Reservation.clear_for(self.pr, self.pr.amount_total)
        self.assertIn('Radios', str(ctx.exception))
        self.assertIn('signature is incomplete', str(ctx.exception))

    def test_validation_engine_requires_every_line_covered(self):
        def reservation_check():
            result = self.env['beast.budget.validation'].validate(
                self.pr, checkpoint='pr')
            return next(c for c in result['checks']
                        if c['code'] == 'reservation_status')

        reservations = self.Reservation.clear_for(
            self.pr, self.pr.amount_total)
        self.assertEqual(reservation_check()['status'], 'pass')
        # release ONE line's reservation → the engine names the gap
        by_line = {r.line_res_id: r for r in reservations}
        by_line[self.pr.line_ids[0].id].action_release()
        check = reservation_check()
        self.assertNotEqual(check['status'], 'pass')
        self.assertIn('Cleaners', check['message'])


@tagged('post_install', '-at_install', 'beast_proc')
class TestLineClearancePreview(TestPerLineClearance):
    """S1f — the wizard's per-line truth comes from the SAME resolver
    the clearance executes."""

    def test_preview_mirrors_the_engine(self):
        rows = self.Reservation.line_clearance_preview(self.pr)
        self.assertEqual(len(rows), 3)
        by_name = {r['line'].name: r for r in rows}
        self.assertEqual(by_name['Cleaners']['state'], 'ready')
        self.assertEqual(by_name['Cleaners']['budget_line'], self.bline1)
        self.assertEqual(by_name['Radios']['budget_line'], self.bline2)
        # cumulative planning: shrink the shared budget so the SECOND
        # cleaning line goes short in the preview, exactly like the run
        self.bline1.write({'amount': 30000.0})
        rows = self.Reservation.line_clearance_preview(self.pr)
        by_name = {r['line'].name: r for r in rows}
        self.assertEqual(by_name['Cleaners']['state'], 'ready')
        self.assertEqual(by_name['Deep clean']['state'], 'blocked')
        self.assertIn('SHORT', by_name['Deep clean']['verdict'])
        # a GL-less line reads incomplete
        self.pr.line_ids[2].write({'gl_account_id': False})
        rows = self.Reservation.line_clearance_preview(self.pr)
        by_name = {r['line'].name: r for r in rows}
        self.assertIn('signature incomplete',
                      by_name['Radios']['verdict'])
        # cleared lines read as reserved
        self.pr.line_ids[2].write(
            {'gl_account_id': self.gl2.id})
        self.bline1.write({'amount': 40000.0})
        self.Reservation.clear_for(self.pr, self.pr.amount_total)
        rows = self.Reservation.line_clearance_preview(self.pr)
        self.assertTrue(all(r['state'] == 'cleared' for r in rows))
