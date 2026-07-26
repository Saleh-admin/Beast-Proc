# -*- coding: utf-8 -*-
"""Vendor-portal pages for the COMPLETE vendor catalogue (P3-d —
TOTAL_AGREED §9.1/§9.2 portal wiring).

Routes live under ``/vendor/beast/catalogue`` next to the tender portal
namespace. Same contract as the tender pages: ``auth='user'``; reads of
the vendor's OWN rows run sudo-free on the vendor-scoped record rules
(``portal_user_id = user.id``); ``sudo()`` appears only to execute the
audited engine actions on behalf of the asserted identity (parse /
import — the batch was fetched under the requesting user's rules
first)."""
import base64

from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal


class BeastVendorCataloguePortal(CustomerPortal):

    def _vendor_profile(self):
        """The requesting portal user's vendor profile (identity chain
        profile → portal.vendor → user, falling back to the partner's
        user)."""
        user = request.env.user
        Profile = request.env['beast.vendor.profile'].sudo()
        profile = Profile.search([
            ('portal_vendor_id.vendor_user_id', '=', user.id)], limit=1)
        if not profile:
            profile = Profile.search([
                ('partner_id', '=', user.partner_id.id)], limit=1)
        return profile

    # ------------------------------------------------------------------
    @http.route('/vendor/beast/catalogue', type='http', auth='user',
                website=True)
    def catalogue_home(self, **kw):
        profile = self._vendor_profile()
        if not profile:
            return request.render(
                'beast_proc_vendor.portal_catalogue_no_vendor', {})
        items = request.env['beast.vendor.catalogue.item'].search(
            [], order='name')     # record rules scope to the vendor
        batches = request.env['beast.vendor.import.batch'].search(
            [], order='id desc', limit=10)
        return request.render(
            'beast_proc_vendor.portal_catalogue_home', {
                'profile': profile,
                'items': items,
                'batches': batches,
                'page_name': 'beast_vendor_catalogue',
            })

    @http.route('/vendor/beast/catalogue/template', type='http',
                auth='user', website=True)
    def catalogue_template(self, **kw):
        if not self._vendor_profile():
            return request.redirect('/vendor/beast/catalogue')
        data = request.env[
            'beast.vendor.import.batch'].sudo().generate_template()
        return request.make_response(data, headers=[
            ('Content-Type',
             'application/vnd.openxmlformats-officedocument.'
             'spreadsheetml.sheet'),
            ('Content-Disposition',
             'attachment; filename="beast_vendor_catalogue.xlsx"'),
        ])

    @http.route('/vendor/beast/catalogue/upload', type='http',
                auth='user', website=True, methods=['POST'],
                csrf=True)
    def catalogue_upload(self, workbook=None, **kw):
        profile = self._vendor_profile()
        if not profile or workbook is None:
            return request.redirect('/vendor/beast/catalogue')
        batch = request.env['beast.vendor.import.batch'].sudo().create({
            'vendor_profile_id': profile.id,
            'file': base64.b64encode(workbook.read()),
            'file_name': workbook.filename or 'upload.xlsx',
        })
        batch.action_parse()
        return request.redirect(
            '/vendor/beast/catalogue/import/%d' % batch.id)

    @http.route('/vendor/beast/catalogue/import/<int:batch_id>',
                type='http', auth='user', website=True)
    def catalogue_preview(self, batch_id, **kw):
        # fetched under the vendor's OWN record rules — ownership assert
        batch = request.env['beast.vendor.import.batch'].search(
            [('id', '=', batch_id)], limit=1)
        if not batch:
            return request.redirect('/vendor/beast/catalogue')
        return request.render(
            'beast_proc_vendor.portal_catalogue_preview', {
                'batch': batch,
                'page_name': 'beast_vendor_catalogue',
            })

    @http.route('/vendor/beast/catalogue/import/<int:batch_id>/confirm',
                type='http', auth='user', website=True,
                methods=['POST'], csrf=True)
    def catalogue_confirm(self, batch_id, **kw):
        batch = request.env['beast.vendor.import.batch'].search(
            [('id', '=', batch_id)], limit=1)
        if not batch:
            return request.redirect('/vendor/beast/catalogue')
        try:
            batch.sudo().action_import()
        except Exception as exc:  # surfaced on the preview page
            return request.render(
                'beast_proc_vendor.portal_catalogue_preview', {
                    'batch': batch,
                    'import_error': str(exc),
                    'page_name': 'beast_vendor_catalogue',
                })
        return request.redirect(
            '/vendor/beast/catalogue/import/%d' % batch.id)
