# -*- coding: utf-8 -*-
"""R9.2 — the four subcontracting control points (prompt §3/§8).

A. Tender: the vendor's declaration is bid content — sealed with the
   bid lifecycle, one row per proposed subcontractor.
B. Award: award approval blocks while a declaration exceeds the normal
   policy limit without an approved exception.
C. Contract/PO: the PO-control readiness checklist gains a SUBCONTRACT
   row — a declared subcontractor without a formally approved request
   is not ready; a breach review blocks outright.
D. Delivery/closure: the BU confirms actual use; a discrepancy raises
   the breach flow and final closure cannot complete while a material
   subcontracting discrepancy stands.
"""
from odoo import api, fields, models, _


class BeastSubcontractDeclaration(models.Model):
    """Control point A — part of the immutable bid submission."""
    _name = 'beast.subcontract.declaration'
    _description = 'BEAST PROC Subcontracting Declaration (bid content)'

    invitation_id = fields.Many2one(
        'beast.vendor.invitation', required=True, ondelete='cascade',
        index=True)
    tender_id = fields.Many2one(
        related='invitation_id.tender_id', store=True, readonly=True)
    subcontractor_name = fields.Char(
        required=True,
        help="Proposed subcontractor identity as declared in the bid.")
    scope_description = fields.Text(required=True)
    estimated_value = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.ref(
            'base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    declared_pct = fields.Float(
        string='% of Engagement',
        help="The vendor's declared share of the total engagement "
             "value.")
    saudi_registered = fields.Boolean()
    reason = fields.Text(
        help="Why the Primary Vendor will not perform this scope "
             "directly.")
    subcontract_request_id = fields.Many2one(
        'beast.subcontract.request', readonly=True, copy=False,
        help="The authoritative post-award request this declaration "
             "seeded (control point C).")

    @api.model_create_multi
    def create(self, vals_list):
        invitations = self.env['beast.vendor.invitation'].browse(
            [v['invitation_id'] for v in vals_list
             if v.get('invitation_id')])
        for invitation in invitations.sudo():
            invitation._assert_costsheet_open()   # sealed with the bid
        return super().create(vals_list)

    def write(self, vals):
        for rec in self.sudo():
            rec.invitation_id._assert_costsheet_open()
        return super().write(vals)

    def unlink(self):
        for rec in self.sudo():
            rec.invitation_id._assert_costsheet_open()
        return super().unlink()


class BeastVendorInvitationSub(models.Model):
    _inherit = 'beast.vendor.invitation'

    subcontract_declaration_ids = fields.One2many(
        'beast.subcontract.declaration', 'invitation_id',
        string='Subcontracting Declarations')
    declared_subcontract_pct = fields.Float(
        compute='_compute_declared_pct',
        string='Declared Subcontracting %')

    @api.depends('subcontract_declaration_ids.declared_pct')
    def _compute_declared_pct(self):
        for inv in self:
            inv.declared_subcontract_pct = sum(
                inv.subcontract_declaration_ids.mapped('declared_pct'))


class BeastAwardSubGate(models.Model):
    """Control point B — the award blocks past-limit declarations."""
    _inherit = 'beast.award'

    def action_submit_for_approval(self):
        # the gate sits BEFORE the DoA routing — a past-limit
        # declaration never even enters the approval cycle
        self._assert_subcontracting_within_policy()
        return super().action_submit_for_approval()

    def _assert_subcontracting_within_policy(self):
        limit = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_subcontract.threshold_committee', '50'))
        for rec in self:
            for line in rec.line_ids:
                pct = line.invitation_id.declared_subcontract_pct
                if pct <= limit:
                    continue
                exception = self.env['beast.subcontract.request'].search(
                    [('contract_index_id.award_id', '=', rec.id),
                     ('required_authority', '=', 'executive_exception'),
                     ('state', '=', 'approved')], limit=1)
                if not exception:
                    self.env['beast.error.code'].raise_error(
                        'THR-001',
                        reason=_('%s declared %.1f%% subcontracting — '
                                 'beyond the normal %.0f%% policy limit '
                                 'and no Executive Procurement '
                                 'Committee exception is approved.')
                        % (line.invitation_id.vendor_profile_id
                           .partner_id.name, pct, limit),
                        required_action=_('Obtain the approved exception '
                                          'or award within the limit.'),
                        owner=_('Executive Procurement Committee'),
                        reference=rec.reference)


class BeastPoControlSubGate(models.Model):
    """Control point C — declared subcontracting needs the formal
    approval before the PO is ready."""
    _inherit = 'beast.po.control'

    def _readiness_results(self):
        results = super()._readiness_results()
        row = self._row_subcontracting()
        if row:
            results.append(row)
        return results

    def _row_subcontracting(self):
        self.ensure_one()
        Request = self.env.get('beast.subcontract.request')
        if Request is None:
            return None
        invitation = (self.award_line_id.invitation_id
                      if self.award_line_id else False)
        declarations = invitation.subcontract_declaration_ids \
            if invitation else self.env[
                'beast.subcontract.declaration']
        contract = self.env['beast.contract.index'].search(
            [('award_id', '=', self.award_id.id)], limit=1) \
            if self.award_id else self.env['beast.contract.index']
        requests = Request.search(
            [('contract_index_id', '=', contract.id)]) if contract \
            else Request.browse()
        breaches = requests.filtered(
            lambda r: r.state == 'breach_review')
        if breaches:
            return ('SUBCONTRACT', _('Subcontracting approved'), False,
                    _('breach review open on %s — issuance blocked '
                      'until Procurement decides.')
                    % ', '.join(breaches.mapped('reference')))
        if not declarations:
            return ('SUBCONTRACT', _('Subcontracting approved'), True,
                    _('No subcontracting declared.'))
        approved = requests.filtered(lambda r: r.state == 'approved')
        missing = [d.subcontractor_name for d in declarations
                   if not any(
                       (r.subcontractor_id.partner_id.name or '')
                       .strip().lower()
                       == (d.subcontractor_name or '').strip().lower()
                       for r in approved)]
        if missing:
            return ('SUBCONTRACT', _('Subcontracting approved'), False,
                    _('declared subcontractor(s) without a formally '
                      'approved Subcontracting Request: %s — approval '
                      'must occur before work begins.')
                    % ', '.join(missing))
        return ('SUBCONTRACT', _('Subcontracting approved'), True,
                _('%d declared subcontractor(s), all formally '
                  'approved.') % len(declarations))


class BeastClosureSubGate(models.Model):
    """Control point D — final closure cannot complete while a material
    subcontracting discrepancy stands."""
    _inherit = 'beast.procurement.closure'

    def action_close(self):
        Request = self.env.get('beast.subcontract.request')
        if Request is not None:
            for rec in self:
                award = rec.po_control_id.award_id
                contract = self.env['beast.contract.index'].search(
                    [('award_id', '=', award.id)], limit=1) \
                    if award else False
                if not contract:
                    continue
                open_breaches = Request.search(
                    [('contract_index_id', '=', contract.id),
                     ('state', '=', 'breach_review')])
                if open_breaches:
                    self.env['beast.error.code'].raise_error(
                        'THR-001',
                        reason=_('a material subcontracting discrepancy '
                                 'is unresolved on %s: %s — final '
                                 'closure cannot complete.')
                        % (contract.display_name,
                           ', '.join(open_breaches.mapped('reference'))),
                        required_action=_('Procurement decides the '
                                          'breach review (cure, '
                                          'replacement, suspension or '
                                          'termination), then close.'),
                        owner=_('Procurement'),
                        reference=rec.display_name)
        return super().action_close()
