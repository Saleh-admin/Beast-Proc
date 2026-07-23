# -*- coding: utf-8 -*-
"""Shared scoring-rule primitives (Track C2 consolidation).

The three scoring disciplines — weights must total 100, extreme scores are
evidence-mandated, every score carries a reason — were re-implemented per
surface (evaluation scores, vendor scorecards, evaluation templates, tender
criteria) with drifting thresholds (weight tolerance 0.001 vs 0.01 vs
float_compare; extreme bounds hard-coded vs config). The RULE now lives here
once; each surface keeps its own error code / message / owner (those are
genuinely site-specific governance wording).

Config-first: the extreme bounds resolve from ``beast_scoring.extreme_low``
/ ``beast_scoring.extreme_high`` (legacy ``beast_vendor.extreme_*`` keys are
honoured as fallback), defaulting to the shipped 20 / 95.
"""
from odoo import api, models

#: shipped defaults for the extreme-score evidence mandate (flow 9.8)
EXTREME_LOW_DEFAULT = 20.0
EXTREME_HIGH_DEFAULT = 95.0
#: one canonical tolerance for every weights-must-total-100 check
WEIGHT_TOLERANCE = 0.01


class BeastScoringRules(models.AbstractModel):
    _name = 'beast.scoring.rules'
    _description = 'BEAST PROC Shared Scoring Rules'

    @api.model
    def extreme_bounds(self):
        """(low, high) bounds of the extreme-score evidence mandate."""
        ICP = self.env['ir.config_parameter'].sudo()
        low = float(ICP.get_param(
            'beast_scoring.extreme_low',
            ICP.get_param('beast_vendor.extreme_low',
                          str(EXTREME_LOW_DEFAULT))))
        high = float(ICP.get_param(
            'beast_scoring.extreme_high',
            ICP.get_param('beast_vendor.extreme_high',
                          str(EXTREME_HIGH_DEFAULT))))
        return low, high

    @api.model
    def is_extreme(self, score, low=None, high=None):
        """Extreme scores demand an evidence reference; pass the bounds in
        when checking many lines to avoid re-reading the params."""
        if low is None or high is None:
            low, high = self.extreme_bounds()
        return score <= low or score >= high

    @api.model
    def weights_total_100(self, total):
        """True when a weight sum satisfies the total-100 discipline."""
        return abs(total - 100.0) <= WEIGHT_TOLERANCE
