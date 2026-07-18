# -*- coding: utf-8 -*-
"""PR relational access (re-engineering batch 6): surface the Emergency
Procurement Approval (EPA) and Emergency Recovery Review (ERR) records that
relate to a request, one click from the PR. Search-based — the authoritative
records stay on beast.fasttrack / beast.err (no data duplication)."""
from odoo import api, fields, models, _


class BeastProcRequest(models.Model):
    _inherit = 'beast.proc.request'

    epa_count = fields.Integer(compute='_compute_epa_err_counts')
    err_count = fields.Integer(compute='_compute_epa_err_counts')

    @api.depends('event_id')
    def _compute_epa_err_counts(self):
        FT = self.env['beast.fasttrack']
        ERR = self.env['beast.err']
        for rec in self:
            rec.epa_count = FT.search_count([
                ('model_name', '=', 'beast.proc.request'),
                ('res_id', '=', rec.id)]) if rec.id else 0
            rec.err_count = ERR.search_count(
                [('event_id', '=', rec.event_id.id)]) if rec.event_id else 0

    def action_view_epa(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Emergency Procurement (EPA)'),
            'res_model': 'beast.fasttrack', 'view_mode': 'tree,form',
            'domain': [('model_name', '=', 'beast.proc.request'),
                       ('res_id', '=', self.id)],
        }

    def action_view_err(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Emergency Recovery Review (ERR)'),
            'res_model': 'beast.err', 'view_mode': 'tree,form',
            'domain': [('event_id', '=', self.event_id.id)],
        }

    # ---- Action HQ contributions ----
    def _hq_actions(self):
        acts = super()._hq_actions()
        if self.epa_count:
            acts.append({'key': 'epa', 'name': _('Emergency Procurement (%d)')
                         % self.epa_count, 'group': _('Emergency'),
                         'sequence': 60})
        if self.err_count:
            acts.append({'key': 'err', 'name': _('Emergency Recovery (%d)')
                         % self.err_count, 'group': _('Emergency'),
                         'sequence': 61})
        return acts

    def action_hq_run(self, key):
        if key == 'epa':
            return self.action_view_epa()
        if key == 'err':
            return self.action_view_err()
        return super().action_hq_run(key)
