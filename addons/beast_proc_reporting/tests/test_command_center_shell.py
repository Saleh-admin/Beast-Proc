# -*- coding: utf-8 -*-
"""R2.3 — the Command Center shell is role-aware: every visible tile and
KPI section works for the viewer; gated sections vanish from the
rendered view (server-side, via fields_view_get group processing)."""
from lxml import etree

from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCommandCenterShell(TransactionCase):

    def _tree_for(self, login, role_xmlids):
        groups = [self.env.ref('base.group_user'),
                  self.env.ref('beast_proc_core.group_beast_user')]
        groups += [self.env.ref(x) for x in role_xmlids]
        user = self.env['res.users'].create({
            'name': login, 'login': login,
            'email': '%s@test.local' % login,
            'groups_id': [(6, 0, [g.id for g in groups])]})
        res = self.env['beast.home.dashboard'].with_user(user)\
            .fields_view_get(view_type='form')
        return etree.fromstring(res['arch'])

    def _hidden(self, tree, xpath):
        """Odoo 14 group processing marks gated non-field nodes
        invisible='1' (they never render) rather than removing them."""
        nodes = tree.xpath(xpath)
        assert nodes, 'node not found: %s' % xpath
        return nodes[0].get('invisible') == '1'

    TILE = ("//div[@name='quicknav']/button[span["
            "@class='o_beast_tile_label' and text()='%s']]")

    def test_requester_shell(self):
        tree = self._tree_for('r23-req', [])
        # the requester keeps their three universal workspaces + KPIs
        self.assertFalse(self._hidden(tree, self.TILE % 'Buy Something'))
        self.assertFalse(self._hidden(tree, self.TILE % 'My Requests'))
        self.assertFalse(self._hidden(tree, "//div[@name='kpi_box_my']"))
        # role-gated tiles and sections never render
        self.assertTrue(
            self._hidden(tree, self.TILE % 'Procurement Cases'))
        self.assertTrue(
            self._hidden(tree, "//div[@name='kpi_box_finance']"))
        self.assertTrue(
            self._hidden(tree, "//div[@name='kpi_box_controls']"))

    def test_buyer_shell(self):
        tree = self._tree_for(
            'r23-buyer', ['beast_proc_core.group_role_buyer'])
        self.assertFalse(
            self._hidden(tree, self.TILE % 'Procurement Cases'))
        self.assertFalse(
            self._hidden(tree, "//div[@name='kpi_box_pipeline']"))
        self.assertFalse(
            self._hidden(tree, "//div[@name='kpi_box_finance']"))
        self.assertTrue(
            self._hidden(tree, "//div[@name='kpi_box_controls']"))

    def test_guardian_shell(self):
        tree = self._tree_for(
            'r23-guard', ['beast_proc_core.group_role_guardian'])
        self.assertFalse(
            self._hidden(tree, "//div[@name='kpi_box_controls']"))

    def test_every_tile_resolves_a_real_action(self):
        """Design-prompt rule 11: every visible action must work — each
        quick-nav tile references an installed window action."""
        view = self.env.ref(
            'beast_proc_reporting.view_beast_home_dashboard_form')
        tree = etree.fromstring(view.arch)
        tiles = tree.xpath("//div[@name='quicknav']/button[@type='action']")
        self.assertGreaterEqual(len(tiles), 5)
        for tile in tiles:
            action = self.env['ir.actions.act_window'].browse(
                int(tile.get('name')))
            self.assertTrue(action.exists(),
                            'dead tile action %s' % tile.get('name'))
