# -*- coding: utf-8 -*-
"""§6 / P0.3 batch a — execution-package foundation: line-to-package
lineage, multi-case capability, package-scoped amounts and sealing,
all-packages-complete advance guard. The legacy un-scoped case keeps
whole-PR behaviour bit-identically."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)


@tagged('post_install', '-at_install', 'beast_proc')
class TestExecutionPackages(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.pr = env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'PKG-BU',
            'need_date': fields.Date.context_today(env.user),
            'line_ids': [
                (0, 0, {'name': 'Package line A', 'quantity': 2.0,
                        'price_estimate': 100.0}),
                (0, 0, {'name': 'Package line B', 'quantity': 1.0,
                        'price_estimate': 300.0}),
                (0, 0, {'name': 'Package line C', 'quantity': 1.0,
                        'price_estimate': 500.0}),
            ]})
        self.line_a, self.line_b, self.line_c = self.pr.line_ids
        self.Case = env['beast.sourcing.case']

    def test_scoped_packages_coexist_unscoped_stays_unique(self):
        pkg1 = self.Case.create({'pr_id': self.pr.id})
        pkg1.write({'line_ids': [(6, 0, (self.line_a + self.line_b).ids)]})
        pkg2 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, self.line_c.ids)]})
        self.assertEqual(pkg2.line_ids, self.line_c)
        # a second UN-scoped (whole-PR) case is still refused
        other_pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {'name': 'solo', 'quantity': 1.0})]})
        self.Case.create({'pr_id': other_pr.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.Case.create({'pr_id': other_pr.id})

    def test_package_lines_bridge_and_amount(self):
        """Un-scoped = the whole PR (legacy); scoped = its own lines,
        and the package assesses ITS value, not the PR total."""
        legacy = self.Case.create({'pr_id': self.pr.id})
        self.assertEqual(legacy.package_lines(), self.pr.line_ids)
        self.assertAlmostEqual(legacy.amount_sar, 1000.0)  # PR total
        legacy.write({'line_ids': [(6, 0, (self.line_a
                                           + self.line_b).ids)]})
        self.assertEqual(legacy.package_lines(),
                         self.line_a + self.line_b)
        self.assertAlmostEqual(legacy.amount_sar, 500.0)   # 2×100 + 300
        pkg2 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, self.line_c.ids)]})
        self.assertAlmostEqual(pkg2.amount_sar, 500.0)

    def test_pr_advances_only_when_all_packages_complete(self):
        """§6: completing ONE package audits and holds; the PR moves out
        of sourcing only with the LAST one."""
        buyer = self.env['res.users'].create({
            'name': 'PKG Buyer', 'login': 'pkg_buyer',
            'email': 'pkg_buyer@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_buyer').id])]})
        pkg1 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, (self.line_a + self.line_b).ids)]})
        pkg2 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, self.line_c.ids)]})
        (pkg1 + pkg2).sudo().write({'state': 'strategy_approval',
                                    'selected_route': 'direct_low'})
        pkg1.with_user(buyer).action_complete_strategy()
        self.assertEqual(pkg1.state, 'completed')
        held = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', pkg1._name), ('res_id', '=', pkg1.id),
            ('action_code', '=', 'SRC-PACKAGE-DONE')])
        self.assertTrue(held, 'the open sibling must hold the PR')
        self.assertIn('1 package(s)', held.reason)
        pkg2.with_user(buyer).action_complete_strategy()
        self.assertEqual(pkg2.state, 'completed')
        self.assertFalse(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', pkg2._name), ('res_id', '=', pkg2.id),
            ('action_code', '=', 'SRC-PACKAGE-DONE')]))

    def test_sealed_parents_scope_to_the_package(self):
        """The tender seals ITS package's lines, never the whole PR."""
        pkg = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, (self.line_a + self.line_b).ids)]})
        tender = self.env['beast.tender.event'].create({
            'name': 'PKG Tender', 'sourcing_case_id': pkg.id})
        tender._generate_rfp_parent_lines()
        parents = tender.rfp_parent_line_ids
        self.assertEqual(len(parents), 2)
        self.assertEqual(parents.mapped('pr_line_id'),
                         self.line_a + self.line_b)
        self.assertNotIn(self.line_c, parents.mapped('pr_line_id'))


