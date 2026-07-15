# -*- coding: utf-8 -*-
"""PO-line → JE-line propagation, extended to levels 9–10 (directive 2).

The existing module already copies levels 1–8 in
``purchase.order.line._prepare_account_move_line`` — that override is reused
as-is via ``super()``; BEAST only appends the two new levels. Bill lines ARE
journal-entry lines in Odoo, so this single hook keeps the JE complete.

Bills created WITHOUT a purchase order keep today's behavior unchanged —
the existing ``account.analytic.default`` engine and its posting constraint
remain the authority for non-PO documents (D4: no new Finance-side
constraint).
"""
from odoo import models

from .analytic_mixin_ext import NEW_LEVELS


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    def _prepare_account_move_line(self, move=False):
        vals = super()._prepare_account_move_line(move)
        for level in NEW_LEVELS:
            field = 'analytic_account_ids_level_%d' % level
            vals[field] = self[field].id
        return vals
