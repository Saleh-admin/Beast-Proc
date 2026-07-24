# -*- coding: utf-8 -*-
"""R2.1 — restore role-correct login landing (Command Center batch 1).

``custom_vendor_portal.NewAuthSignupHome._login_redirect`` ends with an
unconditional ``return super()._login_redirect(uid, redirect='/vendor')``,
which hijacks EVERY login — internal administrators included — onto the
vendor portal. This override keeps the legacy behaviour ONLY for actual
vendor users (including its grant-on-first-login side effect) and gives
everyone else the standard Odoo destination, re-pointable via the
``beast_home.landing_*`` parameters (``res_users_ext.py``).
"""
import logging

from odoo.http import request

_logger = logging.getLogger(__name__)

try:
    from odoo.addons.custom_vendor_portal.controllers.main import (
        NewAuthSignupHome as _LandingBase,
    )
except ImportError:  # clean install without the legacy landscape
    from odoo.addons.auth_signup.controllers.main import (
        AuthSignupHome as _LandingBase,
    )
    _logger.info('custom_vendor_portal absent — BEAST landing override '
                 'extends auth_signup directly')


class BeastHome(_LandingBase):

    def _login_redirect(self, uid, redirect=None):
        user = request.env['res.users'].sudo().browse(uid)
        if user.exists() and user._beast_login_audience() != 'vendor':
            # skip the legacy vendor hijack entirely: honour an explicit
            # redirect, else the audience's configured landing
            if redirect:
                return super(_LandingBase, self)._login_redirect(
                    uid, redirect=redirect)
            return user._beast_login_destination()
        return super()._login_redirect(uid, redirect=redirect)