@tagged('post_install', '-at_install', 'beast_proc')
class TestIntakeGrouping(TestExecutionPackages):
    """§6 batch b — intake grouping: compatible lines share a package,
    incompatible signatures split; single group keeps the classic case."""

    def _pools(self):
        Pool = self.env['beast.spend.pool']
        dom1 = Pool.create({'code': 'PKG-D1', 'name': 'PKG D1',
                            'level': 'domain'})
        cat1 = Pool.create({'code': 'PKG-C1', 'name': 'PKG C1',
                            'level': 'category', 'parent_id': dom1.id})
        dom2 = Pool.create({'code': 'PKG-D2', 'name': 'PKG D2',
                            'level': 'domain'})
        return dom1, cat1, dom2

    def test_intake_grouping_splits_by_signature(self):
        dom1, cat1, dom2 = self._pools()
        self.line_a.write({'spend_pool_id': cat1.id})
        self.line_b.write({'spend_pool_id': dom1.id})
        self.line_c.write({'spend_pool_id': dom2.id})
        cases = self.Case.create_packages_for_pr(self.pr)
        self.assertEqual(len(cases), 2)
        by_lines = {frozenset(c.line_ids.ids) for c in cases}
        self.assertIn(frozenset((self.line_a + self.line_b).ids),
                      by_lines)
        self.assertIn(frozenset(self.line_c.ids), by_lines)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.pr._name),
            ('res_id', '=', self.pr.id),
            ('action_code', '=', 'SRC-PACKAGE-SPLIT')]))
        # idempotent: a re-entry returns the existing packages
        again = self.Case.create_packages_for_pr(self.pr)
        self.assertEqual(again, cases)

    def test_single_group_keeps_the_classic_case(self):
        """Identical signatures (no pools at all) → ONE whole-PR case,
        exactly the pre-package shape."""
        cases = self.Case.create_packages_for_pr(self.pr)
        self.assertEqual(len(cases), 1)
        self.assertFalse(cases.line_ids)

    def test_grouping_param_off_keeps_single_case(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_sourcing.package_grouping', 'False')
        dom1, cat1, dom2 = self._pools()
        self.line_a.write({'spend_pool_id': cat1.id})
        self.line_c.write({'spend_pool_id': dom2.id})
        cases = self.Case.create_packages_for_pr(self.pr)
        self.assertEqual(len(cases), 1)
        self.assertFalse(cases.line_ids)
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_sourcing.package_grouping', 'True')


@tagged('post_install', '-at_install', 'beast_proc')
class TestPackageLineage(TestExecutionPackages):
    """§6 batch c — the requester's per-package view: package count and
    the source-line lineage summary."""

    def test_pr_surfaces_packages_with_lineage(self):
        pkg1 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, (self.line_a + self.line_b).ids)]})
        pkg2 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, self.line_c.ids)]})
        self.assertEqual(self.pr.execution_package_count, 2)
        self.assertEqual(self.pr.execution_package_ids, pkg1 + pkg2)
        self.assertIn('Package line A', pkg1.line_summary)
        self.assertIn('Package line B', pkg1.line_summary)
        self.assertNotIn('Package line C', pkg1.line_summary)
        self.assertEqual(pkg2.line_summary, 'Package line C')

    def test_legacy_case_summary_says_whole_pr(self):
        legacy = self.Case.create({'pr_id': self.pr.id})
        self.assertEqual(self.pr.execution_package_count, 1)
        self.assertIn('(whole PR)', legacy.line_summary)
        self.assertIn('Package line A', legacy.line_summary)


