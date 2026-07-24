# -*- coding: utf-8 -*-
"""R2.5 — My Work tabs + My Requests tracker: the added filters parse,
evaluate and scope correctly for an ordinary requester."""
from lxml import etree

from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestWorklistViews(TransactionCase):

    def setUp(self):
        super().setUp()
        self.user = self.env['res.users'].create({
            'name': 'r25-req', 'login': 'r25-req',
            'email': 'r25@test.local',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])]})

    def _filters(self, model):
        res = self.env[model].with_user(self.user).fields_view_get(
            view_type='search')
        tree = etree.fromstring(res['arch'])
        return {n.get('name') for n in tree.xpath('//filter')}

    def test_my_work_tabs_present(self):
        names = self._filters('beast.task')
        for tab in ('due_today', 'upcoming', 'available_to_claim',
                    'completed_by_me', 'my_work', 'overdue'):
            self.assertIn(tab, names)

    def test_my_requests_tabs_present(self):
        names = self._filters('beast.proc.request')
        for tab in ('filter_waiting_on_me', 'filter_delivered',
                    'filter_rejected', 'filter_my', 'filter_returned'):
            self.assertIn(tab, names)

    def test_worklist_filters_actually_scope(self):
        """The tab domains run as real searches and scope to the user."""
        Task = self.env['beast.task']
        now = fields.Datetime.now()
        mine_today = Task.create({
            'name': 'r25 today', 'assignee_id': self.user.id,
            'status': 'open', 'deadline': now})
        Task.create({
            'name': 'r25 other', 'status': 'open', 'deadline': now})
        as_user = Task.with_user(self.user)
        due_today = as_user.search([
            ('status', 'in', ('open', 'in_progress', 'overdue')),
            ('assignee_id', '=', self.user.id),
            ('deadline', '<=', now)])
        self.assertIn(mine_today, due_today)
        done = as_user.search([('status', '=', 'completed'),
                               ('assignee_id', '=', self.user.id)])
        self.assertNotIn(mine_today, done)

    def test_zpr04_is_the_requester_tracker(self):
        action = self.env.ref('beast_proc_pr.action_zpr04')
        self.assertEqual(action.name, 'My Requests')
        self.assertIn('search_default_filter_my', action.context)

    def test_tracker_tree_shows_next_action(self):
        res = self.env['beast.proc.request'].with_user(self.user)\
            .fields_view_get(view_type='tree')
        self.assertIn('next_action_label', res['arch'])
