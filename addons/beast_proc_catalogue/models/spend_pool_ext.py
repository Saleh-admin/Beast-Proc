# -*- coding: utf-8 -*-
"""Catalogue-side extension of the spend classification: a node exposes the
catalogue items classified beneath it (a Level-3 subcategory shows its items;
a parent domain/category shows every item in its descendants), with an item
count roll-up. Additive — the catalogue module owns the catalogue model, so it
owns this relation (docs/REENGINEERING_FIT_ASSESSMENT.md item 4)."""
from odoo import api, fields, models


class BeastSpendPool(models.Model):
    _inherit = 'beast.spend.pool'

    catalogue_item_ids = fields.One2many(
        'beast.catalogue.item', 'suggested_spend_pool_id',
        string='Catalogue Items',
        help="Items classified directly against this node.")
    item_count = fields.Integer(
        string='Items', compute='_compute_item_count')

    @api.depends('catalogue_item_ids')
    def _compute_item_count(self):
        Item = self.env['beast.catalogue.item']
        for rec in self:
            # a subcategory shows its own items; a parent rolls up descendants
            node_ids = rec.descendant_ids().ids
            rec.item_count = Item.search_count(
                [('suggested_spend_pool_id', 'in', node_ids)])

    def action_view_catalogue_items(self):
        self.ensure_one()
        node_ids = self.descendant_ids().ids
        return {
            'type': 'ir.actions.act_window',
            'name': 'Catalogue Items — %s' % self.display_name,
            'res_model': 'beast.catalogue.item',
            'view_mode': 'tree,form',
            'domain': [('suggested_spend_pool_id', 'in', node_ids)],
            'context': {'default_suggested_spend_pool_id': self.id}
            if self.level == 'subcategory' else {},
        }
