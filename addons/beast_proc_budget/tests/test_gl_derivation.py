# -*- coding: utf-8 -*-
"""Budgeting-stage GL write-back + dimension re-derivation, and GL-first
budget priority.

The requester rarely knows the GL up front; FP&A supplies it at the
budget_check stage in the Clear-Budget wizard, which writes it back onto the
line(s) and re-derives dimensions from the GL Account Defaults (fill empties,
flag conflicts). Budget matching then always prefers a GL-keyed budget line.
"""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestGlFirstTiering(TransactionCase):

    def setUp(self):
        super().setUp()
        self.company = self.env.company
        self.fy = str(fields.Date.today().year)
        self.gl = self.env['account.account'].create({
            'code': 'GLT001', 'name': 'GL Tier Test',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.company.id})
        AA = self.env['account.analytic.account']
        self.aa1 = AA.create({'name': 'T-AA1', 'code': 'TAA1'})
        self.aa2 = AA.create({'name': 'T-AA2', 'code': 'TAA2'})
        self.aa3 = AA.create({'name': 'T-AA3', 'code': 'TAA3'})
        self.Line = self.env['beast.budget.line']

    def _version(self, code):
        return self.env['beast.budget.version'].create({
            'code': code, 'name': code, 'fiscal_year': self.fy,
            'company_id': self.company.id})

    def test_gl_exact_beats_aa_only(self):
        version = self._version('V-TIER-1')
        # AA-only line matches all three key levels but has NO GL
        aa_line = self.Line.create({
            'version_id': version.id, 'name': 'AA-only',
            'analytic_account_ids_level_1': self.aa1.id,
            'analytic_account_ids_level_2': self.aa2.id,
            'analytic_account_ids_level_3': self.aa3.id, 'amount': 10000.0})
        # GL-keyed line matches only the GL
        gl_line = self.Line.create({
            'version_id': version.id, 'name': 'GL-keyed',
            'gl_account_id': self.gl.id, 'amount': 10000.0})
        version.action_activate()
        ranked = self.Line.rank_candidates(
            version, gl_account=self.gl,
            level_values={1: self.aa1, 2: self.aa2, 3: self.aa3},
            amount=1000.0)
        # GL always wins: only the GL-keyed line is eligible
        self.assertEqual([r[0] for r in ranked], [gl_line])
        self.assertNotIn(aa_line, [r[0] for r in ranked])

    def test_no_gl_exact_falls_back_to_scoring(self):
        version = self._version('V-TIER-2')
        aa_line = self.Line.create({
            'version_id': version.id, 'name': 'AA-only',
            'analytic_account_ids_level_1': self.aa1.id, 'amount': 10000.0})
        version.action_activate()
        # GL supplied but no line is GL-exact → the AA line is still eligible
        ranked = self.Line.rank_candidates(
            version, gl_account=self.gl,
            level_values={1: self.aa1}, amount=1000.0)
        self.assertIn(aa_line, [r[0] for r in ranked])


