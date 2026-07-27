# -*- coding: utf-8 -*-
"""Approvals bridge tests (TESTPLAN T-APR-1 slice, T-APR-3)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestDoaSeedMigration(TransactionCase):
    """T-APR-3: every legacy hr.department.approver row is reproduced in the
    PR-level matrix — department→org mapping, bands, sequence, alternates and
    windows preserved."""

    def setUp(self):
        super().setUp()
        self.dept = self.env['hr.department'].create({'name': 'Beast Test Dept'})
        emp_user = self.env['res.users'].create({'name': 'Legacy Approver', 'login': 'beast_legacy1'})
        self.env['hr.employee'].create({'name': 'Legacy Approver', 'user_id': emp_user.id})
        alt_user = self.env['res.users'].create({'name': 'Legacy Alt', 'login': 'beast_legacy2'})
        self.approver_user = emp_user
        self.alt_user = alt_user
        self.legacy = self.env['hr.department.approver'].create({
            'department_id': self.dept.id,
            'user_id': emp_user.id,
            'alt_user_id': alt_user.id,
            'date_from': '2026-08-01 00:00:00',
            'date_to': '2026-08-15 00:00:00',
            'min_order_amount': 1000,
            'max_order_amount': 250000,
            'sequence': 3,
            'add_self_and_alt': True,
        })

    def test_seed_fidelity(self):
        wizard = self.env['beast.doa.seed.migration'].create({'dry_run': False})
        wizard.action_migrate()
        row = self.env['beast.approval.matrix'].search([
            ('legacy_ref', '=', 'hr.department.approver,%d' % self.legacy.id)])
        self.assertEqual(len(row), 1)
        self.assertEqual(row.stage_code, 'awarded')                    # D9: the PR's real is_approval award stage
        self.assertEqual(row.department_id, self.dept)
        self.assertEqual(row.value_from, 1000)
        self.assertEqual(row.value_to, 250000)
        self.assertEqual(row.sequence, 3)
        self.assertEqual(row.approver_user_id, self.approver_user)
        self.assertEqual(row.alt_user_id, self.alt_user)
        self.assertTrue(row.include_both)
        self.assertTrue(row.alt_date_from and row.alt_date_to)
        self.assertIn(str(self.legacy.id), wizard.report)

    def test_idempotent(self):
        self.env['beast.doa.seed.migration'].create({'dry_run': False}).action_migrate()
        w2 = self.env['beast.doa.seed.migration'].create({'dry_run': False})
        w2.action_migrate()
        rows = self.env['beast.approval.matrix'].search([
            ('legacy_ref', '=', 'hr.department.approver,%d' % self.legacy.id)])
        self.assertEqual(len(rows), 1)          # no duplicates
        self.assertTrue(w2.skipped_count >= 1)

    def test_dry_run_creates_nothing(self):
        before = self.env['beast.approval.matrix'].search_count([])
        wizard = self.env['beast.doa.seed.migration'].create({'dry_run': True})
        wizard.action_migrate()
        self.assertEqual(self.env['beast.approval.matrix'].search_count([]), before)
        self.assertIn('DRY RUN', wizard.report)


@tagged('post_install', '-at_install', 'beast_proc')
class TestApprovalsBridge(TransactionCase):

    def setUp(self):
        super().setUp()
        self.approver = self.env['res.users'].create({
            'name': 'Bridge Approver', 'login': 'beast_bridge_appr', 'email': 'beast_bridge_appr@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('approvals.group_approval_user').id,
                                  self.env.ref('purchase.group_purchase_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.matrix_row = self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': self.approver.id,
        })
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.APR', 'name': 'Approval Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'business_review', 'name': 'Business Review',
                        'is_approval': True}),
                (0, 0, {'sequence': 2, 'code': 'approved', 'name': 'Approved'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'Bridge Target'})

    def test_category_sync_namespaced(self):
        created = self.env['beast.approval.matrix'].sync_approval_categories()
        cat = self.env['approval.category'].search(
            [('beast_stage_code', '=', 'business_review')])
        self.assertEqual(len(cat), 1)
        self.assertTrue(cat.name.startswith('BEAST PR — '))    # R-004 namespacing

    def test_request_resolution_and_callback(self):
        """T-APR-1 slice: matrix resolves approvers; approving the request
        advances the workflow via the engine callback."""
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.APR')
        request = self.env['beast.approval.matrix'].create_request_for(
            instance, 'business_review', amount_sar=5000)
        self.assertEqual(request.beast_instance_id, instance)
        self.assertEqual(request.approver_ids.mapped('user_id'), self.approver)
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_non_beast_approval_cannot_move_beast_state(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.APR')
        stage_before = instance.current_stage_id.code
        plain_cat = self.env['approval.category'].create({
            'name': 'Plain Category', 'approval_minimum': 1})
        request = self.env['approval.request'].create({
            'name': 'Unrelated approval',
            'category_id': plain_cat.id,
            'request_owner_id': self.env.uid,
            'approver_ids': [(0, 0, {'user_id': self.approver.id})],
        })
        request.action_confirm()
        request.with_user(self.approver).action_approve()
        self.assertEqual(instance.current_stage_id.code, stage_before)

    def test_missing_matrix_band_blocks(self):
        from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.APR')
        with self.assertRaises(BeastProcError):
            self.env['beast.approval.matrix'].create_request_for(
                instance, 'nonexistent_stage', amount_sar=5000)


@tagged('post_install', '-at_install', 'beast_proc')
class TestDeadlockEscalationPool(TransactionCase):
    """User ruling 2026-07-27: an approval whose resolved approver set
    collapses to NOBODY (SoD requester-only) escalates to the configured
    pools (default: BEAST super admins + Head of Procurement) instead of
    dead-ending. This class unit-tests the pool resolution; the full
    request flow (SoD needs a record with requester_id) lives in
    beast_proc_pr TestPrDeadlockEscalation."""

    def setUp(self):
        super().setUp()
        self.esc_user = self.env['res.users'].create({
            'name': 'DLK Escalation Authority', 'login': 'beast_dlk_esc',
            'email': 'beast_dlk_esc@beast.test'})
        # config-first pool: a test-owned group registered with an xmlid so
        # the escalation param can name it
        self.pool = self.env['res.groups'].create({
            'name': 'DLK Escalation Pool',
            'users': [(4, self.esc_user.id)]})
        self.env['ir.model.data'].create({
            'name': 'dlk_pool', 'module': 'beast_test_dlk',
            'model': 'res.groups', 'res_id': self.pool.id})
        self.Matrix = self.env['beast.approval.matrix']

    def _set_param(self, value):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_approvals.deadlock_escalation_groups', value)

    def test_configured_pool_resolves(self):
        self._set_param('beast_test_dlk.dlk_pool')
        self.assertEqual(self.Matrix._deadlock_escalation_users(None),
                         self.esc_user)

    def test_root_and_unknown_xmlids_excluded(self):
        # root (uid 1) never receives escalated tickets; unknown xmlids
        # are skipped, not fatal
        self.pool.write({'users': [(4, 1)]})
        self._set_param('beast_test_dlk.dlk_pool,beast_test_dlk.missing')
        self.assertEqual(self.Matrix._deadlock_escalation_users(None),
                         self.esc_user)

    def test_default_param_names_admin_and_head_procurement(self):
        """With no param set, the pools are the BEAST super admins AND
        the Head of Procurement (both groups' members, root excluded)."""
        self.env['ir.config_parameter'].sudo().search([
            ('key', '=', 'beast_approvals.deadlock_escalation_groups')
        ]).unlink()
        admin_g = self.env.ref('beast_proc_core.group_beast_admin')
        head_g = self.env.ref('beast_proc_core.group_role_head_procurement')
        head_user = self.env['res.users'].create({
            'name': 'DLK Head Proc', 'login': 'beast_dlk_head',
            'email': 'beast_dlk_head@beast.test',
            'groups_id': [(4, head_g.id)]})
        users = self.Matrix._deadlock_escalation_users(None)
        self.assertIn(head_user, users)
        expected = (admin_g.users | head_g.users).filtered(
            lambda u: u.active and u.id != 1)
        self.assertEqual(users, expected)

    def test_empty_pool_resolves_nobody(self):
        self.pool.write({'users': [(5, 0, 0)]})
        self._set_param('beast_test_dlk.dlk_pool')
        self.assertFalse(self.Matrix._deadlock_escalation_users(None))
