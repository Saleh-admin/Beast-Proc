# -*- coding: utf-8 -*-
"""Vendor invitations (flow 9.5 hand-off → 9.6 release → 9.7 acknowledge).

Every creation (and every vendor swap) passes THE protected qualification
gate ``beast.vendor.profile.assert_invitable()`` — only qualified AND
unrestricted vendors may ever be invited (QUO-001; protected invariant, no
configuration or Fast Track bypass). Invitations become portal-visible at
release (``_send_invite``); vendors acknowledge or decline (with a
mandatory reason) from the portal, and every portal action is audited with
the ``portal.vendor`` identity (PORTAL_CONTRACT §1).
"""
import uuid

from odoo import api, fields, models, _

INVITATION_STATES = [
    ('draft', 'Draft'),
    ('invited', 'Invited'),
    ('acknowledged', 'Acknowledged'),
    ('declined', 'Declined'),
    ('cancelled', 'Cancelled'),
]

#: E3 engagement mode — the buyer vets every vendor BEFORE bidding opens.
#: Defaults to 'approved' (backward compatible: the buyer only needs to act
#: to reject); a rejected vendor is held back at release (never invited).
BUYER_PREBID_DECISIONS = [
    ('pending', 'Pending'),
    ('approved', 'Approved to Bid'),
    ('rejected', 'Rejected'),
]


