# -*- coding: utf-8 -*-
"""R5 glue — a submitted typed addendum response immediately opens its
internal estimation workspace: the estimate auto-creates (one per
response, same ``get_or_create_for`` the workspace uses) and runs a
first derivation pass, so the estimating teams start from proposed
lines instead of an empty form. The estimate is an INTERNAL artifact —
a derivation failure logs and never blocks the vendor's submission."""
import logging

from odoo import models

_logger = logging.getLogger(__name__)


class BeastAddendumResponse(models.Model):
    _inherit = 'beast.addendum.response'

    def action_submit_response(self, portal_identity=None):
        res = super().action_submit_response(
            portal_identity=portal_identity)
        for rec in self:
            try:
                # SAVEPOINT: a failed derivation must never leave a
                # half-derived estimate behind (TOTAL_AGREED gap #4).
                # sudo: the submitter is a PORTAL vendor with no
                # estimate ACL — the estimate stays invisible to them.
                with self.env.cr.savepoint():
                    estimate = self.env['beast.operational.estimate'] \
                        .sudo().get_or_create_for(rec.sudo())
                    if estimate.state == 'draft':
                        estimate.action_derive()
            except Exception:
                _logger.exception(
                    'Auto-estimate for addendum response %s failed — '
                    'the vendor submission stands; derive manually '
                    'from Estimation > Internal Estimates.', rec.id)
        return res
