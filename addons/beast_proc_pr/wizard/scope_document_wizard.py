# -*- coding: utf-8 -*-
"""'+ Scope Package' — add an additional required document to the PR.

The requester adds documents beyond the standard sourcing-pack slots: a
context/title, a description and (optionally) a file. Each becomes a
governed beast.document inside the request's Scope Package — the single
document source of truth (batch 7)."""
import base64

from odoo import api, fields, models, _


class BeastScopeDocumentWizard(models.TransientModel):
    _name = 'beast.scope.document.wizard'
    _description = 'BEAST PROC Add Scope-Package Document'

    pr_id = fields.Many2one(
        'beast.proc.request', string='Request', required=True)
    name = fields.Char(
        string='Context / Title', required=True,
        help="What this required document is (e.g. 'HSE Plan', 'BoQ').")
    description = fields.Text(string='Description')
    doc_type = fields.Selection([
        ('general', 'General'), ('specification', 'Specification'),
        ('quotation', 'Quotation'), ('justification', 'Justification'),
        ('evidence', 'Evidence'), ('certificate', 'Certificate'),
        ('report', 'Report'), ('other', 'Other'),
    ], default='general', required=True)
    file = fields.Binary(string='File (optional)', attachment=False)
    filename = fields.Char()

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'pr_id' in fields_list and not res.get('pr_id'):
            res['pr_id'] = self.env.context.get('active_id')
        return res

    def action_add(self):
        self.ensure_one()
        pr = self.pr_id
        pkg = self.env['beast.scope.package'].sudo().get_or_create_for(pr)
        content = self.file or base64.b64encode(
            _('(placeholder — file to be uploaded)').encode('utf-8'))
        attachment = self.env['ir.attachment'].sudo().create({
            'name': self.filename or self.name,
            'datas': content,
            'res_model': pr._name, 'res_id': pr.id,
        })
        pr.beast_attach_document(
            attachment, name=self.name, doc_type=self.doc_type,
            scope_package_id=pkg.id, notes=self.description or False)
        pr.message_post(
            body=_('Added required document "%s" to the scope package %s.')
            % (self.name, pkg.reference))
        return {'type': 'ir.actions.act_window_close'}


class BeastProcRequestScopeDoc(models.Model):
    _inherit = 'beast.proc.request'

    def action_add_scope_document(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('+ Scope Package Document'),
            'res_model': 'beast.scope.document.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'active_id': self.id, 'default_pr_id': self.id},
        }
