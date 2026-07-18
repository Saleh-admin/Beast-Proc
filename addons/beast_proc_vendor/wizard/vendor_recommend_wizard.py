# -*- coding: utf-8 -*-
"""Requester vendor recommendation (config-gated).

When ``beast_vendor.allow_requester_recommendation`` is enabled, a requester
may recommend a vendor by supplying enough seed information for the vendor to
complete the onboarding form on ``portal.vendor``. The vendor becomes
CONSIDERED only — invited to onboard, profile unqualified — NOT chosen, let
alone accepted; the existing qualification gate (QUO-001) still bars them
from tenders until they qualify."""
from odoo import api, fields, models, _

ALLOW_PARAM = 'beast_vendor.allow_requester_recommendation'


class BeastVendorRecommendationWizard(models.TransientModel):
    _name = 'beast.vendor.recommendation.wizard'
    _description = 'BEAST PROC Recommend a Vendor'

    vendor_name = fields.Char(string='Vendor / Company', required=True)
    contact_name = fields.Char(string='Contact Person')
    email = fields.Char(
        string='Email', required=True,
        help="The onboarding invitation is sent here — the vendor completes "
             "the portal.vendor onboarding form.")
    phone = fields.Char()
    category = fields.Char(
        string='Procurement Category',
        help="Comma-separated category codes the vendor may serve.")
    justification = fields.Text(
        string='Why recommend this vendor?', required=True)
    context_type = fields.Selection(
        [('corporate', 'Corporate'), ('event', 'Event')],
        string='Procurement Context',
        help="When set, gating is checked per context "
             "(beast_vendor.allow_requester_recommendation_<context>), "
             "falling back to the global policy.")

    def _recommendation_allowed(self):
        """Condition-driven gate: some procurement types permit requester
        recommendation and others do not. A context-specific policy
        parameter (…_corporate / …_event) wins when present; otherwise the
        global policy applies."""
        self.ensure_one()
        ICP = self.env['ir.config_parameter'].sudo()
        if self.context_type:
            specific = ICP.get_param(
                '%s_%s' % (ALLOW_PARAM, self.context_type))
            if specific in ('True', 'False'):
                return specific == 'True'
        return ICP.get_param(ALLOW_PARAM, 'False') == 'True'

    def action_recommend(self):
        self.ensure_one()
        if not self._recommendation_allowed():
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Requester vendor recommendation is not enabled in '
                         'the configuration.'),
                required_action=_('Ask a System Administrator to enable '
                                  'beast_vendor.allow_requester_recommendation.'),
                owner=_('System Administrator'))
        Partner = self.env['res.partner'].sudo()
        partner = Partner.search(
            ['|', ('email', '=', self.email),
             ('name', '=', self.vendor_name)], limit=1)
        if not partner:
            partner = Partner.create({
                'name': self.vendor_name, 'email': self.email,
                'phone': self.phone, 'is_company': True})
        PortalVendor = self.env['portal.vendor'].sudo()
        portal = PortalVendor.search(
            [('partner_id', '=', partner.id)], limit=1)
        if not portal:
            portal = PortalVendor.create({
                'partner_id': partner.id, 'state': 'new'})  # invited to onboard
        Profile = self.env['beast.vendor.profile'].sudo()
        profile = Profile.search([('partner_id', '=', partner.id)], limit=1)
        vals = {
            'partner_id': partner.id,
            'portal_vendor_id': portal.id,
            'categories': self.category or False,
            'is_requester_recommended': True,
            'recommended_by_id': self.env.uid,
            'recommendation_note': self.justification,
        }
        if profile:
            profile.write({k: v for k, v in vals.items()
                           if k not in ('partner_id',)})
        else:
            vals['qualification_status'] = 'unqualified'
            profile = Profile.create(vals)
        profile.beast_audit(
            'VEN-RECOMMEND', new_value=self.vendor_name,
            reason=_('Vendor recommended by %s (considered, not accepted; '
                     'onboarding invited). Reason: %s')
            % (self.env.user.name, self.justification))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Recommended Vendor'),
            'res_model': 'beast.vendor.profile',
            'res_id': profile.id, 'view_mode': 'form', 'target': 'current',
        }


class BeastVendorProfileRecommend(models.Model):
    _inherit = 'beast.vendor.profile'

    is_requester_recommended = fields.Boolean(
        string='Requester-Recommended',
        help="A requester recommended this vendor — considered only "
             "(invited to onboard), not chosen or accepted.")
    recommended_by_id = fields.Many2one('res.users', string='Recommended By',
                                        readonly=True)
    recommendation_note = fields.Text(string='Recommendation Note')
