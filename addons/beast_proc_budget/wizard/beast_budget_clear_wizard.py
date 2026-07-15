# -*- coding: utf-8 -*-
"""Funding clearance wizard (ZFUND01, flow 9.3).

The wizard is a thin UI shell over the transactional API
``beast.budget.reservation.clear_for()`` — it collects the external
reference + attestation (external mode) and delegates everything else
(mode resolution, matching, all-or-nothing check, duplicate guard, audit)
to the engine, so both entry points behave identically.
"""
from odoo import api, fields, models, _


class BeastBudgetClearWizard(models.TransientModel):
    _name = 'beast.budget.clear.wizard'
    _description = 'BEAST PROC Budget Clearance Wizard'

    model_name = fields.Char(
        string='Source Model', required=True,
        default=lambda self: self.env.context.get('active_model'))
    res_id = fields.Integer(
        string='Source Record', required=True,
        default=lambda self: self.env.context.get('active_id'))
    amount = fields.Monetary(required=True, currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.company.currency_id)
    mode = fields.Char(
        string='Operating Mode', compute='_compute_mode',
        help="Resolved from configuration (beast_budget.mode) — never chosen "
             "per transaction.")
    external_reference = fields.Char(
        string='External Reference',
        help="External mode: the outside-BEAST system / e-mail reference.")
    attestation = fields.Text(
        help="External mode: the attestation statement of the confirmer.")

    def _compute_mode(self):
        mode = self.env['ir.config_parameter'].sudo().get_param(
            'beast_budget.mode', 'external')
        for rec in self:
            rec.mode = mode

    def action_clear(self):
        self.ensure_one()
        record = self.env[self.model_name].browse(self.res_id)
        reservation = self.env['beast.budget.reservation'].clear_for(
            record, self.amount,
            external_reference=self.external_reference or None,
            attestation=self.attestation or None)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Budget Reservation'),
            'res_model': 'beast.budget.reservation',
            'res_id': reservation.id,
            'view_mode': 'form',
        }
