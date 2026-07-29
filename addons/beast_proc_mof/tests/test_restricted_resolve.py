# -*- coding: utf-8 -*-
"""Dimension resolution never needs accounting ACLs (live finding: a
requester submitting a PR hit the account.analytic.default access
error — a plain-env recordset union silently stripped the sudo)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestRestrictedResolve(TransactionCase):

    def test_requester_resolves_without_accounting_acls(self):
        env = self.env
        user = env['res.users'].sudo().with_context(
            no_reset_password=True).create({
                'name': 'FD Requester', 'login': 'fd_requester_test',
                'email': 'fd_requester_test@beast.test',
                'groups_id': [(6, 0, [
                    env.ref('base.group_user').id,
                    env.ref('beast_proc_core.group_beast_user').id])]})
        self.assertFalse(
            user.has_group('analytic.group_analytic_accounting'))
        gl = env['account.account'].sudo().search([], limit=1)
        self.assertTrue(gl)
        env['account.analytic.default'].sudo().create({
            'account_id': gl.id, 'company_id': env.company.id})
        resolved = env['beast.fd.rule'].with_user(user).resolve_line(
            gl_account=gl)
        self.assertIsInstance(resolved, dict)
