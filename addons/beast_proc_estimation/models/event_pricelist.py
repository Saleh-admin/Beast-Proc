# -*- coding: utf-8 -*-
"""R5.1 — the CONFIDENTIAL Event Operational Pricelist (spec §6.5, N4).

Internal rates per event, versioned and approved; frozen snapshots feed
evaluations; corrections keep history (new version, never edits to an
approved one). Rates are invisible to vendors (no portal ACL at all)
and to technical evaluators (no beast-user ACL — only the rate-owning
and finalizing roles read this model). Missing rates BLOCK finalization
rather than pricing at zero.
"""
from odoo import api, fields, models, _


class BeastEventPricelist(models.Model):
    _name = 'beast.event.pricelist'
    _description = 'BEAST PROC Event Operational Pricelist (confidential)'
    _inherit = ['mail.thread']
    _order = 'event_id, version desc'

    name = fields.Char(required=True)
    event_id = fields.Many2one(
        'beast.event', required=True, ondelete='restrict', index=True)
    company_id = fields.Many2one(
        'res.company', required=True,
        default=lambda self: self.env.company,
        help="Confidential rates are COMPANY-isolated (TOTAL_AGREED "
             "§13 / gap #8) — the record rule scopes on this.")
    version = fields.Integer(default=1, readonly=True, copy=False)
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.ref(
            'base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    date_from = fields.Date()
    date_to = fields.Date()
    state = fields.Selection([
        ('draft', 'Draft'),
        ('approved', 'Approved'),
        ('superseded', 'Superseded'),
    ], default='draft', required=True, tracking=True, copy=False)
    approved_by_id = fields.Many2one('res.users', readonly=True,
                                     copy=False)
    approved_at = fields.Datetime(readonly=True, copy=False)
    line_ids = fields.One2many(
        'beast.event.pricelist.line', 'pricelist_id', string='Rates',
        copy=True)

    def name_get(self):
        return [(rec.id, '%s (v%s, %s)' % (rec.name, rec.version,
                                           rec.state)) for rec in self]

    # ------------------------------------------------------------------
    def write(self, vals):
        content = {'line_ids', 'event_id', 'currency_id', 'version'}
        for rec in self:
            if rec.state != 'draft' and content & set(vals):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('pricelist "%s" v%s is %s — approved rates '
                             'are immutable; corrections create version '
                             'n+1 and keep history.')
                    % (rec.name, rec.version, rec.state),
                    required_action=_('Use New Version.'),
                    owner=_('FP&A'),
                    reference=rec.display_name)
        return super().write(vals)

    def action_approve(self):
        for rec in self:
            if not rec._beast_pricelist_authority():
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Approving an Event Operational Pricelist '
                             'requires the configured rate authority '
                             '(FP&A owns rates — ruling N4).'),
                    required_action=_('Route the approval to FP&A / the '
                                      'Head of Procurement.'),
                    owner=_('FP&A'), reference=rec.display_name)
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Only a draft pricelist can be approved '
                             '(state: %s).') % rec.state,
                    required_action=_('Open the draft version.'),
                    reference=rec.display_name)
            previous = self.search([
                ('event_id', '=', rec.event_id.id),
                ('state', '=', 'approved'), ('id', '!=', rec.id)])
            previous.write({'state': 'superseded'})
            rec.write({'state': 'approved',
                       'approved_by_id': self.env.uid,
                       'approved_at': fields.Datetime.now()})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'EST-PRICELIST-APPROVE',
                new_value='v%s' % rec.version,
                reason=_('Event Operational Pricelist %s approved (%d '
                         'rate(s)); %d prior version(s) superseded. '
                         'Rates remain confidential.')
                % (rec.display_name, len(rec.line_ids), len(previous)))
        return True

    def _beast_pricelist_authority(self):
        user = self.env.user
        return (self.env.su
                or user.has_group('beast_proc_core.group_beast_admin')
                or user.has_group(
                    'beast_proc_core.group_role_budget_approver')
                or user.has_group(
                    'beast_proc_core.group_role_head_procurement'))

    def action_new_version(self):
        self.ensure_one()
        new = self.copy({'version': self.version + 1, 'state': 'draft'})
        self.env['beast.audit.event'].log(
            new._name, new.id, 'EST-PRICELIST-VERSION',
            old_value='v%s' % self.version, new_value='v%s' % new.version,
            reason=_('Pricelist correction: new draft version from %s.')
            % self.display_name)
        return {'type': 'ir.actions.act_window', 'res_model': self._name,
                'res_id': new.id, 'view_mode': 'form'}

    # ------------------------------------------------------------------
    @api.model
    def rate_for(self, event, resource, pricelist=None):
        """THE rate resolution: the FROZEN pricelist when one was
        snapshotted at release (TOTAL_AGREED §10.4 — later derivation
        uses the snapshot; adopting a newer version is change control),
        else the event's latest APPROVED. Returns
        ``(rate, pricelist_line)`` or ``(None, empty)`` — a missing
        rate is a finalization BLOCKER, never a silent zero."""
        if not resource or not (event or pricelist):
            return None, self.env['beast.event.pricelist.line']
        if not pricelist:
            pricelist = self.search([
                ('event_id', '=', event.id), ('state', '=', 'approved')],
                order='version desc', limit=1)
        line = pricelist.line_ids.filtered(
            lambda l: l.resource_id == resource and l.active)[:1]
        if not line:
            return None, line
        return line.rate, line


class BeastEventPricelistLine(models.Model):
    _name = 'beast.event.pricelist.line'
    _description = 'BEAST PROC Event Pricelist Rate (confidential)'

    pricelist_id = fields.Many2one(
        'beast.event.pricelist', required=True, ondelete='cascade',
        index=True)
    resource_id = fields.Many2one(
        'beast.operational.resource', required=True, ondelete='restrict')
    rate = fields.Monetary(required=True, currency_field='currency_id')
    currency_id = fields.Many2one(
        related='pricelist_id.currency_id', store=True, readonly=True)
    source = fields.Char(
        help="Evidence/source of the rate (contract, quote, travel "
             "policy year...).")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('rate_non_negative', 'CHECK (rate >= 0)',
         'Internal rates cannot be negative.'),
        ('one_rate_per_resource',
         'unique (pricelist_id, resource_id)',
         'One rate per resource per pricelist version.'),
    ]
