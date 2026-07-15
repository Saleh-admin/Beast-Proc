# -*- coding: utf-8 -*-
"""Levels 9–10 on the EXISTING dimension substrate (R-001: adopt + extend).

`multilevel_analytic_accounting` defines `analytic.account.mixin` with
levels 1–8 (`analytic_account_ids_level_N` Many2one + per-level type
Selection), mixed into `purchase.order.line`, `account.move.line`,
`account.analytic.default` and others.

BEAST adds levels 9 and 10 **on the same mixin** — no parallel fields, no
new propagation code. Every model already inheriting the mixin receives the
new columns automatically, keeping Finance's tracking a single unbroken
mechanism (D4).
"""
from odoo import fields, models

# The full BEAST dimension range: existing 1–8 + BEAST 9–10 (D4).
BEAST_LEVEL_RANGE = range(1, 11)
EXISTING_LEVEL_RANGE = range(1, 9)
NEW_LEVELS = (9, 10)


class AnalyticAccountMixin(models.AbstractModel):
    _inherit = 'analytic.account.mixin'

    analytic_account_ids_level_9 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 9', store=True)
    analytic_account_ids_level_10 = fields.Many2one(
        'account.analytic.account', string='Analytic Account Level 10', store=True)
    # Same per-level type mechanism the existing levels use
    analytic_account_type_level_9 = fields.Selection(
        selection=[('finance', 'Finance'), ('procurement', 'Procurement')],
        string='Analytic Account Type Level 9')
    analytic_account_type_level_10 = fields.Selection(
        selection=[('finance', 'Finance'), ('procurement', 'Procurement')],
        string='Analytic Account Type Level 10')


class AccountAnalyticDefault(models.Model):
    """Extend the EXISTING L2 rule engine's per-level configuration to the
    new levels — the engine itself (best-match `account_get`) is untouched."""
    _inherit = 'account.analytic.default'

    boolean_account_9 = fields.Boolean(string='Static Account 9')
    boolean_account_10 = fields.Boolean(string='Static Account 10')
    analytic_group_type_id_9 = fields.Many2one(
        'account.analytic.group.type', string='Group Type Level 9')
    analytic_group_type_id_10 = fields.Many2one(
        'account.analytic.group.type', string='Group Type Level 10')
