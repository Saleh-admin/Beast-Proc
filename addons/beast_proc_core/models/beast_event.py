# -*- coding: utf-8 -*-
"""Event registry.

PRs (and later transactions) reference a governed event record instead of a
free-text label: the Corporate XOR Event context (DEPT-001) needs a
searchable, controlled event identity — "Soundstorm 2026" typed five
different ways is five different events to every report downstream.
"""
from odoo import api, fields, models, _


class BeastEvent(models.Model):
    _name = 'beast.event'
    _description = 'BEAST PROC Event'
    _inherit = ['mail.thread']
    _order = 'date_from desc, name'

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(index=True, copy=False, tracking=True,
                       help="Short reference used in cost visibility and "
                            "reporting (e.g. SS26).")
    date_from = fields.Date(string='Starts', tracking=True)
    date_to = fields.Date(string='Ends', tracking=True)
    company_id = fields.Many2one('res.company',
                                 default=lambda self: self.env.company)
    description = fields.Text()
    active = fields.Boolean(default=True, tracking=True,
                            help="Archived events stop appearing in new "
                                 "requests; history keeps its link.")

    _sql_constraints = [
        ('code_company_uniq', 'unique(code, company_id)',
         'The event code must be unique per company.'),
        ('dates_valid', 'CHECK (date_to IS NULL OR date_from IS NULL '
                        'OR date_to >= date_from)',
         'The event end date must be on or after the start date.'),
    ]

    def name_get(self):
        return [(rec.id, rec.code and '[%s] %s' % (rec.code, rec.name)
                 or rec.name) for rec in self]

    @api.model
    def _name_search(self, name='', args=None, operator='ilike', limit=100,
                     name_get_uid=None):
        args = args or []
        if name:
            args = ['|', ('code', operator, name),
                    ('name', operator, name)] + args
            name = ''
        return super()._name_search(name, args=args, operator=operator,
                                    limit=limit, name_get_uid=name_get_uid)
