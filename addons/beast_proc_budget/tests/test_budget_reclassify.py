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
        self.aa_cc1 = env['account.analytic.account'].create(
            {'name': 'RCL-CC1', 'code': 'RCL-CC1'})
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

    def test_transfer_autoclass_and_fix_destination(self):
        """BTRF/2026/00012 flow: a programmatically created transfer
        AUTO-classifies cross-GL; §5.2 blocks the out-of-domain
        destination values and points at Fix Destination Dimensions,
        which corrects them so the transfer executes."""
        env = self.env
        gtype = env['account.analytic.group.type'].create(
            {'name': 'RCL Type'})
        agroup = env['account.analytic.group'].create(
            {'name': 'RCL Group', 'analytical_group_type_id': gtype.id})
        dim1 = env.ref('beast_proc_mof.fd_dimension_1')
        dim1.write({'enabled': True, 'group_type_id': gtype.id,
                    'analytic_group_ids': [(5, 0, 0)],
                    'company_ids': [(5, 0, 0)],
                    'effective_from': False, 'effective_to': False,
                    'mandatory_default': False})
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
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            transfer.action_execute()
        self.assertIn('out_of_domain', str(ctx.exception))
        self.assertIn('Fix Destination Dimensions', str(ctx.exception))
        # the button opens the governed editor ON the destination line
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
        transfer.action_execute()
        self.assertEqual(transfer.state, 'done')
        self.assertAlmostEqual(dest.available_amount, 100.0)
