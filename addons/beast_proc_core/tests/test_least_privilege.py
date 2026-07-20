# -*- coding: utf-8 -*-
"""Batch B2 (least-privilege, requester-first): back-office configuration is
hidden from requesters but unchanged for every other role."""
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestRequesterConfigVisibility(TransactionCase):

    def setUp(self):
        super().setUp()
        base_user = self.env.ref('base.group_user').id
        Users = self.env['res.users']
        self.requester = Users.create({
            'name': 'B2 Requester', 'login': 'b2_req',
            'email': 'b2_req@beast.test',
            'groups_id': [(6, 0, [base_user, self.env.ref(
                'beast_proc_core.group_role_requester').id])]})
        self.buyer = Users.create({
            'name': 'B2 Buyer', 'login': 'b2_buyer',
            'email': 'b2_buyer@beast.test',
            'groups_id': [(6, 0, [base_user, self.env.ref(
                'beast_proc_core.group_role_buyer').id])]})

    def test_requester_cannot_read_approval_matrix(self):
        row = self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review', 'value_from': 0, 'value_to': 0,
            'approver_group_id': self.env.ref(
                'beast_proc_core.group_role_buyer').id})
        # requester: scoped away by the deny rule + direct read blocked
        self.assertFalse(self.env['beast.approval.matrix'].with_user(
            self.requester).search([('id', '=', row.id)]))
        with self.assertRaises(AccessError):
            row.with_user(self.requester).read(['stage_code'])
        # a staff role keeps full read (unchanged from before B2)
        self.assertTrue(self.env['beast.approval.matrix'].with_user(
            self.buyer).search([('id', '=', row.id)]))

    def test_requester_cannot_read_backoffice_config_models(self):
        """The whole group-1 set is denied to requesters; the buyer still
        reads whatever is seeded (proves the deny is requester-only)."""
        for model in ('beast.config.version', 'beast.config.rule',
                      'beast.sod.rule', 'beast.approval.matrix',
                      'beast.notification.rule',
                      # group 2
                      'beast.procurement.playbook', 'beast.fd.rule',
                      'beast.fd.crosswalk', 'beast.budget.policy',
                      'beast.budget.mode.rule', 'beast.guardian.rule',
                      'beast.juro.status.map', 'beast.vendor.kpi.template'):
            self.assertFalse(
                self.env[model].with_user(self.requester).search([]),
                '%s must be hidden from requesters' % model)
            # buyer read must not raise (full visibility retained)
            self.env[model].with_user(self.buyer).search([])