@tagged('post_install', '-at_install', 'beast_proc')
class TestCartLineStatus(TestExecutionPackages):
    """P1-a (§4.4): the cart's line-level truth — exact-budget status,
    MSA coverage and the resolved route on every requirement line."""

    def test_exact_budget_status_states(self):
        env = self.env
        gl = env['account.account'].create({
            'code': 'CART01', 'name': 'Cart GL',
            'user_type_id': env.ref(
                'account.data_account_type_expenses').id,
            'company_id': env.company.id})
        # (an 'unchecked' pre-state is landscape-dependent — beast_test
        # carries a persisted active version, so it is not asserted)
        version = env['beast.budget.version'].create({
            'code': 'V-CART', 'name': 'Cart FY',
            'fiscal_year': str(fields.Date.today().year),
            'company_id': env.company.id,
            'line_ids': [(0, 0, {'gl_account_id': gl.id,
                                 'amount': 250.0})]})
        version.action_activate()
        (self.line_a + self.line_b + self.line_c).invalidate_cache()
        # no GL on the line → signature incomplete
        self.assertEqual(self.line_a.exact_budget_status, 'incomplete')
        # GL set: line A (200) fits within 250 → matched
        self.line_a.write({'gl_account_id': gl.id})
        self.assertEqual(self.line_a.exact_budget_status, 'matched')
        # line C (500) exceeds the 250 available → short
        self.line_c.write({'gl_account_id': gl.id})
        self.assertEqual(self.line_c.exact_budget_status, 'short')
        # a different GL carries no budget line at all → missing
        other_gl = env['account.account'].create({
            'code': 'CART02', 'name': 'Cart GL 2',
            'user_type_id': gl.user_type_id.id,
            'company_id': env.company.id})
        self.line_b.write({'gl_account_id': other_gl.id})
        self.assertEqual(self.line_b.exact_budget_status, 'missing')

    def test_msa_and_route_chips(self):
        env = self.env
        # free-text line: MSA not applicable
        self.assertEqual(self.line_a.msa_status, 'na')
        # covered catalogue item
        item = env['beast.catalogue.item'].sudo().create(
            {'name': 'Cart Crew'})
        partner = env['res.partner'].create(
            {'name': 'Cart Vendor', 'vat': '300000000000005'})
        vendor = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        today = fields.Date.context_today(env['res.users'])
        coverage = env['beast.framework.coverage'].create({
            'name': 'Cart MSA', 'vendor_profile_id': vendor.id,
            'date_from': fields.Date.subtract(today, days=1),
            'date_to': fields.Date.add(today, days=30),
            'ceiling_amount': 10000.0,
            'item_line_ids': [(0, 0, {
                'catalogue_item_id': item.id, 'unit_price': 10.0})]})
        coverage.action_activate()
        self.line_b.write({'catalogue_item_id': item.id})
        self.assertEqual(self.line_b.msa_status, 'covered')
        # route: the legacy whole-PR case backs every line
        case = self.Case.create({'pr_id': self.pr.id})
        case.sudo().write({'recommended_route': 'rfq'})
        self.assertEqual(self.line_a.line_route, 'rfq')
        # a scoped package's own selection wins for its lines
        case.write({'line_ids': [(6, 0, self.line_c.ids)],
                    'selected_route': 'tender'})
        self.line_c.invalidate_cache()
        self.assertEqual(self.line_c.line_route, 'tender')


