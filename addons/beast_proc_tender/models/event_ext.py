# -*- coding: utf-8 -*-
"""Operational Addendum set at the EVENT level (cost-sheet redesign realignment).

Per the original request: the operational addendum (the tender template) is
configured once on the festival event (`beast.event`); competitive RFPs spawned
for a PR under that event inherit it automatically. This extends core's
`beast.event` from the tender module (which owns `beast.operational.addendum`),
avoiding a core→tender dependency.
"""
from odoo import fields, models


class BeastEventOperationalAddendum(models.Model):
    _inherit = 'beast.event'

    operational_addendum_id = fields.Many2one(
        'beast.operational.addendum',
        string='Operational Addendum (Tender Template)',
        help="The tender template — questions + spend-classification cost "
             "structure — for this event's RFPs, set once at the event level. "
             "Competitive tenders spawned for a PR under this event inherit it.")
