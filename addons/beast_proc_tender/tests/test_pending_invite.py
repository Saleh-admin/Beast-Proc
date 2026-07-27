# -*- coding: utf-8 -*-
"""Pending tender invites (live-caught 2026-07-27): inviting a vendor
who still has to onboard/qualify must (a) be VISIBLE on the tender
immediately (Awaiting Onboarding) and (b) convert into a real
invitation automatically the moment the vendor becomes invitable —
the wizard's "invited once qualified" promise. QUO-001 is never
weakened: conversion runs the same invitation create gate, so a
qualified-but-restricted vendor stays pending until the restriction
lifts."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestPendingInvite(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Tender = self.env['beast.tender.event']
        self.Invitation = self.env['beast.vendor.invitation']
        self.Pending = self.env['beast.tender.pending.invite']
        item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'OU-PND-1',
            'need_date': fields.Date.today() + timedelta(days=90),
            'line_ids': [(0, 0, {
                'name': 'Pending invite line',
                'catalogue_item_id': item.id, 'quantity': 1.0,
                'uom_id': item.uom_id.id, 'price_estimate': 400000.0})],
        })
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.write({'selected_route': 'rfq', 'min_vendor_threshold': 1})
        now = fields.Datetime.now()
        self.tender = self.Tender.create({
            'name': 'Pending Invite Tender',
            'sourcing_case_id': case.id,
            'submission_deadline': now + timedelta(hours=48),
            'clarification_deadline': now + timedelta(hours=24),
        })

    def _invite_by_email(self, email, name):
        return self.env['beast.invite.vendor.wizard'].create({
            'tender_id': self.tender.id,
            'email': email, 'name': name,
        }).action_invite()

    def test_unknown_vendor_parks_visibly_then_auto_invites(self):
        self._invite_by_email('new.vendor@pending.test', 'Pending Vendor Co')
        profile = self.env['beast.vendor.profile'].search(
            [('partner_id.email', '=', 'new.vendor@pending.test')])
        self.assertEqual(profile.qualification_status, 'in_progress')
        # (a) visible immediately: parked on the tender, NO invitation yet
        pending = self.Pending.search([('tender_id', '=', self.tender.id)])
        self.assertEqual(pending.vendor_profile_id, profile)
        self.assertFalse(self.Invitation.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)]))
        # re-invite is idempotent — still one pending row
        self._invite_by_email('new.vendor@pending.test', 'Pending Vendor Co')
        self.assertEqual(len(self.Pending.search(
            [('tender_id', '=', self.tender.id)])), 1)
        # (b) qualification completes → the invitation appears by itself
        profile.write({'qualification_status': 'qualified'})
        invitation = self.Invitation.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)])
        self.assertEqual(len(invitation), 1)
        self.assertEqual(invitation.state, 'draft')   # tender not released
        self.assertFalse(
            self.Pending.search([('tender_id', '=', self.tender.id)]))

    def test_restricted_vendor_stays_pending_until_lifted(self):
        self._invite_by_email('restricted@pending.test', 'Restricted Co')
        profile = self.env['beast.vendor.profile'].search(
            [('partner_id.email', '=', 'restricted@pending.test')])
        profile.write({'restriction': 'suspended'})
        # qualification alone is NOT enough — QUO-001 keeps it pending
        profile.write({'qualification_status': 'qualified'})
        self.assertFalse(self.Invitation.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)]))
        self.assertTrue(self.Pending.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)]))
        # lifting the restriction converts it
        profile.write({'restriction': 'none'})
        self.assertTrue(self.Invitation.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)]))
        self.assertFalse(self.Pending.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)]))

    def test_stale_tender_drops_pending_with_note(self):
        self._invite_by_email('late@pending.test', 'Late Co')
        profile = self.env['beast.vendor.profile'].search(
            [('partner_id.email', '=', 'late@pending.test')])
        self.tender.write({'state': 'cancelled'})
        profile.write({'qualification_status': 'qualified'})
        self.assertFalse(self.Invitation.search(
            [('tender_id', '=', self.tender.id),
             ('vendor_profile_id', '=', profile.id)]))
        self.assertFalse(self.Pending.search(
            [('tender_id', '=', self.tender.id)]))
