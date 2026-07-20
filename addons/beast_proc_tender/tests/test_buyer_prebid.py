# -*- coding: utf-8 -*-
"""E3 — buyer per-vendor approve/reject BEFORE bidding.

The buyer vets every invited vendor before the tender releases. A vendor
the buyer rejects (with a mandatory reason) is HELD BACK at release: it is
never invited, never portal-visible, and does not count toward the minimum.
The decision defaults to 'approved' so existing flows are unchanged.
"""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestBuyerPrebid(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Tender = self.env['beast.tender.event']
        self.Invitation = self.env['beast.vendor.invitation']
        self.item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')
        self.uom_unit = self.env.ref('uom.product_uom_unit')
        group_user = self.env.ref('base.group_user')
        beast_user = self.env.ref('beast_proc_core.group_beast_user')

        def make_user(name, login, group_xmlid):
            return self.env['res.users'].create({
                'name': name, 'login': login,
                'email': '%s@test.example' % login,
                'groups_id': [(6, 0, [
                    group_user.id, beast_user.id,
                    self.env.ref(group_xmlid).id])]})
        self.tender_admin = make_user(
            'PB Admin', 'pb_test_admin',
            'beast_proc_core.group_role_tender_admin')
        self.buyer = make_user(
            'PB Buyer', 'pb_test_buyer', 'beast_proc_core.group_role_buyer')
        self.outsider = make_user(
            'PB Outsider', 'pb_test_outsider',
            'beast_proc_core.group_role_technical_evaluator')
        self._seq = 0

    # ------------------------------------------------------------------
    # Helpers (mirrors test_tender.py)
    # ------------------------------------------------------------------
    def _make_template(self):
        self._seq += 1
        template = self.env['beast.response.template'].create({
            'name': 'PB Response Template %s' % self._seq,
            'field_ids': [
                (0, 0, {'name': 'Delivery Approach', 'field_type': 'text',
                        'envelope': 'technical', 'mandatory': True,
                        'sequence': 1}),
                (0, 0, {'name': 'Total Bid Price (SAR)',
                        'field_type': 'number', 'envelope': 'commercial',
                        'mandatory': True, 'sequence': 2}),
            ]})
        template.with_user(self.tender_admin).action_publish()
        return template

    def _make_vendor(self, name):
        partner = self.env['res.partner'].create({'name': name})
        return self.env['beast.vendor.profile'].create({
            'partner_id': partner.id, 'qualification_status': 'qualified'})

    def _make_tender(self, invite=2, min_vendors=1):
        self._seq += 1
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'org_unit_ref': 'OU-PB-%02d' % self._seq,
            'need_date': fields.Date.today() + timedelta(days=90),
            'line_ids': [(0, 0, {
                'name': 'Prebid test line',
                'catalogue_item_id': self.item.id,
                'quantity': 1.0, 'uom_id': self.uom_unit.id,
                'price_estimate': 400000.0})]})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.write({'selected_route': 'rfq',
                    'min_vendor_threshold': min_vendors})
        now = fields.Datetime.now()
        tender = self.Tender.create({
            'name': 'PB Tender %s' % self._seq,
            'sourcing_case_id': case.id,
            'template_id': self._make_template().id,
            'submission_deadline': now + timedelta(hours=48),
            'criteria_ids': [
                (0, 0, {'name': 'Technical fit', 'kind': 'technical',
                        'weight': 100.0}),
                (0, 0, {'name': 'Total cost', 'kind': 'commercial',
                        'weight': 100.0})]})
        invitations = self.Invitation
        for i in range(invite):
            vendor = self._make_vendor('PB Bidder %s-%s' % (self._seq, i))
            invitations |= self.Invitation.create({
                'tender_id': tender.id, 'vendor_profile_id': vendor.id})
        return tender, invitations

    def _release(self, tender):
        attachment = self.env['ir.attachment'].create({
            'name': 'pack.pdf', 'datas': b'cGFjaw==',
            'res_model': 'beast.tender.event', 'res_id': tender.id})
        tender.beast_attach_document(attachment, doc_type='specification')
        tender.with_user(self.tender_admin).action_approve_release()
        tender.with_user(self.tender_admin).action_release()
        return tender

    # ------------------------------------------------------------------
    # Tests
    # ------------------------------------------------------------------
    def test_default_decision_is_approved(self):
        _tender, invitations = self._make_tender(invite=1)
        self.assertEqual(invitations.buyer_prebid_decision, 'approved')

    def test_rejected_vendor_held_back_at_release(self):
        tender, invitations = self._make_tender(invite=2)
        keep, drop = invitations[0], invitations[1]
        drop.with_user(self.buyer).action_buyer_prebid_reject(
            reason='Restricted in the requesting region.')
        self.assertEqual(drop.buyer_prebid_decision, 'rejected')
        self._release(tender)
        # the kept vendor is invited; the rejected one stays draft (held back)
        self.assertEqual(keep.state, 'invited')
        self.assertEqual(drop.state, 'draft')
        # the veto is audited on the tender
        held = self.env['beast.audit.event'].search([
            ('model_name', '=', 'beast.tender.event'),
            ('res_id', '=', tender.id),
            ('action_code', '=', 'VND-PREBID-HELD')])
        self.assertTrue(held)

    def test_reject_requires_reason(self):
        _tender, invitations = self._make_tender(invite=1)
        with self.assertRaises(BeastProcError) as ctx:
            invitations.with_user(self.buyer).action_buyer_prebid_reject()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')

    def test_only_buyer_can_decide(self):
        _tender, invitations = self._make_tender(invite=1)
        with self.assertRaises(BeastProcError) as ctx:
            invitations.with_user(self.outsider).action_buyer_prebid_reject(
                reason='nope')
        self.assertEqual(ctx.exception.beast_code, 'APR-001')

    def test_approve_clears_prior_rejection(self):
        _tender, invitations = self._make_tender(invite=1)
        inv = invitations[0]
        inv.with_user(self.buyer).action_buyer_prebid_reject(reason='hold')
        self.assertEqual(inv.buyer_prebid_decision, 'rejected')
        inv.with_user(self.buyer).action_buyer_prebid_approve()
        self.assertEqual(inv.buyer_prebid_decision, 'approved')

    def test_release_blocked_when_all_rejected(self):
        tender, invitations = self._make_tender(invite=1)
        invitations.with_user(self.buyer).action_buyer_prebid_reject(
            reason='all out')
        with self.assertRaises(BeastProcError) as ctx:
            self._release(tender)
        self.assertEqual(ctx.exception.beast_code, 'TND-001')

    def test_reject_after_release_refused(self):
        tender, invitations = self._make_tender(invite=2)
        self._release(tender)
        # an already-invited vendor can no longer be pre-bid rejected
        with self.assertRaises(BeastProcError) as ctx:
            invitations[0].with_user(self.buyer).action_buyer_prebid_reject(
                reason='too late')
        self.assertEqual(ctx.exception.beast_code, 'TND-001')

    def test_rejected_vendor_excluded_from_minimum(self):
        # min 2, invite 2, reject 1 → below minimum → release blocked
        tender, invitations = self._make_tender(invite=2, min_vendors=2)
        invitations[0].with_user(self.buyer).action_buyer_prebid_reject(
            reason='drop one')
        with self.assertRaises(BeastProcError) as ctx:
            self._release(tender)
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('minimum', str(ctx.exception).lower())
