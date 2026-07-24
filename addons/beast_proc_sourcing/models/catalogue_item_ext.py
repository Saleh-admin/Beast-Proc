# -*- coding: utf-8 -*-
"""R3.1 — the catalogue item's MSA status is COMPUTED from live
framework coverage (MSA spec §3: never a stale checkbox)."""
from odoo import api, fields, models, _


class BeastCatalogueItem(models.Model):
    _inherit = 'beast.catalogue.item'

    msa_covered = fields.Boolean(
        compute='_compute_msa_status', string='Under MSA',
        help="Derived live from framework coverage — an active, "
             "in-window, in-ceiling coverage line contracts this item.")
    msa_coverage_hint = fields.Char(
        compute='_compute_msa_status', string='MSA Coverage',
        help="The covering framework (or why none applies).")

    def _compute_msa_status(self):
        Coverage = self.env['beast.framework.coverage']
        for item in self:
            line, reasons = Coverage.resolve_item_coverage(item)
            item.msa_covered = bool(line)
            if line:
                item.msa_coverage_hint = _(
                    '%s — %s %s / %s') % (
                    line.coverage_id.name, line.unit_price,
                    line.currency_id.name,
                    line.uom_id.name or line.catalogue_item_id.uom_id.name
                    or _('unit'))
            else:
                item.msa_coverage_hint = reasons[0] if reasons else False
