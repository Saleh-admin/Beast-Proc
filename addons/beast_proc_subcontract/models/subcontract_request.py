# -*- coding: utf-8 -*-
"""R9.1 — the Subcontracting Request (Procurement Policy; policy
constants M-SUB: 30%/50% cumulative thresholds, frozen in
docs/POLICY_CONSTANTS_FROZEN_2026-07.md).

One record per Primary Vendor + governing contract + subcontractor.
The CUMULATIVE approved-plus-requested percentage of the governing
contract value (ex-VAT) resolves the authority — never the single
request in isolation, so splitting a subcontract can never evade a
threshold. Decision-time calculation inputs freeze on the record.
Second-tier subcontracting is prohibited with no normal override.
"""
from odoo import api, fields, models, _

SUB_STATES = [
    ('draft', 'Draft'),
    ('submitted', 'Submitted'),
    ('pending_approval', 'Pending Approval'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
    ('revoked', 'Revoked'),
    ('completed', 'Completed'),
    ('breach_review', 'Breach Review'),
]

#: config-first policy thresholds (percent of governing contract value)
PARAM_HOP_LIMIT = 'beast_subcontract.threshold_hop'            # 30
PARAM_COMMITTEE_LIMIT = 'beast_subcontract.threshold_committee'  # 50


class BeastSubcontractRequest(models.Model):
    _name = 'beast.subcontract.request'
    _description = 'BEAST PROC Subcontracting Request'
    _inherit = ['mail.thread', 'beast.authority.mixin']
    _order = 'id desc'

    reference = fields.Char(
        readonly=True, copy=False, index=True,
        default=lambda self: self.env['ir.sequence'].next_by_code(
            'beast.subcontract.request') or _('New'))
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    contract_index_id = fields.Many2one(
        'beast.contract.index', string='Governing Contract',
        required=True, ondelete='restrict', index=True)
    primary_vendor_id = fields.Many2one(
        'beast.vendor.profile', string='Primary Vendor', required=True,
        ondelete='restrict', index=True)
    subcontractor_id = fields.Many2one(
        'beast.vendor.profile', string='Subcontractor', required=True,
        ondelete='restrict', index=True)
    source = fields.Selection([
        ('tender_declaration', 'Tender Declaration'),
        ('post_award', 'Post-award Request'),
        ('amendment', 'Amendment'),
        ('delivery_discovery', 'Delivery Discovery'),
    ], default='post_award', required=True)

    scope_description = fields.Text(required=True)
    subcontract_value = fields.Monetary(
        required=True, currency_field='currency_id',
        help="Agreed subcontract value, ex-VAT.")
    governing_contract_value = fields.Monetary(
        currency_field='currency_id', readonly=True,
        help="Frozen at submission from the governing contract — the "
             "percentage denominator (ex-VAT).")
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.ref(
            'base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    date_from = fields.Date()
    date_to = fields.Date()

    # compliance (declaration content — evidence completeness gates
    # submission)
    justification = fields.Text(
        required=True,
        help="Why the Primary Vendor will not perform this scope "
             "directly.")
    saudi_registered = fields.Boolean(
        help="Saudi-registered subcontractor (policy preference).")
    local_outreach_evidence = fields.Text(
        help="MANDATORY for a non-Saudi subcontractor: evidence of "
             "genuine local market outreach.")
    saudization_ratio = fields.Float()
    no_second_tier_declared = fields.Boolean(
        help="The subcontractor declares it will NOT subcontract "
             "again — second-tier subcontracting is prohibited.")
    accountability_acknowledged = fields.Boolean(
        help="The Primary Vendor acknowledges it remains accountable "
             "for subcontractor performance, compliance, quality and "
             "conduct.")

    # governance
    state = fields.Selection(
        SUB_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False)
    requested_pct = fields.Float(
        readonly=True, copy=False,
        help="THIS request's share of the governing contract value, "
             "frozen at submission.")
    cumulative_pct = fields.Float(
        readonly=True, copy=False,
        help="Cumulative approved + this request, frozen at "
             "submission — the figure the authority routing judged.")
    required_authority = fields.Selection([
        ('head_procurement', 'Head of Procurement'),
        ('procurement_committee', 'Procurement Committee'),
        ('executive_exception', 'Executive Procurement Committee '
                                '(policy exception)'),
    ], readonly=True, copy=False, tracking=True)
    decided_by_id = fields.Many2one('res.users', readonly=True,
                                    copy=False)
    decided_at = fields.Datetime(readonly=True, copy=False)
    decision_reason = fields.Text(readonly=True, copy=False)
    conditions = fields.Text(
        help="Approval conditions — unsatisfied conditions surface as "
             "blocking work items downstream.")
    actual_use_status = fields.Selection([
        ('pending', 'Pending confirmation'),
        ('used', 'Approved subcontractor used'),
        ('not_used', 'No subcontractor used'),
        ('discrepancy', 'Discrepancy observed'),
    ], default='pending', copy=False, tracking=True)

    # ------------------------------------------------------------------
    def _audit(self, action_code, **kw):
        for rec in self:
            self.env['beast.audit.event'].log(
                rec._name, rec.id, action_code, **kw)

    def _thresholds(self):
        icp = self.env['ir.config_parameter'].sudo()
        return (float(icp.get_param(PARAM_HOP_LIMIT, '30')),
                float(icp.get_param(PARAM_COMMITTEE_LIMIT, '50')))

    def _cumulative_pct(self):
        """Approved (and active) subcontracting on the SAME governing
        contract plus this request — the anti-evasion figure. A revoked,
        rejected or completed request stops counting."""
        self.ensure_one()
        counting = self.search([
            ('contract_index_id', '=', self.contract_index_id.id),
            ('state', 'in', ('approved', 'breach_review')),
            ('id', '!=', self.id)])
        base = self.governing_contract_value \
            or self._contract_value() or 0.0
        if base <= 0:
            self.env['beast.error.code'].raise_error(
                'THR-001',
                reason=_('the governing contract value of %s is zero/'
                         'unset — a percentage cannot be judged against '
                         'an empty denominator.')
                % self.contract_index_id.display_name,
                required_action=_('Record the contract value first.'),
                owner=_('Legal / Contract Manager'),
                reference=self.reference)
        total = sum(counting.mapped('subcontract_value')) \
            + self.subcontract_value
        return total / base * 100.0

    def _contract_value(self):
        self.ensure_one()
        contract = self.contract_index_id
        for field in ('contract_value', 'value', 'amount_total',
                      'ceiling_amount'):
            if field in contract._fields and contract[field]:
                return contract[field]
        return 0.0

    def _resolve_authority(self, pct):
        hop_limit, committee_limit = self._thresholds()
        if pct <= hop_limit:
            return 'head_procurement'
        if pct <= committee_limit:
            return 'procurement_committee'
        return 'executive_exception'

    AUTHORITY_GROUPS = {
        'head_procurement':
            'beast_proc_core.group_role_head_procurement',
        'procurement_committee':
            'beast_proc_core.group_role_procurement_committee',
        'executive_exception':
            'beast_proc_core.group_role_executive_procurement_committee',
    }

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                rec._policy_error(_('Only drafts submit.'))
            rec._assert_declaration_complete()
            rec._assert_no_second_tier()
            rec._assert_subcontractor_clean()
            rec.governing_contract_value = rec._contract_value()
            pct = rec._cumulative_pct()
            authority = rec._resolve_authority(pct)
            rec.write({
                'state': 'pending_approval',
                'requested_pct': rec.subcontract_value
                / rec.governing_contract_value * 100.0,
                'cumulative_pct': pct,
                'required_authority': authority,
            })
            rec._audit(
                'SUB-SUBMIT', new_value=authority,
                reason=_('Subcontracting request %s submitted: %s → %s '
                         'for "%s" (%.2f%% of contract; cumulative '
                         '%.2f%%) — authority: %s. Calculation inputs '
                         'frozen at submission.')
                % (rec.reference,
                   rec.primary_vendor_id.partner_id.name,
                   rec.subcontractor_id.partner_id.name,
                   (rec.scope_description or '')[:60], rec.requested_pct,
                   pct, authority))
            if authority == 'executive_exception':
                Exc = self.env.get('beast.exception.register')
                if Exc is not None:
                    Exc.log_exception(
                        'threshold_exception', rec._name, rec.id,
                        _('Cumulative subcontracting %.2f%% exceeds the '
                          'policy limit of %.0f%% on %s — normal '
                          'approval is blocked; an Executive '
                          'Procurement Committee exception is required.')
                        % (pct, rec._thresholds()[1],
                           rec.contract_index_id.display_name),
                        severity='high')
        return True

    def action_approve(self, reason=None):
        for rec in self:
            if rec.state != 'pending_approval':
                rec._policy_error(
                    _('Only pending requests are decided.'))
            group = self.AUTHORITY_GROUPS[rec.required_authority]
            if not rec._beast_user_in_authority(
                    group, param_key='subcontract.%s'
                    % rec.required_authority):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('deciding this subcontracting request '
                             '(cumulative %.2f%%) requires: %s.')
                    % (rec.cumulative_pct,
                       dict(rec._fields['required_authority'].selection)
                       [rec.required_authority]),
                    required_action=_('Route the decision to the '
                                      'resolved authority.'),
                    owner=dict(rec._fields['required_authority']
                               .selection)[rec.required_authority],
                    reference=rec.reference)
            rec.write({'state': 'approved',
                       'decided_by_id': self.env.uid,
                       'decided_at': fields.Datetime.now(),
                       'decision_reason': reason or False})
            rec._audit(
                'SUB-APPROVE', new_value='approved',
                reason=_('Subcontracting approved by %s (%s authority; '
                         'cumulative %.2f%%). %s')
                % (self.env.user.name, rec.required_authority,
                   rec.cumulative_pct, reason or ''))
        return True

    def action_reject(self, reason=None):
        for rec in self:
            if rec.state != 'pending_approval':
                rec._policy_error(
                    _('Only pending requests are decided.'))
            rec.write({'state': 'rejected',
                       'decided_by_id': self.env.uid,
                       'decided_at': fields.Datetime.now(),
                       'decision_reason': reason or False})
            rec._audit('SUB-REJECT', new_value='rejected',
                       reason=reason or _('Rejected.'))
        return True

    def action_revoke(self, reason=None):
        for rec in self:
            if rec.state not in ('approved', 'breach_review'):
                rec._policy_error(
                    _('Only approved requests are revoked.'))
            rec.write({'state': 'revoked'})
            rec._audit('SUB-REVOKE', new_value='revoked',
                       guardian_flag=True,
                       reason=reason or _('Approval revoked.'))
        return True

    def write(self, vals):
        # decisions are immutable: post-decision content edits are a new
        # request (supersession), never a silent change
        content = {'subcontract_value', 'scope_description',
                   'subcontractor_id', 'primary_vendor_id',
                   'contract_index_id'}
        for rec in self:
            if rec.state not in ('draft',) and content & set(vals):
                rec._policy_error(
                    _('A %s request is immutable — amendments create a '
                      'new request that supersedes this one (the '
                      'cumulative judgement then re-runs).')
                    % rec.state)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Policy guards
    # ------------------------------------------------------------------
    def _policy_error(self, reason):
        self.ensure_one()
        self.env['beast.error.code'].raise_error(
            'APR-001', reason=reason,
            required_action=_('Follow the subcontracting lifecycle.'),
            owner=_('Procurement'), reference=self.reference)

    def _assert_declaration_complete(self):
        self.ensure_one()
        problems = []
        if not self.no_second_tier_declared:
            problems.append(_('the no-second-tier declaration'))
        if not self.accountability_acknowledged:
            problems.append(_("the Primary Vendor's accountability "
                              'acknowledgement'))
        if not self.saudi_registered \
                and not (self.local_outreach_evidence or '').strip():
            problems.append(_('local market outreach evidence (the '
                              'subcontractor is not Saudi-registered)'))
        if problems:
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('the declaration is incomplete: %s missing.')
                % '; '.join(problems),
                required_action=_('Complete the declaration, then '
                                  'submit.'),
                owner=_('Primary Vendor / Procurement'),
                reference=self.reference)

    def _assert_no_second_tier(self):
        """Second-tier prohibition: the PRIMARY of this request must not
        itself be an approved SUBCONTRACTOR on the same governing
        contract."""
        self.ensure_one()
        second_tier = self.search([
            ('contract_index_id', '=', self.contract_index_id.id),
            ('subcontractor_id', '=', self.primary_vendor_id.id),
            ('state', 'in', ('approved', 'breach_review'))], limit=1)
        if second_tier:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('%s is itself an APPROVED SUBCONTRACTOR on %s '
                         '(request %s) — a subcontractor may not '
                         'subcontract again; second-tier subcontracting '
                         'is prohibited with no normal override.')
                % (self.primary_vendor_id.partner_id.name,
                   self.contract_index_id.display_name,
                   second_tier.reference),
                required_action=_('Only the Policy Owner changing the '
                                  'POLICY itself could permit this.'),
                owner=_('Policy Owner'),
                reference=self.reference)

    def _assert_subcontractor_clean(self):
        """Restricted/suspended subcontractors block approval."""
        self.ensure_one()
        profile = self.subcontractor_id
        try:
            profile.assert_invitable(reference=self.reference)
        except Exception:
            self.env['beast.error.code'].raise_error(
                'QUO-001',
                reason=_('subcontractor %s is not a qualified, '
                         'unrestricted vendor — restricted or '
                         'sanctioned subcontractors block approval.')
                % profile.partner_id.name,
                required_action=_('Qualify the subcontractor (or pick '
                                  'a clean one).'),
                owner=_('Vendor Qualification Officer'),
                reference=self.reference)

    # ------------------------------------------------------------------
    # Delivery-side discovery (control point D)
    # ------------------------------------------------------------------
    def flag_unauthorized_use(self, observed_partner_name, observed_by,
                              details):
        """Unauthorized subcontracting = material breach: guardian-
        flagged exception + breach review; closure blocks while it
        stands (spec §9)."""
        self.ensure_one()
        self.write({'state': 'breach_review',
                    'actual_use_status': 'discrepancy'})
        description = _(
            'UNAUTHORIZED SUBCONTRACTING on %s (%s): "%s" observed by '
            '%s — %s. Material breach: stop-work / cure / replacement / '
            'suspension / termination decisions route to Procurement.'
        ) % (self.contract_index_id.display_name,
             self.primary_vendor_id.partner_id.name,
             observed_partner_name, observed_by, details)
        Exc = self.env.get('beast.exception.register')
        if Exc is not None:
            Exc.log_exception('other', self._name, self.id, description,
                              severity='high')
        self._audit('SUB-UNAUTHORIZED', guardian_flag=True,
                    new_value=observed_partner_name, reason=description)
        return True
