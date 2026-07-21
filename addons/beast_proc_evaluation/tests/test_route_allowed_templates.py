# -*- coding: utf-8 -*-
"""Task #38 — the WORKFLOW route pins which tender templates apply. The buyer
picks one of that set on the tender space; the requester may only SUGGEST one
from it. An empty set means NO restriction (config-first — existing routes and
the default BEAST.PR flow are never broken)."""
from odoo.tests.common import TransactionCase, tagged
from odoo.exceptions import ValidationError

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestRouteAllowedTemplates(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base = [ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id]
        self.buyer = self.env['res.users'].create({
            'name': 'RA Buyer', 'login': 'ra_buyer',
            'email': 'ra_b@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_buyer').id])]})
        Tmpl = self.env['beast.evaluation.template']
        self.tmpl_a = Tmpl.create({
            'code': 'RA-A', 'name': 'RA Allowed',
            'committee_ids': [(0, 0, {
                'name': 'Tech', 'committee_type': 'Technical',
                'weight': 100.0, 'is_approving': True})]})
        self.tmpl_b = Tmpl.create({
            'code': 'RA-B', 'name': 'RA Other',
            'committee_ids': [(0, 0, {
                'name': 'Tech', 'committee_type': 'Technical',
                'weight': 100.0, 'is_approving': True})]})
        Route = self.env['beast.workflow.route']
        self.route_open = Route.create({
            'name': 'RA Open', 'context_type': 'corporate'})
        self.route_restricted = Route.create({
            'name': 'RA Restricted', 'context_type': 'corporate',
            'allowed_template_ids': [(6, 0, [self.tmpl_a.id])]})

    def _pr_ev(self, route):
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        pr.sudo().write({'route_id': route.id})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = self.env['beast.tender.event'].create(
            {'name': 'RA Tender', 'sourcing_case_id': case.id})
        ev = self.env['beast.evaluation'].create({'tender_id': tender.id})
        return pr, ev

    def test_unrestricted_route_allows_any_template(self):
        pr, ev = self._pr_ev(self.route_open)
        # no set pinned → the computed allowed set is EVERY template
        self.assertIn(self.tmpl_a, pr.route_allowed_template_ids)
        self.assertIn(self.tmpl_b, pr.route_allowed_template_ids)
        ev.applied_template_id = self.tmpl_b
        ev.with_user(self.buyer).action_apply_template()
        self.assertEqual(ev.applied_template_id, self.tmpl_b)
        self.assertTrue(ev.committee_ids)

    def test_restricted_route_allows_in_set(self):
        pr, ev = self._pr_ev(self.route_restricted)
        self.assertEqual(pr.route_allowed_template_ids, self.tmpl_a)
        self.assertEqual(ev.route_allowed_template_ids, self.tmpl_a)
        ev.applied_template_id = self.tmpl_a
        ev.with_user(self.buyer).action_apply_template()
        self.assertEqual(ev.applied_template_id, self.tmpl_a)
        self.assertTrue(ev.committee_ids)

    def test_restricted_route_blocks_out_of_set_on_evaluation(self):
        pr, ev = self._pr_ev(self.route_restricted)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            ev.applied_template_id = self.tmpl_b

    def test_restricted_route_blocks_requester_suggestion(self):
        pr, ev = self._pr_ev(self.route_restricted)
        pr.suggested_evaluation_template_id = self.tmpl_a  # in-set → ok
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            pr.suggested_evaluation_template_id = self.tmpl_b

    def test_apply_guard_fires_when_route_tightens(self):
        # picked while the route was open, then the route tightens → the
        # buyer-facing apply guard (BeastProcError) fires with guidance
        pr, ev = self._pr_ev(self.route_open)
        ev.applied_template_id = self.tmpl_b
        pr.sudo().write({'route_id': self.route_restricted.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            ev.with_user(self.buyer).action_apply_template()

    def test_autogen_clamps_conflicting_default_to_route_set(self):
        # HIGH pool → playbook default PP-TENDER-STD; the route restricts to
        # tmpl_a, so auto-generation must clamp the default to the route set
        # (the workflow's authority wins) — and NOT trip the new constraint.
        high = self.env.ref('beast_proc_core.spend_pool_high')
        pr = self.env['beast.proc.request'].create({'spend_pool_id': high.id})
        pr.sudo().write({'route_id': self.route_restricted.id})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.sudo().write({'state': 'strategy_approval',
                           'selected_route': 'tender'})
        case.with_user(self.buyer).action_complete_strategy()
        tender = self.env['beast.tender.event'].search(
            [('sourcing_case_id', '=', case.id)])
        ev = self.env['beast.evaluation'].search(
            [('tender_id', '=', tender.id)])
        self.assertEqual(ev.applied_template_id, self.tmpl_a)