@tagged('post_install', '-at_install', 'beast_proc')
class TestTransferPendingChip(TestExecutionPackages):
    """P1-b (§4.4/§16.10): a live draft transfer wired to the request
    reads 'Budget transfer pending' on the short line's chip."""

    def test_short_line_shows_transfer_pending(self):
        env = self.env
        gl = env['account.account'].create({
            'code': 'CART03', 'name': 'Cart GL 3',
            'user_type_id': env.ref(
                'account.data_account_type_expenses').id,
            'company_id': env.company.id})
        version = env['beast.budget.version'].create({
            'code': 'V-CARTT', 'name': 'Cart Transfer FY',
            'fiscal_year': str(fields.Date.today().year),
            'company_id': env.company.id,
            'line_ids': [
                (0, 0, {'gl_account_id': gl.id, 'amount': 100.0}),
            ]})
        version.action_activate()
        dest = version.line_ids
        source = env['beast.budget.line'].create({
            'version_id': version.id, 'gl_account_id': gl.id,
            'analytic_account_ids_level_1': env[
                'account.analytic.account'].create(
                {'name': 'CART-SRC'}).id,
            'amount': 5000.0})
        self.line_c.write({'gl_account_id': gl.id})   # 500 > 100 avail
        self.assertEqual(self.line_c.exact_budget_status, 'short')
        transfer = env['beast.budget.transfer'].create({
            'version_id': version.id,
            'source_line_id': source.id,
            'dest_line_id': dest.id,
            'amount': 400.0, 'reason': 'fund the cart line',
            'recheck_model': self.pr._name,
            'recheck_res_id': self.pr.id,
            'recheck_amount': 500.0})
        self.line_c.invalidate_cache()
        self.assertEqual(self.line_c.exact_budget_status,
                         'transfer_pending')
        transfer.action_cancel()
        self.line_c.invalidate_cache()
        self.assertEqual(self.line_c.exact_budget_status, 'short')


@tagged('post_install', '-at_install', 'beast_proc')
class TestPackageRouteScoping(TestExecutionPackages):
    """§6: route assessment judges the PACKAGE — an open-ended framework
    never vacuously claims a package none of whose lines it covers."""

    def _framework(self, item=None):
        env = self.env
        partner = env['res.partner'].create(
            {'name': 'RS Vendor', 'vat': '300000000000092'})
        vendor = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        today = fields.Date.context_today(env['res.users'])
        vals = {
            'name': 'RS MSA', 'vendor_profile_id': vendor.id,
            'date_from': fields.Date.subtract(today, days=1),
            'date_to': fields.Date.add(today, days=30),
            'ceiling_amount': 100000.0}
        if item is not None:
            vals['item_line_ids'] = [(0, 0, {
                'catalogue_item_id': item.id, 'unit_price': 10.0})]
        coverage = env['beast.framework.coverage'].create(vals)
        coverage.action_activate()
        return coverage

    def test_uncovered_package_is_not_calloff_recommended(self):
        item = self.env['beast.catalogue.item'].sudo().create(
            {'name': 'RS Radios'})
        self._framework(item=item)
        # the package's lines carry NO items → the framework must not
        # vacuously claim it
        pkg = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, (self.line_a + self.line_b).ids)]})
        pkg.action_assess_route()
        self.assertNotEqual(pkg.recommended_route, 'framework_calloff')
        # the covered line's package still recommends the call-off
        self.line_c.write({'catalogue_item_id': item.id})
        pkg2 = self.Case.create({
            'pr_id': self.pr.id,
            'line_ids': [(6, 0, self.line_c.ids)]})
        pkg2.action_assess_route()
        self.assertEqual(pkg2.recommended_route, 'framework_calloff')


@tagged('post_install', '-at_install', 'beast_proc')
class TestCartHtml(TestExecutionPackages):
    """P1-e (§4.4): the cart groups lines visually by spend pool with
    their live chips."""

    def test_cart_groups_by_pool_with_chips(self):
        Pool = self.env['beast.spend.pool']
        dom = Pool.create({'code': 'CARTH-D', 'name': 'Cart Cleaning',
                           'level': 'domain'})
        self.line_a.write({'spend_pool_id': dom.id})
        self.line_b.write({'spend_pool_id': dom.id})
        html = self.pr.cart_html
        self.assertIn('Cart Cleaning', html)
        self.assertIn('Unclassified', html)      # line C has no pool
        self.assertIn('Package line A', html)
        self.assertIn('New requirement', html)
        # the budget chip renders the live status (GL-less lines read
        # 'Dimensions incomplete')
        self.assertIn('Dimensions incomplete', html)
        empty = self.env['beast.proc.request'].create({
            'context_type': 'corporate'})
        self.assertFalse(empty.cart_html)
