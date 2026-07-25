# -*- coding: utf-8 -*-
"""R3.3 — Event Profile × Spend Pool applicability: system-resolved,
version-frozen, and the MSA call-off addendum gate (spec §7/§8/§10;
acceptance #4/#8/#9/#12)."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestAddendumApplicability(TransactionCase):

    def setUp(self):
        super().setUp()
        Pool = self.env['beast.spend.pool']
        self.dom = Pool.create({
            'code': 'R33-DOM', 'name': 'R33 Services', 'level': 'domain'})
        self.cat = Pool.create({
            'code': 'R33-CAT', 'name': 'R33 Cleaning', 'level': 'category',
            'parent_id': self.dom.id})
        self.profile = self.env['beast.event.profile'].create(
            {'name': 'Major Festival', 'code': 'R33-FEST'})
        today = fields.Date.context_today(self.env['res.users'])
        self.event = self.env['beast.event'].create({
            'name': 'R33 Festival', 'event_profile_id': self.profile.id,
            'date_start': today, 'date_end': today})
        self.template = self.env['beast.operational.addendum'].create({
            'name': 'R33 Festival Service Addendum',
            'code': 'R33-FSA', 'state': 'published'})
        self.Matrix = self.env['beast.addendum.applicability']
        self.row = self.Matrix.create({
            'profile_id': self.profile.id,
            'spend_pool_id': self.dom.id,
            'required': True, 'addendum_code': 'R33-FSA'})

    def test_resolution_and_specificity(self):
        res = self.Matrix.resolve(self.event, self.cat)
        self.assertTrue(res['required'])
        self.assertEqual(res['template'], self.template)
        self.assertIn('R33-FSA', res['reason'])
        # S2 rewrite (2026-07-25, TOTAL_AGREED §10): a deeper unticked
        # cell no longer EXEMPTS — it rules out SPECIALIZED content, so
        # the governed default applies (the event addendum is never
        # optional)
        self.Matrix.create({
            'profile_id': self.profile.id,
            'spend_pool_id': self.cat.id, 'required': False})
        res = self.Matrix.resolve(self.event, self.cat)
        self.assertTrue(res['required'])
        default = self.env['beast.operational.addendum'].resolve_default()
        self.assertTrue(default, 'the governed default (OA-STD) must be '
                                 'published')
        self.assertEqual(res['template'], default)
        self.assertIn('no specialized content', res['reason'])

    def test_no_event_never_requires_and_config_gaps_default(self):
        """S2 rewrite (2026-07-25): only the EVENT decides applicability
        — no event never requires; an event with a configuration gap
        (no profile / no matrix row) still requires, on the governed
        default."""
        res = self.Matrix.resolve(self.env['beast.event'], self.cat)
        self.assertFalse(res['required'])
        self.assertIn('no Event', res['reason'])
        default = self.env['beast.operational.addendum'].resolve_default()
        bare = self.env['beast.event'].create({
            'name': 'R33 No Profile',
            'date_start': fields.Date.context_today(self.env['res.users']),
            'date_end': fields.Date.context_today(self.env['res.users'])})
        res = self.Matrix.resolve(bare, self.cat)
        self.assertTrue(res['required'])
        self.assertEqual(res['template'], default)
        self.assertIn('no Event Profile', res['reason'])
        # profile set but NO matrix row over this classification tree
        orphan_pool = self.env['beast.spend.pool'].create({
            'code': 'R33-ORPH', 'name': 'R33 Orphan', 'level': 'domain'})
        res = self.Matrix.resolve(self.event, orphan_pool)
        self.assertTrue(res['required'])
        self.assertEqual(res['template'], default)
        self.assertIn('no matrix row', res['reason'])
        # and a missing spend classification also defaults
        res = self.Matrix.resolve(self.event, None)
        self.assertTrue(res['required'])
        self.assertEqual(res['template'], default)

    def _calloff_for_event(self, event):
        item = self.env['beast.catalogue.item'].sudo().create({
            'name': 'R33 Crew', 'suggested_spend_pool_id': self.cat.id})
        partner = self.env['res.partner'].create(
            {'name': 'R33 Vendor', 'vat': '300000000000004'})
        vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        today = fields.Date.context_today(self.env['res.users'])
        coverage = self.env['beast.framework.coverage'].create({
            'name': 'R33 MSA', 'vendor_profile_id': vendor.id,
            'date_from': fields.Date.subtract(today, days=1),
            'date_to': fields.Date.add(today, days=30),
            'ceiling_amount': 10000.0,
            'item_line_ids': [(0, 0, {
                'catalogue_item_id': item.id, 'unit_price': 10.0})]})
        coverage.action_activate()
        pr_vals = {
            'context_type': 'event' if event else 'corporate',
            'need_date': fields.Date.add(today, days=7),
            'line_ids': [(0, 0, {
                'name': 'crew', 'quantity': 5.0, 'price_estimate': 1.0,
                'catalogue_item_id': item.id})]}
        if event:
            pr_vals['event_id'] = event.id
        pr = self.env['beast.proc.request'].create(pr_vals)
        # a cleared reservation so the BUDGET readiness row passes
        version = self.env['beast.budget.version'].create({
            'code': 'R33-%s' % pr.id, 'name': 'R33 FY %s' % pr.id})
        bline = self.env['beast.budget.line'].create({
            'version_id': version.id, 'name': 'R33 line',
            'amount': 1000.0})
        self.env['beast.budget.reservation'].sudo().create({
            'model_name': pr._name, 'res_id': pr.id,
            'budget_line_id': bline.id, 'amount': 50.0,
            'kind': 'official', 'state': 'cleared'})
        case = self.env['beast.sourcing.case'].create_for_pr(pr)
        case.write({'selected_route': 'framework_calloff'})
        return case._execute_framework_calloff()

    def test_calloff_freezes_and_gates_the_addendum(self):
        """Spec §10: the Soundstorm-cleaning shape — fast call-off, but
        the supplier's Event addendum gates PO issuance."""
        calloff = self._calloff_for_event(self.event)
        self.assertTrue(calloff.addendum_required)
        self.assertEqual(calloff.addendum_template_id, self.template)
        # a LATER matrix change never mutates the frozen ruling
        self.row.required = False
        self.assertTrue(calloff.addendum_required)
        calloff.action_confirm()
        control = calloff.po_control_ids
        control.action_run_readiness()
        addendum_row = control.readiness_check_ids.filtered(
            lambda i: i.code == 'ADDENDUM')
        self.assertEqual(addendum_row.state, 'fail')
        self.assertEqual(control.state, 'draft')
        # completion is a governed act; readiness then passes
        calloff.action_mark_addendum_complete()
        control.action_run_readiness()
        addendum_row = control.readiness_check_ids.filtered(
            lambda i: i.code == 'ADDENDUM')
        self.assertEqual(addendum_row.state, 'pass')
        self.assertEqual(control.state, 'ready')

    def test_corporate_calloff_carries_no_event_addendum(self):
        """Spec §10 second shape: corporate office cleaning under the
        SAME MSA — no Event, no Event addendum, no gate row."""
        calloff = self._calloff_for_event(False)
        self.assertFalse(calloff.addendum_required)
        self.assertIn('no Event', calloff.addendum_resolution_note)
        calloff.action_confirm()
        control = calloff.po_control_ids
        control.action_run_readiness()
        self.assertFalse(control.readiness_check_ids.filtered(
            lambda i: i.code == 'ADDENDUM'))
        self.assertEqual(control.state, 'ready')
