# -*- coding: utf-8 -*-
"""Emergency Recovery Review (ERR, ticket req 10) + Event-closure hook.

When an Event is marked closed, the system checks whether it carried any
ACTIVE Emergency Procurement (fast-track) and, if so, automatically raises
an Emergency Recovery Review. The ERR is mandatory: the linked EPA(s)
cannot be fully closed (post-use review) until the ERR is closed.

The Event model lives in core; this overlay extends its ``_on_event_closed``
hook — core owns the event lifecycle, the fast-track module owns the
emergency-governance response.
"""
from odoo import api, fields, models, _

#: fast-track states that count as "active EPA" at event closure
ACTIVE_EPA_STATES = ('approved', 'active', 'expired', 'post_use_review')


class BeastEmergencyRecoveryReview(models.Model):
    _name = 'beast.err'
    _description = 'BEAST PROC Emergency Recovery Review'
    _order = 'id desc'
    _inherit = ['mail.thread']

    reference = fields.Char(
        readonly=True, copy=False, default=lambda self: _('New'), index=True)
    event_id = fields.Many2one(
        'beast.event', string='Event', required=True, ondelete='cascade',
        index=True)
    fasttrack_ids = fields.Many2many(
        'beast.fasttrack', string='Emergency Procurements Reviewed',
        help="The active EPA(s) on the event that triggered this review.")
    state = fields.Selection([
        ('open', 'Open'), ('closed', 'Closed')],
        default='open', required=True, index=True, tracking=True, copy=False)
    review_outcome = fields.Text(
        help="The recovery-review findings — mandatory to close.")
    reviewed_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    reviewed_at = fields.Datetime(readonly=True, copy=False)
    company_id = fields.Many2one(
        related='event_id.company_id', store=True, readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.err') or _('New')
        return super().create(vals_list)

    def name_get(self):
        return [(r.id, '%s (%s)' % (r.reference, r.event_id.code or ''))
                for r in self]

    def action_close_review(self, outcome=None):
        for rec in self:
            text = (outcome or rec.review_outcome or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('The Emergency Recovery Review outcome is '
                             'mandatory before it can close.'),
                    required_action=_('Record the recovery-review findings, '
                                      'then close.'),
                    owner=_('BEAST PROC Guardian'),
                    reference=rec.reference)
            rec.write({'state': 'closed', 'review_outcome': text,
                       'reviewed_by_id': self.env.uid,
                       'reviewed_at': fields.Datetime.now()})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'ERR-CLOSE', new_value='closed',
                reason=_('Emergency Recovery Review %s closed: %s')
                % (rec.reference, text), guardian_flag=True)
        return True


class BeastEventEpaClosure(models.Model):
    _inherit = 'beast.event'

    err_ids = fields.One2many('beast.err', 'event_id',
                              string='Emergency Recovery Reviews')

    def _on_event_closed(self):
        res = super()._on_event_closed()
        Fasttrack = self.env['beast.fasttrack'].sudo()
        ERR = self.env['beast.err'].sudo()
        for event in self:
            pr_ids = self.env['beast.proc.request'].sudo().search(
                [('event_id', '=', event.id)]).ids if \
                'beast.proc.request' in self.env else []
            if not pr_ids:
                continue
            epas = Fasttrack.search([
                ('model_name', '=', 'beast.proc.request'),
                ('res_id', 'in', pr_ids),
                ('state', 'in', list(ACTIVE_EPA_STATES))])
            if not epas:
                continue
            if ERR.search([('event_id', '=', event.id),
                           ('state', '=', 'open')]):
                continue  # idempotent — one open ERR per event
            err = ERR.create({
                'event_id': event.id,
                'fasttrack_ids': [(6, 0, epas.ids)]})
            self.env['beast.audit.event'].log(
                event._name, event.id, 'ERR-OPEN', new_value=err.reference,
                reason=_('Event %s closed with %d active Emergency '
                         'Procurement(s) — Emergency Recovery Review %s '
                         'raised (mandatory before the EPA can fully '
                         'close).') % (event.code, len(epas), err.reference),
                guardian_flag=True)
        return res
