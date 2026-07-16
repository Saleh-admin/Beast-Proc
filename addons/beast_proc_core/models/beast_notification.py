# -*- coding: utf-8 -*-
"""In-app notification inbox (Ticket §14 / SA.1 — merge plan batch 1.2).

``beast.notification.rule.fire()`` was a catalogue with no consumers and
no delivery record. Now every fired rule lands one row PER RECIPIENT in
this inbox (read/unread, deep link to the governed record) and records
the delivery outcome per channel — a failed dispatch queues visibly
instead of vanishing (never silent)."""
from odoo import api, fields, models, _


class BeastNotification(models.Model):
    _name = 'beast.notification'
    _description = 'BEAST PROC Notification'
    _order = 'id desc'

    name = fields.Char(required=True, string='Subject')
    body = fields.Text()
    rule_code = fields.Char(index=True, help="NTF catalogue code that fired.")
    trigger_code = fields.Char(index=True)
    model_name = fields.Char(index=True)
    res_id = fields.Integer(index=True)
    record_display = fields.Char(string='Record')
    user_id = fields.Many2one('res.users', required=True, index=True,
                              string='Recipient')
    channel = fields.Selection([
        ('inapp', 'In-App'),
        ('email', 'Email'),
        ('both', 'In-App + Email'),
        ('teams', 'Teams (post-go-live)'),
    ], default='inapp', required=True)
    delivery_status = fields.Selection([
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
    ], default='delivered', required=True, index=True,
        help="Per-channel outcome — failures stay visible for the admin "
             "queue instead of vanishing.")
    delivery_note = fields.Char()
    is_read = fields.Boolean(default=False, index=True)
    read_at = fields.Datetime(readonly=True)
    company_id = fields.Many2one('res.company',
                                 default=lambda self: self.env.company)

    def action_open_record(self):
        self.ensure_one()
        if not self.is_read:
            self.sudo().write({'is_read': True,
                               'read_at': fields.Datetime.now()})
        if not (self.model_name and self.model_name in self.env
                and self.res_id):
            return True
        return {
            'type': 'ir.actions.act_window',
            'res_model': self.model_name,
            'res_id': self.res_id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_mark_read(self):
        self.sudo().write({'is_read': True, 'read_at': fields.Datetime.now()})
        return True

    def action_mark_unread(self):
        self.sudo().write({'is_read': False, 'read_at': False})
        return True

    @api.model
    def action_mark_all_read(self):
        self.sudo().search([('user_id', '=', self.env.uid),
                            ('is_read', '=', False)]).write(
            {'is_read': True, 'read_at': fields.Datetime.now()})
        return True
