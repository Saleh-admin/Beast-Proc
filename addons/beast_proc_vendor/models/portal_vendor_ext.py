# -*- coding: utf-8 -*-
"""portal.vendor is the vendor-qualification system of record (R-002).

The BEAST vendor profile no longer runs a parallel qualification: approving
the vendor on the portal (state → approved) qualifies the BEAST profile
(creating it when missing), portal expiry expires it, and the PR-side vendor
artefacts (scorecards / evaluations) surface directly on the portal vendor
form. The profile remains the BEAST control record for restriction,
classification and the QUO-001 invitation gate.
"""
from odoo import api, fields, models, _


class PortalVendor(models.Model):
    _inherit = 'portal.vendor'

    beast_profile_id = fields.Many2one(
        'beast.vendor.profile', compute='_compute_beast_profile',
        string='BEAST Vendor Profile')
    beast_qualification_status = fields.Selection(
        related='beast_profile_id.qualification_status',
        string='BEAST Qualification', readonly=True)
    beast_restriction = fields.Selection(
        related='beast_profile_id.restriction', string='BEAST Restriction',
        readonly=True)
    beast_classification = fields.Selection(
        related='beast_profile_id.classification',
        string='BEAST Classification', readonly=True)
    beast_rolling_score = fields.Float(
        related='beast_profile_id.rolling_score', string='Rolling Score',
        readonly=True)
    beast_scorecard_count = fields.Integer(
        compute='_compute_beast_profile', string='Scorecards')

    def _compute_beast_profile(self):
        Profile = self.env['beast.vendor.profile'].sudo()
        for rec in self:
            profile = rec.partner_id and Profile.search(
                [('partner_id', '=', rec.partner_id.id)], limit=1)
            rec.beast_profile_id = profile or False
            rec.beast_scorecard_count = (profile and profile.scorecard_count
                                         or 0)

    def action_view_beast_scorecards(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Vendor Scorecards'),
            'res_model': 'beast.vendor.scorecard',
            'view_mode': 'tree,form',
            'domain': [('vendor_profile_id', '=', self.beast_profile_id.id)],
            'context': {
                'default_vendor_profile_id': self.beast_profile_id.id},
        }

    # ------------------------------------------------------------------
    # Portal lifecycle drives BEAST qualification
    # ------------------------------------------------------------------
    def write(self, vals):
        res = super().write(vals)
        if vals.get('state') == 'approved':
            self._beast_sync_qualification()
        elif vals.get('state') == 'expired':
            self._beast_expire_qualification()
        return res

    def _beast_sync_qualification(self):
        Profile = self.env['beast.vendor.profile'].sudo()
        for rec in self.filtered('partner_id'):
            profile = Profile.search(
                [('partner_id', '=', rec.partner_id.id)], limit=1)
            if not profile:
                profile = Profile.create({'partner_id': rec.partner_id.id})
            if profile.qualification_status == 'qualified':
                continue
            if profile.qualification_status in ('unqualified', 'expired'):
                profile.action_start_qualification()
            profile.action_mark_qualified()

    def _beast_expire_qualification(self):
        Profile = self.env['beast.vendor.profile'].sudo()
        for rec in self.filtered('partner_id'):
            profile = Profile.search(
                [('partner_id', '=', rec.partner_id.id),
                 ('qualification_status', '=', 'qualified')], limit=1)
            if profile:
                profile.with_context(
                    beast_qual_audit_code='VND-QUAL-EXPIRED',
                    beast_audit_reason=_('Portal onboarding record expired.'),
                ).write({'qualification_status': 'expired'})
