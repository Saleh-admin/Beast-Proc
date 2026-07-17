# -*- coding: utf-8 -*-
"""Per-decision delegation (merge plan 4.6, DoA decision-set extension).

An approver hands THIS decision — and only this decision — to another
user: their own approver line moves to the delegate; the delegation is
audited on the governed record and both users are notified. It is not a
standing out-of-office rule: one request, one delegation."""
from odoo import fields, models, _


class BeastApprovalDelegateWizard(models.TransientModel):
    _name = 'beast.approval.delegate.wizard'
    _description = 'BEAST PROC Per-Decision Delegation'

    request_id = fields.Many2one(
        'approval.request', required=True, readonly=True,
        default=lambda self: self.env.context.get('active_id'))
    delegate_to_id = fields.Many2one(
        'res.users', required=True, string='Delegate To',
        help="Takes over THIS decision only.")
    reason = fields.Text(
        required=True,
        help="Why the decision is delegated — audited on the governed "
             "record.")

    def action_delegate(self):
        self.ensure_one()
        request = self.request_id
        Err = self.env['beast.error.code']
        if not request.beast_instance_id:
            Err.raise_error(
                'APR-001',
                reason=_('delegation applies to BEAST-governed approval '
                         'requests only.'),
                required_action=_('Use the standard Approvals features '
                                  'for non-BEAST requests.'))
        line = request.approver_ids.filtered(
            lambda a: a.user_id == self.env.user
            and a.status in ('new', 'pending', 'waiting'))
        if not line:
            Err.raise_error(
                'APR-001',
                reason=_('you hold no open approver line on request "%s" '
                         '— only the assigned approver delegates their '
                         'own decision.') % request.display_name,
                required_action=_('The listed approver(s) delegate from '
                                  'their own session.'),
                reference=request.display_name)
        if self.delegate_to_id == self.env.user:
            Err.raise_error(
                'APR-001',
                reason=_('delegating a decision to yourself changes '
                         'nothing.'),
                required_action=_('Pick another user.'))
        if request.approver_ids.filtered(
                lambda a: a.user_id == self.delegate_to_id):
            Err.raise_error(
                'APR-001',
                reason=_('%s already holds an approver line on this '
                         'request.') % self.delegate_to_id.name,
                required_action=_('They can decide directly — no '
                                  'delegation needed.'))
        line[:1].sudo().write({'user_id': self.delegate_to_id.id})
        self.env['beast.approval.delegation'].sudo().create({
            'request_id': request.id,
            'delegator_id': self.env.uid,
            'delegate_id': self.delegate_to_id.id,
            'reason': self.reason,
        })
        if request.claimed_by_id == self.env.user:
            request.sudo().write(
                {'claimed_by_id': self.delegate_to_id.id})
        record = self.env[request.beast_instance_id.model_name].browse(
            request.beast_instance_id.res_id)
        self.env['beast.audit.event'].sudo().log(
            record._name, record.id, 'APR-DELEGATE',
            new_value=self.delegate_to_id.name,
            reason=_('Decision on "%s" DELEGATED by %s to %s: %s')
                   % (request.display_name, self.env.user.name,
                      self.delegate_to_id.name, self.reason))
        request.message_post(
            body=_('Decision delegated by %s to %s: %s')
                 % (self.env.user.name, self.delegate_to_id.name,
                    self.reason),
            partner_ids=self.delegate_to_id.partner_id.ids)
        request._beast_sync_approver_activities()
        return {'type': 'ir.actions.act_window_close'}


class BeastApprovalDelegation(models.Model):
    """The documented delegation record — the matrix-authority check
    honors it; append-only evidence."""
    _name = 'beast.approval.delegation'
    _description = 'BEAST PROC Per-Decision Delegation Record'
    _order = 'id'

    request_id = fields.Many2one(
        'approval.request', required=True, ondelete='cascade', index=True)
    delegator_id = fields.Many2one('res.users', required=True,
                                   readonly=True)
    delegate_id = fields.Many2one('res.users', required=True,
                                  readonly=True)
    reason = fields.Text(readonly=True)
