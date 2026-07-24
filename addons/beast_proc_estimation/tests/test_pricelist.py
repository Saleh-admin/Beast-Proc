# -*- coding: utf-8 -*-
"""R5.1 — the confidential pricelist: versioned approval, immutability,
rate resolution, and the confidentiality wall (acceptance #6)."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEventPricelist(TransactionCase):

    def setUp(self):
        super().setUp()
        today = fields.Date.context_today(self.env['res.users'])
        self.event = self.env['beast.event'].create({
            'name': 'R51 Festival', 'date_start': today,
            'date_end': today})
        self.radio = self.env['beast.operational.resource'].create({
            'name': 'Radio', 'code': 'R51-RADIO',
            'section_code': 'onsite', 'uom_name': 'radio-day',
            'qty_basis': 'count_days', 'owner_team': 'event_ops'})
        self.pricelist = self.env['beast.event.pricelist'].create({
            'name': 'R51 Ops Pricelist', 'event_id': self.event.id,
            'line_ids': [(0, 0, {'resource_id': self.radio.id,
                                 'rate': 21.44,
                                 'source': 'SS24 rate card'})]})

    def test_rate_resolution_needs_approval(self):
        Pricelist = self.env['beast.event.pricelist']
        rate, line = Pricelist.rate_for(self.event, self.radio)
        self.assertIsNone(rate)          # draft rates never resolve
        self.pricelist.action_approve()
        rate, line = Pricelist.rate_for(self.event, self.radio)
        self.assertEqual(rate, 21.44)
        self.assertEqual(line.source, 'SS24 rate card')

    def test_approved_rates_are_immutable_and_versioned(self):
        self.pricelist.action_approve()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.pricelist.write({'line_ids': [(5, 0, 0)]})
        action = self.pricelist.action_new_version()
        new = self.env['beast.event.pricelist'].browse(action['res_id'])
        self.assertEqual(new.version, 2)
        new.line_ids.write({'rate': 25.0})
        new.action_approve()
        self.assertEqual(self.pricelist.state, 'superseded')
        rate, _line = self.env['beast.event.pricelist'].rate_for(
            self.event, self.radio)
        self.assertEqual(rate, 25.0)      # latest approved version wins

    def _user(self, login, groups):
        return self.env['res.users'].create({
            'name': login, 'login': login,
            'email': '%s@test.local' % login,
            'groups_id': [(6, 0, [self.env.ref(g).id for g in groups])]})

    def test_confidentiality_wall(self):
        """Vendors and technical evaluators cannot read rates at all;
        FP&A can (rate owner, ruling N4)."""
        self.pricelist.action_approve()
        evaluator = self._user('r51-eval', [
            'base.group_user', 'beast_proc_core.group_beast_user',
            'beast_proc_core.group_role_technical_evaluator'])
        with self.assertRaises(AccessError):
            self.env['beast.event.pricelist'].with_user(
                evaluator).search([]).mapped('line_ids.rate')
        portal = self._user('r51-portal', ['base.group_portal'])
        with self.assertRaises(AccessError):
            self.env['beast.event.pricelist.line'].with_user(
                portal).search([('rate', '>', 0)])
        fpa = self._user('r51-fpa', [
            'base.group_user', 'beast_proc_core.group_beast_user',
            'beast_proc_core.group_role_budget_approver'])
        rates = self.env['beast.event.pricelist'].with_user(
            fpa).search([('id', '=', self.pricelist.id)])
        self.assertTrue(rates)

    def test_approval_authority(self):
        buyer = self._user('r51-buyer', [
            'base.group_user', 'beast_proc_core.group_beast_user',
            'beast_proc_core.group_role_buyer'])
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.pricelist.with_user(buyer).action_approve()
