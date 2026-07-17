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
        if profile.qualification_status != 'qualified':
            # honest outcome: onboarded, but the QUO-001 gate stands —
            # the invitation happens the moment qualification completes
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Provisional vendor onboarded'),
                    'message': _(
                        '%s is onboarded with qualification IN PROGRESS — '
                        'the qualification worklist task is open. The '
                        'QUO-001 gate stands: invite the vendor once '
                        'qualified.') % partner.display_name,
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
