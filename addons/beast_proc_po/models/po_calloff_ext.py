# -*- coding: utf-8 -*-
"""R3.2b — the framework call-off drives the SAME PO lifecycle
(MSA spec §4): a confirmed call-off opens a beast.po.control anchored
on the call-off instead of an award, and every gate the award path has
still runs — readiness, budget consumption, PO authority, audit. The
route skipped competitive sourcing, never PO control.
"""
from odoo import api, fields, models, _
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)

READINESS = {
    'AWARD': 'Award approved',
    'GATE': 'Contract gate',
    'VENDOR': 'Vendor qualified',
    'PRICE': 'Price alignment',
}


class BeastPoControl(models.Model):
    _inherit = 'beast.po.control'

    calloff_id = fields.Many2one(
        'beast.framework.calloff', string='Framework Call-off',
        ondelete='restrict', index=True, copy=False, tracking=True,
        help="The confirmed call-off this PO executes — the framework "
             "agreement stands in for the award (MSA spec §4).")
    # related=False: same-name redefinitions MERGE attributes in Odoo —
    # the base fields' related= must be explicitly cancelled or it wins
    # over the compute
    pr_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request', related=False,
        compute='_compute_anchor', store=True, readonly=True)
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', related=False,
        compute='_compute_anchor', store=True, readonly=True)
    currency_id = fields.Many2one(
        'res.currency', related=False, compute='_compute_anchor',
        store=True, readonly=True)

    @api.depends('award_id.pr_id', 'award_id.currency_id',
                 'award_line_id.vendor_profile_id',
                 'calloff_id.pr_id', 'calloff_id.vendor_profile_id',
                 'calloff_id.currency_id')
    def _compute_anchor(self):
        for rec in self:
            if rec.calloff_id:
                rec.pr_id = rec.calloff_id.pr_id
                rec.vendor_profile_id = rec.calloff_id.vendor_profile_id
                rec.currency_id = rec.calloff_id.currency_id
            else:
                rec.pr_id = rec.award_id.pr_id
                rec.vendor_profile_id = \
                    rec.award_line_id.vendor_profile_id
                rec.currency_id = rec.award_id.currency_id

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        # api.constrains only fires for fields present in vals — an
        # anchorless create({}) must still refuse
        records._check_anchor()
        return records

    @api.constrains('award_id', 'calloff_id')
    def _check_anchor(self):
        for rec in self:
            if bool(rec.award_id) == bool(rec.calloff_id):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('A PO control anchors on exactly ONE '
                             'transaction: an approved award OR a '
                             'confirmed framework call-off.'),
                    required_action=_('Set either the award or the '
                                      'call-off, never both/neither.'),
                    reference=rec.reference or '-')

    # ---- anchor-specific readiness (the call-off variant) --------------
    def _anchor_task_pairs(self):
        if not self.calloff_id:
            return super()._anchor_task_pairs()
        pr = self.pr_id
        return [(pr._name, pr.id),
                ('beast.framework.calloff', self.calloff_id.id)]

    def _row_anchor_approved(self):
        if not self.calloff_id:
            return super()._row_anchor_approved()
        ok = self.calloff_id.state in ('confirmed', 'po_created')
        return ('AWARD', READINESS['AWARD'], ok,
                _('Framework call-off %s is %s (stands in for the '
                  'award on the streamlined route).')
                % (self.calloff_id.reference, self.calloff_id.state))

    def _confirm_contract_gate(self):
        if not self.calloff_id:
            return super()._confirm_contract_gate()
        cov = self.calloff_id.coverage_id
        ok = cov.state == 'active'
        return ok, _('The framework agreement IS the signed contract: '
                     'coverage %s is %s (valid %s → %s).') \
            % (cov.name, cov.state, cov.date_from, cov.date_to)

    def _row_contract_gate(self):
        if not self.calloff_id:
            return super()._row_contract_gate()
        ok, reason = self._confirm_contract_gate()
        return ('GATE', READINESS['GATE'], ok, reason)

    def _row_vendor(self):
        if not self.calloff_id:
            return super()._row_vendor()
        profile = self.calloff_id.vendor_profile_id
        try:
            profile.assert_invitable(reference=self.reference)
            return ('VENDOR', READINESS['VENDOR'], True,
                    _('Vendor %s is qualified and unrestricted.')
                    % profile.partner_id.display_name)
        except BeastProcError as exc:
            return ('VENDOR', READINESS['VENDOR'], False, str(exc))

    def _po_alignment_baseline(self):
        if self.calloff_id:
            return self.calloff_id.total_commitment or 0.0
        return super()._po_alignment_baseline()

    def committed_value(self):
        self.ensure_one()
        if self.calloff_id and not self.po_amount_total:
            return self.calloff_id.total_commitment or 0.0
        return super().committed_value()

    def _readiness_results(self):
        results = super()._readiness_results()
        calloff = self.calloff_id
        if calloff and 'addendum_required' in calloff._fields \
                and calloff.addendum_required:
            # R3.3 (spec §10): coverage never suppresses the Event
            # Operational Addendum — the frozen requirement gates
            # issuance at the configured point
            gate = self.env['ir.config_parameter'].sudo().get_param(
                'beast_tender.calloff_addendum_gate', 'po_issue')
            if gate != 'off':
                ok = bool(calloff.addendum_completed)
                results.append((
                    'ADDENDUM', _('Event addendum complete'), ok,
                    ok and _('Supplier addendum recorded complete '
                             '(template %s).')
                    % (calloff.addendum_template_id.display_name or '-')
                    or _('The Event Operational Addendum (%s) is frozen '
                         'as REQUIRED on call-off %s and is not yet '
                         'complete: %s')
                    % (calloff.addendum_template_id.display_name or '-',
                       calloff.reference,
                       calloff.addendum_resolution_note or '')))
        return results

    # ---- PO generation from the CONTRACTED call-off lines ---------------
    def _po_vendor_profile(self):
        if self.calloff_id:
            return self.calloff_id.vendor_profile_id
        return super()._po_vendor_profile()

    def _po_order_line_vals(self, product, po_taxes, date_planned):
        if not self.calloff_id:
            return super()._po_order_line_vals(
                product, po_taxes, date_planned)
        line_vals = []
        for cline in self.calloff_id.line_ids:
            pr_line = cline.pr_line_id
            line_product = (
                pr_line.spend_pool_id
                and pr_line.spend_pool_id.effective_fallback_product()
            ) or product
            vals = {
                'product_id': line_product.id,
                'name': pr_line.name or pr_line.description
                        or line_product.display_name,
                'product_qty': cline.quantity,
                'product_uom': (
                    cline.coverage_item_line_id.uom_id.id
                    or pr_line.uom_id.id or line_product.uom_po_id.id),
                # the CONTRACTED price — never the requester's estimate
                'price_unit': cline.unit_price,
                'date_planned': date_planned or fields.Datetime.now(),
            }
            if po_taxes:
                vals['taxes_id'] = [(6, 0, po_taxes.ids)]
            POLine = self.env['purchase.order.line']
            for level in range(1, 11):
                field = 'analytic_account_ids_level_%d' % level
                if field in POLine._fields and field in pr_line._fields \
                        and pr_line[field]:
                    vals[field] = pr_line[field].id
            line_vals.append((0, 0, vals))
        return line_vals

    def action_create_po(self):
        res = super().action_create_po()
        for rec in self:
            if rec.calloff_id and rec.state == 'po_created' \
                    and rec.calloff_id.state == 'confirmed':
                rec.calloff_id.write({'state': 'po_created'})
        return res


class BeastFrameworkCalloff(models.Model):
    _inherit = 'beast.framework.calloff'

    po_control_ids = fields.One2many(
        'beast.po.control', 'calloff_id', string='PO Controls')
    po_control_count = fields.Integer(compute='_compute_po_control_count')

    def _compute_po_control_count(self):
        for rec in self:
            rec.po_control_count = len(rec.po_control_ids)

    def action_confirm(self):
        """Confirmation consumes the ceiling (super) and opens the PO
        control in DRAFT — spec §4: '… create framework call-off →
        generate draft PO → authorized PO issue'. Readiness / Create PO /
        Issue remain the buyer's audited acts on the control."""
        res = super().action_confirm()
        Control = self.env['beast.po.control']
        for rec in self:
            if rec.state == 'confirmed' and not rec.po_control_ids:
                control = Control.create({'calloff_id': rec.id})
                control.message_post(body=_(
                    'PO control opened from framework call-off %s '
                    '(framework %s, commitment %s %s).')
                    % (rec.reference, rec.coverage_id.name,
                       rec.total_commitment, rec.currency_id.name))
        return res
