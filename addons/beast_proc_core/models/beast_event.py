# -*- coding: utf-8 -*-
"""Event — the operational activity (ticket req 8).

An Event is a first-class operational model, NOT an analytic account: it
represents the festival / production / activation the procurement serves.
It LINKS to the analytic dimension (the L9 'Event' financial dimension) —
the separation is deliberate: the Event carries operational lifecycle and
governance, the analytic account carries financial reporting.

Closing an Event automatically triggers any outstanding governance the
overlay modules attach to ``_on_event_closed`` (e.g. the fast-track module
raises an Emergency Recovery Review when the event carried active Emergency
Procurement — req 10). Core defines the hook; overlays extend it.
"""
from odoo import api, fields, models, _

EVENT_STATES = [
    ('draft', 'Draft'),
    ('active', 'Active'),
    ('closed', 'Closed'),
]


class BeastEvent(models.Model):
    _name = 'beast.event'
    _description = 'BEAST PROC Event'
    _order = 'date_start desc, code'
    _inherit = ['mail.thread']

    code = fields.Char(
        required=True, index=True, copy=False,
        default=lambda self: self.env['ir.sequence'].next_by_code(
            'beast.event') or _('New'))
    name = fields.Char(required=True, tracking=True)
    state = fields.Selection(
        EVENT_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False)
    analytic_account_id = fields.Many2one(
        'account.analytic.account', string='Analytic Dimension',
        help="The financial reporting dimension (the L9 Event analytic "
             "value). The Event is the operational activity; this account "
             "is its financial mirror — the two are deliberately separate.")
    event_ref = fields.Char(
        string='Event Key', help="Technical key propagated to transactions "
        "(matches the analytic value used for matrix scoping / reporting).")
    date_start = fields.Date(tracking=True)
    date_end = fields.Date(tracking=True)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    closed_at = fields.Datetime(readonly=True, copy=False)
    notes = fields.Text()

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Event code must be unique.'),
    ]

    def name_get(self):
        return [(rec.id, '[%s] %s' % (rec.code, rec.name)) for rec in self]

    @api.onchange('analytic_account_id')
    def _onchange_analytic(self):
        for rec in self:
            if rec.analytic_account_id and not rec.event_ref:
                rec.event_ref = (rec.analytic_account_id.code
                                 or rec.analytic_account_id.name)

    def action_activate(self):
        for rec in self:
            rec.state = 'active'
        return True

    def action_close(self):
        """Close the event and fire the governance hook. Overlays
        (fast-track ERR, etc.) extend ``_on_event_closed``."""
        for rec in self:
            if rec.state == 'closed':
                continue
            rec.write({'state': 'closed',
                       'closed_at': fields.Datetime.now()})
            rec._on_event_closed()
        return True

    def _on_event_closed(self):
        """Extension hook — overlays create their outstanding governance
        processes here (fast-track raises the Emergency Recovery Review)."""
        return True
