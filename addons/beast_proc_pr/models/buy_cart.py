# -*- coding: utf-8 -*-
"""The requester's PERSISTENT shopping cart (corrective handoff §6).

"Buy Something" opens the browsable catalogue FIRST; every "Add to Cart"
lands here (one cart per user, surviving navigation). The checkout wizard
(beast.buy.wizard) turns the cart into ONE draft PR — existing catalogue
items and "can't find it" free-text requirements coexist (§6.3), the
shared business context is captured ONCE, and every line keeps its own
classification.
"""
from odoo import api, fields, models, _


class BeastBuyCartLine(models.Model):
    _name = 'beast.buy.cart.line'
    _description = 'BEAST PROC Buy Something Cart Line'
    _order = 'id'

    user_id = fields.Many2one(
        'res.users', required=True, index=True, ondelete='cascade',
        default=lambda self: self.env.uid)
    catalogue_item_id = fields.Many2one(
        'beast.catalogue.item', string='Catalogue Item',
        help="OPTIONAL (§6.2): a cart line without an item is a "
             "first-class free-text requirement — it needs its spend "
             "classification instead.")
    description = fields.Char(string='What is needed')
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification',
        domain="[('selectable', '=', True)]",
        help="Mandatory per UNMATCHED line (§6.2); a catalogue item "
             "supplies its own.")
    quantity = fields.Float(default=1.0)
    uom_id = fields.Many2one('uom.uom', string='UoM')
    price_estimate = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    need_date = fields.Date(string='Needed by')
    delivery_location = fields.Char()
    specification = fields.Text(
        string='Additional Specification',
        help="Free-text spec for the unmatched requirement (§6.2).")

    @api.onchange('catalogue_item_id')
    def _onchange_item(self):
        Line = self.env['beast.proc.request.line']
        for rec in self:
            item = rec.catalogue_item_id
            if item:
                rec.description = rec.description or item.name
                rec.uom_id = item.uom_id or rec.uom_id
                rec.spend_pool_id = Line._item_supplied_pool(item)

    @api.model
    def my_cart(self):
        return self.search([('user_id', '=', self.env.uid)])


class BeastCatalogueItemCart(models.Model):
    _inherit = 'beast.catalogue.item'

    buy_cart_qty = fields.Float(
        compute='_compute_buy_cart_qty', string='In My Cart',
        help="Quantity of this item in YOUR cart.")

    def _compute_buy_cart_qty(self):
        lines = self.env['beast.buy.cart.line'].search(
            [('user_id', '=', self.env.uid),
             ('catalogue_item_id', 'in', self.ids or [0])])
        per_item = {}
        for line in lines:
            per_item[line.catalogue_item_id.id] = \
                per_item.get(line.catalogue_item_id.id, 0.0) + line.quantity
        for item in self:
            item.buy_cart_qty = per_item.get(item.id, 0.0)

    def action_add_to_buy_cart(self):
        """The card's Add to Cart (§6.1): one more unit of THIS item in
        the user's persistent cart."""
        Cart = self.env['beast.buy.cart.line']
        Line = self.env['beast.proc.request.line']
        for item in self:
            existing = Cart.search([
                ('user_id', '=', self.env.uid),
                ('catalogue_item_id', '=', item.id)], limit=1)
            if existing:
                existing.quantity += 1.0
            else:
                # an unclassified item still goes in the cart — the
                # checkout/PR layer derives or demands the pool later
                pool = Line._item_supplied_pool(item)
                Cart.create({
                    'catalogue_item_id': item.id,
                    'description': item.name,
                    'uom_id': item.uom_id.id or False,
                    'spend_pool_id': pool.id if pool else False,
                    'quantity': 1.0,
                })
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Added to cart'),
                'message': _('%s — open the cart banner above to review '
                             'or check out.') % ', '.join(
                    self.mapped('name')),
                'type': 'success',
                'sticky': False,
            },
        }

    def action_open_buy_checkout(self):
        """Checkout entry (also reachable from the cart banner)."""
        return {
            'type': 'ir.actions.act_window',
            'name': _('Checkout — Create My Request'),
            'res_model': 'beast.buy.wizard',
            'view_mode': 'form',
            'target': 'current',
        }
