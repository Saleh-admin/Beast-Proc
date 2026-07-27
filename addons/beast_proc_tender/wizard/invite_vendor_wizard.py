# -*- coding: utf-8 -*-
"""Invite-by-e-mail with provisional vendor onboarding (merge plan 4.3,
flow 9.6): typing an e-mail either REUSES the existing vendor (dedupe by
e-mail / tax id — no duplicate profiles) or onboards a PROVISIONAL profile
whose qualification runs through the ordinary vendor flow. The QUO-001
gate stays intact: only qualified vendors ever receive an invitation."""
from odoo import fields, models, _


class BeastInviteVendorWizard(models.TransientModel):
    _name = 'beast.invite.vendor.wizard'
    _description = 'BEAST PROC — Invite Vendor by E-mail'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, readonly=True,
        default=lambda self: self.env.context.get('active_id'))
    email = fields.Char(required=True, string='Vendor E-mail')
    name = fields.Char(
        string='Company Name',
        help="Required when the e-mail matches no existing vendor.")
    tax_id = fields.Char(
        string='Tax ID',
        help="Second dedupe key besides the e-mail.")

    def _ensure_portal_onboarding(self, partner, profile):
        """Put the vendor through the EXISTING custom_vendor_portal onboarding
        (same process as the portal's own invite): a portal user + a
        portal.vendor(is_invited) + the onboarding invitation mail, linked to
        the BEAST profile. Guarded — no-op if the vendor portal isn't
        installed or the vendor is already on the portal."""
        if 'portal.vendor' not in self.env or profile.portal_vendor_id:
            return False
        PortalVendor = self.env['portal.vendor'].sudo()
        portal = PortalVendor.search(
            [('partner_id', '=', partner.id)], limit=1)
        if not portal:
            Users = self.env['res.users'].sudo()
            user = Users.search([('login', '=', partner.email)], limit=1) \
                or (partner.user_ids and partner.user_ids[0])
            if not user:
                # reuse the deduped vendor partner as the portal login's
                # partner so profile ↔ portal ↔ user stay one identity
                user = Users.with_context(no_reset_password=True).create({
                    'partner_id': partner.id, 'login': partner.email,
                    'email': partner.email,
                    'groups_id': [(4, self.env.ref('base.group_portal').id)]})
            portal = PortalVendor.search(
                [('vendor_user_id', '=', user.id)], limit=1)
            if not portal:
                portal = PortalVendor.create({
                    'vendor_user_id': user.id, 'partner_id': partner.id,
                    'is_invited': True})
            if 'is_vendor' in user._fields:
                user.is_vendor = True
            if hasattr(portal, 'send_invitation_mail'):
                try:
                    portal.send_invitation_mail()
                except Exception:      # mail issues never block onboarding
                    pass
        profile.sudo().portal_vendor_id = portal.id
        return portal

    def action_invite(self):
        self.ensure_one()
        Err = self.env['beast.error.code']
        email = (self.email or '').strip().lower()
        if '@' not in email:
            Err.raise_error(
                'TND-001',
                reason=_('"%s" is not a valid e-mail address.') % self.email,
                required_action=_('Enter the vendor contact e-mail.'),
                reference=self.tender_id.reference)
        Partner = self.env['res.partner']
        Profile = self.env['beast.vendor.profile']
        # dedupe by e-mail OR tax id — never a duplicate profile
        domain = [('email', '=ilike', email)]
        if (self.tax_id or '').strip():
            domain = ['|'] + domain + [('vat', '=ilike', self.tax_id.strip())]
        partner = Partner.search(domain, limit=1)
        profile = partner and Profile.search(
            [('partner_id', '=', partner.id)], limit=1) or Profile
        if not partner:
            if not (self.name or '').strip():
                Err.raise_error(
                    'TND-001',
                    reason=_('the e-mail matches no existing vendor — the '
                             'company name is required to onboard a NEW '
                             'one.'),
                    required_action=_('Fill "Company Name" (and the tax id '
                                      'if known), then invite.'),
                    reference=self.tender_id.reference)
            partner = Partner.create({
                'name': self.name.strip(),
                'email': email,
                'vat': (self.tax_id or '').strip() or False,
            })
        if not profile:
            profile = Profile.create({
                'partner_id': partner.id,
                'qualification_status': 'in_progress',
            })
            profile._create_qualification_task(
                _('Qualify PROVISIONAL vendor (invited by e-mail to %s): '
                  '%s') % (self.tender_id.reference,
                           partner.display_name))
            profile.beast_audit(
                'VND-PROVISIONAL',
                reason=_('Provisionally onboarded from e-mail invite to '
                         'tender %s by %s (dedupe: no existing profile '
                         'matched %s%s).')
                % (self.tender_id.reference, self.env.user.name, email,
                   self.tax_id and ' / %s' % self.tax_id or ''))
        # connect to the EXISTING vendor-portal onboarding process
        self._ensure_portal_onboarding(partner, profile)
        if profile.qualification_status != 'qualified':
            # honest outcome: onboarded, but the QUO-001 gate stands —
            # the invitation happens the moment qualification completes.
            # Live-caught 2026-07-27: that promise needs a RECORD — the
            # pending row is visible on the tender's Invitations page and
            # converts automatically when the vendor becomes invitable.
            Pending = self.env['beast.tender.pending.invite']
            if not Pending.search([
                    ('tender_id', '=', self.tender_id.id),
                    ('vendor_profile_id', '=', profile.id)], limit=1):
                Pending.create({
                    'tender_id': self.tender_id.id,
                    'vendor_profile_id': profile.id,
                })
                self.tender_id.message_post(body=_(
                    'Vendor %s invited by e-mail — onboarding/qualification '
                    'in progress. Parked under "Awaiting Onboarding"; the '
                    'invitation is added automatically once the vendor '
                    'qualifies.') % partner.display_name)
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Vendor sent to onboarding'),
                    'message': _(
                        '%s has been sent through the vendor-portal '
                        'onboarding process (portal invitation issued); '
                        'qualification is IN PROGRESS and the worklist task '
                        'is open. The vendor now shows under "Awaiting '
                        'Onboarding" on the Invitations page and the tender '
                        'invitation is added automatically once the vendor '
                        'is approved (QUO-001).')
                    % partner.display_name,
                    'type': 'warning', 'sticky': True,
                },
            }
        Invitation = self.env['beast.vendor.invitation']
        invitation = Invitation.search([
            ('tender_id', '=', self.tender_id.id),
            ('vendor_profile_id', '=', profile.id)], limit=1)
        if not invitation:
            invitation = Invitation.create({
                'tender_id': self.tender_id.id,
                'vendor_profile_id': profile.id,
            })
        if invitation.state == 'draft' \
                and self.tender_id.state in ('released', 'clarification'):
            invitation.action_send_invite()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Invitation'),
            'res_model': 'beast.vendor.invitation',
            'res_id': invitation.id,
            'view_mode': 'form',
        }
