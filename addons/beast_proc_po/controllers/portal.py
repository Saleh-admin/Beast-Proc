# -*- coding: utf-8 -*-
"""BEAST vendor-portal PO acknowledgement pages (flow 9.13 step 6).

Namespace and auth split per PORTAL_CONTRACT (same pattern as
``beast_proc_tender.controllers.portal``):

* routes live under ``/vendor/beast/...`` inside the existing
  ``custom_vendor_portal`` UX — this class inherits
  ``portal.CustomerPortal`` additively;
* all routes are ``auth='user'`` — the identity chain is asserted by the
  vendor-scoped record rule (``portal_user_id = user.id``), searched
  sudo-FREE;
* ``sudo()`` appears only AFTER the ownership assertion, (a) to render
  PO content the vendor is entitled to see and (b) to execute the audited
  ``action_acknowledge`` on behalf of the asserted identity (portal ACLs
  are read-only by design). The acknowledgement is audited PO-ACK with
  the ``portal.vendor`` identity.
"""
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

from ..models.po_control import CONTROL_STATES

PORTAL_LABELS = {
    'control_state_labels': dict(CONTROL_STATES),
}


class BeastPoPortal(CustomerPortal):

    # ------------------------------------------------------------------
    # /my home counter (additive)
    # ------------------------------------------------------------------
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'beast_po_ack_count' in counters:
            values['beast_po_ack_count'] = \
                request.env['beast.po.control'].search_count(
                    self._own_po_control_domain())
        return values

    # ------------------------------------------------------------------
    # Identity chain helpers (vendor-scoped record rule, sudo-free reads)
    # ------------------------------------------------------------------
    def _own_po_control_domain(self):
        return [('portal_user_id', '=', request.env.user.id),
                ('state', 'in', ('issued', 'acknowledged', 'closed'))]

    def _own_po_controls(self):
        return request.env['beast.po.control'].search(
            self._own_po_control_domain(), order='id desc')

    def _own_po_control(self, control_id):
        """The vendor's own control or an empty recordset — fetched
        sudo-free under the record rule, returned sudo AFTER the
        ownership assertion so the template can traverse the PO."""
        control = request.env['beast.po.control'].search(
            self._own_po_control_domain() + [('id', '=', int(control_id))],
            limit=1)
        return control.sudo()

    # ------------------------------------------------------------------
    # Purchase orders list
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/pos'], type='http', auth='user',
                website=True, sitemap=False)
    def beast_po_list(self, **kw):
        return request.render(
            'beast_proc_po.portal_beast_pos', {**PORTAL_LABELS,
                'page_name': 'beast_pos',
                'controls': self._own_po_controls().sudo(),
            })

    # ------------------------------------------------------------------
    # PO summary + acknowledgement
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/po/<int:control_id>/acknowledge'],
                type='http', auth='user', methods=['GET', 'POST'],
                website=True, sitemap=False)
    def beast_po_acknowledge(self, control_id, **post):
        control = self._own_po_control(control_id)
        if not control:
            return request.not_found()
        error = None
        if request.httprequest.method == 'POST':
            # sudo: audited model action on the asserted own control;
            # attribution carries the portal.vendor identity. The vendor's
            # acknowledgement DECISION (merge plan 5.3): accept records the
            # mobilization date and acknowledges; clarify/reject keep the PO
            # ISSUED and open a buyer worklist task.
            identity = control._portal_identity()
            decision = (post.get('decision') or 'accept').strip()
            note = post.get('note') or ''
            mobilization = post.get('mobilization_date') or False
            try:
                if decision == 'clarify':
                    control.action_ack_clarify(
                        note=note, portal_identity=identity)
                elif decision == 'reject':
                    control.action_ack_reject(
                        note=note, portal_identity=identity)
                else:  # accept — also the legacy plain-acknowledge default
                    control.action_ack_accept(
                        portal_identity=identity,
                        mobilization_date=mobilization)
            except BeastProcError as exc:
                error = str(exc)
        return request.render(
            'beast_proc_po.portal_beast_po_ack', {**PORTAL_LABELS,
                'page_name': 'beast_pos',
                'control': control,
                'po': control.purchase_order_id,
                'error': error,
            })
