# -*- coding: utf-8 -*-
"""PR-linked requester vendor recommendation (Batch E2).

Extends the vendor module's ``beast.vendor.recommendation.wizard`` so that,
when launched from a purchase request, it (a) honours the request-level gate
(buyer PR toggle / suggested-template toggle / global config), and (b) records
the recommendation ON the request — reason + supporting documents — via
``beast.pr.vendor.recommendation``, not only on the vendor profile."""
from odoo import fields, models, _


class BeastVendorRecommendationWizardPR(models.TransientModel):
    _inherit = 'beast.vendor.recommendation.wizard'

    request_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request',
        help="When set, the recommendation is recorded on this request "
             "(reason + documents) and gated by the request's policy.")
    attachment_ids = fields.Many2many(
        'ir.attachment', 'beast_recommend_wizard_attachment_rel',
        'wizard_id', 'attachment_id', string='Supporting Documents',
        help="Documents supporting the recommendation — stored on the "
             "request.")

    def _recommendation_allowed(self):
        """When tied to a request, defer to the request-level gate (buyer PR
        toggle / suggested-template toggle / global config) so the toggle can
        live on the template AND the PR — not only in the global parameter."""
        self.ensure_one()
        if self.request_id:
            return self.request_id._requester_recommendation_allowed()
        return super()._recommendation_allowed()

    def action_recommend(self):
        """Run the vendor-side recommendation, then record it on the request
        (reason + documents) when launched from a PR."""
        self.ensure_one()
        res = super().action_recommend()
        if self.request_id and isinstance(res, dict) and res.get('res_id'):
            profile = self.env['beast.vendor.profile'].browse(res['res_id'])
            recommendation = self.env['beast.pr.vendor.recommendation'].create({
                'request_id': self.request_id.id,
                'vendor_profile_id': profile.id,
                'vendor_name': self.vendor_name,
                'reason': self.justification,
                'attachment_ids': [(6, 0, self.attachment_ids.ids)],
            })
            # store the documents ON the request (they surface in the PR's
            # attachment area) while staying linked to the recommendation row
            if self.attachment_ids:
                self.attachment_ids.sudo().write({
                    'res_model': 'beast.proc.request',
                    'res_id': self.request_id.id,
                })
            self.request_id.message_post(
                body=_('Vendor recommended for consideration: <b>%s</b> — %s'
                       '%s')
                % (self.vendor_name, self.justification,
                   _(' (%d document(s) attached)') % len(self.attachment_ids)
                   if self.attachment_ids else ''))
        return res
