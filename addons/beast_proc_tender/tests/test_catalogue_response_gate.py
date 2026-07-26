# -*- coding: utf-8 -*-
"""§9.9 / P3.4 — the 'Require vendor catalogue response before bid
close' toggle: bid-finalization gate, tender-close gate, governed
waiver."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)


@tagged('post_install', '-at_install', 'beast_proc')
class TestCatalogueResponseGate(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {'name': 'gate need', 'quantity': 1.0,
                                 'price_estimate': 10.0})]})
        case = env['beast.sourcing.case'].create_for_pr(pr)
        self.tender = env['beast.tender.event'].create({
            'name': 'CatResp Tender', 'sourcing_case_id': case.id})
        self.tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.add(
                fields.Datetime.now(), days=5)})
        partner = env['res.partner'].create(
            {'name': 'CatResp Vendor', 'vat': '300000000000077'})
        vendor = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        self.invitation = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': vendor.id})
        self.invitation.sudo().write({'state': 'acknowledged'})
        self.admin_user = env['res.users'].create({
            'name': 'CatResp Admin', 'login': 'catresp_admin',
            'email': 'catresp_admin@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('beast_proc_core.group_beast_user').id,
                env.ref(
                    'beast_proc_core.group_role_tender_admin').id])]})

    def test_toggle_off_changes_nothing(self):
        self.assertFalse(self.tender.require_catalogue_response)
        self.invitation.submit_cost_sheet()   # finalizes freely
        self.tender.with_user(self.admin_user).action_close_submissions()
        self.assertEqual(self.tender.state, 'submission_closed')

    def test_bid_finalization_gated_until_confirmed(self):
        self.tender.write({'require_catalogue_response': True})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.invitation.submit_cost_sheet()
        self.assertIn('catalogue response', str(ctx.exception))
        self.invitation.action_confirm_catalogue_response()
        self.assertEqual(self.invitation.catalogue_response_state,
                         'confirmed')
        self.invitation.submit_cost_sheet()   # now finalizes

    def test_close_blocked_then_waiver_clears(self):
        self.tender.write({'require_catalogue_response': True})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.tender.with_user(
                self.admin_user).action_close_submissions()
        self.assertIn('CatResp Vendor', str(ctx.exception))
        # a plain user cannot waive
        plain = self.env['res.users'].create({
            'name': 'CatResp Plain', 'login': 'catresp_plain',
            'email': 'catresp_plain@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id])]})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.with_user(
                plain).action_waive_catalogue_response('why not')
        # the admin needs a REASON
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.with_user(
                self.admin_user).action_waive_catalogue_response('')
        self.invitation.with_user(
            self.admin_user).action_waive_catalogue_response(
            'vendor supplies bespoke services — no catalogue applies')
        self.assertEqual(self.invitation.catalogue_response_state,
                         'waived')
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.invitation._name),
            ('res_id', '=', self.invitation.id),
            ('action_code', '=', 'TND-CATRESP-WAIVE')])
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)
        self.tender.with_user(self.admin_user).action_close_submissions()
        self.assertEqual(self.tender.state, 'submission_closed')
