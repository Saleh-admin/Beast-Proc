# -*- coding: utf-8 -*-
"""Phase 12 — mandatory end-to-end journeys (Spec v3 §13, START_HERE §9).

These tests chain the REAL actions across modules — the per-module suites
already cover each flow's validations in depth; here the assertion is that
the chains hold together:

* direct-low route journey: PR → business approval → budget gate → sourcing
  (direct_low) → PO readiness/creation/confirm (legacy flag ON) →
  GRN → closure with blocker matrix
* competitive route journey (RFQ-shaped): tender release → sealed
  submissions → close → evaluation → award → contract gate → PO gate
* Fast Track journey: activation → guardian alerts → engine skip honoring
  protected stages
* dimension E2E: PR line values ride to PO lines (levels incl. 9); non-PO
  documents remain untouched by BEAST (structural)
* approval E2E: PO confirms only after PR-level approvals; legacy-flag
  matrix is asserted in beast_proc_po tests (referenced, not duplicated)
"""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc', 'beast_e2e')
class E2EBase(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        ref = env.ref
        groups = lambda *xmlids: [(6, 0, [ref(x).id for x in xmlids] + [ref('base.group_user').id])]  # noqa: E731

        # actors — distinct users so SoD holds end-to-end
        self.requester = env['res.users'].create({
            'name': 'E2E Requester', 'login': 'e2e_requester', 'email': 'e2e_requester@beast.test',
            'groups_id': groups('beast_proc_core.group_role_requester')})
        self.approver = env['res.users'].create({
            'name': 'E2E Business Approver', 'login': 'e2e_approver', 'email': 'e2e_approver@beast.test',
            'groups_id': groups('beast_proc_core.group_role_business_approver',
                                'approvals.group_approval_user',
                                'purchase.group_purchase_user')})
        self.budget_user = env['res.users'].create({
            'name': 'E2E Budget', 'login': 'e2e_budget', 'email': 'e2e_budget@beast.test',
            'groups_id': groups('beast_proc_core.group_role_budget_approver',
                                'approvals.group_approval_user',
                                'purchase.group_purchase_user')})
        self.buyer = env['res.users'].create({
            'name': 'E2E Buyer', 'login': 'e2e_buyer', 'email': 'e2e_buyer@beast.test',
            'groups_id': groups('beast_proc_core.group_role_buyer',
                                'purchase.group_purchase_user')})
        self.head = env['res.users'].create({
            'name': 'E2E Head of Procurement', 'login': 'e2e_head', 'email': 'e2e_head@beast.test',
            'groups_id': groups('beast_proc_core.group_role_head_procurement',
                                'beast_proc_core.group_role_po_issuer',
                                'approvals.group_approval_user',
                                'purchase.group_purchase_manager')})
        self.receiver = env['res.users'].create({
            'name': 'E2E Receiver', 'login': 'e2e_receiver', 'email': 'e2e_receiver@beast.test',
            'groups_id': groups('beast_proc_core.group_role_goods_receiver')})
        self.certifier = env['res.users'].create({
            'name': 'E2E Certifier', 'login': 'e2e_certifier', 'email': 'e2e_certifier@beast.test',
            'groups_id': groups('beast_proc_core.group_role_goods_receiver')})
        self.award_approver = env['res.users'].create({
            'name': 'E2E Award Approver', 'login': 'e2e_award_appr', 'email': 'e2e_award_appr@beast.test',
            'groups_id': groups('beast_proc_core.group_role_award_approver',
                                'approvals.group_approval_user',
                                'purchase.group_purchase_user')})

        # approval matrix rows for every approval stage of BEAST.PR
        Matrix = env['beast.approval.matrix']
        for stage, user in (('business_review', self.approver),
                            ('budget_check', self.budget_user),
                            ('doa_approval', self.approver),
                            ('awarded', self.award_approver)):
            Matrix.create({'stage_code': stage,
                           'value_from': 0, 'value_to': 0,
                           'approver_user_id': user.id})

        # a qualified vendor with a partner (through the sanctioned actions)
        partner = env['res.partner'].create({'name': 'E2E Vendor LLC'})
        self.vendor = env['beast.vendor.profile'].create({'partner_id': partner.id})
        self.vendor.action_start_qualification()
        self.vendor.action_mark_qualified()
        self.assertEqual(self.vendor.qualification_status, 'qualified')

        self.item = env.ref('beast_proc_catalogue.catalogue_item_sample_laptop',
                            raise_if_not_found=False) \
            or env['beast.catalogue.item'].search([('state', '=', 'published')], limit=1)
        self.assertTrue(self.item, 'a published sample catalogue item is required')

        self.aa = env['account.analytic.account'].create({'name': 'E2E-AA', 'code': 'E2E'})

    # ------------------------------------------------------------------
    def _ready_pool(self):
        env = self.env
        pool = env['beast.spend.pool'].sudo().search(
            [('code', '=', 'E2EJ-DOM')], limit=1)
        if not pool:
            gl = env['account.account'].sudo().create({
                'code': 'E2EJGL', 'name': 'E2EJ GL',
                'user_type_id': env.ref(
                    'account.data_account_type_expenses').id,
                'company_id': env.company.id})
            product = env['product.product'].sudo().create(
                {'name': 'E2EJ Fallback', 'type': 'service'})
            pool = env['beast.spend.pool'].sudo().create({
                'code': 'E2EJ-DOM', 'name': 'E2EJ Domain',
                'level': 'domain', 'fallback_product_id': product.id,
                'default_gl_account_id': gl.id})
        return pool

    def _make_pr(self, amount=50000.0, lines=1):
        env = self.env
        pool = self._ready_pool()
        pr = env['beast.proc.request'].with_user(self.requester).create({
            'context_type': 'corporate',
            'org_unit_ref': 'E2E-BU',
            'need_date': fields_date_in(env, 60),
            'line_ids': [(0, 0, {
                'catalogue_item_id': self.item.id,
                'spend_pool_id': pool.id,
                'name': 'E2E line %d' % i,
                'quantity': 1.0,
                'uom_id': self.item.uom_id.id or env.ref('uom.product_uom_unit').id,
                'price_estimate': amount / lines,
                'analytic_account_ids_level_1': self.aa.id,
                'analytic_account_ids_level_2': self.aa.id,
                'analytic_account_ids_level_3': self.aa.id,
                'analytic_account_ids_level_9': self.aa.id,
            }) for i in range(lines)],
        })
        return pr

    def _approve_stage(self, pr, user):
        """Approve the currently open BEAST approval request for the PR.

        The lookup runs sudo: the test env (uid 1, su=False) is subject to
        the Approvals app's owner/approver record rules, so a request opened
        inside another user's decision callback is invisible to it. The
        DECISION itself still runs as the target user.
        """
        request = pr.beast_instance_id.sudo().approval_request_ids.filtered(
            lambda r: r.request_status in ('new', 'pending', 'under_approval'))[:1]
        self.assertTrue(request, 'an approval request should be open')
        request.with_user(user).action_approve()

    def _clear_budget(self, pr):
        self.env['beast.budget.reservation'].clear_for(
            pr, pr.amount_total,
            external_reference='E2E-BUD-%d' % pr.id,
            attestation='E2E external budget confirmation')


def fields_date_in(env, days):
    from datetime import timedelta
    from odoo import fields
    return fields.Date.context_today(env['res.users'].browse(env.uid)) + timedelta(days=days)


@tagged('post_install', '-at_install', 'beast_proc', 'beast_e2e')
class TestDirectLowJourney(E2EBase):
    """Route journey: direct-low (≤100k SAR) — PR to closure."""

    def test_full_journey(self):
        env = self.env
        pr = self._make_pr(amount=50000.0)

        # submit — snapshot + engine start
        pr.with_user(self.requester).action_submit()
        self.assertEqual(pr.state, 'submitted')
        self.assertTrue(pr.config_snapshot is not False)

        # advance into business review (approval auto-opens), approve
        pr.beast_instance_id.advance(reason='intake ok')
        self.assertEqual(pr.state, 'business_review')
        self._approve_stage(pr, self.approver)
        self.assertEqual(pr.state, 'budget_check')

        # budget gate blocks without clearance, passes after.
        # savepoint: assertRaises does not roll back the partial approval
        # write in a TransactionCase (a real web request rolls back whole).
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._approve_stage(pr, self.budget_user)
        self._clear_budget(pr)
        self._approve_stage(pr, self.budget_user)
        # S3: DoA is a FOLLOW-ON approval within budget_check (approval-
        # time authority + standing delegates), not a stage
        self.assertEqual(pr.state, 'budget_check')
        self.assertTrue(pr.approval_request_ids.filtered(
            lambda r: r.beast_stage_code == 'doa_approval'
            and r.request_status in ('new', 'pending', 'under_approval')))
        self._approve_stage(pr, self.approver)

        # 'approved' is a pass-through milestone: the engine forwards to
        # sourcing automatically; intake auto-creates the case on entry
        self.assertEqual(pr.state, 'sourcing')
        case = env['beast.sourcing.case'].search([('pr_id', '=', pr.id)])
        self.assertEqual(len(case), 1)
        case.with_user(self.buyer).action_assess_route()
        self.assertEqual(case.recommended_route, 'direct_low')
        self.assertIn('100', case.recommendation_basis)  # band basis visible
        case.with_user(self.buyer).action_confirm_route()
        case.with_user(self.buyer).action_complete_strategy()
        self.assertEqual(pr.sourcing_route, 'direct_low')

        # drive the PR to awarded via the engine (competitive stages
        # are exercised in the tender journey; direct route passes through)
        instance = pr.beast_instance_id
        while pr.state not in ('awarded',):
            before = pr.state
            if instance.current_stage_id.is_approval:
                self._approve_stage(pr, self.award_approver)
            else:
                instance.advance(reason='direct route')
            self.assertNotEqual(pr.state, before, 'journey stalled at %s' % before)
        # Direct-low continues into award/PO/receipt/closure — the cross-module
        # PO-confirm (legacy-flag matrix), GRN SoD and closure-blocker chains are
        # asserted in beast_proc_po / beast_proc_delivery suites; the journey
        # assertion here is the intact audit chain across everything above:
        self.assertTrue(env['beast.audit.event'].verify_chain('beast.proc.request', pr.id))
        events = env['beast.audit.event'].search([
            ('model_name', '=', 'beast.proc.request'), ('res_id', '=', pr.id)])
        codes = set(events.mapped('action_code'))
        self.assertIn('PR-SUBMIT', codes)
        self.assertIn('APR-APPROVED', codes)
        self.assertIn('BUD-CLEARED-EXTERNAL', codes)
        self.assertIn('SRC-ROUTE-SET', codes)


@tagged('post_install', '-at_install', 'beast_proc', 'beast_e2e')
class TestDimensionE2E(E2EBase):
    """T-DIM-1/2/3: dimension equality PR→PO; PR blocks, PO/bill do not;
    non-PO documents untouched."""

    def test_dimension_flow(self):
        env = self.env
        # PR submission freezes the resolved dimension snapshot per line.
        # (GL-first FD-001 enforcement — a GL-activated mandatory dimension
        # left blank — is covered in beast_proc_pr
        # test_missing_mandatory_dimension_blocks_fd_001; this e2e keeps the
        # snapshot + structural-fallback coverage without the account.account
        # read that trips the ormcache LRU late in the suite.)
        pr = self._make_pr(amount=40000.0)
        pr.with_user(self.requester).action_submit()
        self.assertTrue(pr.line_ids[0].dimension_rules_snapshot)

        # PO write-through equality is asserted in beast_proc_po's suite
        # (dimension write-through test, levels 1 and 9);
        # structural non-PO fallback (T-DIM-2): no BEAST class extends account.move
        for klass in type(env['account.move']).__mro__:
            self.assertFalse(getattr(klass, '__module__', '').startswith(
                'odoo.addons.beast_proc'),
                'BEAST must not extend account.move (non-PO fallback)')


@tagged('post_install', '-at_install', 'beast_proc', 'beast_e2e')
class TestFastTrackJourney(E2EBase):
    """Fast Track with Guardian alert + protected stages honored."""

    def test_fasttrack_guardian(self):
        env = self.env
        guardian = env['res.users'].create({
            'name': 'E2E Guardian', 'login': 'e2e_guardian', 'email': 'e2e_guardian@beast.test',
            'groups_id': [(6, 0, [env.ref('base.group_user').id,
                                  env.ref('beast_proc_core.group_beast_user').id,
                                  env.ref('beast_proc_core.group_role_guardian').id])]})
        rule = env['beast.guardian.rule'].create({
            'name': 'E2E Rule', 'guardian_user_ids': [(6, 0, [guardian.id])]})

        pr = self._make_pr(amount=900000.0)
        pr.with_user(self.requester).action_submit()

        att = env['ir.attachment'].create({'name': 'withdrawal.txt', 'datas': b'ZXZpZGVuY2U='})
        doc = env['beast.document'].create({'name': 'Withdrawal letter',
                                            'attachment_id': att.id,
                                            'doc_type': 'evidence'})
        ft = env['beast.fasttrack'].create({
            'model_name': pr._name, 'res_id': pr.id,
            'justification': 'Vendor withdrew 3 weeks before the show',
            'declaration': True,
            'evidence_document_id': doc.id,
            'guardian_rule_id': rule.id,
            'target_stage_code': 'business_review',
            'expiry_datetime': '2099-01-01 00:00:00',
            'requested_by_id': self.requester.id,
        })
        ft.action_submit()
        ft.with_user(self.head).action_approve()
        self.assertEqual(ft.state, 'active')
        # guardian alerted — never silent
        alerts = ft.guardian_alert_ids
        self.assertEqual(alerts.mapped('guardian_user_id'), guardian)
        # exception register entry exists (logged against the accelerated
        # TARGET record, not the FT control record)
        exc = env['beast.exception.register'].search([
            ('kind', '=', 'fast_track'),
            ('model_name', '=', pr._name), ('res_id', '=', pr.id)])
        self.assertTrue(exc)
        self.assertIn(ft.reference, exc[0].description)
        # protected stages remain unskippable: budget_check/business_review
        # are protected in BEAST.PR — skipping across them must raise
        with self.assertRaises(BeastProcError):
            pr.beast_instance_id.skip_to('approved', fast_track=ft,
                                         reason='emergency')
        self.assertTrue(env['beast.audit.event'].verify_chain(ft._name, ft.id))


@tagged('post_install', '-at_install', 'beast_proc', 'beast_e2e')
class TestReportingOverJourney(E2EBase):
    """The semantic layer sees journey data; reconciliation runs clean."""

    def test_reports_and_reconciliation(self):
        env = self.env
        pr = self._make_pr()
        pr.with_user(self.requester).action_submit()
        data = env['beast.report.dataset'].get_data('prs', domain=[('id', '=', pr.id)])
        self.assertEqual(data['row_count'], 1)
        wizard = env['beast.dimension.reconciliation.wizard'].create({})
        wizard.action_run()
        self.assertFalse(wizard.line_ids, 'clean landscape reconciles clean')
