# -*- coding: utf-8 -*-
"""ADDITIVE extension of the EXISTING Juro integration (D8 / R-004).

``wt_juro_contract_webhook`` is never modified: its public webhook keeps
creating ``juro.contract`` rows and its model keeps its raw ``status``
Char. THIS inherit only reacts:

* ``create``: webhook-created contracts are auto-linked to any contract
  index waiting on the same Juro contract id (``juro_external_ref``,
  entered by Legal when known), then synced.
* ``write``: any status change — webhook-driven OR manual — remaps the
  linked indexes through ``beast.juro.status.map`` (CTR-STATUS-SYNC /
  CTR-STATUS-UNMAPPED) and completes signature work items when a signed
  status arrives.
"""
from odoo import api, models, _


class JuroContract(models.Model):
    _inherit = 'juro.contract'

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        Index = self.env['beast.contract.index'].sudo()
        for record in records:
            if not record.contract_id:
                continue
            orphans = Index.search([
                ('juro_external_ref', '=', record.contract_id),
                ('juro_contract_id', '=', False),
            ])
            if orphans:
                orphans.write({'juro_contract_id': record.id})
                for index in orphans:
                    index.beast_audit(
                        'INT-JURO-LINK', new_value=record.contract_id,
                        reason='Webhook-created Juro contract %s auto-'
                               'linked by Juro contract id (entered by '
                               'Legal on %s).'
                               % (record.contract_id, index.reference))
                orphans._sync_from_juro()
        return records

    def write(self, vals):
        res = super().write(vals)
        if 'status' in vals:
            indexes = self.env['beast.contract.index'].sudo().search([
                ('juro_contract_id', 'in', self.ids)])
            indexes._sync_from_juro()
        return res


class BeastIntegrationEvent(models.Model):
    _inherit = 'beast.integration.event'

    def _get_handler(self):
        """Retry handler: a failed 'juro.sync' re-runs the status remap —
        the moment the status map gains the missing row, the retry heals."""
        self.ensure_one()
        if self.event_type == 'juro.sync' \
                and self.model_name == 'beast.contract.index':
            def _handler(event):
                index = self.env['beast.contract.index'].sudo().browse(
                    event.res_id).exists()
                if not index:
                    return False, _('contract index no longer exists')
                raw = (index.juro_contract_id.status or '').strip()
                if not self.env['beast.juro.status.map'].sudo().search(
                        [('juro_status', '=', raw)], limit=1):
                    return False, _('status %r still unmapped') % raw
                index._sync_from_juro()
                return True, _('re-synced from Juro (status %r)') % raw
            return _handler
        return super()._get_handler()
