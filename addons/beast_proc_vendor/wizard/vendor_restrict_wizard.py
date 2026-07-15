# -*- coding: utf-8 -*-
"""UI wizard for the guarded restriction actions (flow 9.5/9.16).

Thin transport only: authority (Head of Procurement) and the mandatory-reason
control are enforced in ``beast.vendor.profile.action_restrict`` /
``action_lift_restriction`` — never here.
"""
from odoo import fields, models


class BeastVendorRestrictWizard(models.TransientModel):
    _name = 'beast.vendor.restrict.wizard'
    _description = 'Vendor Restriction Decision'

    profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor Profile', required=True)
    mode = fields.Selection([
        ('restrict', 'Restrict / Suspend'),
        ('lift', 'Lift Restriction'),
    ], default='restrict', required=True)
    restriction = fields.Selection([
        ('restricted', 'Restricted'),
        ('suspended', 'Suspended'),
    ], default='restricted')
    reason = fields.Text(required=True)

    def action_apply(self):
        self.ensure_one()
        if self.mode == 'lift':
            self.profile_id.action_lift_restriction(self.reason)
        else:
            self.profile_id.action_restrict(self.restriction, self.reason)
        return {'type': 'ir.actions.act_window_close'}
