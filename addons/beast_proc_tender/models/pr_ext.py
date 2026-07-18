# -*- coding: utf-8 -*-
"""PR-as-hub: the Tendering stage surfaces ON the request (phase 2A).

The buyer works the tender from a Tendering tab on the PR, mirroring the
Sourcing tab — the request is the single hub for the whole lifecycle. The
tender events are read-only here; the audited TND-* actions stay on the
event record (ZTND01)."""
from odoo import api, fields, models


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    tender_event_ids = fields.One2many(
        'beast.tender.event', 'pr_id', string='Tenders', readonly=True)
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

    @api.depends('tender_event_ids')
    def _compute_tender_event_count(self):
        for rec in self:
            rec.tender_event_count = len(rec.tender_event_ids)

    @api.depends('tender_event_ids')
    def _compute_tender_related_counts(self):
        Inv = self.env['beast.vendor.invitation']
        Sub = self.env['beast.bid.submission']
        Clar = self.env['beast.tender.clarification']
        for rec in self:
            tids = rec.tender_event_ids.ids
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
