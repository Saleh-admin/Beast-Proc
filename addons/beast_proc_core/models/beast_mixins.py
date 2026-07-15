# -*- coding: utf-8 -*-
"""Standard transaction mixin (Ticket §7.3, Spec v3 §3).

Every BEAST PROC transaction form carries the standard tab set:
Workflow | Timeline | Document Log | Comments | Attachments | Tasks | Audit | Related.

Phase 1 provides the mixin with the document-log surface; the workflow,
timeline, task and audit surfaces attach in Phase 2 (the mixin is the single
place they plug into — transaction models only ever inherit this mixin plus
``mail.thread``/``mail.activity.mixin``).
"""
from odoo import api, fields, models, _


class BeastTransactionMixin(models.AbstractModel):
    _name = 'beast.transaction.mixin'
    _description = 'BEAST PROC Transaction Mixin'

    beast_document_ids = fields.One2many(
        'beast.document', compute='_compute_beast_documents', string='Controlled Documents')
    beast_document_count = fields.Integer(compute='_compute_beast_documents')

    def _compute_beast_documents(self):
        docs = self.env['beast.document'].search([
            ('res_model', '=', self._name),
            ('res_id', 'in', self.ids or [0]),
        ])
        by_res = {}
        for doc in docs:
            by_res.setdefault(doc.res_id, []).append(doc.id)
        for rec in self:
            ids = by_res.get(rec.id, [])
            rec.beast_document_ids = [(6, 0, ids)]
            rec.beast_document_count = len(ids)

    def action_view_beast_documents(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Document Log'),
            'res_model': 'beast.document',
            'view_mode': 'tree,form',
            'domain': [('res_model', '=', self._name), ('res_id', '=', self.id)],
            'context': {'default_res_model': self._name, 'default_res_id': self.id},
        }

    def beast_attach_document(self, attachment, **vals):
        """Wrap an ``ir.attachment`` as a controlled document on this record."""
        self.ensure_one()
        return self.env['beast.document'].create(dict(
            name=vals.pop('name', attachment.name),
            attachment_id=attachment.id,
            res_model=self._name,
            res_id=self.id,
            **vals,
        ))
