# -*- coding: utf-8 -*-
"""One-page flow item 4: the sourcing case surfaces ON the PR.

The buyer drives the route (assess → confirm → complete) from a Sourcing
tab on the request — direct routes become genuinely one-page from draft to
awarded. The case remains the system of record; the PR only PROXIES its
audited actions as the current user (role gates and the engine unchanged).
"""
from odoo import api, fields, models, _

from .sourcing_case import CASE_STATES, ROUTES


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    sourcing_case_id = fields.Many2one(
        'beast.sourcing.case', compute='_compute_sourcing_case',
        string='Sourcing Case')
    sourcing_case_state = fields.Selection(
        CASE_STATES, compute='_compute_sourcing_case', string='Case Status')
    sourcing_recommended_route = fields.Selection(
        ROUTES, compute='_compute_sourcing_case', string='Recommended Route')
    sourcing_recommendation_basis = fields.Text(
        compute='_compute_sourcing_case', string='Recommendation Basis')
    sourcing_selected_route = fields.Selection(
        ROUTES, compute='_compute_sourcing_case', string='Selected Route')
    sourcing_route_deviation = fields.Boolean(
        compute='_compute_sourcing_case', string='Route Deviation')
    sourcing_needs_market_validation = fields.Boolean(
        compute='_compute_sourcing_case', string='Needs Market Validation')
    sourcing_buyer_id = fields.Many2one(
        'res.users', compute='_compute_sourcing_case',
        string='Assigned Buyer')
    # §6: per-package progress with source-line lineage — the requester
    # keeps ONE PR and sees every execution package on it
    execution_package_ids = fields.One2many(
        'beast.sourcing.case', 'pr_id', string='Execution Packages')
    execution_package_count = fields.Integer(
        compute='_compute_execution_package_count',
        string='Execution Packages #')

    @api.depends('execution_package_ids')
    def _compute_execution_package_count(self):
        for rec in self:
            rec.execution_package_count = len(rec.execution_package_ids)

    @api.depends('state')
    def _compute_sourcing_case(self):
        Case = self.env['beast.sourcing.case']
        for rec in self:
            case = rec.id and Case.search(
                [('pr_id', '=', rec.id)], limit=1) or Case
            rec.sourcing_case_id = case.id
            rec.sourcing_case_state = case.state or False
            rec.sourcing_recommended_route = case.recommended_route or False
            rec.sourcing_recommendation_basis = \
                case.recommendation_basis or False
            rec.sourcing_selected_route = case.selected_route or False
            rec.sourcing_route_deviation = case.route_deviation
            rec.sourcing_needs_market_validation = \
                case.needs_market_validation
            rec.sourcing_buyer_id = case.buyer_id.id

    # ------------------------------------------------------------------
    # Proxies: the audited case actions, run AS the current user
    # ------------------------------------------------------------------
    def _sourcing_case(self):
        self.ensure_one()
        if not self.sourcing_case_id:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('No sourcing case exists for %s yet — intake opens '
                         'it when the request reaches Sourcing.')
                % self.reference,
                required_action=_('Advance the request to Sourcing first.'),
                reference=self.reference)
        return self.sourcing_case_id

    def action_sourcing_assess(self):
        return self._sourcing_case().action_assess_route()

    def action_sourcing_confirm(self):
        return self._sourcing_case().action_confirm_route()

    def action_sourcing_complete(self):
        return self._sourcing_case().action_complete_strategy()

    def action_open_sourcing_case(self):
        case = self._sourcing_case()
        return {
            'type': 'ir.actions.act_window',
            'name': case.reference,
            'res_model': 'beast.sourcing.case',
            'res_id': case.id,
            'view_mode': 'form',
        }

    # ---- Action HQ contributions ----
    def _hq_actions(self):
        acts = super()._hq_actions()
        if self.sourcing_case_id:
            acts.append({'key': 'sourcing_case',
                         'name': _('Open Sourcing Case'),
                         'group': _('Sourcing'), 'sequence': 30})
        return acts

    def action_hq_run(self, key):
        if key == 'sourcing_case':
            return self.action_open_sourcing_case()
        return super().action_hq_run(key)