class BeastVendorInvitation(models.Model):
    _name = 'beast.vendor.invitation'
    _description = 'BEAST PROC Vendor Invitation'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade', index=True)
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', required=True,
        ondelete='restrict', index=True, tracking=True,
        help="All vendors are visible (approved, onboarding and failed — the "
             "qualification/restriction columns show status). Only APPROVED "
             "(qualified, unrestricted) vendors can actually be invited — the "
             "QUO-001 gate blocks the rest at save.")
    state = fields.Selection(
        INVITATION_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False)
    # one-page flow item 11: the vendor snapshot travels with the vendor
    vendor_qualification = fields.Selection(
        related='vendor_profile_id.qualification_status', readonly=True,
        string='Qualification')
    vendor_restriction = fields.Selection(
        related='vendor_profile_id.restriction', readonly=True,
        string='Restriction')
    vendor_rolling_score = fields.Float(
        related='vendor_profile_id.rolling_score', readonly=True,
        string='Score')
    acknowledged_at = fields.Datetime(readonly=True, copy=False)
    declined_reason = fields.Text(readonly=True, copy=False)
    # --- E3: buyer per-vendor approve/reject BEFORE bidding ---
    buyer_prebid_decision = fields.Selection(
        BUYER_PREBID_DECISIONS, default='approved', required=True,
        copy=False, tracking=True, string='Buyer Pre-Bid Decision',
        help="The buyer vets each vendor BEFORE bidding opens. A rejected "
             "vendor is held back at release (never invited) — the reason is "
             "recorded. Defaults to 'Approved to Bid' so the buyer only needs "
             "to act on the vendors they want to keep out.")
    buyer_prebid_reason = fields.Text(
        string='Pre-Bid Reason', copy=False,
        help="Mandatory when the buyer rejects a vendor before bidding; "
             "captured on the audit trail (VND-PREBID-REJECT).")
    buyer_prebid_decided_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False, string='Pre-Bid Decided By')
    buyer_prebid_decided_at = fields.Datetime(readonly=True, copy=False)
    token = fields.Char(
        readonly=True, copy=False, index=True,
        default=lambda self: uuid.uuid4().hex,
        help="Portal deep-link token for invitation e-mails.")
    portal_user_id = fields.Many2one(
        'res.users', string='Portal User', compute='_compute_portal_user',
        store=True,
        help="Resolved from the identity chain profile → portal.vendor → "
             "vendor_user_id (falling back to the partner's user). Stored: "
             "the vendor-scoped record rules key on it.")
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)

    _sql_constraints = [
        ('tender_vendor_uniq', 'unique(tender_id, vendor_profile_id)',
         'This vendor is already invited to this tender.'),
    ]

    def name_get(self):
        return [(rec.id, '%s — %s' % (
            rec.tender_id.reference,
            rec.vendor_profile_id.partner_id.display_name)) for rec in self]

    @api.depends('vendor_profile_id',
                 'vendor_profile_id.portal_vendor_id',
                 'vendor_profile_id.portal_vendor_id.vendor_user_id',
                 'vendor_profile_id.partner_id.user_ids')
    def _compute_portal_user(self):
        for rec in self:
            profile = rec.vendor_profile_id
            rec.portal_user_id = (
                profile.portal_vendor_id.vendor_user_id
                or profile.partner_id.user_ids[:1])

    def _portal_identity(self):
        """Audit attribution per PORTAL_CONTRACT §1: the portal.vendor
        reference when it exists, else the partner display name."""
        self.ensure_one()
        portal_vendor = self.vendor_profile_id.portal_vendor_id
        if portal_vendor:
            return 'portal.vendor,%s' % portal_vendor.id
        return self.vendor_profile_id.partner_id.display_name or ''

    # ------------------------------------------------------------------
    # ORM — the protected qualification gate applies at create AND on
    # every vendor swap (QUO-001).
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        Profile = self.env['beast.vendor.profile']
        Tender = self.env['beast.tender.event']
        for vals in vals_list:
            profile = Profile.browse(vals.get('vendor_profile_id'))
            tender = Tender.browse(vals.get('tender_id'))
            profile.assert_invitable(reference=tender.reference)
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('vendor_profile_id'):
            profile = self.env['beast.vendor.profile'].browse(
                vals['vendor_profile_id'])
            for rec in self:
                profile.assert_invitable(reference=rec.tender_id.reference)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Release notification (equal + logged, flow 9.6 AC)
    # ------------------------------------------------------------------
    def _send_invite(self):
        for rec in self:
            rec.write({'state': 'invited'})
            rec.beast_audit(
                'VND-INVITE',
                new_value=rec.vendor_profile_id.partner_id.display_name,
                reason=_('Invitation released for tender %s — submission '
                         'deadline %s. All vendor notifications are equal '
                         'and logged.')
                       % (rec.tender_id.reference,
                          rec.tender_id.submission_deadline))
            rec.message_post(
                body=_('You are invited to tender %s (%s). Submission '
                       'deadline: %s. Respond via the vendor portal.')
                     % (rec.tender_id.reference, rec.tender_id.name,
                        rec.tender_id.submission_deadline),
                partner_ids=rec.vendor_profile_id.partner_id.ids)
        return True

    invite_preview_html = fields.Html(
        compute='_compute_invite_preview', sanitize=False,
        string='Invitation Preview',
        help="Exactly what the vendor receives (merge plan 4.3) — review "
             "BEFORE the release/resend sends it.")

    def _compute_invite_preview(self):
        for rec in self:
            tender = rec.tender_id
            rec.invite_preview_html = (
                '<div class="o_mail_notification">'
                '<p><b>%s</b></p><p>%s</p><ul><li>%s</li><li>%s</li>'
                '<li>%s</li></ul></div>') % (
                _('Invitation to tender %s — %s')
                % (tender.reference, tender.name or ''),
                _('You are invited to respond via the vendor portal.'),
                _('Submission deadline: %s (BEAST server clock)')
                % (tender.submission_deadline or _('not set')),
                _('Clarification deadline: %s')
                % (tender.clarification_deadline or _('none')),
                _('Method: %s') % (tender.method or ''))

    def action_resend_invite(self):
        """Merge plan 4.3: re-notify an already invited vendor (bounced
        mail, contact change) — audited, never silent."""
        for rec in self:
            if rec.state not in ('invited', 'acknowledged'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('only sent invitations can be re-sent '
                             '(current state: %s).') % rec.state,
                    required_action=_('Draft invitations are sent at '
                                      'release (or via Send).'),
                    reference=rec.tender_id.reference)
            rec.message_post(
                body=_('Invitation RE-SENT: tender %s (%s), submission '
                       'deadline %s.')
                     % (rec.tender_id.reference, rec.tender_id.name,
                        rec.tender_id.submission_deadline),
                partner_ids=rec.vendor_profile_id.partner_id.ids)
            rec.beast_audit(
                'VND-REINVITE',
                new_value=rec.vendor_profile_id.partner_id.display_name,
                reason=_('Invitation re-sent by %s.') % self.env.user.name)
        return True

    def action_cancel_invite(self):
        """Merge plan 4.3: withdraw an invitation — refused once the
        vendor has a live submission (their participation is real)."""
        for rec in self:
            live = rec.tender_id.submission_ids.filtered(
                lambda s: s.invitation_id == rec and not s.superseded
                and s.state in ('submitted', 'sealed', 'late'))
            if live:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('vendor %s already submitted — an invitation '
                             'with a live submission cannot be cancelled.')
                    % rec.vendor_profile_id.partner_id.name,
                    required_action=_('The vendor may withdraw their own '
                                      'submission before close.'),
                    reference=rec.tender_id.reference)
            rec.write({'state': 'cancelled'})
            rec.beast_audit(
                'VND-INVITE-CANCEL',
                new_value=rec.vendor_profile_id.partner_id.display_name,
                reason=_('Invitation cancelled by %s.') % self.env.user.name)
        return True

    def action_send_invite(self):
        """Backend action for invitations added to an already released
        tender (late additions still pass the QUO-001 gate at create)."""
        for rec in self:
            if rec.tender_id.state not in ('released', 'clarification'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('invitations are sent at release; tender %s is '
                             '%s.') % (rec.tender_id.reference,
                                       rec.tender_id.state),
                    required_action=_('Release the tender — invitations are '
                                      'notified automatically.'),
                    reference=rec.tender_id.reference)
            if rec.buyer_prebid_decision == 'rejected':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the buyer rejected this vendor before bidding '
                             '(%s) — it cannot be invited.')
                           % (rec.buyer_prebid_reason or _('no reason')),
                    required_action=_('Approve the vendor to bid first '
                                      '(Buyer), then send the invitation.'),
                    reference=rec.tender_id.reference)
            if rec.state == 'draft':
                rec._send_invite()
        return True

    # ------------------------------------------------------------------
    # E3: buyer per-vendor approve/reject BEFORE bidding (new gate).
    # Today only the committee-chair verdict exists — and that is DURING
    # evaluation, long after bids are in. This lets the buyer vet each
    # invited vendor before the tender releases; a rejected vendor is held
    # back (never invited). Enforced in beast.tender.event.action_release.
    # ------------------------------------------------------------------
    def _assert_buyer_prebid(self):
        """Only the buyer / tender admin / admin (or a system hook) may set
        the pre-bid vendor decision (APR-001)."""
        self.ensure_one()
        if self._beast_user_in_authority(
                'beast_proc_core.group_role_buyer',
                param_key='invitation.prebid_vet') \
                or self._beast_user_in_authority(
                    'beast_proc_core.group_role_tender_admin',
                    param_key='invitation.prebid_vet'):
            return
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('vetting a vendor before bidding is a buyer decision.'),
            required_action=_('Route the pre-bid approve/reject to the '
                              'buyer or tender administrator.'),
            owner=_('Procurement Buyer'),
            reference=self.tender_id.reference)

    def _assert_prebid_stage(self):
        """Pre-bid vetting only applies while the invitation is still a
        DRAFT (not yet released to the vendor). After release, use Cancel."""
        self.ensure_one()
        if self.state != 'draft':
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('the vendor is already invited (state: %s) — the '
                         'pre-bid decision only applies before release.')
                       % self.state,
                required_action=_('Use "Cancel" to withdraw an invitation '
                                  'that has already been released.'),
                reference=self.tender_id.reference)

    def action_buyer_prebid_approve(self, reason=None):
        """Buyer approves a vendor to bid (clears any prior rejection)."""
        for rec in self:
            rec._assert_buyer_prebid()
            rec._assert_prebid_stage()
            text = (reason or rec.buyer_prebid_reason or '').strip()
            # identity guard above is the control; the write runs sudo (the
            # buyer holds read-only ACL) — same pattern as committee decisions.
            rec.sudo().write({
                'buyer_prebid_decision': 'approved',
                'buyer_prebid_reason': text or False,
                'buyer_prebid_decided_by_id': self.env.uid,
                'buyer_prebid_decided_at': fields.Datetime.now(),
            })
            rec.sudo().beast_audit(
                'VND-PREBID-APPROVE',
                new_value=rec.vendor_profile_id.partner_id.display_name,
                reason=text or _('Vendor approved to bid by %s before '
                                 'release.') % self.env.user.name)
        return True

    def action_buyer_prebid_reject(self, reason=None):
        """Buyer rejects a vendor before bidding — mandatory reason. The
        vendor is held back at release (never invited)."""
        for rec in self:
            rec._assert_buyer_prebid()
            rec._assert_prebid_stage()
            text = (reason or rec.buyer_prebid_reason or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('rejecting a vendor before bidding requires a '
                             'documented reason.'),
                    required_action=_('State why the vendor is rejected in '
                                      '"Pre-Bid Reason", then reject.'),
                    owner=_('Procurement Buyer'),
                    reference=rec.tender_id.reference)
            rec.sudo().write({
                'buyer_prebid_decision': 'rejected',
                'buyer_prebid_reason': text,
                'buyer_prebid_decided_by_id': self.env.uid,
                'buyer_prebid_decided_at': fields.Datetime.now(),
            })
            rec.sudo().beast_audit(
                'VND-PREBID-REJECT',
                new_value=rec.vendor_profile_id.partner_id.display_name,
                reason=text)
        return True

    # ------------------------------------------------------------------
    # Portal dashboard: the vendor's outstanding required actions
    # ------------------------------------------------------------------
    def portal_required_actions(self):
        """[{'label', 'url'}] of everything this vendor still has to do
        for the invitation — rendered on the portal dashboard. Called by
        the portal controller AFTER the ownership assertion (sudo)."""
        self.ensure_one()
        actions = []
        tender = self.tender_id
        if self.state == 'invited':
            actions.append({
                'label': _('Acknowledge (or decline) the invitation'),
                'url': '/vendor/beast/invitations/%s' % self.id})
            return actions
        if self.state != 'acknowledged' \
                or tender.state not in ('released', 'clarification'):
            return actions
        unacked = tender.addendum_ids.filtered(
            lambda a: a.state == 'issued'
            and not a.is_acknowledged_by(self))
        if unacked:
            actions.append({
                'label': _('Acknowledge %d addendum(s) — mandatory '
                           'before submitting') % len(unacked),
                'url': '/vendor/beast/tender/%s/addenda' % tender.id})
        addendum = tender.operational_addendum_id
        if addendum and addendum.schema_version == 2:
            response = self.env['beast.addendum.response'].sudo().search(
                [('invitation_id', '=', self.id)], limit=1)
            if not response or response.state == 'draft':
                actions.append({
                    'label': _('Complete and submit the operational '
                               'addendum (%.0f%% complete)')
                    % (response.completion_pct if response else 0.0),
                    'url': '/vendor/beast/invitation/%s/addendum'
                           % self.id})
        elif addendum and not self.cost_line_ids.filtered(
                lambda l: l.line_kind == 'direct'):
            actions.append({
                'label': _('Fill and submit the cost sheet'),
                'url': '/vendor/beast/tender/%s/costsheet' % tender.id})
        parents = tender.rfp_parent_line_ids
        if parents:
            answered = self.cost_line_ids.filtered(
                lambda l: l.parent_line_id
                and l.pricing_status != 'not_answered'
            ).mapped('parent_line_id')
            missing = parents - answered
            if missing:
                actions.append({
                    'label': _('Price %d of %d RFP line(s) — blank is '
                               'never zero') % (len(missing), len(parents)),
                    'url': '/vendor/beast/invitation/%s/pricing'
                           % self.id})
        if tender.require_catalogue_response \
                and self.catalogue_response_state == 'pending':
            actions.append({
                'label': _('Confirm your catalogue response — required '
                           'before bid close'),
                'url': '/vendor/beast/invitation/%s/pricing' % self.id})
        live = tender.submission_ids.filtered(
            lambda s: s.invitation_id == self
            and s.state == 'submitted' and not s.superseded)
        if not live:
            actions.append({
                'label': _('Submit your sealed bid before %s (BEAST '
                           'server clock)') % tender.submission_deadline,
                'url': '/vendor/beast/tender/%s/submit' % tender.id})
        return actions

    # ------------------------------------------------------------------
    # Vendor actions (portal controller entry points)
    # ------------------------------------------------------------------
    def action_acknowledge(self):
        for rec in self:
            if rec.state not in ('invited', 'acknowledged'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('this invitation cannot be acknowledged '
                             '(state: %s).') % rec.state,
                    required_action=_('Only released (invited) invitations '
                                      'can be acknowledged.'),
                    reference=rec.tender_id.reference)
            if rec.state == 'acknowledged':
                continue  # idempotent
            rec.write({
                'state': 'acknowledged',
                'acknowledged_at': fields.Datetime.now(),
            })
            rec.beast_audit(
                'VND-ACK', new_value='acknowledged',
                portal_identity=rec._portal_identity(),
                reason=_('Vendor acknowledged participation in tender %s.')
                       % rec.tender_id.reference)
        return True

    def action_decline(self, reason=None):
        text = (reason or '').strip()
        if not text:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('a reason is mandatory when declining an '
                         'invitation (flow 9.7 step 1).'),
                required_action=_('Provide the decline reason.'),
                owner=_('Vendor'))
        for rec in self:
            if rec.state not in ('invited', 'acknowledged'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('this invitation cannot be declined '
                             '(state: %s).') % rec.state,
                    required_action=_('Only released invitations can be '
                                      'declined.'),
                    reference=rec.tender_id.reference)
            if rec.tender_id.state in ('submission_closed', 'evaluation',
                                       'awarded'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the submission window of tender %s has '
                             'closed — participation can no longer be '
                             'withdrawn (bids are sealed).')
                           % rec.tender_id.reference,
                    required_action=_('Contact procurement through the '
                                      'clarification channel.'),
                    reference=rec.tender_id.reference)
            # Withdrawing participation withdraws every live bid envelope
            # too (SUB-WITHDRAW audited per envelope) — a declined
            # vendor's bid must never seal or open at close.
            live = rec.tender_id.submission_ids.filtered(
                lambda s: s.invitation_id == rec
                and s.state in ('submitted', 'late'))
            if live:
                live.action_withdraw()
            rec.write({'state': 'declined', 'declined_reason': text})
            rec.beast_audit(
                'VND-DECLINE', new_value='declined', reason=text,
                portal_identity=rec._portal_identity())
        return True
