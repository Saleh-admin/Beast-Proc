# -*- coding: utf-8 -*-
"""Action HQ: one hub on the PR that lists + launches every available action /
related record (extensible per module via _hq_actions / action_hq_run)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestActionHq(TransactionCase):

    def setUp(self):
        super().setUp()
        self.pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})

    def test_open_hq_populates_lines(self):
        act = self.pr.action_open_hq()
        self.assertEqual(act['res_model'], 'beast.action.hq')
        hq = self.env['beast.action.hq'].browse(act['res_id'])
        keys = hq.line_ids.mapped('key')
        # core governance actions are always available
        for k in ('documents', 'scope_package', 'audit'):
            self.assertIn(k, keys)

    def test_hq_run_dispatches_core_action(self):
        act = self.pr.action_hq_run('documents')
        self.assertIsInstance(act, dict)
        self.assertEqual(act.get('type'), 'ir.actions.act_window')

    def test_hq_line_go_returns_action(self):
        act = self.pr.action_open_hq()
        hq = self.env['beast.action.hq'].browse(act['res_id'])
        audit_line = hq.line_ids.filtered(lambda l: l.key == 'audit')[:1]
        self.assertTrue(audit_line)
        res = audit_line.action_go()
        self.assertIsInstance(res, dict)

    def test_hq_run_unknown_key_raises(self):
        with self.assertRaises(NotImplementedError):
            self.pr.action_hq_run('nope_nonexistent_key')
