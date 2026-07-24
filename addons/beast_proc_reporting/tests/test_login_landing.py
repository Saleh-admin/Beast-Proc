# -*- coding: utf-8 -*-
"""R2.1 — login-landing policy: internal roles must never land on the
vendor portal (Command Center design prompt, 'Role landing behavior')."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestLoginLanding(TransactionCase):

    def _user(self, login, groups):
        return self.env['res.users'].create({
            'name': login, 'login': login, 'email': '%s@test.local' % login,
            'groups_id': [(6, 0, [self.env.ref(g).id for g in groups])],
        })

    def test_internal_user_lands_on_web(self):
        user = self._user('r21-internal', ['base.group_user'])
        self.assertEqual(user._beast_login_audience(), 'internal')
        self.assertEqual(user._beast_login_destination(), '/web')

    def test_portal_user_lands_on_my(self):
        user = self._user('r21-portal', ['base.group_portal'])
        self.assertEqual(user._beast_login_audience(), 'portal')
        self.assertEqual(user._beast_login_destination(), '/my')

    def test_vendor_user_keeps_the_vendor_portal(self):
        user = self._user('r21-vendor', ['base.group_portal'])
        if 'vendor_id' not in user.partner_id._fields:
            self.skipTest('legacy vendor landscape not installed')
        self.env['portal.vendor'].sudo().create(
            {'partner_id': user.partner_id.id})
        # vendor_id is a stored compute over vendor_ids on the partner
        self.assertEqual(user._beast_login_audience(), 'vendor')
        self.assertEqual(user._beast_login_destination(), '/vendor')

    def test_landing_is_config_first(self):
        user = self._user('r21-configured', ['base.group_user'])
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_home.landing_internal',
            '/web#action=beast_command_center')
        self.assertEqual(user._beast_login_destination(),
                         '/web#action=beast_command_center')
