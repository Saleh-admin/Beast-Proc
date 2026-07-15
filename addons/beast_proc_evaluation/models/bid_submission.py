# -*- coding: utf-8 -*-
"""Bid-submission extension: the immutable opening record (flow 9.9).

Adds the ``opened`` marker the Bid Opener ceremony writes — through the
sealed-write guard's sanctioned ``beast_bid_opening`` context hook only.
The submission's ``state`` stays ``sealed`` (the seal event is history,
never rewritten); ``opened/opened_at/opened_by_id`` plus the per-
submission OPEN-BID audit event (carrying the sealed payload hash) form
the immutable opening record. Commercial envelopes of technically
non-qualified vendors never receive the marker — they stay sealed
forever.
"""
from odoo import fields, models


class BeastBidSubmission(models.Model):
    _inherit = 'beast.bid.submission'

    opened = fields.Boolean(
        readonly=True, copy=False, index=True,
        help="Opened by the authorized Bid Opener ceremony (Phase 7). "
             "Set only under the sanctioned beast_bid_opening context; "
             "the OPEN-BID audit event is the immutable opening record.")
    opened_at = fields.Datetime(readonly=True, copy=False)
    opened_by_id = fields.Many2one(
        'res.users', string='Opened By (Bid Opener)', readonly=True,
        copy=False,
        help="Never the tender preparer (SoD-02).")
