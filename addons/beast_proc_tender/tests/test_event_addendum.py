# -*- coding: utf-8 -*-
"""Event-model realignment — the operational addendum (tender template) is set
once on the festival event, and a competitive RFP spawned for a PR under that
event inherits it automatically."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEventAddendum(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        self.buyer = self.env['res.users'].create({
            'name': 'EVT Buyer', 'login': 'beast_evt_buyer',
            'email': 'beast_evt_buyer@beast.test',
            'groups_id': [(6, 0, [
                ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id,
                ref('beast_proc_core.group_role_buyer').id])]})
        self.addendum = self.env['beast.operational.addendum'].sudo().create(
            {'name': 'Cleaning RFP', 'code': 'EVT-OADD'})

    def test_event_carries_addendum(self):
        event = self.env['beast.event'].sudo().create({
            'name': 'SoundStorm 2025',
            'operational_addendum_id': self.addendum.id})
        self.assertEqual(event.operational_addendum_id, self.addendum)

    def test_spawned_tender_inherits_event_addendum(self):
        env = self.env
        event = env['beast.event'].sudo().create({
            'name': 'SoundStorm 2025',
            'operational_addendum_id': self.addendum.id})
        pr = env['beast.proc.request'].sudo().create(
            {'context_type': 'event', 'event_id': event.id})
        case = env['beast.sourcing.case'].sudo().search(
            [('pr_id', '=', pr.id)], limit=1) \
            or env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        # sanctioned direct write to the strategy-approval state (the assess/
        # confirm lifecycle is the sourcing suite's concern)
        case.sudo().write({'selected_route': 'rfp',
                           'state': 'strategy_approval'})
        case.with_user(self.buyer).action_complete_strategy()
        tender = env['beast.tender.event'].sudo().search(
            [('sourcing_case_id', '=', case.id)], limit=1)
        self.assertTrue(tender, 'a competitive strategy must spawn a tender')
        self.assertEqual(tender.operational_addendum_id, self.addendum,
                         'the spawned RFP should inherit the event addendum')
