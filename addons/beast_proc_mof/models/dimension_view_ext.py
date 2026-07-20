# -*- coding: utf-8 -*-
"""Dynamic dimension labels + per-dimension value domains on the PARENT doc
that shows dimension line fields INLINE (subview) — the purchase order. The
line model carries ``analytic.account.mixin`` but its fields render inside the
PO form, whose ``fields_view_get`` produces the inline arch; so the relabel
must run at the parent level. Only ``analytic_account_ids_level_N`` nodes are
touched — every other field is left exactly as the native view defines it.

NB: ``account.move`` is deliberately NOT extended — a protected invariant
(non-PO bill fallback stays untouched; BEAST adds nothing to account.move).
Vendor-bill line dimensions therefore keep their native labels.
"""
from odoo import api, models


class PurchaseOrderDimLabels(models.Model):
    _inherit = 'purchase.order'

    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        res = super().fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar,
            submenu=submenu)
        if res.get('arch') and 'analytic_account_ids_level_' in res['arch']:
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'])
        return res
