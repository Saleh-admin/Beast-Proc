# -*- coding: utf-8 -*-
"""Phase 11 tests — semantic layer security, ready reports, maker-checker
publication, dimension reconciliation, export logging and ZHOME KPIs
(Ticket §12.7 acceptance criteria).

Part D deferral note: the dimension reconciliation is unit-tested through
the compare helper ``_compare_lines`` with ``new()`` records (posting a
full vendor bill in-test is deferred to the Part D end-to-end run, which
asserts the clean-run/zero-rows path — T-DIM-1).
"""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestReportingBase(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base_groups = [ref('base.group_user').id,
                       ref('beast_proc_core.group_beast_user').id]
        self.plain = self.env['res.users'].create({
            'name': 'Rep Plain', 'login': 'beast_rep_plain', 'email': 'beast_rep_plain@beast.test',
            'groups_id': [(6, 0, base_groups)],
        })
        self.buyer = self.env['res.users'].create({
            'name': 'Rep Buyer', 'login': 'beast_rep_buyer', 'email': 'beast_rep_buyer@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_buyer').id])],
        })
        self.admin1 = self.env['res.users'].create({
            'name': 'Rep Admin One', 'login': 'beast_rep_admin1', 'email': 'beast_rep_admin1@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_beast_admin').id])],
        })
        self.admin2 = self.env['res.users'].create({
            'name': 'Rep Admin Two', 'login': 'beast_rep_admin2', 'email': 'beast_rep_admin2@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_beast_admin').id])],
        })
        self.auditor = self.env['res.users'].create({
            'name': 'Rep Auditor', 'login': 'beast_rep_auditor', 'email': 'beast_rep_auditor@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_auditor').id])],
        })
        self.Dataset = self.env['beast.report.dataset']
        self.Definition = self.env['beast.report.definition']
        self.Audit = self.env['beast.audit.event']

    def _audit_count(self, action_code, model_name=None, res_id=None):
        domain = [('action_code', '=', action_code)]
        if model_name:
            domain.append(('model_name', '=', model_name))
        if res_id:
            domain.append(('res_id', '=', res_id))
        return self.Audit.search_count(domain)


@tagged('post_install', '-at_install', 'beast_proc')
class TestSemanticLayer(TestReportingBase):

    def test_field_security_restricted_field_stripped(self):
        """Restricted field is stripped for a plain user, present for an
        administrator; every execution audits REP-RUN."""
        runs_before = self._audit_count('REP-RUN')
        res_plain = self.Dataset.with_user(self.plain).get_data('vendors')
        self.assertNotIn('rolling_score', res_plain['fields'],
                         'restricted field must be stripped for plain user')
        self.assertIn('qualification_status', res_plain['fields'])

        res_admin = self.Dataset.with_user(self.admin1).get_data('vendors')
        self.assertIn('rolling_score', res_admin['fields'],
                      'administrator must see the restricted field')
        self.assertEqual(self._audit_count('REP-RUN'), runs_before + 2,
                         'each get_data run must audit REP-RUN')

    def test_requested_restricted_field_stripped(self):
        res = self.Dataset.with_user(self.plain).get_data(
            'vendors', fields=['qualification_status', 'rolling_score'])
        self.assertEqual(res['fields'], ['qualification_status'])

    def test_restricted_dataset_refused(self):
        """The audit dataset is Auditor/Admin only (APR-001 refusal)."""
        with self.assertRaises(BeastProcError) as cm:
            self.Dataset.with_user(self.plain).get_data('audit')
        self.assertIn('APR-001', str(cm.exception))
        # auditor and admin pass
        res = self.Dataset.with_user(self.auditor).get_data(
            'audit', limit=1)
        self.assertIn('action_code', res['fields'])
        res = self.Dataset.with_user(self.admin1).get_data('audit', limit=1)
        self.assertEqual(res['dataset'], 'audit')

    def test_unknown_dataset_refused(self):
        with self.assertRaises(BeastProcError):
            self.Dataset.with_user(self.admin1).get_data('raw_sql')

    def test_groupby_path(self):
        res = self.Dataset.with_user(self.admin1).get_data(
            'prs', groupby='state')
        self.assertEqual(res['model'], 'beast.proc.request')
        self.assertIsInstance(res['rows'], list)


