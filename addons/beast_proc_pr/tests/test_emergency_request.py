# -*- coding: utf-8 -*-
"""Batch F — procurement-initiated Emergency Request wizard (policy §8.3)."""
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEmergencyRequest(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base = [ref('base.group_user').id, ref('beast_proc_core.group_beast_user').id]
        self.buyer = self.env['res.users'].create({
            'name': 'EMG Buyer', 'login': 'beast_emg_buyer',
            'email': 'beast_emg_buyer@beast.test',
            'groups_id': [(6, 0, base + [ref('beast_proc_core.group_role_buyer').id])]})
        self.plain = self.env['res.users'].create({
            'name': 'EMG Plain', 'login': 'beast_emg_plain',
            'email': 'beast_emg_plain@beast.test',
            'groups_id': [(6, 0, base)]})

    def _wizard(self, user):
        return self.env['beast.emergency.request.wizard'].with_user(user).create({
            'description': 'Emergency site cleaning crew — 48h to showtime',
            'context_type': 'corporate',
            'need_date': '2026-08-01',
            'reason': 'Incumbent vendor pulled out; safety risk if unresolved.'})

    def test_non_procurement_cannot_raise(self):
        wiz = self._wizard(self.plain)
        with self.assertRaises(BeastProcError) as err:
            wiz.action_create_emergency_pr()
        self.assertIn('APR-001', str(err.exception))

    def test_procurement_raises_flagged_emergency_pr(self):
        wiz = self._wizard(self.buyer)
        action = wiz.action_create_emergency_pr()
        pr = self.env['beast.proc.request'].browse(action['res_id'])
        self.assertTrue(pr.business_continuity)
        self.assertTrue(pr.emergency_initiated)
        self.assertEqual(pr.emergency_reason,
                         'Incumbent vendor pulled out; safety risk if unresolved.')
        self.assertTrue(pr.emergency_hop_deadline)   # 24h HoP-approval clock set
        self.assertEqual(pr.description,
                         'Emergency site cleaning crew — 48h to showtime')
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.proc.request'), ('res_id', '=', pr.id),
            ('action_code', '=', 'PR-EMERGENCY-INIT')]))
