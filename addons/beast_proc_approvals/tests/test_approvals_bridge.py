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
            'business_case': 'soundstorm',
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
        self.assertEqual(row.stage_code, 'award')                      # D9: final authority step
        self.assertEqual(row.business_case, 'soundstorm')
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
            'business_case': 'normal',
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