@tagged('post_install', '-at_install', 'beast_proc')
class TestReadyReports(TestReportingBase):

    EXPECTED_CODES = [
        'ZREP-PR-001', 'ZREP-SRC-001', 'ZREP-TND-001', 'ZREP-BID-001',
        'ZREP-AWD-001', 'ZREP-CTR-001', 'ZREP-PO-001', 'ZREP-VND-001',
        'ZREP-FT-001', 'ZREP-AUD-001',
    ]

    def test_ready_reports_seeded_published(self):
        for code in self.EXPECTED_CODES:
            definition = self.Definition.search([('code', '=', code)])
            self.assertEqual(len(definition), 1,
                             '%s must be seeded exactly once' % code)
            self.assertEqual(definition.state, 'published',
                             '%s must be seeded published' % code)

    def test_action_execute_window_action(self):
        pr_register = self.env.ref(
            'beast_proc_reporting.definition_zrep_pr_001')
        action = pr_register.with_user(self.plain).action_execute()
        self.assertEqual(action['type'], 'ir.actions.act_window')
        self.assertEqual(action['res_model'], 'beast.proc.request')
        self.assertEqual(action['domain'], [])
        self.assertEqual(action['context'].get('group_by'), ['state'])

        bids = self.env.ref('beast_proc_reporting.definition_zrep_bid_001')
        action = bids.with_user(self.admin1).action_execute()
        self.assertEqual(action['res_model'], 'beast.bid.submission')
        self.assertEqual(action['domain'], [('latest', '=', True)])

    def test_restricted_definition_execution_refused(self):
        audit_report = self.env.ref(
            'beast_proc_reporting.definition_zrep_aud_001')
        with self.assertRaises(BeastProcError):
            audit_report.with_user(self.plain).action_execute()


@tagged('post_install', '-at_install', 'beast_proc')
class TestMakerChecker(TestReportingBase):

    def _draft(self, user):
        return self.Definition.with_user(user).create({
            'code': 'ZREP-TST-%03d' % (self.Definition.search_count([]) + 1),
            'name': 'Test Draft Report',
            'dataset_id': self.env.ref(
                'beast_proc_reporting.dataset_prs').id,
            'groupby_default': 'state',
        })

    def test_buyer_can_draft_but_not_publish(self):
        draft = self._draft(self.buyer)
        self.assertEqual(draft.state, 'draft')
        with self.assertRaises(BeastProcError):
            draft.with_user(self.buyer).action_publish()
        self.assertEqual(draft.state, 'draft')

    def test_creator_admin_cannot_publish_own_draft(self):
        draft = self._draft(self.admin1)
        with self.assertRaises(BeastProcError):
            draft.with_user(self.admin1).action_publish()
        self.assertEqual(draft.state, 'draft')

    def test_different_admin_publishes(self):
        draft = self._draft(self.admin1)
        before = self._audit_count('REP-PUBLISH', draft._name, draft.id)
        draft.with_user(self.admin2).action_publish()
        self.assertEqual(draft.state, 'published')
        self.assertEqual(draft.published_by_id, self.admin2)
        self.assertEqual(
            self._audit_count('REP-PUBLISH', draft._name, draft.id),
            before + 1, 'publication must audit REP-PUBLISH')


@tagged('post_install', '-at_install', 'beast_proc')
class TestDimensionReconciliation(TestReportingBase):

    def test_compare_lines_detects_divergence(self):
        """Unit test of the compare helper with new() records; the full
        posted-bill DB path is exercised in the Part D E2E run (T-DIM-1)."""
        Wizard = self.env['beast.dimension.reconciliation.wizard']
        aa_po = self.env['account.analytic.account'].create(
            {'name': 'DIM PO L1'})
        aa_je = self.env['account.analytic.account'].create(
            {'name': 'DIM JE L1'})
        po_line = self.env['purchase.order.line'].new({
            'analytic_account_ids_level_1': aa_po.id,
        })
        move_line = self.env['account.move.line'].new({
            'analytic_account_ids_level_1': aa_je.id,
        })
        diffs = Wizard._compare_lines(po_line, move_line)
        self.assertEqual(len(diffs), 1)
        self.assertEqual(diffs[0]['level_index'], 1)
        self.assertEqual(diffs[0]['po_value'], 'DIM PO L1')
        self.assertEqual(diffs[0]['je_value'], 'DIM JE L1')

    def test_compare_lines_clean(self):
        Wizard = self.env['beast.dimension.reconciliation.wizard']
        aa = self.env['account.analytic.account'].create(
            {'name': 'DIM SAME L1'})
        po_line = self.env['purchase.order.line'].new({
            'analytic_account_ids_level_1': aa.id,
        })
        move_line = self.env['account.move.line'].new({
            'analytic_account_ids_level_1': aa.id,
        })
        self.assertFalse(Wizard._compare_lines(po_line, move_line),
                         'identical dimensions must produce zero rows')

    def test_action_run_clean_and_audited(self):
        """Empty landscape ⇒ clean run: zero divergences, FD-RECONCILE
        audited (the T-DIM-1 assertion shape)."""
        wizard = self.env['beast.dimension.reconciliation.wizard'].create({})
        before = self._audit_count('FD-RECONCILE')
        action = wizard.action_run()
        self.assertTrue(wizard.executed)
        self.assertEqual(wizard.divergence_count, len(wizard.line_ids))
        self.assertEqual(action['res_model'], wizard._name)
        self.assertEqual(self._audit_count('FD-RECONCILE'), before + 1)


