# -*- coding: utf-8 -*-
"""Scope Package — the official procurement package (ticket req 11).

Controlled documents no longer live as loose attachments: every document
of a sourcing exercise belongs to a Scope Package — the single source of
truth binding scope, specifications, drawings, deliverables, supporting
documents, evaluation documents, supplier responses and clarifications.

The package groups existing ``beast.document`` records (which already carry
the reference sequence, version chain and audit trail); it adds ownership,
a package reference, and the container identity. One package per owning
record (PR / tender / …), created on demand.
"""
from odoo import api, fields, models, _


class BeastScopePackage(models.Model):
    _name = 'beast.scope.package'
    _description = 'BEAST PROC Scope Package'
    _order = 'id desc'
    _inherit = ['mail.thread']

    reference = fields.Char(
        readonly=True, copy=False, index=True,
        default=lambda self: _('New'))
    name = fields.Char(required=True, tracking=True)
    model_name = fields.Char(
        string='Owner Model', index=True,
        help="Model of the record this package belongs to (PR / tender …).")
    res_id = fields.Integer(string='Owner Record', index=True)
    owner_id = fields.Many2one(
        'res.users', string='Package Owner',
        default=lambda self: self.env.uid, tracking=True)
    state = fields.Selection([
        ('active', 'Active'), ('closed', 'Closed')],
        default='active', required=True, index=True, tracking=True)
    document_ids = fields.One2many(
        'beast.document', 'scope_package_id', string='Documents')
    document_count = fields.Integer(compute='_compute_document_count')
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    notes = fields.Text()

    _sql_constraints = [
        ('owner_uniq', 'unique(model_name, res_id)',
         'A record has a single scope package.'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference') or vals['reference'] == _('New'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.scope.package') or _('New')
        return super().create(vals_list)

    def _compute_document_count(self):
        for rec in self:
            rec.document_count = len(rec.document_ids)

    def name_get(self):
        return [(r.id, '%s — %s' % (r.reference, r.name)) for r in self]

    @api.model
    def get_or_create_for(self, record, name=None):
        """The single package for an owning record — created on demand and
        back-filled with that record's existing controlled documents."""
        record.ensure_one()
        pkg = self.search([('model_name', '=', record._name),
                           ('res_id', '=', record.id)], limit=1)
        if not pkg:
            pkg = self.create({
                'name': name or _('Scope Package — %s')
                % (record.display_name or record._name),
                'model_name': record._name, 'res_id': record.id,
                'company_id': getattr(record, 'company_id', False)
                and record.company_id.id or self.env.company.id,
            })
            # adopt the record's existing controlled documents
            self.env['beast.document'].sudo().search([
                ('res_model', '=', record._name),
                ('res_id', '=', record.id),
                ('scope_package_id', '=', False),
            ]).write({'scope_package_id': pkg.id})
        return pkg

    def action_open_documents(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Documents — %s') % self.reference,
            'res_model': 'beast.document',
            'view_mode': 'tree,form',
            'domain': [('scope_package_id', '=', self.id)],
            'context': {'default_scope_package_id': self.id},
        }
