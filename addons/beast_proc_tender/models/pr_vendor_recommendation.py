# -*- coding: utf-8 -*-
"""Requester vendor recommendation captured ON the request (Batch E2).

The requester "recommend a vendor by e-mail" flow (config-gated) records a
reason AND the supporting documents on the PURCHASE REQUEST itself — not only
on the vendor profile — so the buyer sees, on the hub, who was recommended for
this request, why, and with what evidence. The vendor onboarding side effects
stay in ``beast.vendor.recommendation.wizard`` (beast_proc_vendor): this model
is purely the request-side record of the recommendation."""
from odoo import api, fields, models


class BeastPrVendorRecommendation(models.Model):
    _name = 'beast.pr.vendor.recommendation'
    _description = 'BEAST PROC Requester Vendor Recommendation (on the PR)'
    _order = 'recommended_on desc, id desc'

    request_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request', required=True,
        ondelete='cascade', index=True)
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', ondelete='set null',
        help="The considered vendor profile created/reused by the "
             "recommendation (onboarding-invited, not chosen).")
    vendor_name = fields.Char(
        string='Vendor / Company',
        help="Denormalised so the recommendation stays readable even if the "
             "vendor profile is later archived.")
    reason = fields.Text(
        string='Why recommend this vendor?', required=True)
    recommended_by_id = fields.Many2one(
        'res.users', string='Recommended By', readonly=True,
        default=lambda self: self.env.uid)
    recommended_on = fields.Datetime(
        readonly=True, default=fields.Datetime.now)
    attachment_ids = fields.Many2many(
        'ir.attachment', 'beast_pr_vendor_recommendation_attachment_rel',
        'recommendation_id', 'attachment_id', string='Supporting Documents')
    attachment_count = fields.Integer(compute='_compute_attachment_count')
    company_id = fields.Many2one(
        related='request_id.company_id', store=True, readonly=True)

    @api.depends('attachment_ids')
    def _compute_attachment_count(self):
        for rec in self:
            rec.attachment_count = len(rec.attachment_ids)
