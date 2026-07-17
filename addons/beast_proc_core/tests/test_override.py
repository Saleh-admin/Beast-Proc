# -*- coding: utf-8 -*-
"""Governed override service (procurement-automation batch 8):
the Overrider role, mandatory reason, old/new/user/timestamp + audit."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestOverride(TransactionCase):

    def setUp(self):
        super().setUp()
        base = [self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id]
        self.overrider = self.env['res.users'].create({
            'name': 'OV Overrider', 'login': 'ov_overrider',
            'email': 'ov_overrider@beast.test',
            'groups_id': [(6, 0, base + [
                self.env.ref('beast_proc_core.group_role_overrider').id])]})
        self.plain = self.env['res.users'].create({
            'name': 'OV Plain', 'login': 'ov_plain',
            'email': 'ov_plain@beast.test',
            'groups_id': [(6, 0, base)]})
        # any governed record with the transaction mixin
        self.doc = self.env['beast.event'].create({'name': 'OV Event'})

    def test_override_records_log_and_audit(self):
        entry = self.env['beast.override.log'].with_user(
            self.overrider).record(
            self.doc, 'stage-skip', 'Emergency: venue changed.',
            old_value='draft', new_value='closed')
        self.assertEqual(entry.action_code, 'stage-skip')
        self.assertEqual(entry.user_id, self.overrider)
        self.assertTrue(entry.override_at)
        self.assertEqual(entry.old_value, 'draft')
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.event'), ('res_id', '=', self.doc.id),
            ('action_code', '=', 'OVERRIDE')])
        self.assertTrue(audit)
        self.assertTrue(all(audit.mapped('guardian_flag')))

    def test_override_requires_role(self):
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.env['beast.override.log'].with_user(
                self.plain).record(self.doc, 'x', 'no authority')

    def test_override_requires_reason(self):
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.env['beast.override.log'].with_user(
                self.overrider).record(self.doc, 'x', '   ')

    def test_mixin_sugar_on_transaction_record(self):
        # beast_override() convenience on a transaction-mixin record
        pr = self.env['beast.proc.request'].create({})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        entry = case.with_user(self.overrider).beast_override(
            'route-deviation', 'Documented exception.')
        self.assertEqual(entry.model_name, 'beast.sourcing.case')
        self.assertEqual(entry.res_id, case.id)

    def test_override_log_is_append_only(self):
        entry = self.env['beast.override.log'].with_user(
            self.overrider).record(self.doc, 'x', 'documented')
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            entry.sudo().write({'reason': 'tampered'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            entry.sudo().unlink()
