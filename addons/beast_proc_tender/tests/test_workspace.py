# -*- coding: utf-8 -*-
"""Tender Workspace vs Evaluation Workspace (re-engineering batch 8): the
tender owns vendor management and renders the vendor workspace; the internal
evaluation workspace is launched FROM the tender once vendors have
responded."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestTenderWorkspace(TransactionCase):

    def _tender(self):
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        return self.env['beast.tender.event'].create(
            {'name': 'WS Tender', 'sourcing_case_id': case.id})

    def test_workspace_renders(self):
        tender = self._tender()
        html = tender.workspace_html
        self.assertIn('Tender Workspace', html)
        self.assertIn('Invited', html)  # vendor-management tiles present

    def test_all_vendors_visible_but_quo001_gates_invite(self):
        # the selector no longer hard-hides non-approved vendors (so invited /
        # failed ones are visible) …
        self.assertFalse(self.env['beast.vendor.invitation']._fields[
            'vendor_profile_id'].domain)
        # … but QUO-001 still blocks actually inviting a non-approved vendor
        tender = self._tender()
        partner = self.env['res.partner'].create({'name': 'WS Unqualified'})
        profile = self.env['beast.vendor.profile'].create({
            'partner_id': partner.id, 'qualification_status': 'in_progress'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.env['beast.vendor.invitation'].sudo().create({
                'tender_id': tender.id, 'vendor_profile_id': profile.id})

    def test_invite_wizard_connects_to_portal_onboarding(self):
        if 'portal.vendor' not in self.env:
            self.skipTest('vendor portal not installed')
        tender = self._tender()
        self.env['beast.invite.vendor.wizard'].create({
            'tender_id': tender.id, 'email': 'wsnewvendor@example.com',
            'name': 'WS New Vendor Co'}).action_invite()
        partner = self.env['res.partner'].search(
            [('email', '=ilike', 'wsnewvendor@example.com')], limit=1)
        self.assertTrue(partner)
        profile = self.env['beast.vendor.profile'].search(
            [('partner_id', '=', partner.id)], limit=1)
        self.assertTrue(profile)
        # the invited vendor is now on the custom_vendor_portal onboarding
        self.assertTrue(profile.portal_vendor_id)
        self.assertEqual(profile.portal_vendor_id.partner_id, partner)

    def test_evaluation_launched_from_tender(self):
        tender = self._tender()
        # no evaluation yet → launch guides the user instead of failing blind
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            tender.action_open_evaluation_workspace()
        evaluation = self.env['beast.evaluation'].create(
            {'tender_id': tender.id})
        act = tender.action_open_evaluation_workspace()
        self.assertEqual(act['res_model'], 'beast.evaluation')
        self.assertEqual(act['res_id'], evaluation.id)
