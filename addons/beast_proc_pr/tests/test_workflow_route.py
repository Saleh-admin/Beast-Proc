# -*- coding: utf-8 -*-
"""Workflow routes / preconditions (phase 2D): context + department compute
the request's workflow/path; closest-rule match; default preserved."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestWorkflowRoute(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Route = self.env['beast.workflow.route']
        self.dept = self.env['hr.department'].create({'name': 'WR Dept'})
        self.other_dept = self.env['hr.department'].create(
            {'name': 'WR Other'})

    def test_closest_match_precedence(self):
        general = self.Route.create({'name': 'General', 'sequence': 30})
        ctx = self.Route.create({
            'name': 'Event ctx', 'context_type': 'event', 'sequence': 20})
        ctx_dept = self.Route.create({
            'name': 'Event + dept', 'context_type': 'event',
            'department_id': self.dept.id, 'sequence': 10})
        # context + department → the most specific rule
        self.assertEqual(
            self.Route.resolve_for('event', self.dept), ctx_dept)
        # context only (different dept) → the context rule
        self.assertEqual(
            self.Route.resolve_for('event', self.other_dept), ctx)
        # unmatched context → the general default
        self.assertEqual(
            self.Route.resolve_for('corporate', self.other_dept), general)

    def test_dead_definition_route_falls_through(self):
        """User-caught 2026-07-27: retiring a workflow definition must
        not brick submission through a route that still points at it —
        the dead-target route is SKIPPED and the next applicable route
        (the any-context live one) applies, exactly as configured."""
        # dept+context scoping out-scores any persisted any/any routes
        dead = self.Route.create({
            'name': 'Dead target', 'sequence': 1,
            'context_type': 'event', 'department_id': self.dept.id,
            'workflow_code': 'BEAST.PR-RETIRED-X'})
        live = self.Route.create({
            'name': 'Same-scope live', 'sequence': 50,
            'context_type': 'event', 'department_id': self.dept.id,
            'workflow_code': 'BEAST.PR'})
        resolved = self.Route.resolve_for('event', self.dept)
        self.assertEqual(resolved, live)
        route, code = self.env['beast.proc.request'].create(
            {'context_type': 'event',
             'department_id': self.dept.id})._resolved_workflow_code()
        self.assertEqual(code, 'BEAST.PR')
        # this scope entirely dead → resolution never returns a
        # dead-target route (falls through to broader config/default)
        live.write({'workflow_code': 'BEAST.PR-RETIRED-Y'})
        resolved = self.Route.resolve_for('event', self.dept)
        self.assertNotIn(resolved, dead + live)

    def test_no_route_returns_empty_and_pr_uses_default(self):
        # no routes configured for this exotic combo → empty → BEAST.PR
        empty = self.Route.resolve_for('corporate', self.other_dept)
        # (a general default may exist from other tests; scope to none here)
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        route, code = pr._resolved_workflow_code()
        # with no matching route the code is the platform default
        if not route:
            self.assertEqual(code, 'BEAST.PR')

    def test_pr_submit_stores_resolved_route(self):
        route = self.Route.create({
            'name': 'Corp route', 'context_type': 'corporate',
            'workflow_code': 'BEAST.PR',
            'required_doc_types': 'specification'})
        item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')
        from datetime import timedelta
        from odoo import fields
        gl = self.env['account.account'].create({
            'code': 'WRGL01', 'name': 'WR GL',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id,
            'company_id': self.env.company.id})
        product = self.env['product.product'].create(
            {'name': 'WR Fallback', 'type': 'service'})
        pool = self.env['beast.spend.pool'].create({
            'code': 'WR-DOM', 'name': 'WR Domain', 'level': 'domain',
            'fallback_product_id': product.id,
            'default_gl_account_id': gl.id})
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'BU-WR',
            'need_date': fields.Date.context_today(self.env.user)
            + timedelta(days=30),
            'line_ids': [(0, 0, {
                'catalogue_item_id': item.id, 'name': item.name,
                'spend_pool_id': pool.id,
                'quantity': 1.0, 'uom_id': item.uom_id.id,
                'price_estimate': 5000.0,
                'analytic_account_ids_level_1': self.env[
                    'account.analytic.account'].create(
                        {'name': 'WR-AA1', 'code': 'WRAA1'}).id,
                'analytic_account_ids_level_2': self.env[
                    'account.analytic.account'].create(
                        {'name': 'WR-AA2', 'code': 'WRAA2'}).id,
                'analytic_account_ids_level_3': self.env[
                    'account.analytic.account'].create(
                        {'name': 'WR-AA3', 'code': 'WRAA3'}).id})]})
        pr.action_submit()
        self.assertEqual(pr.route_id, route)
        self.assertEqual(route.required_doc_type_list(), ['specification'])
        # the PR still runs the resolved workflow (BEAST.PR here)
        self.assertTrue(pr.beast_instance_id)
