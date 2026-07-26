# -*- coding: utf-8 -*-
"""Actionable clearance workspace tests (corrective handoff §2 — B3).

Version-first (§2.1): the wizard displays and defaults the applicable
active version, never silently picks or mutates one. Workspace (§2.2):
one actionable row per line. Per-line actions (§2.3) and the governed
zero-balance materialization (§2.4).
"""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestClearanceWorkspace(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.fy = str(fields.Date.today().year)
        Param = env['ir.config_parameter'].sudo()
        Param.set_param('beast_budget.mode', 'internal')
        Param.set_param('beast_budget.key_levels', '1,2,3')
        self.Reservation = env['beast.budget.reservation']
        expense = env.ref('account.data_account_type_expenses').id
        self.gl_a = env['account.account'].create({
            'code': 'WSP62A', 'name': 'Workspace GL A',
            'user_type_id': expense, 'company_id': env.company.id})
        self.gl_b = env['account.account'].create({
            'code': 'WSP62B', 'name': 'Workspace GL B',
            'user_type_id': expense, 'company_id': env.company.id})
        self.pool_a = env['beast.spend.pool'].create({
            'code': 'WSP-DOM-A', 'name': 'Workspace Domain A',
            'level': 'domain', 'default_gl_account_id': self.gl_a.id})
        # domain WITHOUT financial control → its line stays blocked
        self.pool_b = env['beast.spend.pool'].create({
            'code': 'WSP-DOM-B', 'name': 'Workspace Domain B',
            'level': 'domain'})
        self.version = env['beast.budget.version'].create({
            'code': 'V-WSP', 'name': 'Workspace FY', 'fiscal_year': self.fy,
            'company_id': env.company.id,
            'line_ids': [(0, 0, {'gl_account_id': self.gl_a.id,
                                 'amount': 10000.0})]})
        self.version.action_activate()
        self.bline_a = self.version.line_ids
        self.pr = env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [
                (0, 0, {'name': 'workspace line A', 'quantity': 1.0,
                        'price_estimate': 4000.0,
                        'spend_pool_id': self.pool_a.id}),
                (0, 0, {'name': 'workspace line B', 'quantity': 1.0,
                        'price_estimate': 2500.0,
                        'spend_pool_id': self.pool_b.id}),
            ]})
        self.line_a, self.line_b = self.pr.line_ids

    def _wizard(self):
        return self.env['beast.budget.clear.wizard'].with_context(
            active_model=self.pr._name, active_id=self.pr.id).create({
                'model_name': self.pr._name, 'res_id': self.pr.id,
                'amount': self.pr.amount_total})

    def test_open_for_returns_saved_fullscreen_workspace(self):
        """User feedback 2026-07-26: the workspace opens as a SAVED
        record, full-screen — per-row actions run directly, no unsaved-
        dialog save/validation dance."""
        action = self.env['beast.budget.clear.wizard'].open_for(self.pr)
        self.assertEqual(action['target'], 'current')
        self.assertTrue(action.get('res_id'))
        wizard = self.env['beast.budget.clear.wizard'].browse(
            action['res_id'])
        self.assertTrue(wizard.exists())
        self.assertEqual(wizard.model_name, self.pr._name)
        self.assertEqual(wizard.res_id, self.pr.id)
        self.assertAlmostEqual(wizard.amount, self.pr.amount_total)
        self.assertEqual(wizard.budget_version_id, self.version)
        self.assertEqual(len(wizard.line_row_ids), 2)

    def test_version_first_default_and_rows(self):
        """§2.1 + §2.2: the applicable active version is defaulted AND
        displayed; one actionable row per line with GL provenance."""
        wizard = self._wizard()
        self.assertEqual(wizard.budget_version_id, self.version)
        self.assertEqual(len(wizard.line_row_ids), 2)
        row_a = wizard.line_row_ids.filtered(
            lambda r: r.line_res_id == self.line_a.id)
        row_b = wizard.line_row_ids - row_a
        self.assertEqual(row_a.gl_account_id, self.gl_a)
        self.assertEqual(row_a.gl_source, 'inherited_l1')
        self.assertEqual(row_a.pool_path, self.pool_a.display_name)
        self.assertEqual(row_a.budget_line_id, self.bline_a)
        self.assertEqual(row_a.state, 'ready')
        self.assertAlmostEqual(row_a.shortfall, 0.0)
        # the blocked line still carries its actions — never a dead row
        self.assertEqual(row_b.state, 'blocked')
        self.assertEqual(row_b.gl_source, 'none')
        self.assertIn('signature incomplete', row_b.verdict)

    def test_row_reserve_line_touches_that_line_only(self):
        """§2.3 action 1/5: per-line clear/reserve — one reservation for
        THIS line; the sibling stays untouched."""
        wizard = self._wizard()
        row_a = wizard.line_row_ids.filtered(
            lambda r: r.line_res_id == self.line_a.id)
        row_a.action_reserve_line()
        reservations = self.Reservation.search([
            ('model_name', '=', self.pr._name),
            ('res_id', '=', self.pr.id)])
        self.assertEqual(len(reservations), 1)
        self.assertEqual(reservations.line_res_id, self.line_a.id)
        self.assertEqual(reservations.budget_line_id, self.bline_a)
        self.assertAlmostEqual(reservations.amount, 4000.0)
        # rows rebuilt: the reserved line reads cleared
        row_a = wizard.line_row_ids.filtered(
            lambda r: r.line_res_id == self.line_a.id)
        self.assertEqual(row_a.state, 'cleared')

    def test_governed_gl_correction_dialog(self):
        """§2.3 action 2: the governed correction changes only its line,
        with mandatory reason, and the workspace re-resolves."""
        wizard = self._wizard()
        correct = self.env['beast.budget.gl.correct.wizard'].create({
            'clear_wizard_id': wizard.id,
            'line_model': self.line_b._name,
            'line_res_id': self.line_b.id,
            'line_label': self.line_b.name,
            'new_gl_account_id': self.gl_a.id,
            'reason': 'books under domain A GL per FP&A ruling'})
        correct.action_apply()
        self.assertEqual(self.line_b.gl_account_id, self.gl_a)
        self.assertFalse(self.line_a.gl_account_id)   # sibling untouched
        row_b = wizard.line_row_ids.filtered(
            lambda r: r.line_res_id == self.line_b.id)
        self.assertEqual(row_b.gl_account_id, self.gl_a)
        self.assertEqual(row_b.gl_source, 'explicit')
        self.assertEqual(row_b.budget_line_id, self.bline_a)

    def test_version_selection_governs_resolution(self):
        """§2.1: changing the SELECTED version changes the resolution
        scope — no silent fallback to another version."""
        other = self.env['beast.budget.version'].create({
            'code': 'V-WSP2', 'name': 'Workspace other FY',
            'fiscal_year': str(int(self.fy) + 1),
            'company_id': self.env.company.id})
        other.action_activate()
        wizard = self._wizard()
        self.assertEqual(wizard.budget_version_id, self.version)
        wizard.budget_version_id = other
        wizard._refresh_rows()
        row_a = wizard.line_row_ids.filtered(
            lambda r: r.line_res_id == self.line_a.id)
        self.assertEqual(row_a.state, 'blocked')      # no line in V-WSP2
        self.assertFalse(row_a.budget_line_id)

    def test_materialize_zero_destination_contract(self):
        """§2.4: zero balance, selected active version, no duplicate,
        audited — and never on a non-active version."""
        Line = self.env['beast.budget.line']
        aa = self.env['account.analytic.account'].create(
            {'name': 'WSP-AA', 'code': 'WSPAA'})
        dest = Line.materialize_zero_destination(
            self.version, self.gl_b, level_values={1: aa},
            context_ref='test-context')
        self.assertAlmostEqual(dest.amount, 0.0)
        self.assertEqual(dest.gl_account_id, self.gl_b)
        self.assertEqual(dest.analytic_account_ids_level_1, aa)
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', dest._name), ('res_id', '=', dest.id),
            ('action_code', '=', 'BUD-LINE-AUTOCREATE')])
        self.assertTrue(audit)
        self.assertIn('test-context', audit.reason)
        # duplicate signature → the EXISTING line comes back
        again = Line.materialize_zero_destination(
            self.version, self.gl_b, level_values={1: aa})
        self.assertEqual(again, dest)
        # a non-active version is never a destination home
        closed = self.env['beast.budget.version'].create({
            'code': 'V-WSP-CLOSED', 'fiscal_year': self.fy,
            'company_id': self.env.company.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            Line.materialize_zero_destination(
                closed, self.gl_b, level_values={1: aa})