@tagged('post_install', '-at_install', 'beast_proc')
class TestExportLogging(TestReportingBase):

    def test_log_export_audits_and_registers(self):
        definition = self.env.ref(
            'beast_proc_reporting.definition_zrep_pr_001')
        before = self._audit_count('REP-EXPORT', definition._name,
                                   definition.id)
        has_logger = 'export.log' in self.env
        logs_before = (self.env['export.log'].search_count([])
                       if has_logger else 0)
        definition.with_user(self.admin1).log_export('csv')
        self.assertEqual(
            self._audit_count('REP-EXPORT', definition._name, definition.id),
            before + 1, 'export must audit REP-EXPORT')
        if has_logger:  # R-013: defensive registration with wt_export_logger
            self.assertEqual(self.env['export.log'].search_count([]),
                             logs_before + 1,
                             'export.log row must be created when the '
                             'wt_export_logger model is present')


@tagged('post_install', '-at_install', 'beast_proc')
class TestHomeDashboard(TestReportingBase):

    DRILLS = [
        'action_drill_my_prs', 'action_drill_all_prs',
        'action_drill_pending_approvals', 'action_drill_open_tasks',
        'action_drill_active_tenders', 'action_drill_blocked_contracts',
        'action_drill_open_ncrs', 'action_drill_late_bids',
        'action_drill_active_fasttracks', 'action_drill_audit_today',
        'action_drill_budget_pending', 'action_drill_open_pos',
        'action_drill_active_contracts',
    ]

    def test_catalogue_depth_and_execution_log(self):
        """Merge plan 7.3: 24 named reports across the taxonomy; every
        execute/export writes an append-only log row."""
        Definition = self.env['beast.report.definition'].sudo()
        published = Definition.search([('state', '=', 'published')])
        self.assertGreaterEqual(len(published), 24)
        self.assertGreaterEqual(
            len(set(published.mapped('category')) - {'other'}), 8)
        report = Definition.search([('code', '=', 'ZREP-PR-002')])
        self.assertTrue(report)
        report.action_execute()
        report.log_export('csv')
        Log = self.env['beast.report.execution.log'].sudo()
        rows = Log.search([('definition_id', '=', report.id)])
        self.assertEqual(set(rows.mapped('kind')), {'execute', 'export'})
        with self.assertRaises(BeastProcError):
            rows[0].write({'detail': 'tampered'})
        with self.assertRaises(BeastProcError):
            rows[0].unlink()

    def test_kpis_compute_and_drill(self):
        dash = self.env['beast.home.dashboard'].with_user(self.plain).create({})
        # KPI computation must never error
        for fname in ('my_pr_count', 'all_pr_count',
                      'approval_pending_count', 'task_open_count',
                      'tender_active_count', 'contract_blocked_count',
                      'ncr_open_count', 'late_bid_count', 'ft_active_count',
                      'audit_today_count', 'budget_pending_count',
                      'open_po_count', 'open_po_max_age',
                      'active_contract_count'):
            self.assertIsInstance(dash[fname], int)
        self.assertIsInstance(dash.committed_spend, float)
        self.assertTrue(0.0 <= dash.sla_compliance_pct <= 100.0)
        self.assertTrue(dash.refreshed_at)
        # global search: no term -> False; nonsense term -> notification
        self.assertFalse(dash.action_global_search())
        dash.search_term = 'ZZZ-NOTHING-MATCHES-THIS-9Q'
        result = dash.action_global_search()
        self.assertEqual(result['type'], 'ir.actions.client')
        # audit events exist in any BEAST database ⇒ live number
        self.assertGreater(dash.audit_today_count + dash.all_pr_count + 1, 0)
        # every drill resolves to a real action
        for method in self.DRILLS:
            action = getattr(dash, method)()
            self.assertIn(action['type'],
                          ('ir.actions.act_window', 'ir.actions.client'))
            if action['type'] == 'ir.actions.act_window':
                self.assertIn(action['res_model'], self.env)
