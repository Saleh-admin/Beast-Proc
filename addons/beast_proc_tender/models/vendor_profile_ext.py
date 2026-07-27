# -*- coding: utf-8 -*-
"""Vendor profile → tender bridge (live-caught 2026-07-27).

The invite-by-e-mail wizard tells the buyer the tender invitation
happens "the moment qualification completes" — this is the code that
keeps that promise. Watching write() (not just action_mark_qualified)
covers every path that makes a vendor invitable: qualification
completing AND a restriction being lifted.
"""
from odoo import models


class BeastVendorProfileTender(models.Model):
    _inherit = 'beast.vendor.profile'

    def write(self, vals):
        res = super().write(vals)
        if vals.get('qualification_status') == 'qualified' \
                or vals.get('restriction') == 'none':
            pending = self.env['beast.tender.pending.invite'].sudo().search(
                [('vendor_profile_id', 'in', self.ids)])
            if pending:
                pending._try_convert_to_invitation()
        return res
