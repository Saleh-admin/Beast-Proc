# -*- coding: utf-8 -*-
"""One-page flow item 10: post-award visibility ON the PR.

Once the request is contracted, the PO controls (and their generated POs,
amounts, invoice status and vendor acknowledgement) surface in a
Post-Award tab — the requester sees what happens after contracting
without leaving the page. Read-only: the audited PO-* actions stay on
the control record (ZPO01)."""
from odoo import api, fields, models


class BeastPoControl(models.Model):
    _inherit = 'beast.po.control'

    invoice_status = fields.Selection(
        related='purchase_order_id.invoice_status', readonly=True,
        string='Invoice Status')


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    po_control_ids = fields.One2many(
        'beast.po.control', 'pr_id', string='PO Controls', readonly=True)
    po_control_count = fields.Integer(compute='_compute_po_control_count')

    @api.depends('po_control_ids')
    def _compute_po_control_count(self):
        for rec in self:
            rec.po_control_count = len(rec.po_control_ids)
