# -*- coding: utf-8 -*-
"""Spend-pool L1 financial control — the hidden fallback product (R1.1).

Only the top-level Spend Domain owns the hidden fallback product; descendants
inherit it (L1 spec §2, master handoff §4.1). It exists purely because
``purchase.order.line.product_id`` is required in Odoo 14 — reporting and
sourcing use the spend classification, never this product. The field lives
HERE because products enter the BEAST graph with this module's purchase
dependency. PO generation resolves: catalogue item product (when the line
carries an item that maps to one) → the top domain's fallback → the seeded
generic service item (legacy behaviour, retained for unclassified lines) —
the resolution rewiring lands with the R1 PO-compatibility batch.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class BeastSpendPool(models.Model):
    _inherit = 'beast.spend.pool'

    fallback_product_id = fields.Many2one(
        'product.product', string='Hidden Fallback Product (L1)',
        help="Technical product carried by PO lines for requirements "
             "classified under this domain when no catalogue item supplies "
             "one. Never a reporting or sourcing dimension — the spend "
             "classification is. Only a Level 1 Spend Domain carries it; "
             "descendants inherit.")

    @api.constrains('fallback_product_id', 'level')
    def _check_fallback_only_on_domain(self):
        for rec in self:
            if rec.fallback_product_id and rec.level != 'domain':
                raise ValidationError(_(
                    "'%s' is a %s — only a Level 1 Spend Domain owns the "
                    "hidden fallback product; descendants inherit it.")
                    % (rec.display_name, rec.level))

    def effective_fallback_product(self):
        """The technical product a PO line resolves to for this
        classification when no catalogue item supplies one."""
        self.ensure_one()
        return self.top_domain().fallback_product_id

    def financial_control_ready(self):
        """True when this node's L1 domain carries BOTH financial-control
        anchors (GL + fallback product). Requester line resolution through
        an unready domain raises at the consumption gate (R1.2) — existing
        domains stay valid until they are actually used for
        classification-first intake (L1 spec acceptance #1)."""
        self.ensure_one()
        top = self.top_domain()
        return bool(top.fallback_product_id
                    and getattr(top, 'default_gl_account_id', False))
