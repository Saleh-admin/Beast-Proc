# -*- coding: utf-8 -*-
"""Pending tender invites (live-caught 2026-07-27).

The invite-by-e-mail wizard promises "invited once qualified" (QUO-001:
an invitation record may never exist for a non-invitable vendor), but
nothing recorded the intent — the vendor went to onboarding and the
tender never learned about them, so the Invitations list "didn't
update". This model is the visible parking slot: one row per
tender+vendor awaiting qualification, shown on the tender's Invitations
page, converted AUTOMATICALLY into a real invitation the moment the
vendor becomes invitable (see vendor_profile_ext.py). QUO-001 stays
protected — the conversion runs the same assert_invitable create gate.
"""
from odoo import api, fields, models, _


class BeastTenderPendingInvite(models.Model):
    _name = 'beast.tender.pending.invite'
    _description = 'BEAST PROC Tender Invite Pending Vendor Onboarding'
    _order = 'id desc'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade', index=True)
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', required=True,
        ondelete='cascade', index=True)
    vendor_qualification = fields.Selection(
        related='vendor_profile_id.qualification_status', readonly=True,
        string='Qualification')
    vendor_restriction = fields.Selection(
        related='vendor_profile_id.restriction', readonly=True,
        string='Restriction')
    requested_by_id = fields.Many2one(
        'res.users', string='Requested By', readonly=True,
        default=lambda self: self.env.uid)
    requested_at = fields.Datetime(
        readonly=True, default=fields.Datetime.now)
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)

    _sql_constraints = [
        ('tender_vendor_pending_uniq', 'unique(tender_id, vendor_profile_id)',
         'This vendor is already awaiting onboarding for this tender.'),
    ]

    def _try_convert_to_invitation(self):
        """Convert each pending row whose vendor is NOW invitable into a
        real invitation (QUO-001 enforced by the invitation create gate).
        Auto-sends on an already released tender — same behaviour the
        wizard applies to qualified vendors. Rows whose vendor is still
        blocked (e.g. qualified but restricted) stay pending; rows whose
        tender moved past bidding are dropped with an explanatory note."""
        from odoo.addons.beast_proc_core.models.beast_error_code import \
            BeastProcError
        Invitation = self.env['beast.vendor.invitation'].sudo()
        for rec in self:
            tender = rec.tender_id
            vendor = rec.vendor_profile_id
            if tender.state not in ('draft', 'approved_release',
                                    'released', 'clarification'):
                tender.message_post(body=_(
                    'Pending vendor %s completed onboarding, but the '
                    'tender is already %s — no invitation was added.')
                    % (vendor.partner_id.display_name, tender.state))
                rec.unlink()
                continue
            try:
                invitation = Invitation.search([
                    ('tender_id', '=', tender.id),
                    ('vendor_profile_id', '=', vendor.id)], limit=1)
                if not invitation:
                    invitation = Invitation.create({
                        'tender_id': tender.id,
                        'vendor_profile_id': vendor.id,
                    })
            except BeastProcError:
                # still not invitable (e.g. restricted) — stays pending;
                # the next qualification/restriction change retries
                continue
            if invitation.state == 'draft' \
                    and tender.state in ('released', 'clarification'):
                invitation.action_send_invite()
            tender.message_post(body=_(
                'Vendor %s completed onboarding and qualification — the '
                'invitation promised at invite time was added '
                'automatically%s.')
                % (vendor.partner_id.display_name,
                   invitation.state == 'invited'
                   and _(' and released') or ''))
            rec.unlink()
        return True


class BeastTenderEventPending(models.Model):
    _inherit = 'beast.tender.event'

    pending_invite_ids = fields.One2many(
        'beast.tender.pending.invite', 'tender_id',
        string='Awaiting Onboarding')
    pending_invite_count = fields.Integer(
        compute='_compute_pending_invite_count')

    @api.depends('pending_invite_ids')
    def _compute_pending_invite_count(self):
        for rec in self:
            rec.pending_invite_count = len(rec.pending_invite_ids)
