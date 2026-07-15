# -*- coding: utf-8 -*-
"""New-item catalogue request (flow 9.1 step 3, ZCAT03).

A requester who cannot find an item raises a linked request; the PR draft
stays available, but a PR line pointing at an unapproved request BLOCKS
submission (controlled-exception routes come with later phases).

This is a MASTER-DATA request, not a procurement transaction — a plain
selection state driven by explicit actions is deliberate (the workflow
engine governs transactions only). Creation raises a Category-Manager task
with a 16-working-hour SLA plus the CAT-REQUEST audit event.
"""
from odoo import api, fields, models, _

REQUEST_SLA_HOURS = 16


class BeastCatalogueRequest(models.Model):
    _name = 'beast.catalogue.request'
    _description = 'BEAST PROC Catalogue New-Item Request'
    _order = 'id desc'

    name = fields.Char(string='Requested Item', required=True)
    description = fields.Text()
    requester_id = fields.Many2one('res.users', string='Requester', required=True,
                                   default=lambda self: self.env.uid, index=True)
    needed_by = fields.Date()
    justification = fields.Text(required=True)
    state = fields.Selection([
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='new', required=True, index=True, copy=False)
    created_item_id = fields.Many2one(
        'beast.catalogue.item', string='Created Catalogue Item', readonly=True,
        copy=False, help="Draft item created on approval; the Category Manager "
                         "completes and publishes it.")
    rejection_reason = fields.Text(readonly=True, copy=False)
    pr_line_ref = fields.Char(
        string='PR Line Reference',
        help="Reference of the PR draft line waiting on this request.")
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        Task = self.env['beast.task'].sudo()
        group = self.env.ref('beast_proc_core.group_role_category_manager')
        for rec in records:
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST',
                reason=_('New catalogue item requested: %s') % rec.name,
                new_value=rec.pr_line_ref or '')
            Task.create({
                'name': _('Resolve catalogue item request: %s') % rec.name,
                'model_name': rec._name,
                'res_id': rec.id,
                'role_group_id': group.id,
                'sla_hours': REQUEST_SLA_HOURS,
                'deadline': Task.add_working_hours(
                    fields.Datetime.now(), REQUEST_SLA_HOURS),
                'description': rec.justification,
            })
        return records

    # ------------------------------------------------------------------
    # Resolution actions (Catalogue Admin / Category Manager)
    # ------------------------------------------------------------------
    def action_review(self):
        for rec in self:
            rec.write({'state': 'in_review'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-REVIEW', new_value='in_review')
        return True

    def action_approve(self):
        """Approve: create the draft catalogue item and link it. The item
        still needs Category-Manager completion + publication before any PR
        line using it can be submitted."""
        Item = self.env['beast.catalogue.item']
        for rec in self:
            item = Item.create({
                'name': rec.name,
                'description': rec.description,
                'company_ids': [(6, 0, rec.company_id.ids)] if rec.company_id else False,
            })
            rec.write({'state': 'approved', 'created_item_id': item.id})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-APPROVE',
                new_value=item.code,
                reason=_('Request approved — draft catalogue item %s created') % item.code)
        return True

    def action_reject(self, reason=None):
        if not reason:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Rejecting a catalogue item request requires a '
                         'mandatory reason.'),
                required_action=_('State why the item is rejected so the '
                                  'requester can adjust or escalate.'),
                owner=_('Category Manager'))
        for rec in self:
            rec.write({'state': 'rejected', 'rejection_reason': reason})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-REJECT', reason=reason)
        return True


class BeastCatalogueRequestRejectWizard(models.TransientModel):
    """Minimal wizard collecting the mandatory rejection reason (UI path;
    the API path is ``action_reject(reason=...)`` directly)."""
    _name = 'beast.catalogue.request.reject.wizard'
    _description = 'BEAST PROC Catalogue Request Rejection'

    request_id = fields.Many2one(
        'beast.catalogue.request', required=True,
        default=lambda self: self.env.context.get('active_id'))
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        self.request_id.action_reject(reason=self.reason)
        return {'type': 'ir.actions.act_window_close'}
