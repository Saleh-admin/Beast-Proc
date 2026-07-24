# -*- coding: utf-8 -*-
"""R2.2 — navigation gating: an ordinary requester's menu collapses to the
requester surface; each operational tree stays visible to its owning
role. Presentation only — the ACL layer is the security control."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestNavigationGating(TransactionCase):

    def _user(self, login, role_xmlids):
        groups = [self.env.ref('base.group_user'),
                  self.env.ref('beast_proc_core.group_beast_user')]
        groups += [self.env.ref(x) for x in role_xmlids]
        return self.env['res.users'].create({
            'name': login, 'login': login,
            'email': '%s@test.local' % login,
            'groups_id': [(6, 0, [g.id for g in groups])]})

    def _visible(self, user):
        Menu = self.env['ir.ui.menu'].with_user(user)
        visible = Menu.browse(Menu._visible_menu_ids())
        return {m.complete_name for m in visible}

    def test_requester_sees_only_the_requester_surface(self):
        seen = self._visible(self._user('r22-req', []))
        beast = {p for p in seen if p.startswith('BEAST PROC')}
        # the requester surface stays
        self.assertIn('BEAST PROC/Purchase Requests/Create PR (ZPR01)',
                      beast)
        self.assertIn('BEAST PROC/Reporting/Command Center (ZHOME)', beast)
        self.assertIn('BEAST PROC/My Role Workspace', beast)
        # the operational trees are gone
        for tree in ('Sourcing', 'Tendering', 'Evaluation', 'Award',
                     'Budget', 'Vendors', 'Contracts',
                     'Purchase Orders (BEAST)', 'Delivery & Closure',
                     'Fast Track & Oversight', 'Events', 'Documents',
                     'Configuration'):
            hit = [p for p in beast
                   if p.startswith('BEAST PROC/%s' % tree)]
            self.assertFalse(
                hit, 'requester still sees %s: %s' % (tree, hit))
        # monitoring/legacy leaves are gone too
        self.assertNotIn(
            'BEAST PROC/Purchase Requests/PR Monitoring (ZPR05)', beast)
        self.assertNotIn(
            'BEAST PROC/Reporting/Reporting Center (ZREP01)', beast)

    def test_each_role_keeps_its_tree(self):
        cases = [
            (['beast_proc_core.group_role_buyer'],
             'BEAST PROC/Sourcing/Sourcing Workbench'),
            (['beast_proc_core.group_role_budget_approver'],
             'BEAST PROC/Budget/FP&A Funding Clearance (ZFUND01)'),
            (['beast_proc_core.group_role_tender_admin'],
             'BEAST PROC/Tendering/Tender Monitor'),
            (['beast_proc_core.group_role_technical_evaluator'],
             'BEAST PROC/Evaluation/Evaluation Center'),
            (['beast_proc_core.group_role_guardian'],
             'BEAST PROC/Fast Track & Oversight/Breach Register'),
            (['beast_proc_core.group_role_legal_contract_manager'],
             'BEAST PROC/Contracts/Contract Register (ZCTR01)'),
            (['beast_proc_core.group_role_goods_receiver'],
             'BEAST PROC/Delivery & Closure/Goods Receipt (ZGRN01)'),
        ]
        for i, (roles, path) in enumerate(cases):
            user = self._user('r22-role-%d' % i, roles)
            self.assertIn(path, self._visible(user),
                          '%s lost %s' % (roles[0], path))

    def test_legacy_template_surfaces_frozen_to_admin(self):
        buyer = self._user(
            'r22-ta', ['beast_proc_core.group_role_tender_admin'])
        seen = self._visible(buyer)
        self.assertNotIn('BEAST PROC/Tendering/Template Builder', seen)
        self.assertNotIn(
            'BEAST PROC/Tendering/Field & Template Simulator', seen)
        admin = self._user('r22-adm', ['beast_proc_core.group_beast_admin'])
        self.assertIn('BEAST PROC/Tendering/Template Builder',
                      self._visible(admin))
