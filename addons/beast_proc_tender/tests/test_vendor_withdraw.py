# -*- coding: utf-8 -*-
"""Vendor withdrawal: an acknowledged vendor may decline participation
with a mandatory reason while the window is open; declining withdraws
every live bid envelope (never sealed/opened), and the whole path is
refused once submissions close."""
from datetime import timedelta

from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestVendorWithdraw(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].sudo().create(
            {'context_type': 'corporate'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'Withdraw Tender', 'sourcing_case_id': case.id})
        partner = env['res.partner'].sudo().create({'name': 'WD Vendor'})
        profile = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        profile.sudo().write({'qualification_status': 'qualified'})
        self.invitation = env['beast.vendor.invitation'].sudo().create({
            'tender_id': self.tender.id,
            'vendor_profile_id': profile.id})
        self.tender.sudo().write({
            'submission_deadline':
                fields.Datetime.now() + timedelta(days=2)})
        self.tender.sudo().write({'state': 'released'})
        self.invitation.sudo().write({'state': 'acknowledged'})

    def _submit_envelope(self):
        submission = self.env['beast.bid.submission'].sudo().create({
            'invitation_id': self.invitation.id,
            'envelope': 'technical'})
        submission.action_vendor_submit({'Answer': 'yes'})
        return submission

    def test_decline_after_acknowledge_withdraws_live_envelopes(self):
        submission = self._submit_envelope()
        self.assertEqual(submission.state, 'submitted')
        self.invitation.action_decline('Cannot meet the timeline.')
        self.assertEqual(self.invitation.state, 'declined')
        self.assertEqual(self.invitation.declined_reason,
                         'Cannot meet the timeline.')
        self.assertEqual(submission.state, 'withdrawn')
        # withdrawn envelopes never seal at close
        self.tender.sudo().action_close_submissions()
        self.assertEqual(submission.state, 'withdrawn')

    def test_decline_requires_reason(self):
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.action_decline('   ')

    def test_decline_refused_after_close(self):
        self._submit_envelope()
        self.tender.sudo().action_close_submissions()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.action_decline('Too late to leave.')
        self.assertEqual(self.invitation.state, 'acknowledged')
