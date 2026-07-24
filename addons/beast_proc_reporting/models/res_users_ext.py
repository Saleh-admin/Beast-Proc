# -*- coding: utf-8 -*-
"""R2.1 — login-landing policy (Command Center program, batch 1).

The legacy ``custom_vendor_portal`` controller forces EVERY successful
login to ``/vendor`` (its ``_login_redirect`` returns the vendor portal
unconditionally), so internal users — including administrators — land on
the vendor portal. The destination decision moves here so it is testable
and config-first; the thin controller override in
``controllers/main.py`` consumes it.
"""
from odoo import models


class ResUsers(models.Model):
    _inherit = 'res.users'

    # config-first: each audience's landing path may be re-pointed by a
    # parameter (e.g. the Command Center action once the R2 shell ships)
    BEAST_LANDING_PARAMS = {
        'internal': ('beast_home.landing_internal', '/web'),
        'portal': ('beast_home.landing_portal', '/my'),
        'vendor': ('beast_home.landing_vendor', '/vendor'),
    }

    def _beast_login_audience(self):
        """'vendor' (portal user tied to a vendor profile), 'portal'
        (other share users, e.g. external reviewers) or 'internal'."""
        self.ensure_one()
        partner = self.partner_id
        # vendor_id is added by the legacy vendor landscape; absent on a
        # clean core install
        if self.share and getattr(partner, 'vendor_id', False):
            return 'vendor'
        if self.share:
            return 'portal'
        return 'internal'

    def _beast_login_destination(self):
        self.ensure_one()
        key, default = self.BEAST_LANDING_PARAMS[self._beast_login_audience()]
        dest = (self.env['ir.config_parameter'].sudo().get_param(key)
                or default)
        if dest.startswith('action:'):
            # 'action:<xmlid>' → /web#action=<id> (resolved at login so
            # the param survives re-installs that renumber actions)
            action = self.env.ref(dest[7:], raise_if_not_found=False)
            dest = '/web#action=%d' % action.id if action else '/web'
        return dest
