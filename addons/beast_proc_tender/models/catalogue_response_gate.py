# -*- coding: utf-8 -*-
"""'Require vendor catalogue response before bid close' (TOTAL_AGREED
§9.9 / P3.4).

A buyer-controlled PER-TENDER toggle. When enabled, every participating
(acknowledged) vendor must submit or explicitly confirm its catalogue
response: the confirmation gates the vendor's bid finalization, and the
tender cannot close while an acknowledged vendor still lacks it. A
waiver takes authority, a reason and an audit. The toggle controls
response COMPLETENESS only — it never requires vendor items to become
internal catalogue items or Odoo products.
"""
from odoo import fields, models, _

CATALOGUE_RESPONSE_STATES = [
    ('pending', 'Pending'),
    ('confirmed', 'Confirmed'),
    ('waived', 'Waived'),
]


class BeastTenderEventCatalogueGate(models.Model):
    _inherit = 'beast.tender.event'

    require_catalogue_response = fields.Boolean(
        string='Require vendor catalogue response before bid close',
        tracking=True,
        help="§9.9: when on, an acknowledged vendor cannot finalize its "
             "bid — and the tender cannot close — without submitting or "
             "explicitly confirming its catalogue response (existing "
             "vendor-catalogue items and/or new ones). Completeness "
             "only: vendor items never have to become internal items or "
             "products. Waivers take authority, a reason and an audit.")

    def action_close_submissions(self):
        for rec in self.filtered('require_catalogue_response'):
            missing = rec.invitation_ids.filtered(
                lambda i: i.state == 'acknowledged'
                and i.catalogue_response_state == 'pending')
            if missing:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('this tender REQUIRES the vendor catalogue '
                             'response before bid close, and %d '
                             'acknowledged vendor(s) still lack it: %s')
                    % (len(missing), ', '.join(
                        missing.mapped(
                            'vendor_profile_id.partner_id.name'))),
                    required_action=_('Each vendor confirms its '
                                      'catalogue response, or the '
                                      'Tender Administrator records a '
                                      'waiver (authority + reason, '
                                      'audited).'),
                    owner=_('Tender Administrator'),
                    reference=rec.reference)
        return super().action_close_submissions()


class BeastVendorInvitationCatalogueGate(models.Model):
    _inherit = 'beast.vendor.invitation'

    catalogue_response_state = fields.Selection(
        CATALOGUE_RESPONSE_STATES, default='pending', required=True,
        copy=False, tracking=True, string='Catalogue Response',
        help="§9.9 completeness state — meaningful only when the tender "
             "requires the catalogue response before bid close.")
    catalogue_waiver_reason = fields.Text(
        readonly=True, copy=False,
        help="Why the requirement was waived for this vendor "
             "(authority-gated, audited).")

    def action_confirm_catalogue_response(self):
        """The vendor's explicit confirmation (portal or recorded by
        Procurement on the vendor's behalf) — completeness only."""
        for rec in self:
            rec.sudo().write({'catalogue_response_state': 'confirmed'})
            rec.sudo().beast_audit(
                'TND-CATRESP-CONFIRM',
                new_value='confirmed',
                reason=_('Vendor catalogue response confirmed for %s '
                         '(%s) by %s.')
                % (rec.tender_id.reference,
                   rec.vendor_profile_id.partner_id.name,
                   self.env.user.name))
        return True

    def action_waive_catalogue_response(self, reason=None):
        """§9.9: a permitted waiver requires authority, reason and
        audit."""
        reason = (reason or self.env.context.get(
            'beast_catresp_waiver_reason') or '').strip()
        for rec in self:
            # data reads run sudo (the DECIDING user may lack tender
            # ACLs); the AUTHORITY check stays on the real user — a
            # sudo'd resolver would authorise everyone
            rec_su = rec.sudo()
            if not rec._beast_user_in_authority(
                    'beast_proc_core.group_role_tender_admin',
                    param_key='tender.catalogue_response_waiver'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Waiving the catalogue-response requirement '
                             'is a Tender Administrator authority.'),
                    required_action=_('Route the waiver to the Tender '
                                      'Administrator.'),
                    owner=_('Tender Administrator'),
                    reference=rec_su.tender_id.reference)
            if not reason:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('A catalogue-response waiver requires a '
                             'documented reason.'),
                    required_action=_('State why the requirement is '
                                      'waived for this vendor.'),
                    reference=rec_su.tender_id.reference)
            rec_su.write({'catalogue_response_state': 'waived',
                          'catalogue_waiver_reason': reason})
            rec_su.beast_audit(
                'TND-CATRESP-WAIVE', new_value='waived',
                guardian_flag=True,
                reason=_('Catalogue-response requirement WAIVED for %s '
                         'on %s by %s: %s')
                % (rec_su.vendor_profile_id.partner_id.name,
                   rec_su.tender_id.reference, self.env.user.name,
                   reason))
        return True

    def submit_cost_sheet(self, answers=None, cost_lines=None,
                          portal_identity=None):
        """§9.9: with the toggle on, the catalogue response must be in
        BEFORE the vendor finalizes the bid."""
        for rec in self:
            if rec.tender_id.require_catalogue_response \
                    and rec.catalogue_response_state == 'pending':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('this tender requires your catalogue '
                             'response before the bid finalizes — '
                             'submit or confirm it first.'),
                    required_action=_('Confirm your catalogue response '
                                      '(existing items and/or new '
                                      'ones), then submit the cost '
                                      'sheet.'),
                    owner=_('Vendor'),
                    reference=rec.tender_id.reference)
        return super().submit_cost_sheet(
            answers=answers, cost_lines=cost_lines,
            portal_identity=portal_identity)
