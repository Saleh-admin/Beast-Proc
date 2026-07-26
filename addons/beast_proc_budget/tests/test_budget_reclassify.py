# -*- coding: utf-8 -*-
"""Governed reclassification (user ask 2026-07-27): the workspace's
"Correct Dimensions" shows the EXISTING signatures under the effective
GL to pick from, or edits every dimension on one screen; the transfer's
"Fix Destination Dimensions" corrects a §5.2-blocked destination budget
line. Transfers auto-classify as cross-GL when the GLs differ."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestReclassify(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.fy = str(fields.Date.today().year)
        Param = env['ir.config_parameter'].sudo()
        Param.set_param('beast_budget.mode', 'internal')
        Param.set_param('beast_budget.key_levels', '1,2,3')
        expense = env.ref('account.data_account_type_expenses').id
        self.gl_a = env['account.account'].create({
            'code': 'RCL62A', 'name': 'Reclassify GL A',
            'user_type_id': expense, 'company_id': env.company.id})
        self.pool_a = env['beast.spend.pool'].create({
            'code': 'RCL-DOM-A', 'name': 'Reclassify Domain A',
            'level': 'domain', 'default_gl_account_id': self.gl_a.id})
        # PIN dim1's value domain: candidates must be DOMAIN-VALID to be
        # pickable (user ruling: mandated coverage or nothing)
        self.gtype = env['account.analytic.group.type'].create(
            {'name': 'RCL Type'})
        self.agroup = env['account.analytic.group'].create(
            {'name': 'RCL Group', 'analytical_group_type_id': self.gtype.id})
        self.dim1 = env.ref('beast_proc_mof.fd_dimension_1')
        self.dim1.write({'enabled': True, 'group_type_id': self.gtype.id,
                         'analytic_group_ids': [(5, 0, 0)],
                         'company_ids': [(5, 0, 0)],
                         'effective_from': False, 'effective_to': False,
                         'mandatory_default': False})
        self.aa_cc1 = env['account.analytic.account'].create(
            {'name': 'RCL-CC1', 'code': 'RCL-CC1',
             'group_id': self.agroup.id})
        self.aa_stray = env['account.analytic.account'].create(
            {'name': 'RCL-STRAY', 'code': 'RCL-STRAY'})
        self.version = env['beast.budget.version'].create({
            'code': 'V-RCL', 'name': 'Reclassify FY',
            'fiscal_year': self.fy, 'company_id': env.company.id,
            'line_ids': [
                (0, 0, {'gl_account_id': self.gl_a.id,
                        'analytic_account_ids_level_1': self.aa_cc1.id,
                        'amount': 10000.0}),
                (0, 0, {'gl_account_id': self.gl_a.id, 'amount': 500.0}),
            ]})
        self.version.action_activate()
        self.b_cc1 = self.version.line_ids.filtered(
            lambda l: l.analytic_account_ids_level_1 == self.aa_cc1)
        self.b_plain = self.version.line_ids - self.b_cc1
        self.pr = env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {
                'name': 'reclassify me', 'quantity': 1.0,
                'price_estimate': 4000.0,
                'spend_pool_id': self.pool_a.id,
                'analytic_account_ids_level_1': self.aa_stray.id})]})
        self.line = self.pr.line_ids

    def _reclassify(self):
        workspace_action = self.env[
            'beast.budget.clear.wizard'].open_for(self.pr)
        workspace = self.env['beast.budget.clear.wizard'].browse(
            workspace_action['res_id'])
        row = workspace.line_row_ids
        self.assertEqual(row.state, 'blocked')   # stray signature
        action = row.action_correct_dimensions()
        return workspace, self.env[
            'beast.budget.reclassify.wizard'].browse(action['res_id'])

    def test_pick_existing_signature_under_the_gl(self):
        """The screen LISTS the signatures that already exist under the
        effective GL; picking one aligns the line exactly (extra key
        values cleared) and lands back on the re-resolved workspace."""
        workspace, wizard = self._reclassify()
        self.assertEqual(len(wizard.signature_row_ids), 2)
        self.assertEqual(wizard.gl_account_id, self.gl_a)
        # current values prefilled on the one-screen editor
        self.assertEqual(wizard.analytic_account_ids_level_1,
                         self.aa_stray)
        # reason is MANDATORY before any apply
        target = wizard.signature_row_ids.filtered(
            lambda r: r.budget_line_id == self.b_cc1)
        self.assertTrue(target.covers)           # 10k covers 4k
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            target.action_use_signature()
        wizard.reason = 'align to the funded CC1 signature'
        result = target.action_use_signature()
        self.assertEqual(self.line.analytic_account_ids_level_1,
                         self.aa_cc1)
        self.assertEqual(result.get('res_id'), workspace.id)
        row = workspace.line_row_ids
        self.assertEqual(row.state, 'ready')
        self.assertEqual(row.budget_line_id, self.b_cc1)

    def test_manual_one_screen_edit(self):
        """No fitting signature? Every dimension is editable on the ONE
        screen — clearing the stray value aligns to the plain line."""
        workspace, wizard = self._reclassify()
        wizard.write({'reason': 'no CC applies here',
                      'analytic_account_ids_level_1': False})
        wizard.action_apply_manual()
        self.assertFalse(self.line.analytic_account_ids_level_1)
        row = workspace.line_row_ids
        # empty-matches-empty: the plain line is now the exact identity
        self.assertEqual(row.budget_line_id, self.b_plain)

    def test_candidates_require_mandated_coverage_only(self):
        """User ruling (refined 2026-07-27, second pass): a pickable line
        must FILL every dimension the GL mandates — COVERAGE only. A
        value's group-membership is config hygiene, never a filter
        (values that predate the group links stay pickable). With a
        mandate no candidate carries, NOTHING is pickable — the remedy
        is materialize + transfer."""
        env = self.env
        other_stray = env['account.analytic.account'].create(
            {'name': 'RCL-STRAY-2', 'code': 'RCL-STRAY-2'})   # no group
        stray_line = env['beast.budget.line'].create({
            'version_id': self.version.id, 'gl_account_id': self.gl_a.id,
            'analytic_account_ids_level_1': other_stray.id,
            'amount': 99999.0})
        # dim1 mandated → only lines FILLING it are pickable; the
        # group-less value does NOT exclude its line (coverage only)
        self.dim1.write({'mandatory_default': True})
        _workspace, wizard = self._reclassify()
        picked = wizard.signature_row_ids.mapped('budget_line_id')
        self.assertIn(self.b_cc1, picked)        # in-domain value
        self.assertIn(stray_line, picked)        # group-less value: OK
        self.assertNotIn(self.b_plain, picked)   # L1 EMPTY → no coverage
        # a GL mandate no candidate carries → NOTHING is pickable
        default = env['account.analytic.default'].create(
            {'account_id': self.gl_a.id})
        dim4 = env['beast.fd.dimension'].search(
            [('level_index', '=', 4)], limit=1)
        env['beast.fd.gl.dimension'].create({
            'default_id': default.id, 'dimension_id': dim4.id,
            'applicable': True, 'mandatory_override': 'mandatory'})
        wizard._refresh_signatures()
        self.assertFalse(wizard.signature_row_ids)
        # ... and the manually edited RESULT needs the same coverage
        wizard.write({'reason': 'coverage check'})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            wizard.action_apply_manual()
        self.assertIn('missing', str(ctx.exception))

    def test_config_static_dimension_is_locked(self):
        """User ruling: reclassification changes VALUES only — a
        dimension whose value is STATIC in the GL's configuration is
        prefilled, displayed as fixed, and can never be overridden."""
        env = self.env
        static_acc = env['account.analytic.account'].create(
            {'name': 'RCL-STATIC', 'code': 'RCL-ST',
             'group_id': self.agroup.id})
        default = env['account.analytic.default'].create(
            {'account_id': self.gl_a.id})
        row1 = env['beast.fd.gl.dimension'].search([
            ('default_id', '=', default.id),
            ('dimension_id', '=', self.dim1.id)])
        row1.write({'default_account_id': static_acc.id})
        _workspace, wizard = self._reclassify()
        # prefilled from CONFIG (not from the line's stray value)
        self.assertEqual(wizard.analytic_account_ids_level_1, static_acc)
        self.assertIn('RCL-STATIC', wizard.locked_summary)
        wizard.write({'reason': 'try to override the static',
                      'analytic_account_ids_level_1': self.aa_cc1.id})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            wizard.action_apply_manual()
        self.assertIn('FIXED by the GL', str(ctx.exception))
        # keeping the configured static applies fine
        wizard.analytic_account_ids_level_1 = static_acc
        wizard.action_apply_manual()
        self.assertEqual(self.line.analytic_account_ids_level_1,
                         static_acc)

    def test_transfer_autoclass_string_to_string_and_optional_fix(self):
        """BTRF/2026/00012 flow under the 2026-07-27 ruling: a
        programmatically created transfer AUTO-classifies cross-GL and
        executes STRING TO STRING — the destination's out-of-domain
        values never block funding. Fixing them stays available as
        OPTIONAL hygiene (governed editor, BUD-DIM-CORRECT audit)."""
        env = self.env
        gtype, agroup, dim1 = self.gtype, self.agroup, self.dim1
        gl_b = env['account.account'].create({
            'code': 'RCL62B', 'name': 'Reclassify GL B',
            'user_type_id': env.ref(
                'account.data_account_type_expenses').id,
            'company_id': env.company.id})
        dest = env['beast.budget.line'].create({
            'version_id': self.version.id, 'gl_account_id': gl_b.id,
            'analytic_account_ids_level_1': self.aa_stray.id,
            'amount': 0.0})
        admin = env.ref('base.user_admin')
        Transfer = env['beast.budget.transfer'].with_user(admin)
        transfer = Transfer.create({
            'version_id': self.version.id,
            'source_line_id': self.b_cc1.id,
            'dest_line_id': dest.id,
            'amount': 100.0, 'reason': 'governed cross-GL',
            'evidence_ref': 'FPA-RCL-1'})
        # auto-classified from the facts — no silent standard-flow pass
        self.assertEqual(transfer.transfer_type, 'cross_gl')
        # STRING TO STRING: the stray destination value does NOT block
        transfer.action_execute()
        self.assertEqual(transfer.state, 'done')
        self.assertAlmostEqual(dest.available_amount, 100.0)
        self.assertEqual(dest.analytic_account_ids_level_1,
                         self.aa_stray)   # funded as-is
        # OPTIONAL hygiene: the governed editor still corrects the
        # destination's values, audited
        action = transfer.action_fix_destination_dims()
        wizard = env['beast.budget.reclassify.wizard'].browse(
            action['res_id'])
        self.assertEqual(wizard.line_model, 'beast.budget.line')
        self.assertFalse(wizard.signature_row_ids)   # no duplicate bait
        valid = env['account.analytic.account'].create(
            {'name': 'RCL-VALID', 'code': 'RCL-VALID',
             'group_id': agroup.id})
        wizard.write({'reason': 'align destination to the GL domain',
                      'analytic_account_ids_level_1': valid.id})
        wizard.action_apply_manual()
        self.assertEqual(dest.analytic_account_ids_level_1, valid)
        self.assertTrue(env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.budget.line'),
            ('res_id', '=', dest.id),
            ('action_code', '=', 'BUD-DIM-CORRECT')]))
