# -*- coding: utf-8 -*-
"""Governed financial-dimension override (re-engineering batch 5): a derived
dimension may be overridden only by the Overrider role, with a recorded
reason, written to the append-only override log + guardian audit."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestDimensionOverride(TransactionCase):

    def setUp(self):
        super().setUp()
        self.dim = self.env['beast.fd.dimension'].search(
            [('enabled', '=', True)], limit=1)
        self.acc_old = self.env['account.analytic.account'].create(
            {'name': 'FD Old', 'code': 'FDOLD'})
        self.acc_new = self.env['account.analytic.account'].create(
            {'name': 'FD New', 'code': 'FDNEW'})
        item = self.env['beast.catalogue.item'].create_provisional(
            name='FD Override Item', origin='fd-test')
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {
                'catalogue_item_id': item.id, 'name': item.name,
                'quantity': 1.0,
                self.dim.field_name: self.acc_old.id})],
        })
        self.line = self.pr.line_ids
        base = self.env.ref('base.group_user').id
        beast = self.env.ref('beast_proc_core.group_beast_user').id
        over = self.env.ref('beast_proc_core.group_role_overrider').id
        self.plain = self.env['res.users'].create({
            'name': 'FD Plain', 'login': 'fd_plain', 'email': 'p@beast.test',
            'groups_id': [(6, 0, [base, beast])]})
        self.overrider = self.env['res.users'].create({
            'name': 'FD Overrider', 'login': 'fd_over', 'email': 'o@beast.test',
            'groups_id': [(6, 0, [base, beast, over])]})

    def _wizard(self, user):
        return self.env['beast.fd.override.wizard'].with_user(user).create({
            'line_id': self.line.id, 'dimension_id': self.dim.id,
            'new_account_id': self.acc_new.id, 'reason': 'Correcting mis-code'})

    def test_overrider_can_override_with_audit(self):
        self._wizard(self.overrider).action_apply()
        self.assertEqual(self.line[self.dim.field_name], self.acc_new)
        log = self.env['beast.override.log'].search([
            ('model_name', '=', 'beast.proc.request.line'),
            ('res_id', '=', self.line.id),
            ('action_code', '=', 'FD-DIMENSION-OVERRIDE')])
        self.assertTrue(log)
        self.assertIn('Correcting mis-code', log[0].reason)

    def test_non_overrider_blocked(self):
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._wizard(self.plain).action_apply()

    def test_override_passes_the_post_submission_freeze(self):
        """User-caught on PR/26/00293: the governed override IS the
        sanctioned post-submission correction (handoff §2.3/§4) — the
        version-preservation freeze admits it through its own audited
        escape, the write runs as the REAL user, and the signature
        re-resolves immediately. Ungoverned writes stay frozen."""
        self.pr.with_context(beast_workflow_engine=True).write(
            {'state': 'business_review'})
        # ungoverned direct write: still frozen
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.line.with_user(self.overrider).write(
                {self.dim.field_name: self.acc_new.id})
        # the governed override passes and re-resolves
        self._wizard(self.overrider).action_apply()
        self.assertEqual(self.line[self.dim.field_name], self.acc_new)
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.proc.request'),
            ('res_id', '=', self.pr.id),
            ('action_code', '=', 'PR-DIM-CORRECT')], limit=1)
        self.assertTrue(audit)
        self.assertIn('Correcting mis-code', audit.reason)
        self.assertIn('FD Overrider', audit.reason)   # the REAL user

    def test_override_returns_to_the_clearance_workspace(self):
        """Opened from the workspace, applying the override lands back on
        the SAVED workspace with rows re-resolved."""
        self.pr.with_context(beast_workflow_engine=True).write(
            {'state': 'budget_check'})
        action = self.env['beast.budget.clear.wizard'].open_for(self.pr)
        workspace = self.env['beast.budget.clear.wizard'].browse(
            action['res_id'])
        wiz = self.env['beast.fd.override.wizard'].with_user(
            self.overrider).create({
                'line_id': self.line.id, 'dimension_id': self.dim.id,
                'new_account_id': self.acc_new.id,
                'reason': 'Correcting mis-code',
                'clear_wizard_id': workspace.id})
        result = wiz.action_apply()
        self.assertEqual(result.get('res_id'), workspace.id)
        self.assertEqual(result.get('target'), 'current')
        self.assertEqual(self.line[self.dim.field_name], self.acc_new)

    def test_route_can_forbid_override(self):
        route = self.env['beast.workflow.route'].create({
            'name': 'No-override route', 'context_type': 'corporate',
            'allow_dimension_override': False})
        self.pr.sudo().write({'route_id': route.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self._wizard(self.overrider).action_apply()
