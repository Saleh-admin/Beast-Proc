# -*- coding: utf-8 -*-
"""Controlled post-approval amendment (merge plan 2.4, Ticket 9.1).

An APPROVED, pre-award request can be amended — but never silently: the
amendment reason is audited, the request returns to Business Review through
the engine (content reopens in the 'returned' state), and the resubmission
runs the FULL approval chain again against a version comparison that shows
exactly what changed."""
from odoo import fields, models, _
from odoo.addons.beast_proc_core.models.beast_workflow import (
    BUSINESS_REVIEW_STAGE_CODE,
)

AMENDABLE_STATES = ('sourcing', 'tendering', 'evaluation')


class BeastPrAmendWizard(models.TransientModel):
    _name = 'beast.pr.amend.wizard'
    _description = 'BEAST PROC — Controlled PR Amendment'

    request_id = fields.Many2one(
        'beast.proc.request', required=True, readonly=True,
        default=lambda self: self.env.context.get('active_id'))
    reason = fields.Text(
        required=True, string='Amendment Reason',
        help="Why the approved content must change — audited, and shown to "
             "every re-approver.")

    def action_amend(self):
        self.ensure_one()
        pr = self.request_id
        if pr.state not in AMENDABLE_STATES:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Amendment applies to APPROVED requests before '
                         'award (sourcing/tendering/evaluation) — this one '
                         'is in state "%s".') % pr.state,
                required_action=_('Before approval, use a targeted return; '
                                  'after award, amend the award/contract/PO '
                                  'through its own controlled flow.'),
                reference=pr.reference)
        note = _('Amendment: %s') % self.reason
        pr.beast_audit('PR-AMEND', reason=note)
        pr.message_post(body=_(
            'Controlled amendment opened by %s — the request returns to '
            'Business Review and the WHOLE approval chain re-runs on the '
            'amended content. Reason: %s') % (self.env.user.name,
                                              self.reason))
        self.env['beast.notification.rule'].sudo().fire(
            'PR-AMEND', pr, body=note)
        pr.sudo().write({'return_instruction': note})
        pr.beast_return_to(BUSINESS_REVIEW_STAGE_CODE, note)
        return {'type': 'ir.actions.act_window_close'}
