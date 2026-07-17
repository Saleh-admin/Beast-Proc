# -*- coding: utf-8 -*-
"""Governed PR split (merge plan 2.4, Ticket 9.1/9.3).

The clean answer to "the budget covers only part of this request": carve
the affected lines out into their OWN governed PR instead of a partial
budget clearance nobody can audit. The split is a CONTENT change, so it is
only allowed while the content is legally editable (draft, or a full
targeted return) — a funded/approved PR must be returned first, keeping
version preservation intact.
"""
from odoo import api, fields, models, _


class BeastPrSplitWizard(models.TransientModel):
    _name = 'beast.pr.split.wizard'
    _description = 'BEAST PROC — Governed PR Split'

    request_id = fields.Many2one(
        'beast.proc.request', required=True, readonly=True,
        default=lambda self: self.env.context.get('active_id'))
    line_ids = fields.Many2many(
        'beast.proc.request.line', required=True,
        string='Lines to Carve Out',
        domain="[('request_id', '=', request_id)]",
        help="These lines MOVE to a new draft request that runs its own "
             "full governance cycle; the remaining lines stay here.")
    reason = fields.Text(
        required=True, string='Split Reason',
        help="Why the request is being split (e.g. partial budget "
             "coverage) — audited on BOTH requests.")

    def action_split(self):
        self.ensure_one()
        pr = self.request_id
        Err = self.env['beast.error.code']
        if pr.state not in ('draft', 'returned'):
            Err.raise_error(
                'APR-001',
                reason=_('A split changes submitted content — the request '
                         'is frozen in state "%s" (version preservation).')
                % pr.state,
                required_action=_('Request a targeted return first; the '
                                  'split is done while the request is '
                                  'reopened.'),
                reference=pr.reference)
        if pr.return_flagged_line_ids:
            Err.raise_error(
                'APR-001',
                reason=_('This targeted return reopened only flagged '
                         'line(s) — a split moves lines and needs the '
                         'WHOLE record reopened.'),
                required_action=_('Ask the approver for a full return '
                                  '(no flagged lines), then split.'),
                reference=pr.reference)
        lines = self.line_ids
        if not lines:
            Err.raise_error(
                'APR-001', reason=_('No lines were selected to carve out.'),
                required_action=_('Pick at least one line.'),
                reference=pr.reference)
        if lines == pr.line_ids:
            Err.raise_error(
                'APR-001',
                reason=_('Every line was selected — moving ALL lines is '
                         'not a split.'),
                required_action=_('Keep at least one line on the original '
                                  'request.'),
                reference=pr.reference)
        new_pr = pr.copy(default={
            'line_ids': False,
            'split_origin_id': pr.id,
        })
        lines.write({'request_id': new_pr.id})
        for rec, note in ((pr, _('Split OUT of this request → %s: %s')
                           % (new_pr.reference, self.reason)),
                          (new_pr, _('Split FROM %s: %s')
                           % (pr.reference, self.reason))):
            rec.beast_audit('PR-SPLIT', reason=note)
            rec.message_post(body=note)
        self.env['beast.notification.rule'].sudo().fire(
            'PR-SPLIT', new_pr,
            body=_('Request %s was split out of %s (%d line(s)): %s')
            % (new_pr.reference, pr.reference, len(lines), self.reason))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Split Request'),
            'res_model': 'beast.proc.request',
            'res_id': new_pr.id,
            'view_mode': 'form',
        }
