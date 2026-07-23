# -*- coding: utf-8 -*-
"""Catalogue-side extension of the spend classification: a node exposes the
catalogue items classified beneath it (a Level-3 subcategory shows its items;
a parent domain/category shows every item in its descendants), with an item
count roll-up. Additive — the catalogue module owns the catalogue model, so it
owns this relation (docs/REENGINEERING_FIT_ASSESSMENT.md item 4).

R1.1 adds the L1 FINANCIAL CONTROL half owned by this module's accounting
dependency: only the top-level Spend Domain carries the default GL; every
descendant inherits (L1 spec §2). The sibling anchor — the hidden fallback
product — lives in beast_proc_po, where products exist."""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class BeastSpendPool(models.Model):
    _inherit = 'beast.spend.pool'

    default_gl_account_id = fields.Many2one(
        'account.account', string='Default GL (L1)',
        help="The domain's default GL account — required before requester "
             "lines can resolve through this domain. ONLY a Level 1 Spend "
             "Domain carries it; categories and subcategories inherit. A "
             "governed exception uses the approved GL/dimension override "
             "mechanism, never casual lower-level editing (L1 spec §2).")

    @api.constrains('default_gl_account_id', 'level')
    def _check_gl_only_on_domain(self):
        for rec in self:
            if rec.default_gl_account_id and rec.level != 'domain':
                raise ValidationError(_(
                    "'%s' is a %s — only a Level 1 Spend Domain owns the "
                    "default GL; descendants inherit it.")
                    % (rec.display_name, rec.level))

    def effective_gl_account(self):
        """The GL a line classified against this node resolves to: the top
        domain's default GL (server-side resolution, spec §4.1/§8.3)."""
        self.ensure_one()
        return self.top_domain().default_gl_account_id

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
