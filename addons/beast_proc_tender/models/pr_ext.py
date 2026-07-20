# -*- coding: utf-8 -*-
"""PR-as-hub: the Tendering stage surfaces ON the request (phase 2A).

The buyer works the tender from a Tendering tab on the PR, mirroring the
Sourcing tab — the request is the single hub for the whole lifecycle. The
tender events are read-only here; the audited TND-* actions stay on the
event record (ZTND01)."""
from odoo import api, fields, models, _


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    # field-level groups: beast.tender.event is gated to buyer/tender/eval
    # roles, so only they load the One2many — other PR viewers never read it
    # (opening the PR never hits AccessError). Counts show via sudo computes.
    tender_event_ids = fields.One2many(
        'beast.tender.event', 'pr_id', string='Tenders', readonly=True,
        groups='beast_proc_core.group_role_buyer,'
               'beast_proc_core.group_role_tender_admin,'
               'beast_proc_core.group_role_bid_opener,'
               'beast_proc_core.group_role_committee_chair,'
               'beast_proc_core.group_role_committee_secretary,'
               'beast_proc_core.group_role_technical_evaluator,'
               'beast_proc_core.group_role_commercial_evaluator,'
               'beast_proc_core.group_role_head_procurement,'
               'beast_proc_core.group_beast_admin')
    tender_event_count = fields.Integer(
        compute='_compute_tender_event_count')
    # vendor-facing objects reachable one click from the PR (search-based —
    # no data duplication; the authoritative records stay on the tender)
    vendor_invitation_count = fields.Integer(
        compute='_compute_tender_related_counts')
    bid_submission_count = fields.Integer(
        compute='_compute_tender_related_counts')
    clarification_count = fields.Integer(
        compute='_compute_tender_related_counts')

    # --- requester vendor recommendation (Batch E2): a buyer-set PR toggle
    #     (in addition to the template toggle + the global config parameter),
    #     plus the recommendations captured ON the request (reason + docs). ---
    allow_requester_recommendation = fields.Boolean(
        string='Requester May Recommend Vendors', tracking=True,
        help="Set by the buyer: when enabled, the requester may recommend a "
             "vendor (by e-mail, with a reason + documents) from this "
             "request — in addition to the tender template's own toggle and "
             "the global configuration policy. The buyer/head can always "
             "recommend.")
    vendor_recommendation_ids = fields.One2many(
        'beast.pr.vendor.recommendation', 'request_id',
        string='Recommended Vendors')
    vendor_recommendation_count = fields.Integer(
        compute='_compute_vendor_recommendation_count')

    @api.depends('vendor_recommendation_ids')
    def _compute_vendor_recommendation_count(self):
        for rec in self:
            rec.vendor_recommendation_count = len(rec.vendor_recommendation_ids)

    def _requester_recommendation_allowed(self):
        """Base gate (Batch E2): the requester may recommend a vendor when the
        buyer enabled it on this request, OR the global/context-specific
        configuration policy permits it. beast_proc_evaluation extends this to
        also honour the suggested tender template's own toggle."""
        self.ensure_one()
        if self.allow_requester_recommendation:
            return True
        ICP = self.env['ir.config_parameter'].sudo()
        ctx = self.context_type or ''
        if ctx:
            specific = ICP.get_param(
                'beast_vendor.allow_requester_recommendation_%s' % ctx)
            if specific in ('True', 'False'):
                return specific == 'True'
        return ICP.get_param(
            'beast_vendor.allow_requester_recommendation', 'False') == 'True'

    def action_view_vendor_recommendations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window', 'name': _('Recommended Vendors'),
            'res_model': 'beast.pr.vendor.recommendation',
            'view_mode': 'tree,form',
            'domain': [('request_id', '=', self.id)],
            'context': {'default_request_id': self.id},
        }

    # These badge counts show on the PR to ANY viewer (incl. Business/Budget
    # Approvers), but beast.tender.event / .vendor.invitation / .bid.submission
    # / .tender.clarification are gated to buyer/tender/eval roles — so read
    # them with sudo (the counts leak nothing; the tender surfaces stay gated).
    @api.depends('tender_event_ids')
    def _compute_tender_event_count(self):
        for rec in self:
            rec.tender_event_count = len(rec.sudo().tender_event_ids)

    @api.depends('tender_event_ids',
                 'tender_event_ids.invitation_ids',
                 'tender_event_ids.submission_ids',
                 'tender_event_ids.clarification_ids')
    def _compute_tender_related_counts(self):
        Inv = self.env['beast.vendor.invitation'].sudo()
        Sub = self.env['beast.bid.submission'].sudo()
        Clar = self.env['beast.tender.clarification'].sudo()
        for rec in self:
            tids = rec.sudo().tender_event_ids.ids
            rec.vendor_invitation_count = Inv.search_count(
                [('tender_id', 'in', tids)]) if tids else 0
            rec.bid_submission_count = Sub.search_count(
                [('tender_id', 'in', tids)]) if tids else 0
            rec.clarification_count = Clar.search_count(
                [('tender_id', 'in', tids)]) if tids else 0

    def _action_tender_related(self, model, name):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window', 'name': name,
            'res_model': model, 'view_mode': 'tree,form',
            'domain': [('tender_id', 'in', self.tender_event_ids.ids)],
        }

    def action_view_vendor_invitations(self):
        return self._action_tender_related(
            'beast.vendor.invitation', 'Vendor Invitations')

    def action_view_bid_submissions(self):
        return self._action_tender_related(
            'beast.bid.submission', 'Bid Submissions')

    def action_view_clarifications(self):
        return self._action_tender_related(
            'beast.tender.clarification', 'Clarifications')

    # ---- Action HQ contributions ----
    def _hq_actions(self):
        acts = super()._hq_actions()
        # Requester vendor recommendation: buyer/head may always recommend;
        # the requester when the PR/template/config gate is open (E2).
        is_buyer = (
            self.env.user.has_group('beast_proc_core.group_role_buyer')
            or self.env.user.has_group(
                'beast_proc_core.group_role_head_procurement')
            or self.env.user.has_group('beast_proc_core.group_beast_admin'))
        if is_buyer or self._requester_recommendation_allowed():
            acts.append({'key': 'recommend_vendor',
                         'name': _('Recommend a Vendor'),
                         'group': _('Vendors'), 'sequence': 40})
        if self.vendor_recommendation_count:
            acts.append({'key': 'vendor_recommendations',
                         'name': _('Recommended Vendors (%d)')
                         % self.vendor_recommendation_count,
                         'group': _('Vendors'), 'sequence': 40.5})
        if self.sudo().tender_event_ids:
            acts.append({'key': 'tender_workspace',
                         'name': _('Open Tender Workspace'),
                         'group': _('Tendering'), 'sequence': 41})
            acts.append({'key': 'invite_vendors',
                         'name': _('Invite Vendors'),
                         'group': _('Vendors'), 'sequence': 42})
            if self.vendor_invitation_count:
                acts.append({'key': 'invitations',
                             'name': _('Vendor Invitations (%d)')
                             % self.vendor_invitation_count,
                             'group': _('Vendors'), 'sequence': 43})
            if self.bid_submission_count:
                acts.append({'key': 'bids', 'name': _('Bid Submissions (%d)')
                             % self.bid_submission_count,
                             'group': _('Tendering'), 'sequence': 44})
            if self.clarification_count:
                acts.append({'key': 'clarifications',
                             'name': _('Clarifications (%d)')
                             % self.clarification_count,
                             'group': _('Tendering'), 'sequence': 45})
        return acts

    def action_hq_run(self, key):
        if key == 'recommend_vendor':
            return {
                'type': 'ir.actions.act_window',
                'name': _('Recommend a Vendor'),
                'res_model': 'beast.vendor.recommendation.wizard',
                'view_mode': 'form', 'target': 'new',
                'context': {'default_context_type': self.context_type,
                            'default_request_id': self.id}}
        if key == 'vendor_recommendations':
            return self.action_view_vendor_recommendations()
        if key == 'tender_workspace':
            tender = self.tender_event_ids[:1]
            return {
                'type': 'ir.actions.act_window',
                'name': _('Tender Workspace'),
                'res_model': 'beast.tender.event', 'res_id': tender.id,
                'view_mode': 'form', 'target': 'current'}
        if key == 'invite_vendors':
            tender = self.tender_event_ids[:1]
            return {
                'type': 'ir.actions.act_window', 'name': _('Invite Vendors'),
                'res_model': 'beast.invite.vendor.wizard',
                'view_mode': 'form', 'target': 'new',
                'context': {'default_tender_id': tender.id}}
        if key == 'invitations':
            return self.action_view_vendor_invitations()
        if key == 'bids':
            return self.action_view_bid_submissions()
        if key == 'clarifications':
            return self.action_view_clarifications()
        return super().action_hq_run(key)
