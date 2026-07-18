# -*- coding: utf-8 -*-
"""Sourcing route engine tests (flow 9.4 acceptance criteria).

Covers: value-band recommendations from the published SOURCING.ROUTES
config; framework priority over bands; urgency (lead-time) route with and
without qualified vendors; deviation control (documented reason THR-001 +
Head of Procurement approval APR-001 + SRC-ROUTE-DEVIATION audit);
minimum-qualified-vendor market validation; strategy completion advancing
the PR through the engine; missing published policy → APR-001;
auto-intake case creation on entering the sourcing stage; anti-splitting
warning; framework coverage rule unit checks.

Test setup writes the PR state through the sanctioned engine path
(``beast.workflow.instance._enter_stage``) — never a bare state write.
"""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestSourcingRoute(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Case = self.env['beast.sourcing.case']
        self.Coverage = self.env['beast.framework.coverage']
        self.Audit = self.env['beast.audit.event']
        self.item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')  # IT-HW
        self.uom_unit = self.env.ref('uom.product_uom_unit')
        self.wf = self.env.ref('beast_proc_pr.workflow_beast_pr')
        self.policy_version = self.env.ref(
            'beast_proc_sourcing.config_sourcing_routes_v1')
        group_user = self.env.ref('base.group_user')
        beast_user = self.env.ref('beast_proc_core.group_beast_user')
        buyer_group = self.env.ref('beast_proc_core.group_role_buyer')
        head_group = self.env.ref('beast_proc_core.group_role_head_procurement')
        self.buyer_user = self.env['res.users'].create({
            'name': 'SRC Test Buyer', 'login': 'src_test_buyer', 'email': 'src_test_buyer@beast.test',
            'groups_id': [(6, 0, [group_user.id, beast_user.id, buyer_group.id])],
        })
        self.head_user = self.env['res.users'].create({
            'name': 'SRC Test Head', 'login': 'src_test_head', 'email': 'src_test_head@beast.test',
            'groups_id': [(6, 0, [group_user.id, beast_user.id, head_group.id])],
        })
        self._org_seq = 0

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _make_pr_in_sourcing(self, total, item=None, need_days=60,
                             org_unit=None):
        """Create a PR with one line hitting ``total`` and move it to the
        'sourcing' stage through the sanctioned engine path."""
        item = item or self.item
        if org_unit is None:
            self._org_seq += 1
            org_unit = 'OU-SRC-%02d' % self._org_seq
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'org_unit_ref': org_unit,
            # context_today: the SAME clock the route engine uses to count
            # days-to-need — fields.Date.today() is the UTC date and drifts
            # one day behind around midnight in an eastern user timezone
            'need_date': fields.Date.context_today(self.env.user)
            + timedelta(days=need_days),
            'line_ids': [(0, 0, {
                'name': 'Sourcing test line',
                'catalogue_item_id': item.id,
                'quantity': 1.0,
                'uom_id': self.uom_unit.id,
                'price_estimate': total,
            })],
        })
        pr.write({'submitted_at': fields.Datetime.now()})
        instance = self.env['beast.workflow.instance'].create({
            'workflow_id': self.wf.id,
            'model_name': pr._name,
            'res_id': pr.id,
        })
        instance._enter_stage(self.wf.get_stage('sourcing'))
        return pr

    def _case_for(self, pr):
        case = self.Case.search([('pr_id', '=', pr.id)], limit=1)
        self.assertTrue(case, 'auto-intake must open a case at sourcing entry')
        return case

    def _make_qualified_vendor(self, name, categories='IT-HW'):
        partner = self.env['res.partner'].create({'name': name})
        return self.env['beast.vendor.profile'].create({
            'partner_id': partner.id,
            'qualification_status': 'qualified',
            'categories': categories,
        })

    def _make_active_coverage(self, vendor, **vals):
        today = fields.Date.context_today(self.env.user)
        coverage = self.Coverage.create(dict({
            'name': 'FWK IT Hardware 2026',
            'vendor_profile_id': vendor.id,
            'categories': 'IT-HW',
            'date_from': today - timedelta(days=10),
            'date_to': today + timedelta(days=100),
            'ceiling_amount': 1000000.0,
        }, **vals))
        coverage.action_activate()
        return coverage

    def _audit_count(self, record, action_code):
        return self.Audit.search_count([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('action_code', '=', action_code)])

    # ------------------------------------------------------------------
    # Auto-intake
    # ------------------------------------------------------------------
    def test_auto_intake_creates_single_case_with_buyer(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        self.assertEqual(case.state, 'intake')
        self.assertTrue(case.reference.startswith('SRC/'))
        self.assertIn(case.buyer_id,
                      self.env.ref('beast_proc_core.group_role_buyer').users)
        # idempotent: a second intake returns the same case
        again = self.Case.create_for_pr(pr)
        self.assertEqual(again, case)
        self.assertEqual(self.Case.search_count([('pr_id', '=', pr.id)]), 1)

    # ------------------------------------------------------------------
    # Value bands (config-driven)
    # ------------------------------------------------------------------
    def test_band_recommendations(self):
        expectations = [
            (50000.0, 'direct_low'),
            (380000.0, 'rfq'),
            (1600000.0, 'rfp'),
            (8500000.0, 'tender'),
        ]
        for total, route in expectations:
            pr = self._make_pr_in_sourcing(total)
            case = self._case_for(pr)
            case.action_assess_route()
            self.assertEqual(
                case.recommended_route, route,
                'amount %s must recommend %s' % (total, route))
            self.assertEqual(case.state, 'route_assessment')
            # AC: recommendation explains rule basis + names the policy
            self.assertTrue(case.recommendation_basis)
            self.assertIn('band', case.recommendation_basis)
            self.assertIn('SOURCING.ROUTES v1', case.recommendation_basis)
            self.assertEqual(self._audit_count(case, 'SRC-ROUTE-ASSESS'), 1)

    # ------------------------------------------------------------------
    # Framework priority
    # ------------------------------------------------------------------
    def test_framework_priority_over_value_band(self):
        vendor = self._make_qualified_vendor('FWK Vendor Co')
        coverage = self._make_active_coverage(vendor)
        self.assertEqual(coverage.state, 'active')
        self.assertEqual(self._audit_count(coverage, 'SRC-FWK-ACTIVATE'), 1)
        pr = self._make_pr_in_sourcing(380000.0)  # rfq band without coverage
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'framework_calloff')
        self.assertEqual(case.framework_coverage_id, coverage)
        # basis names the framework and why it applies
        self.assertIn(coverage.name, case.recommendation_basis)
        self.assertIn('ceiling', case.recommendation_basis)

    def test_framework_coverage_rule(self):
        vendor = self._make_qualified_vendor('FWK Rule Vendor')
        coverage = self._make_active_coverage(
            vendor, ceiling_amount=100000.0, consumed_amount=0.0)
        company = self.env.company
        self.assertTrue(coverage.covers('IT-HW', company, 50000.0))
        # remaining ceiling must cover the amount
        self.assertFalse(coverage.covers('IT-HW', company, 150000.0))
        # category must be listed (empty categories would mean all)
        self.assertFalse(coverage.covers('FM-SVC', company, 1000.0))
        # non-active never covers
        coverage.write({'state': 'expired'})
        self.assertFalse(coverage.covers('IT-HW', company, 1000.0))

    # ------------------------------------------------------------------
    # Lead time / urgency
    # ------------------------------------------------------------------
    def test_lead_time_with_vendor_recommends_direct_urgent(self):
        self._make_qualified_vendor('Urgent Supplier')
        pr = self._make_pr_in_sourcing(380000.0, need_days=9)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'direct_urgent')
        # basis states the day count, vendor availability, and the value band
        # that would otherwise apply (deviation documentation)
        self.assertIn('9 day', case.recommendation_basis)
        self.assertIn('qualified vendor', case.recommendation_basis)
        self.assertIn('RFQ', case.recommendation_basis)

    def test_lead_time_without_vendor_falls_back_to_band(self):
        pr = self._make_pr_in_sourcing(380000.0, need_days=9)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'rfq')
        self.assertEqual(case.qualified_vendor_count, 0)

    # ------------------------------------------------------------------
    # Minimum qualified vendors → market validation
    # ------------------------------------------------------------------
    def test_competitive_route_below_threshold_needs_market_validation(self):
        pr = self._make_pr_in_sourcing(380000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'rfq')
        self.assertEqual(case.qualified_vendor_count, 0)
        self.assertEqual(case.min_vendor_threshold, 3)
        self.assertTrue(case.needs_market_validation)
        self.assertIn('MARKET VALIDATION', case.recommendation_basis)

    def test_non_competitive_route_ignores_threshold(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'direct_low')
        self.assertFalse(case.needs_market_validation)

    # ------------------------------------------------------------------
    # Deviation control
    # ------------------------------------------------------------------
    def test_deviation_without_reason_raises_thr001(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        with self.assertRaises(BeastProcError) as ctx:
            case.with_user(self.buyer_user).action_confirm_route('rfq')
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        self.assertEqual(case.state, 'route_assessment')

    def test_deviation_without_head_group_raises_apr001(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        case.with_user(self.buyer_user).write(
            {'deviation_reason': 'Market approach preferred by category plan.'})
        with self.assertRaises(BeastProcError) as ctx:
            case.with_user(self.buyer_user).action_confirm_route('rfq')
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        self.assertEqual(case.state, 'route_assessment')

    def test_deviation_with_head_and_reason_confirms(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        case.write({'deviation_reason':
                    'Category plan mandates competition despite low value.'})
        case.with_user(self.head_user).action_confirm_route('rfq')
        self.assertEqual(case.selected_route, 'rfq')
        self.assertTrue(case.route_deviation)
        self.assertEqual(case.deviation_approved_by_id, self.head_user)
        self.assertEqual(case.state, 'strategy_approval')
        self.assertEqual(pr.sourcing_route, 'rfq')
        self.assertEqual(self._audit_count(case, 'SRC-ROUTE-DEVIATION'), 1)
        self.assertEqual(self._audit_count(case, 'SRC-ROUTE-CONFIRM'), 1)
        self.assertEqual(self._audit_count(pr, 'SRC-ROUTE-SET'), 1)

    def test_market_validation_confirmation_needs_reason_and_head(self):
        # recommended route kept, but <threshold → same reason+approval gate
        pr = self._make_pr_in_sourcing(380000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertTrue(case.needs_market_validation)
        with self.assertRaises(BeastProcError) as ctx:
            case.with_user(self.buyer_user).action_confirm_route()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        case.write({'deviation_reason':
                    'Market validation: RFP portal scan found 4 candidates; '
                    'onboarding started.'})
        case.with_user(self.head_user).action_confirm_route()
        self.assertEqual(case.selected_route, 'rfq')
        self.assertFalse(case.route_deviation)
        self.assertEqual(case.deviation_approved_by_id, self.head_user)
        self.assertEqual(case.state, 'strategy_approval')

    # ------------------------------------------------------------------
    # One-page flow: the sourcing panel on the PR proxies the case
    # ------------------------------------------------------------------
    def test_sourcing_panel_proxies_drive_the_case(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        self.assertEqual(pr.sourcing_case_id, case)
        self.assertEqual(pr.sourcing_case_state, 'intake')
        pr_as_buyer = pr.with_user(self.buyer_user)
        pr_as_buyer.action_sourcing_assess()
        pr.invalidate_cache()
        self.assertEqual(pr.sourcing_case_state, 'route_assessment')
        self.assertEqual(pr.sourcing_recommended_route, 'direct_low')
        self.assertTrue(pr.sourcing_recommendation_basis)
        pr_as_buyer.action_sourcing_confirm()
        pr_as_buyer.action_sourcing_complete()
        pr.invalidate_cache()
        self.assertEqual(pr.sourcing_case_state, 'completed')
        self.assertEqual(pr.sourcing_route, 'direct_low')
        self.assertNotEqual(pr.state, 'sourcing')
        # the deep-link opens the real case
        action = pr.action_open_sourcing_case()
        self.assertEqual(action['res_model'], 'beast.sourcing.case')
        self.assertEqual(action['res_id'], case.id)

    # ------------------------------------------------------------------
    # Strategy completion advances the PR through the engine
    # ------------------------------------------------------------------
    def test_complete_strategy_advances_pr(self):
        pr = self._make_pr_in_sourcing(50000.0)
        self.assertEqual(pr.state, 'sourcing')
        case = self._case_for(pr)
        case.action_assess_route()
        case.with_user(self.buyer_user).action_confirm_route()  # no deviation
        self.assertEqual(case.selected_route, 'direct_low')
        self.assertEqual(pr.sourcing_route, 'direct_low')
        case.with_user(self.buyer_user).action_complete_strategy()
        self.assertEqual(case.state, 'completed')
        # PR moved beyond 'sourcing' by the ENGINE (exit criterion 9.4)
        self.assertNotEqual(pr.state, 'sourcing')
        self.assertEqual(pr.state, 'tendering')
        self.assertEqual(self._audit_count(pr, 'SRC-ROUTE-SET'), 1)
        self.assertEqual(self._audit_count(case, 'SRC-STRATEGY-APPROVE'), 1)

    # ------------------------------------------------------------------
    # Anti-splitting warning (non-blocking)
    # ------------------------------------------------------------------
    def test_anti_splitting_warns_when_combined_crosses_band(self):
        pr1 = self._make_pr_in_sourcing(60000.0, org_unit='OU-SPLIT')
        pr2 = self._make_pr_in_sourcing(60000.0, org_unit='OU-SPLIT')
        case2 = self._case_for(pr2)
        case2.action_assess_route()
        # recommendation unaffected (non-blocking warn) ...
        self.assertEqual(case2.recommended_route, 'direct_low')
        # ... but the warning is set, names the sibling and is audited
        self.assertTrue(case2.anti_splitting_note)
        self.assertIn('ANTI-SPLITTING', case2.anti_splitting_note)
        self.assertIn(pr1.reference, case2.anti_splitting_note)
        self.assertEqual(self._audit_count(case2, 'SRC-ANTISPLIT'), 1)
        # guardian flag raised on the audit event
        event = self.Audit.search([
            ('model_name', '=', case2._name), ('res_id', '=', case2.id),
            ('action_code', '=', 'SRC-ANTISPLIT')], limit=1)
        self.assertTrue(event.guardian_flag)

    # ------------------------------------------------------------------
    # Optimization batch (third-batch item 2)
    # ------------------------------------------------------------------
    def test_anti_splitting_block_policy_raises(self):
        self._make_pr_in_sourcing(60000.0, org_unit='OU-BLOCK')
        pr2 = self._make_pr_in_sourcing(60000.0, org_unit='OU-BLOCK')
        case2 = self._case_for(pr2)
        policy = case2._get_route_policy()
        policy['params']['anti_splitting_policy'] = 'block'
        band, band_idx = case2._band_for_amount(policy, case2.amount_sar)
        with self.assertRaises(BeastProcError) as ctx:
            case2._check_anti_splitting(
                policy, case2._pr_categories(), case2.amount_sar, band_idx)
        self.assertEqual(ctx.exception.beast_code, 'THR-001')

    def test_multi_category_worst_case_market(self):
        item2 = self.env['beast.catalogue.item'].create({
            'name': 'Stage Rigging (TEST)', 'item_type': 'goods',
            'uom_id': self.uom_unit.id, 'category': 'EV-PROD',
            'state': 'published'})
        self._make_qualified_vendor('MC IT Vendor', categories='IT-HW')
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'OU-MC',
            'need_date': fields.Date.context_today(self.env.user)
            + timedelta(days=60),
            'line_ids': [
                (0, 0, {'name': 'IT line', 'catalogue_item_id': self.item.id,
                        'quantity': 1.0, 'uom_id': self.uom_unit.id,
                        'price_estimate': 30000.0}),
                (0, 0, {'name': 'Rig line', 'catalogue_item_id': item2.id,
                        'quantity': 1.0, 'uom_id': self.uom_unit.id,
                        'price_estimate': 30000.0}),
            ]})
        pr.write({'submitted_at': fields.Datetime.now()})
        instance = self.env['beast.workflow.instance'].create({
            'workflow_id': self.wf.id, 'model_name': pr._name,
            'res_id': pr.id})
        instance._enter_stage(self.wf.get_stage('sourcing'))
        case = self._case_for(pr)
        self.assertEqual(case._pr_categories(), ['IT-HW', 'EV-PROD'])
        case.action_assess_route()
        self.assertIn('Multi-category', case.recommendation_basis)
        expected = min(case._count_qualified_vendors('IT-HW'),
                       case._count_qualified_vendors('EV-PROD'))
        self.assertEqual(case.qualified_vendor_count, expected)

    def test_best_framework_ranked_by_headroom(self):
        vendor = self._make_qualified_vendor('FW Rank Vendor')
        self._make_active_coverage(vendor, name='FWK small',
                                   ceiling_amount=100000.0)
        big = self._make_active_coverage(vendor, name='FWK big',
                                         ceiling_amount=900000.0)
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'framework_calloff')
        self.assertEqual(case.framework_coverage_id, big)
        self.assertIn('Chosen over', case.recommendation_basis)

    def test_deviation_authority_via_matrix_row(self):
        dev_user = self.env['res.users'].create({
            'name': 'SRC Deviation Approver', 'login': 'src_dev_appr',
            'email': 'src_dev_appr@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_buyer').id])]})
        self.env['beast.approval.matrix'].create({
            'stage_code': 'route_deviation',
            'value_from': 0, 'value_to': 0,
            'approver_user_id': dev_user.id})
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        case.write({'deviation_reason': 'Category plan mandates RFQ.'})
        # a non-listed user is refused with the matrix-resolved names
        with self.assertRaises(BeastProcError) as ctx:
            case.with_user(self.buyer_user).action_confirm_route('rfq')
        self.assertIn(dev_user.name, str(ctx.exception))
        # the matrix-resolved approver (NOT Head of Procurement) confirms
        case.with_user(dev_user).action_confirm_route('rfq')
        self.assertEqual(case.deviation_approved_by_id, dev_user)
        self.assertEqual(case.state, 'strategy_approval')

    def test_amount_sar_identity_while_sar_inactive(self):
        """R-011: conversion engages only once SAR is an active currency;
        rate-less/single-currency deployments keep the historical 1:1."""
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        sar = self.env.ref('base.SAR', raise_if_not_found=False)
        if not (sar and sar.active):
            self.assertEqual(case.amount_sar, pr.amount_total)
        else:
            self.assertEqual(
                case.amount_sar,
                pr.currency_id._convert(
                    pr.amount_total, sar, pr.company_id,
                    fields.Date.context_today(case)))

    # ------------------------------------------------------------------
    # Missing published policy
    # ------------------------------------------------------------------
    def test_missing_published_config_raises_apr001(self):
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        # 'status' is an allowed write on published versions (supersession
        # metadata) — the sanctioned way to retire the seed in a test.
        self.policy_version.sudo().write({'status': 'superseded'})
        try:
            with self.assertRaises(BeastProcError) as ctx:
                case.action_assess_route()
            self.assertEqual(ctx.exception.beast_code, 'APR-001')
            self.assertIn('SOURCING.ROUTES', str(ctx.exception))
        finally:
            self.policy_version.sudo().write({'status': 'published'})

    # ------------------------------------------------------------------
    # Spend classification is NOT a route driver (re-engineering batch 1):
    # the pool only classifies; the strategy playbook (matching on the pool
    # among other context) supplies execution parameters like the vendor
    # floor. The route is decided independently by the value-band engine.
    # ------------------------------------------------------------------
    def test_spend_pool_does_not_determine_route(self):
        """A HIGH spend classification on a low-amount PR does NOT force the
        tender route — classification never pins a route; the value bands
        decide (50k → direct_low)."""
        pr = self._make_pr_in_sourcing(50000.0)
        pr.write({'spend_pool_id':
                  self.env.ref('beast_proc_core.spend_pool_high').id})
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertNotEqual(case.recommended_route, 'tender')
        self.assertEqual(case.recommended_route, 'direct_low')
        self.assertIn('Spend classification', case.recommendation_basis)
        self.assertNotIn('PINS', case.recommendation_basis)

    def test_playbook_min_vendor_override(self):
        """A matching playbook's min_qualified_vendors raises the
        market-validation floor above the global policy minimum. The playbook
        is a strategy input, not a route driver."""
        playbook = self.env.ref('beast_proc_core.playbook_high')
        playbook.write({'min_qualified_vendors': 99})
        # 9M SAR bands to 'tender' (competitive) → the floor is relevant
        pr = self._make_pr_in_sourcing(9000000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'tender')
        self.assertEqual(case.min_vendor_threshold, 99)
        self.assertTrue(case.needs_market_validation)
        self.assertIn('Strategy playbook applied', case.recommendation_basis)

    def test_route_condition_evaluates_full_context(self):
        """A configurable route_condition constrains the route from the full
        context (here: emergency → pin direct_urgent + force market
        validation). Route stays engine-resolved; the pool never owns it."""
        import json
        self.policy_version.sudo().write({'status': 'draft'})
        self.policy_version.sudo().write({'rule_ids': [(0, 0, {
            'name': 'EMERGENCY-DIRECT', 'action_type': 'route_condition',
            'sequence': 100,
            'outcome': json.dumps({
                'match': {'emergency': True},
                'effect': {'pin_route': 'direct_urgent',
                           'force_market_validation': True}}),
        })]})
        self.policy_version.sudo().write({'status': 'published'})

        # non-emergency 50k → value band direct_low (condition doesn't match)
        pr = self._make_pr_in_sourcing(50000.0)
        case = self._case_for(pr)
        case.action_assess_route()
        self.assertEqual(case.recommended_route, 'direct_low')
        self.assertIn('Context evaluated', case.recommendation_basis)

        # emergency PR → the condition pins direct_urgent + forces market val
        pr2 = self._make_pr_in_sourcing(50000.0)
        pr2.sudo().write({'business_continuity': True})
        case2 = self._case_for(pr2)
        case2.action_assess_route()
        self.assertEqual(case2.recommended_route, 'direct_urgent')
        self.assertIn('PINS route', case2.recommendation_basis)
        self.assertTrue(case2.needs_market_validation)
