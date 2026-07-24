# -*- coding: utf-8 -*-
"""R3.2 — the framework call-off (MSA spec §4/§5).

The streamlined route's TRANSACTION record: covered PR lines group into
one call-off per framework/supplier (compatible lines consolidate;
different frameworks split; mixed PRs split execution while the
requester keeps ONE PR). Prices snapshot from the CONTRACTED coverage
line — never the requester's estimate — and ceiling consumption is
serialized with a row lock (same discipline as the R1.5 budget
reserve). The route skips competitive sourcing only: business
authorization, budget, DoA, PO authority and audit all still apply.
"""
from odoo import api, fields, models, _

CALLOFF_STATES = [
    ('draft', 'Draft'),
    ('confirmed', 'Confirmed'),
    ('po_created', 'PO Created'),
    ('cancelled', 'Cancelled'),
]


class BeastFrameworkCalloff(models.Model):
    _name = 'beast.framework.calloff'
    _description = 'BEAST PROC Framework Call-off'
    _inherit = ['mail.thread', 'beast.authority.mixin']
    _order = 'id desc'

    reference = fields.Char(
        readonly=True, copy=False, index=True,
        default=lambda self: self.env['ir.sequence'].next_by_code(
            'beast.framework.calloff') or _('New'))
    pr_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request', required=True,
        ondelete='restrict', index=True)
    sourcing_case_id = fields.Many2one(
        'beast.sourcing.case', string='Sourcing Case', ondelete='set null')
    coverage_id = fields.Many2one(
        'beast.framework.coverage', string='Framework', required=True,
        ondelete='restrict', index=True)
    vendor_profile_id = fields.Many2one(
        related='coverage_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    currency_id = fields.Many2one(
        related='coverage_id.currency_id', store=True, readonly=True)
    event_id = fields.Many2one(
        related='pr_id.event_id', store=True, readonly=True,
        help="The Event context — an Event call-off can still require the "
             "Event Operational Addendum (spec §10).")
    line_ids = fields.One2many(
        'beast.framework.calloff.line', 'calloff_id', string='Lines')
    total_commitment = fields.Monetary(
        compute='_compute_total', store=True, currency_field='currency_id',
        help="Σ contracted commitments — calculated from contract terms, "
             "never the requester's estimate.")
    state = fields.Selection(
        CALLOFF_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False)

    @api.depends('line_ids.commitment')
    def _compute_total(self):
        for rec in self:
            rec.total_commitment = sum(rec.line_ids.mapped('commitment'))

    def _audit(self, action_code, **kw):
        for rec in self:
            self.env['beast.audit.event'].log(
                rec._name, rec.id, action_code, **kw)

    # ------------------------------------------------------------------
    # Lifecycle — consumption is serialized against the coverage row
    # ------------------------------------------------------------------
    def action_confirm(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only a draft call-off can be confirmed '
                             '(state: %s).') % rec.state,
                    required_action=_('Create a new call-off for new '
                                      'requirements.'),
                    reference=rec.reference)
            if not rec._beast_user_in_authority(
                    'beast_proc_core.group_role_buyer',
                    param_key='sourcing.calloff_confirm'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Confirming a framework call-off requires '
                             'the Procurement Buyer role (call-off '
                             'authority).'),
                    required_action=_('Route the confirmation to the '
                                      'assigned buyer.'),
                    owner=_('Procurement Buyer'),
                    reference=rec.reference)
            cov = rec.coverage_id
            # serialize the availability judgement (R1.5 discipline)
            self.env.cr.execute(
                'SELECT id FROM beast_framework_coverage WHERE id = %s '
                'FOR UPDATE', (cov.id,))
            cov.invalidate_cache(ids=cov.ids)
            remaining = ((cov.ceiling_amount or 0.0)
                         - (cov.consumed_amount or 0.0))
            if cov.ceiling_amount and remaining < rec.total_commitment:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('Framework %s has %s %s headroom left; this '
                             'call-off commits %s.')
                    % (cov.name, remaining, cov.currency_id.name,
                       rec.total_commitment),
                    required_action=_('Reduce the call-off, raise the '
                                      'ceiling through change control, or '
                                      'take the normal sourcing route.'),
                    reference=rec.reference)
            cov.sudo().write({
                'consumed_amount': (cov.consumed_amount or 0.0)
                + rec.total_commitment})
            rec.write({'state': 'confirmed'})
            rec._audit(
                'SRC-CALLOFF-CONFIRM', new_value='confirmed',
                reason=_('Call-off %s confirmed against %s: %s %s '
                         'consumed (remaining %s).')
                % (rec.reference, cov.name, rec.total_commitment,
                   cov.currency_id.name,
                   (cov.ceiling_amount or 0.0) - (cov.consumed_amount
                                                  or 0.0)))
        return True

    def action_cancel(self, reason=None):
        for rec in self:
            if rec.state == 'po_created':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A call-off with a PO follows PO change '
                             'control, not cancellation.'),
                    required_action=_('Amend/cancel through the PO change '
                                      'process.'),
                    reference=rec.reference)
            if rec.state == 'confirmed':
                cov = rec.coverage_id.sudo()
                cov.write({'consumed_amount': max(
                    0.0, (cov.consumed_amount or 0.0)
                    - rec.total_commitment)})
            rec.write({'state': 'cancelled'})
            rec._audit('SRC-CALLOFF-CANCEL', new_value='cancelled',
                       reason=reason or _('Call-off cancelled.'))
        return True


class BeastFrameworkCalloffLine(models.Model):
    _name = 'beast.framework.calloff.line'
    _description = 'BEAST PROC Framework Call-off Line'

    calloff_id = fields.Many2one(
        'beast.framework.calloff', required=True, ondelete='cascade',
        index=True)
    pr_line_id = fields.Many2one(
        'beast.proc.request.line', string='PR Line', required=True,
        ondelete='restrict', index=True,
        help="Source lineage: classification, GL and budget allocation "
             "stay traceable to the requester's line (spec §5).")
    coverage_item_line_id = fields.Many2one(
        'beast.framework.coverage.item', string='Contracted Item',
        required=True, ondelete='restrict')
    quantity = fields.Float(required=True, default=1.0)
    unit_price = fields.Monetary(
        currency_field='currency_id', required=True,
        help="Snapshot of the CONTRACTED price at call-off creation.")
    currency_id = fields.Many2one(
        related='calloff_id.currency_id', store=True, readonly=True)
    commitment = fields.Monetary(
        compute='_compute_commitment', store=True,
        currency_field='currency_id')

    @api.depends('quantity', 'unit_price')
    def _compute_commitment(self):
        for line in self:
            line.commitment = (line.quantity or 0.0) * (line.unit_price
                                                        or 0.0)
