# -*- coding: utf-8 -*-
"""R5.1 — the internal resource catalogue (estimation spec §6.3).

A resource is a billable internal thing (radio-day, meal, room-night,
buggy-day, freight movement) the estimation engine proposes from vendor
facts. Quantity derivation uses ONLY the spec §6.4 safe patterns — no
formula language exists anywhere in this module.
"""
from odoo import fields, models

from odoo.addons.beast_proc_tender.models.addendum_typed import (
    OWNER_TEAMS,
)

QTY_BASES = [
    ('count', 'Count'),
    ('count_days', 'Count × Days'),
    ('area_days', 'Area × Days'),
    ('people_service_days', 'People × Service Days'),
    ('rooms_nights', 'Rooms × Nights'),
    ('trips', 'Trips'),
    ('weight', 'Weight'),
    ('distance_trips', 'Distance × Trips'),
    ('fixed', 'Fixed Package'),
]


class BeastOperationalResource(models.Model):
    _name = 'beast.operational.resource'
    _description = 'BEAST PROC Internal Operational Resource'
    _order = 'section_code, name'

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    section_code = fields.Char(
        required=True,
        help="The addendum section this resource serves (e.g. catering, "
             "onsite, crew) — the workspace groups by it.")
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification',
        ondelete='restrict')
    product_id = fields.Many2one(
        'product.product', string='Technical Product',
        help="Optional Odoo product for downstream PO/accounting "
             "integration.")
    uom_name = fields.Char(
        required=True, string='Billable UoM',
        help="Human unit the rate prices: radio-day, meal, m²-day, "
             "room-night, trip...")
    qty_basis = fields.Selection(
        QTY_BASES, required=True, default='count_days',
        help="The SAFE derivation pattern mapping vendor facts to the "
             "billable quantity (spec §6.4) — never a formula.")
    owner_team = fields.Selection(
        OWNER_TEAMS, required=True, default='procurement',
        help="The estimating team that confirms proposals for this "
             "resource (spec §6.6).")
    comparison_group = fields.Char(
        help="Resources sharing a group compare apples-to-apples "
             "across vendors.")
    active = fields.Boolean(default=True)
    date_from = fields.Date()
    date_to = fields.Date()
    notes = fields.Text()

    _sql_constraints = [
        ('code_unique', 'unique (code)',
         'Resource codes must be unique.'),
    ]
