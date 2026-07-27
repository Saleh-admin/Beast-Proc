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

    def _filled_workbook(self, answer='Priced', unit=150.0):
        """Export the workbook, fill one requested line + one proposal
        with openpyxl, return the bytes."""
        import io
        import openpyxl
        parent = self.tender.rfp_parent_line_ids[0]
        book = openpyxl.load_workbook(io.BytesIO(
            self.invitation.build_catalogue_workbook()))
        sheet = next(s for s in book.worksheets
                     if s.title not in ('Instructions', 'Config'))
        new_row = None
        for row in sheet.iter_rows():
            key = row[0].value
            if key == 'P:%d' % parent.id:
                # the cart identity: the requester's catalogue item is
                # sealed onto the requested line
                self.assertIn(parent.catalogue_item_id.name,
                              str(row[2].value))
                row[5].value = answer
                row[6].value = 2
                row[7].value = 3
                row[8].value = unit
            elif key == 'NEW' and new_row is None:
                new_row = row
        new_row[1].value = 'Anti-static floor treatment'
        new_row[2].value = 'ESD-safe resin coat'
        new_row[3].value = 'Service'
        new_row[4].value = 'Units'
        new_row[5].value = 'Both'
        new_row[6].value = 1
        new_row[8].value = 500
        out = io.BytesIO()
        book.save(out)
        return out.getvalue()

    def test_catalogue_workbook_roundtrip(self):
        """Export -> fill -> import: the requested-line answer lands as
        a sub-item and the proposal becomes a structured catalogue
        request (item type / UoM / context / pool / reference price).
        A COMPLETE import auto-confirms the §9.9 catalogue response."""
        self.invitation.sudo().action_acknowledge()
        self.tender.sudo().write({'require_catalogue_response': True})
        result = self.invitation.sudo().import_catalogue_workbook(
            self._filled_workbook())
        self.assertFalse(result['errors'])
        self.assertEqual(result['answers'], 1)
        self.assertEqual(result['proposals'], 1)
        parent = self.tender.rfp_parent_line_ids[0]
        line = self.invitation.cost_line_ids.filtered(
            lambda l: l.parent_line_id == parent)
        self.assertEqual(line.pricing_status, 'priced')
        self.assertAlmostEqual(line.overall_cost, 900.0, places=2)
        own = self.invitation.cost_line_ids.filtered('vendor_defined')
        self.assertEqual(own.name, 'Anti-static floor treatment')
        # every sealed line answered -> the catalogue response confirms
        self.assertEqual(self.invitation.catalogue_response_state,
                         'confirmed')
        request = own.catalogue_request_id
        self.assertTrue(request, 'the proposal must land in catalogue '
                                 'governance immediately')
        self.assertEqual(request.proposed_item_type, 'service')
        self.assertEqual(request.proposed_uom_id.name, 'Units')
        self.assertEqual(request.context_applicability, 'both')
        self.assertAlmostEqual(request.reference_unit_price, 500.0)
        # re-import is an upsert — no duplicate lines or requests
        self.invitation.sudo().import_catalogue_workbook(
            self._filled_workbook(unit=175.0))
        line = self.invitation.cost_line_ids.filtered(
            lambda l: l.parent_line_id == parent)
        self.assertEqual(len(line), 1)
        self.assertAlmostEqual(line.unit_cost, 175.0, places=2)
        self.assertEqual(len(self.invitation.cost_line_ids.filtered(
            'vendor_defined')), 1)

    def test_catalogue_workbook_rejects_invalid_rows(self):
        """All-or-nothing: an Answer outside the configured list aborts
        the whole import with a row-addressed error."""
        self.invitation.sudo().action_acknowledge()
        result = self.invitation.sudo().import_catalogue_workbook(
            self._filled_workbook(answer='Maybe later'))
        self.assertTrue(result['errors'])
        self.assertIn('Maybe later', result['errors'][0])
        self.assertFalse(self.invitation.cost_line_ids)

    def test_catalogue_workbook_wrong_tender_names_the_source(self):
        """A workbook downloaded for another tender is refused with a
        message naming BOTH tenders (live finding: 'unknown requested
        line key P:1' told the vendor nothing)."""
        self.invitation.sudo().action_acknowledge()
        env = self.env
        pr2 = env['beast.proc.request'].sudo().create(
            {'context_type': 'corporate'})
        case2 = env['beast.sourcing.case'].sudo().create({'pr_id': pr2.id})
        tender2 = env['beast.tender.event'].sudo().create({
            'name': 'Other Tender', 'sourcing_case_id': case2.id,
            'submission_deadline':
                fields.Datetime.now() + timedelta(days=3)})
        tender2.sudo().write({'state': 'released'})
        invitation2 = env['beast.vendor.invitation'].sudo().create({
            'tender_id': tender2.id,
            'vendor_profile_id': self.profile.id})
        invitation2.sudo().write({'state': 'acknowledged'})
        result = invitation2.import_catalogue_workbook(
            self._filled_workbook())
        self.assertTrue(result['errors'])
        self.assertIn(self.tender.reference, result['errors'][0])
        self.assertIn(tender2.reference, result['errors'][0])
        self.assertFalse(invitation2.cost_line_ids)

    def test_catalogue_workbook_pages(self):
        """The tool page and the xlsx download both serve."""
        self.invitation.sudo().action_acknowledge()
        self.authenticate('beast_portal_bidder', self.password)
        page = self.url_open(
            '/vendor/beast/invitation/%s/pricing' % self.invitation.id)
        self.assertEqual(page.status_code, 200)
        self.assertIn('Download Workbook', page.text)
        download = self.url_open(
            '/vendor/beast/invitation/%s/catalogue.xlsx'
            % self.invitation.id)
        self.assertEqual(download.status_code, 200)
        self.assertIn('spreadsheetml', download.headers['Content-Type'])
        self.assertTrue(download.content.startswith(b'PK'))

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
