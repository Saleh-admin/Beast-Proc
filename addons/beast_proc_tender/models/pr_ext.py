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

    @api.depends('tender_event_ids')
    def _compute_tender_event_count(self):
        for rec in self:
            rec.tender_event_count = len(rec.tender_event_ids)