@tagged('post_install', '-at_install', 'beast_proc')
class TestGlWriteBack(TransactionCase):

    def setUp(self):
        super().setUp()
        self.company = self.env.company
        self.gl = self.env['account.account'].create({
            'code': 'GLW001', 'name': 'GL Writeback Test',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.company.id})
        dims = self.env['beast.fd.dimension'].search(
            [('enabled', '=', True)], order='level_index')
        self.dim1 = dims[0]
        self.dim2 = dims[1] if len(dims) > 1 else dims[0]
        ref = self.env.ref
        base = [ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id]
        self.plain = self.env['res.users'].create({
            'name': 'WB Plain', 'login': 'wb_plain', 'email': 'wp@beast.test',
            'groups_id': [(6, 0, base)]})

    def _pr_at_budget_check(self, line_extra=None):
        item = self.env['beast.catalogue.item'].create_provisional(
            name='WB Item', origin='wb-test')
        vals = {'catalogue_item_id': item.id, 'name': item.name,
                'quantity': 1.0}
        if line_extra:
            vals.update(line_extra)
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'line_ids': [(0, 0, vals)]})
        # move to the budgeting stage the way the engine does (state is the
        # engine's alone — beast_workflow_engine context is the sanctioned key)
        pr.with_context(beast_workflow_engine=True).write(
            {'state': 'budget_check'})
        return pr, pr.line_ids

    def _wizard(self, pr):
        return self.env['beast.budget.clear.wizard'].create({
            'model_name': 'beast.proc.request', 'res_id': pr.id,
            'amount': 100.0, 'gl_account_id': self.gl.id,
            'apply_gl_to_lines': True})

    def test_fpa_writeback_sets_gl_and_derives(self):
        # GL-first: a GL rule (GL Account Defaults) with a STATIC value for
        # dim1's level → re-derivation fills the empty dimension level.
        acc_default = self.env['account.analytic.account'].create(
            {'name': 'WB Default', 'code': 'WBDEF'})
        lvl = self.dim1.level_index
        self.env['account.analytic.default'].create({
            'account_id': self.gl.id,
            'boolean_account_%d' % lvl: True,
            'analytic_account_ids_level_%d' % lvl: acc_default.id})
        pr, line = self._pr_at_budget_check()
        self.assertFalse(line.gl_account_id)
        self.assertFalse(line[self.dim1.field_name])

        self._wizard(pr)._apply_gl_to_lines()

        self.assertEqual(line.gl_account_id, self.gl)
        self.assertEqual(line[self.dim1.field_name], acc_default)
        self.assertTrue(line.dimension_rules_snapshot)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.proc.request'),
            ('res_id', '=', pr.id),
            ('action_code', '=', 'PR-GL-BUDGET-SET')]))

    def test_fpa_writeback_backfills_catalogue_item(self):
        """Batch D4: FP&A's late GL write-back is reverse-engineered onto the
        linked catalogue item preset (fill-empty), the line is flagged, the
        item version bumps, and a CAT-GL-BACKFILL audit is written."""
        acc_default = self.env['account.analytic.account'].create(
            {'name': 'BF Default', 'code': 'BFDEF'})
        lvl = self.dim1.level_index
        self.env['account.analytic.default'].create({
            'account_id': self.gl.id,
            'boolean_account_%d' % lvl: True,
            'analytic_account_ids_level_%d' % lvl: acc_default.id})
        pr, line = self._pr_at_budget_check()
        item = line.catalogue_item_id
        self.assertFalse(item.gl_account_id)
        self.assertFalse(item[self.dim1.field_name])
        v0 = item.version

        self._wizard(pr)._apply_gl_to_lines()

        # line carries the GL + the FP&A flag
        self.assertEqual(line.gl_account_id, self.gl)
        self.assertTrue(line.dimensions_set_by_fpa)
        # item preset backfilled fill-empty: GL + the derived level + version++
        self.assertEqual(item.gl_account_id, self.gl)
        self.assertEqual(item[self.dim1.field_name], acc_default)
        self.assertEqual(item.version, v0 + 1)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id),
            ('action_code', '=', 'CAT-GL-BACKFILL')]))

    def test_fpa_backfill_never_overwrites_existing_item_preset(self):
        """Fill-empty guarantee: a catalogue item that ALREADY has a GL is not
        overwritten by the write-back (its preset is authoritative)."""
        preset_gl = self.env['account.account'].create({
            'code': 'GLPRE1', 'name': 'Preset GL',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.company.id})
        pr, line = self._pr_at_budget_check()
        line.catalogue_item_id.sudo().write({'gl_account_id': preset_gl.id})
        v0 = line.catalogue_item_id.version
        self._wizard(pr)._apply_gl_to_lines()
        # item GL untouched (was already set); no version bump for GL
        self.assertEqual(line.catalogue_item_id.gl_account_id, preset_gl)

    def test_conflict_flagged_when_value_out_of_domain(self):
        # GL-first: the GL rule activates dim2 with an AAG (group type); an
        # existing value OUTSIDE that AAG is flagged (never silently changed).
        gtype = self.env['account.analytic.group.type'].create(
            {'name': 'WB Group Type'})
        self.dim2.write({'group_type_id': gtype.id})
        acc_out = self.env['account.analytic.account'].create(
            {'name': 'WB Out', 'code': 'WBOUT'})  # no group → outside gtype
        lvl = self.dim2.level_index
        self.env['account.analytic.default'].create({
            'account_id': self.gl.id,
            'analytic_group_type_id_%d' % lvl: gtype.id})
        pr, line = self._pr_at_budget_check(
            line_extra={self.dim2.field_name: acc_out.id})

        self._wizard(pr)._apply_gl_to_lines()

        # the out-of-domain value is FLAGGED, never silently changed
        self.assertTrue(line.dimension_conflict_note)
        self.assertEqual(line[self.dim2.field_name], acc_out)

    def test_freeze_holds_without_writeback_context(self):
        pr, line = self._pr_at_budget_check()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            line.write({'gl_account_id': self.gl.id})

    def test_writeback_context_needs_budget_role(self):
        pr, line = self._pr_at_budget_check()
        # a plain beast user, even with the writeback context, stays frozen
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            line.with_user(self.plain).with_context(
                beast_budget_gl_writeback=True).write(
                    {'gl_account_id': self.gl.id})
