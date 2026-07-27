# -*- coding: utf-8 -*-
"""Vendor-portal smoke test (PORTAL_CONTRACT §4 contract test 1 baseline).

Creates a real portal vendor through the ``custom_vendor_portal`` identity
chain (``res.users`` with ``is_vendor=True`` auto-creates ``portal.vendor``
→ ``res.partner.vendor_id``), links the BEAST vendor profile, releases a
tender with an invitation for that vendor, then logs in as the portal user
and loads ``/vendor/beast/invitations``.
"""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import HttpCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestTenderPortal(HttpCase):

    def setUp(self):
        super().setUp()
        env = self.env
        # Portal vendor user via the custom_vendor_portal identity chain:
        # is_vendor=True → portal.vendor auto-created on res.users.create.
        self.password = 'BeastVendor!234'
        self.vendor_user = env['res.users'].with_context(
            no_reset_password=True).create({
                'name': 'Portal Bidder',
                'login': 'beast_portal_bidder',
                'email': 'beast_portal_bidder@beast.test',
                'password': self.password,
                'email': 'portal.bidder@test.example',
                'is_vendor': True,
                'groups_id': [(6, 0, [env.ref('base.group_portal').id])],
            })
        self.assertTrue(self.vendor_user.partner_id.vendor_id,
                        'custom_vendor_portal must auto-create portal.vendor')
        self.profile = env['beast.vendor.profile'].create({
            'partner_id': self.vendor_user.partner_id.id,
            'qualification_status': 'qualified',
        })
        self.assertEqual(self.profile.portal_vendor_id,
                         self.vendor_user.partner_id.vendor_id)

        # Minimal PR → sourcing case → released tender with the invitation
        item = env.ref('beast_proc_catalogue.catalogue_item_sample_laptop')
        pr = env['beast.proc.request'].create({
            'context_type': 'corporate',
            'org_unit_ref': 'OU-PORTAL-01',
            'need_date': fields.Date.today() + timedelta(days=60),
            'line_ids': [(0, 0, {
                'name': 'Portal smoke line',
                'catalogue_item_id': item.id,
                'quantity': 1.0,
                'uom_id': env.ref('uom.product_uom_unit').id,
                'price_estimate': 250000.0,
            })],
        })
        case = env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.write({'selected_route': 'rfq', 'min_vendor_threshold': 1})
        template = env['beast.response.template'].create({
            'name': 'Portal Smoke Template',
            'field_ids': [(0, 0, {
                'name': 'Delivery Approach', 'field_type': 'text',
                'envelope': 'technical', 'mandatory': True})],
        })
        tender_admin = env['res.users'].create({
            'name': 'Portal TND Admin', 'login': 'portal_tnd_admin', 'email': 'portal_tnd_admin@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('beast_proc_core.group_beast_user').id,
                env.ref('beast_proc_core.group_role_tender_admin').id])],
        })
        template.with_user(tender_admin).action_publish()
        now = fields.Datetime.now()
        self.tender = env['beast.tender.event'].create({
            'name': 'Portal Smoke Tender',
            'sourcing_case_id': case.id,
            'template_id': template.id,
            'submission_deadline': now + timedelta(days=5),
            'clarification_deadline': now + timedelta(days=3),
            'criteria_ids': [
                (0, 0, {'name': 'Technical fit', 'kind': 'technical',
                        'weight': 100.0}),
                (0, 0, {'name': 'Cost', 'kind': 'commercial',
                        'weight': 100.0}),
            ],
        })
        self.invitation = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': self.profile.id,
        })
        self.assertEqual(self.invitation.portal_user_id, self.vendor_user)
        pack = env['ir.attachment'].create({
            'name': 'tender_pack.pdf', 'datas': b'dGVuZGVyIHBhY2s=',
            'res_model': 'beast.tender.event', 'res_id': self.tender.id})
        self.tender.beast_attach_document(pack, doc_type='specification')
        self.tender.with_user(tender_admin).action_approve_release()
        self.tender.with_user(tender_admin).action_release()
        self.assertEqual(self.invitation.state, 'invited')

    def test_costsheet_redirects_typed_addendum_to_navigator(self):
        """A typed (schema v2) operational addendum has no flat
        question_ids — the legacy cost-sheet page would render an empty
        form. /costsheet must land the vendor on the typed section
        navigator instead (live finding, TND/2026/00024)."""
        typed = self.env.ref('beast_proc_tender.oa_std_v2')
        self.assertEqual(typed.schema_version, 2)
        # operational_addendum_id is not part of the frozen released
        # content (FROZEN_FIELDS) — settable on the released tender.
        self.tender.operational_addendum_id = typed
        self.authenticate('beast_portal_bidder', self.password)
        response = self.url_open(
            '/vendor/beast/tender/%s/costsheet' % self.tender.id)
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            '/vendor/beast/invitation/%s/addendum' % self.invitation.id,
            response.url)

    def test_required_actions_dashboard(self):
        """The invitations list opens with the vendor's outstanding
        required actions; an invited (unacknowledged) invitation demands
        acknowledgement."""
        self.authenticate('beast_portal_bidder', self.password)
        response = self.url_open('/vendor/beast/invitations')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Required actions', response.text)
        self.assertIn('Acknowledge (or decline) the invitation',
                      response.text)
        # acknowledged -> the remaining steps surface
        self.invitation.sudo().action_acknowledge()
        response = self.url_open('/vendor/beast/invitations')
        self.assertIn('Submit your sealed bid', response.text)
        self.assertIn('RFP line', response.text)

    def test_pricing_page_roundtrip(self):
        """The vendor prices a sealed RFP parent line from the portal;
        the sub-item lands with its explicit pricing status."""
        self.invitation.sudo().action_acknowledge()
        self.authenticate('beast_portal_bidder', self.password)
        url = '/vendor/beast/invitation/%s/pricing' % self.invitation.id
        page = self.url_open(url)
        self.assertEqual(page.status_code, 200)
        self.assertIn('Portal smoke line', page.text)
        parent = self.tender.rfp_parent_line_ids[0]
        import re
        csrf = re.search(
            r'name="csrf_token"\s+value="([^"]+)"', page.text).group(1)
        response = self.url_open(url, data={
            'csrf_token': csrf,
            'p_%d_status' % parent.id: 'priced',
            'p_%d_qty' % parent.id: '2',
            'p_%d_dur' % parent.id: '3',
            'p_%d_unit' % parent.id: '150.0',
            'new_name_1': 'Anti-static floor treatment',
            'new_qty_1': '1', 'new_unit_1': '500',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('Your pricing was saved', response.text)
        line = self.invitation.cost_line_ids.filtered(
            lambda l: l.parent_line_id == parent)
        self.assertEqual(line.pricing_status, 'priced')
        self.assertAlmostEqual(line.overall_cost, 900.0, places=2)
        own = self.invitation.cost_line_ids.filtered('vendor_defined')
        self.assertEqual(own.name, 'Anti-static floor treatment')

    def test_submit_page_renders(self):
        """The sealed-submission form renders (live finding: a
        t-as=\"env\" loop variable shadowed the qweb Environment and
        crashed web.frontend_layout with KeyError: 'ir.ui.view')."""
        self.authenticate('beast_portal_bidder', self.password)
        response = self.url_open(
            '/vendor/beast/tender/%s/submit' % self.tender.id)
        self.assertEqual(response.status_code, 200)
        self.assertIn('Submit Bid', response.text)
        self.assertIn('Delivery Approach', response.text)

    def test_portal_invitations_page(self):
        """The vendor logs in and sees their invitation list with the BEAST
        tender reference; the detail page renders too."""
        self.authenticate('beast_portal_bidder', self.password)
        response = self.url_open('/vendor/beast/invitations')
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.tender.reference, response.text)
        detail = self.url_open(
            '/vendor/beast/invitations/%s' % self.invitation.id)
        self.assertEqual(detail.status_code, 200)
        self.assertIn(self.tender.reference, detail.text)
        self.assertIn('Acknowledge', detail.text)
