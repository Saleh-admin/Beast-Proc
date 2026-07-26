# -*- coding: utf-8 -*-
"""PR/26/00291 regression (corrective handoff §1 / §9.1 — B2).

Two free-text lines under DIFFERENT L1 spend domains and no stored
explicit GL: each line derives its OWN effective GL (the domain default),
resolves its OWN exact budget line, and reserves separately. No single-GL
bulk write ever happens; preview and execution use the same resolver.
"""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestEffectiveGlClearance(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.company = env.company
        self.fy = str(fields.Date.today().year)
        Param = env['ir.config_parameter'].sudo()
        # pin the params this class assumes (beast_test persists params)
        Param.set_param('beast_budget.mode', 'internal')
        Param.set_param('beast_budget.key_levels', '1,2,3')
        self.Reservation = env['beast.budget.reservation']
        expense = env.ref('account.data_account_type_expenses').id
        self.gl_a = env['account.account'].create({
            'code': 'EFF62A', 'name': 'Effective GL Domain A',
            'user_type_id': expense, 'company_id': self.company.id})
        self.gl_b = env['account.account'].create({
            'code': 'EFF62B', 'name': 'Effective GL Domain B',
            'user_type_id': expense, 'company_id': self.company.id})
        # two L1 domains, each carrying ITS default GL (financial control)
        self.pool_a = env['beast.spend.pool'].create({
            'code': 'EFF-DOM-A', 'name': 'Effective Domain A',
            'level': 'domain', 'default_gl_account_id': self.gl_a.id})
        self.pool_b = env['beast.spend.pool'].create({
            'code': 'EFF-DOM-B', 'name': 'Effective Domain B',
            'level': 'domain', 'default_gl_account_id': self.gl_b.id})
        self.version = env['beast.budget.version'].create({
            'code': 'V-EFF', 'name': 'Effective FY', 'fiscal_year': self.fy,
            'company_id': self.company.id,
            'line_ids': [
                (0, 0, {'gl_account_id': self.gl_a.id, 'amount': 100000.0}),
                (0, 0, {'gl_account_id': self.gl_b.id, 'amount': 500000.0}),
            ]})
        self.version.action_activate()
        self.bline_a = self.version.line_ids.filtered(
            lambda l: l.gl_account_id == self.gl_a)
        self.bline_b = self.version.line_ids - self.bline_a
        # PR/26/00291 shape: two free-text lines, different domains, NO
        # stored GL anywhere
        self.pr = env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [
                (0, 0, {'name': 'Line under domain A', 'quantity': 1.0,
                        'price_estimate': 55453.0,
                        'spend_pool_id': self.pool_a.id}),
                (0, 0, {'name': 'Line under domain B', 'quantity': 1.0,
                        'price_estimate': 444535.0,
                        'spend_pool_id': self.pool_b.id}),
            ]})
        self.line_a, self.line_b = self.pr.line_ids

    def test_each_line_derives_its_own_effective_gl(self):
        self.assertFalse(self.line_a.gl_account_id)
        self.assertFalse(self.line_b.gl_account_id)
        self.assertEqual(self.line_a.effective_line_gl(), self.gl_a)
        self.assertEqual(self.line_b.effective_line_gl(), self.gl_b)
        self.assertEqual(self.line_a.effective_gl_source(), 'inherited_l1')
        self.assertEqual(self.line_b.effective_gl_source(), 'inherited_l1')

    def test_preview_resolves_per_line_via_effective_gl(self):
        rows = self.Reservation.line_clearance_preview(self.pr)
        by_line = {r['line']: r for r in rows}
        row_a, row_b = by_line[self.line_a], by_line[self.line_b]
        self.assertEqual(row_a['gl'], self.gl_a)
        self.assertEqual(row_b['gl'], self.gl_b)
        self.assertEqual(row_a['gl_source'], 'inherited_l1')
        self.assertEqual(row_a['budget_line'], self.bline_a)
        self.assertEqual(row_b['budget_line'], self.bline_b)
        self.assertEqual(row_a['state'], 'ready')
        self.assertEqual(row_b['state'], 'ready')

    def test_clearance_reserves_independently_no_bulk_write(self):
        preview = {r['line']: r['budget_line']
                   for r in self.Reservation.line_clearance_preview(self.pr)}
        reservations = self.Reservation.clear_for(
            self.pr, self.pr.amount_total)
        self.assertEqual(len(reservations), 2)
        by_line = {r.line_res_id: r for r in reservations}
        self.assertEqual(by_line[self.line_a.id].budget_line_id,
                         self.bline_a)
        self.assertEqual(by_line[self.line_b.id].budget_line_id,
                         self.bline_b)
        self.assertAlmostEqual(by_line[self.line_a.id].amount, 55453.0)
        self.assertAlmostEqual(by_line[self.line_b.id].amount, 444535.0)
        # preview and execution used the SAME resolver
        self.assertEqual(preview[self.line_a],
                         by_line[self.line_a.id].budget_line_id)
        self.assertEqual(preview[self.line_b],
                         by_line[self.line_b.id].budget_line_id)
        # NO bulk write: derivation is EFFECTIVE, never stored silently
        self.assertFalse(self.line_a.gl_account_id)
        self.assertFalse(self.line_b.gl_account_id)

    def test_one_domain_short_blocks_naming_the_line_only(self):
        self.bline_a.write({'amount': 1000.0})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Reservation.clear_for(self.pr, self.pr.amount_total)
        self.assertIn('domain A', str(ctx.exception))
        self.assertFalse(self.Reservation.search([
            ('model_name', '=', self.pr._name),
            ('res_id', '=', self.pr.id)]))

    def test_unclassified_line_blocks_as_incomplete(self):
        self.line_b.write({'spend_pool_id': False})
        rows = self.Reservation.line_clearance_preview(self.pr)
        row_b = next(r for r in rows if r['line'] == self.line_b)
        self.assertIn('signature incomplete', row_b['verdict'])
        self.assertEqual(row_b['gl_source'], 'none')
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Reservation.clear_for(self.pr, self.pr.amount_total)
        self.assertIn('domain B', str(ctx.exception))

    def test_governed_correction_touches_one_line_only(self):
        """§1.3: an authorized correction changes ONLY that line, with
        old/inherited/new/reason audited; siblings never move."""
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.line_a.governed_set_gl(self.gl_b, '')   # reason mandatory
        self.line_a.governed_set_gl(self.gl_b, 'booked under domain B GL')
        self.assertEqual(self.line_a.gl_account_id, self.gl_b)
        self.assertFalse(self.line_b.gl_account_id)      # sibling untouched
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.pr._name),
            ('res_id', '=', self.pr.id),
            ('action_code', '=', 'PR-GL-BUDGET-SET')], limit=1)
        self.assertTrue(audit)
        self.assertIn('booked under domain B GL', audit.reason)
        self.assertIn(self.gl_a.display_name, audit.reason)  # inherited value
        # the exact budget identity re-resolves immediately
        rows = self.Reservation.line_clearance_preview(self.pr)
        row_a = next(r for r in rows if r['line'] == self.line_a)
        self.assertEqual(row_a['gl'], self.gl_b)
        self.assertEqual(row_a['gl_source'], 'explicit')
        self.assertEqual(row_a['budget_line'], self.bline_b)

    def test_clear_budget_entry_stays_until_every_line_reserved(self):
        """User-caught on PR/26/00293: ONE reserved line hid the Clear
        Budget button (count>0 was whole-record-era logic) — it must
        stay until EVERY signature line carries its reservation."""
        self.assertFalse(self.pr.budget_fully_cleared)
        self.Reservation.clear_lines_for(self.pr, self.line_a)
        self.pr.invalidate_cache(['budget_fully_cleared'], self.pr.ids)
        self.assertFalse(self.pr.budget_fully_cleared)   # B uncovered
        self.Reservation.clear_lines_for(self.pr, self.line_b)
        self.pr.invalidate_cache(['budget_fully_cleared'], self.pr.ids)
        self.assertTrue(self.pr.budget_fully_cleared)

    def test_wizard_default_never_seeds_a_header_gl_from_lines(self):
        """The 00291 bulk stamp is gone: the wizard's single-coordinate GL
        stays empty for a line-carrying record, and the bulk apply
        surface no longer exists."""
        wizard = self.env['beast.budget.clear.wizard'].with_context(
            active_model=self.pr._name, active_id=self.pr.id).create({
                'model_name': self.pr._name, 'res_id': self.pr.id,
                'amount': self.pr.amount_total})
        self.assertFalse(wizard.gl_account_id)
        self.assertFalse(hasattr(wizard, 'action_apply_gl'))
        self.line_a.write({'gl_account_id': self.gl_a.id})
        wizard2 = self.env['beast.budget.clear.wizard'].with_context(
            active_model=self.pr._name, active_id=self.pr.id).create({
                'model_name': self.pr._name, 'res_id': self.pr.id,
                'amount': self.pr.amount_total})
        self.assertFalse(wizard2.gl_account_id)
