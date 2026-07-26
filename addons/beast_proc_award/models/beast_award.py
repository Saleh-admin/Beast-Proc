# -*- coding: utf-8 -*-
"""Award Recommendation & Approval — flow 9.11 (ZAWD01).

THE FINAL APPROVAL AUTHORITY STEP (client decision D9): the award-per-DoA
approval happens on the governing PR's ``awarded`` stage through
``beast.approval.matrix`` (the stage is ``is_approval=True`` + protected, so
entering it AUTO-OPENS the fronting Approvals-app request — Phase 4 wiring in
``beast_proc_approvals``). THIS record tracks the award CONTENT: the proposed
basis, the recommended vendor line set, BAFO rounds, the endorsement and —
after the DoA decision — the frozen, immutable award record.

SUB-TRANSACTION NESTED IN THE PR ENGINE WORKFLOW
------------------------------------------------
Like ``beast.tender.event`` / ``beast.sourcing.case``, the award is a
sub-transaction of the governing PR: its own lifecycle
(draft → recommended → endorsed → approved / cancelled) is a plain selection
managed by the explicit, AUDITED actions of this model; the workflow ENGINE
remains the sole state mutator of the PR itself —
``action_submit_for_approval()`` moves the PR into its ``awarded``
is_approval stage via ``beast_advance()`` and the approval decision advances
the PR (callback in ``approval_request_ext.py``).

NO AUTO-AWARD (Ticket §2 / flow 9.11 acceptance criteria)
---------------------------------------------------------
``action_propose()`` only PROPOSES: it fills the recommendation fields from
the locked ranking and shows the rule basis. A human buyer confirms
(``action_recommend``), the committee Chair endorses, the DoA approver
decides. The system never advances anything on its own.

IMMUTABILITY
------------
Once ``state == 'approved'`` the award record is frozen: ``write()`` blocks
every field change (TND-001 style: 'the award record is immutable'); the only
sanctioned exception is an administrator cancellation WITH a mandatory
reason. ``unlink()`` is blocked for every non-draft award.
"""
import logging

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)

AWARD_STATES = [
    ('draft', 'Draft'),
    ('recommended', 'Recommended'),
    ('endorsed', 'Endorsed'),
    ('approved', 'Approved'),
    ('no_award', 'No Award (Closed)'),
    ('cancelled', 'Cancelled'),
]

#: The two bases the proposal actions actually set. (best_value / bafo /
#: split / multi_vendor were declared but never assigned nor branched on —
#: retired as dead options; re-add one only together with the logic that
#: differentiates it.)
BASIS_TYPES = [
    ('highest_combined', 'Highest Combined Score'),
    ('lowest_compliant', 'Lowest Compliant'),
]

#: Chatter-technical fields the immutability guard tolerates (posting a
#: message may write the main attachment pointer — never business content).
CHATTER_FIELDS = {
    'message_main_attachment_id', 'message_follower_ids', 'message_ids',
    'activity_ids',
}


class BeastAward(models.Model):
    _name = 'beast.award'
    _description = 'BEAST PROC Award Recommendation'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(readonly=True, copy=False, index=True,
                            help="Assigned from the AWD/ sequence at creation.")
    tender_id = fields.Many2one(
        'beast.tender.event', string='Tender Event', required=True,
        ondelete='restrict', index=True, tracking=True)
    evaluation_id = fields.Many2one(
        'beast.evaluation', string='Evaluation', required=True,
        ondelete='restrict', index=True,
        help="The locked evaluation whose ranking this award consumes "
             "(Phase 7 interface contract).")
    pr_id = fields.Many2one(
        related='tender_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    company_id = fields.Many2one(
        related='pr_id.company_id', store=True, readonly=True)
    state = fields.Selection(
        AWARD_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False,
        help="Award content lifecycle — managed by this model's explicit "
             "audited actions (sub-transaction; see class docstring). The "
             "AUTHORITY approval itself runs on the PR's 'awarded' stage "
             "through the approval matrix (D9).")
    basis_type = fields.Selection(
        BASIS_TYPES, tracking=True,
        help="The SYSTEM PROPOSES the basis via Propose (rule basis shown, "
             "never auto-awarded); the buyer confirms or changes it.")
    recommendation_note = fields.Text(
        help="Rule basis / calculation shown for the recommendation — no "
             "opaque automation (Ticket §2).")
    no_award_reason = fields.Text(
        copy=False, string='No-Award Reason',
        help="First-class NO-AWARD decision (merge plan 4.6): why no "
             "vendor is awarded — mandatory, guardian-flagged; a re-award "
             "starts a NEW award record on the same tender.")
    endorse_return_note = fields.Text(
        copy=False, string='Endorsement Return Note',
        help="The chair's correction note when RETURNING a recommendation "
             "to the buyer instead of endorsing it (merge plan 4.6).")
    non_lowest_justification = fields.Text(
        string='Non-Lowest Justification',
        help="MANDATORY (THR-001) whenever a recommended line's vendor is "
             "not the lowest normalized price among the qualified vendors "
             "(checked against the evaluation ranking's commercial scores).")
    non_lowest_applicable = fields.Boolean(
        compute='_compute_non_lowest_applicable',
        string='Non-Lowest Recommendation',
        help="True when the recommended line set does not include the best "
             "commercial (lowest normalized price) qualified vendor.")
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.ref('base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    amount_total = fields.Monetary(
        compute='_compute_amount_total', store=True,
        currency_field='currency_id', string='Awarded Amount',
        help="Sum of the awarded line amounts.")
    line_ids = fields.One2many('beast.award.line', 'award_id', string='Award Lines')
    bafo_round_ids = fields.One2many(
        'beast.bafo.round', 'award_id', string='BAFO Rounds')
    approved_at = fields.Datetime(readonly=True, copy=False)
    approved_by_ref = fields.Char(
        readonly=True, copy=False, string='Approved By (DoA)',
        help="Logins of the matrix-resolved approver(s) — filled from the "
             "PR 'awarded'-stage approval request at decision time.")
    cancel_reason = fields.Text(readonly=True, copy=False)

    def init(self):
        """One LIVE award per tender: the absolute unique(tender_id)
        constraint is replaced by a partial unique index so a RE-AWARD
        (merge plan 4.6) can follow a no-award/cancellation — the closed
        record stays as evidence."""
        self.env.cr.execute(
            "ALTER TABLE beast_award DROP CONSTRAINT IF EXISTS "
            "beast_award_tender_uniq")
        self.env.cr.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS "
            "beast_award_live_tender_uniq ON beast_award (tender_id) "
            "WHERE state NOT IN ('no_award', 'cancelled')")

    # ------------------------------------------------------------------
    # ORM
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.award') or '/'
        return super().create(vals_list)

    def write(self, vals):
        """Immutability guard (flow 9.11 AC: 'Award record is immutable').

        Once approved, EVERY field change is blocked. The ONLY exception:
        an administrator cancellation with a mandatory reason (state →
        cancelled), performed through ``action_cancel`` (context-flagged).
        Chatter-technical fields are tolerated (never business content).
        """
        if self.env.context.get('beast_award_lock'):
            # internal sanctioned path (_lock_approved / action_cancel)
            return super().write(vals)
        if 'state' in vals:
            # The DoA authority runs on the PR's 'awarded' stage; the award
            # status only ever moves through the audited award actions.
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('the award status is controlled by the audited '
                         'award actions and the DoA approval — it can '
                         'never be written directly.'),
                required_action=_('Use Propose / Recommend / Endorse / '
                                  'Submit for DoA Approval / Cancel.'))
        for rec in self:
            if rec.state != 'approved':
                continue
            if not (set(vals) - CHATTER_FIELDS):
                continue
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('the award record is immutable — award %s is '
                         'approved and frozen (vendors, basis, scores, '
                         'values, reasons and approvals are preserved).')
                       % rec.reference,
                required_action=_('An administrator may cancel the award '
                                  'with a mandatory reason; any new award '
                                  'requires a new recommendation cycle.'),
                owner=_('System Administrator'),
                reference=rec.reference)
        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the award record is immutable — award %s is '
                             '%s and can never be deleted.')
                           % (rec.reference, rec.state),
                    required_action=_('Cancel the award (administrator, '
                                      'mandatory reason) — the record and '
                                      'its audit trail are preserved.'),
                    owner=_('System Administrator'),
                    reference=rec.reference)
        return super().unlink()

    # ------------------------------------------------------------------
    # Computes
    # ------------------------------------------------------------------
    @api.depends('line_ids.amount')
    def _compute_amount_total(self):
        for rec in self:
            rec.amount_total = sum(rec.line_ids.mapped('amount'))

    @api.depends('line_ids.invitation_id', 'evaluation_id',
                 'non_lowest_justification')
    def _compute_non_lowest_applicable(self):
        for rec in self:
            try:
                rec.non_lowest_applicable = bool(rec._non_lowest_lines())
            except Exception:  # ranking not built yet — nothing to flag
                rec.non_lowest_applicable = False

    def _non_lowest_lines(self):
        """The award lines whose invitation is NOT among the lowest
        normalized price (= best commercial score) qualified vendors —
        precisely the THR-001 justification trigger.

        Evaluation-side reads run sudo (here and in the guards/actions
        below): the buyer consumes the LOCKED evaluation strictly through
        the §6 interface contract inside audited award actions — the
        evaluation ACLs stay scoped to the evaluation roles."""
        self.ensure_one()
        evaluation = self.evaluation_id.sudo()
        qualified = evaluation.qualified_invitation_ids
        ranking = evaluation.ranking_line_ids.filtered(
            lambda r: r.invitation_id in qualified)
        if not ranking:
            return self.env['beast.award.line']
        best = max(ranking.mapped(lambda r: r.commercial_score or 0.0))
        top_invitations = ranking.filtered(
            lambda r: (r.commercial_score or 0.0) >= best - 1e-6
        ).mapped('invitation_id')
        return self.line_ids.filtered(
            lambda l: l.invitation_id not in top_invitations)

    # ------------------------------------------------------------------
    # Guards
    # ------------------------------------------------------------------
    def _assert_group(self, group_xmlid, what, owner, param_key=None):
        # config-first: the authorised group(s) are resolved from config
        # (per-action / per-role override), defaulting to the shipped group.
        if self._beast_user_in_authority(group_xmlid, param_key):
            return
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('%s requires the %s role.') % (what, owner),
            required_action=_('Route the action to the %s.') % owner,
            owner=owner,
            reference=self.reference if len(self) == 1 else None)

    def _assert_state(self, expected, what):
        for rec in self:
            if rec.state not in expected:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('%s requires state %s (current state: %s).')
                           % (what, ' / '.join(expected), rec.state),
                    required_action=_('Follow the award lifecycle: propose '
                                      '→ recommend → endorse → submit for '
                                      'DoA approval.'),
                    reference=rec.reference)

    def _assert_evaluation_ready(self):
        """APR-001 unless the evaluation is LOCKED and its committee is
        CLOSED (flow 9.11 entry criteria: evaluation & committee closure)."""
        for rec in self:
            evaluation = rec.evaluation_id.sudo()
            committee = evaluation.committee_id
            blockers = []
            if evaluation.state != 'locked':
                blockers.append(
                    _('evaluation %s is "%s" (must be Locked)')
                    % (evaluation.display_name, evaluation.state))
            if not committee:
                blockers.append(_('the evaluation has no committee'))
            elif committee.state != 'closed':
                blockers.append(
                    _('committee %s is "%s" (must be Closed — Chair '
                      'endorsement of the closure pack)')
                    % (committee.display_name, committee.state))
            # The tender-engagement RULING VOTE is binding: the highest-weight
            # approving committee's head decides. A rejected engagement cannot
            # proceed to award (the ruling vote is not decorative).
            if evaluation.engagement_verdict == 'rejected':
                blockers.append(
                    _('the ruling committee %s REJECTED the engagement '
                      '(binding verdict)')
                    % (evaluation.ruling_committee_id.display_name or '-'))
            if blockers:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Award readiness incomplete: %s.')
                           % '; '.join(blockers),
                    required_action=_('Complete and lock the evaluation and '
                                      'close the committee (flow 9.10) '
                                      'before the award step.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.reference)

    # ------------------------------------------------------------------
    # Step 2 — the system PROPOSES the basis. It NEVER auto-awards.
    # ------------------------------------------------------------------
    def action_propose(self):
        """Fill the recommendation fields from the locked ranking (rank 1 by
        combined score, 100%%, basis shown). Creates DRAFT content only —
        never advances anything; the buyer confirms via Recommend."""
        self._assert_group('beast_proc_core.group_role_buyer',
                           _('Proposing an award basis'),
                           _('Procurement Buyer'))
        for rec in self:
            rec._assert_state(('draft',), _('Proposing'))
            rec._assert_evaluation_ready()
            ranking = rec.evaluation_id.sudo().ranking_line_ids.sorted(
                key=lambda r: (r.rank or 999999, -(r.combined_score or 0.0)))
            if not ranking:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the locked evaluation has no ranking lines — '
                             'there is nothing to propose from.'),
                    required_action=_('Complete the combined ranking '
                                      '(flow 9.9) before the award step.'),
                    owner=_('Commercial Evaluator'),
                    reference=rec.reference)
            top = ranking[:1]
            ties = ranking.filtered(
                lambda r: r.rank == top.rank and r.id != top.id)
            rec.line_ids.unlink()
            rec.write({
                'basis_type': 'highest_combined',
                'line_ids': [(0, 0, {
                    'invitation_id': top.invitation_id.id,
                    'ranking_line_id': top.id,
                    'allocation_pct': 100.0,
                })],
                'recommendation_note': _(
                    'SYSTEM PROPOSAL (never auto-awarded — a human confirms): '
                    'rank %s by combined score. Vendor: %s. Combined %.2f '
                    '(technical %.2f / commercial %.2f). Calculation basis: '
                    '%s.%s')
                % (top.rank,
                   top.invitation_id.vendor_profile_id.partner_id.display_name,
                   top.combined_score or 0.0, top.technical_score or 0.0,
                   top.commercial_score or 0.0,
                   top.calculation_basis or _('see evaluation record'),
                   ties and _(' TIE DETECTED with %s other vendor(s) at the '
                              'same rank — consider a BAFO round.')
                        % len(ties) or ''),
            })
            rec.beast_audit(
                'AWD-PROPOSE',
                new_value='highest_combined',
                reason=_('System proposed rank-1 basis from locked '
                         'evaluation %s (proposal only — no award).')
                       % rec.evaluation_id.display_name)
        return True

    # ------------------------------------------------------------------
    # Step 3/4/5 — buyer confirms the recommendation (blocking validations)
    # ------------------------------------------------------------------
    def action_recommend(self):
        self._assert_group('beast_proc_core.group_role_buyer',
                           _('Recommending an award'), _('Procurement Buyer'))
        Error = self.env['beast.error.code']
        for rec in self:
            rec._assert_state(('draft',), _('Recommending'))
            rec._assert_evaluation_ready()
            # lines non-empty
            if not rec.line_ids:
                Error.raise_error(
                    'THR-001',
                    reason=_('the award has no lines — at least one awarded '
                             'vendor line is required.'),
                    required_action=_('Use Propose (or add lines manually), '
                                      'then recommend.'),
                    reference=rec.reference)
            # split allocations must total 100% (flow 9.11 blocking control)
            total_pct = sum(rec.line_ids.mapped('allocation_pct'))
            if abs(total_pct - 100.0) > 0.001:
                Error.raise_error(
                    'THR-001',
                    reason=_('split allocations must total 100%% — the '
                             'award lines total %s%%.') % total_pct,
                    required_action=_('Adjust the line allocation '
                                      'percentages to total exactly 100.'),
                    reference=rec.reference)
            qualified = rec.evaluation_id.sudo().qualified_invitation_ids
            for line in rec.line_ids:
                vendor = line.vendor_profile_id.partner_id.display_name
                # every awarded line must be a QUALIFIED invitation
                if line.invitation_id not in qualified:
                    Error.raise_error(
                        'QUO-001',
                        reason=_('vendor %s is not in the evaluation\'s '
                                 'qualified vendor set — only qualified '
                                 'bids can be awarded.') % vendor,
                        required_action=_('Remove the line or complete the '
                                          'vendor\'s qualification through '
                                          'the evaluation flow.'),
                        reference=rec.reference)
                # the vendor must STILL pass the invitation gate
                # (restriction may have changed since the tender)
                line.vendor_profile_id.assert_invitable(
                    reference=rec.reference)
            # budget must still validate for the PR (BUD-001) — the SAME
            # Budget Validation Engine used at the budget stage and before
            # PO confirmation, at its 'award' checkpoint
            if 'beast.budget.validation' in self.env:
                self.env['beast.budget.validation'].assert_valid(
                    rec.pr_id, checkpoint='award')
            # the FINANCIAL SIGNATURE must still validate too (corrective
            # handoff §3.4: enforcement at EVERY control point, not just
            # PR submit) — same canonical resolver, 'award' checkpoint
            if 'beast.fd.rule' in self.env:
                self.env['beast.fd.rule'].assert_signature(
                    rec.pr_id.line_ids, 'award',
                    company=rec.pr_id.company_id,
                    reference=rec.reference)
            reservation = self.env['beast.budget.reservation'].search([
                ('model_name', '=', 'beast.proc.request'),
                ('res_id', '=', rec.pr_id.id),
                ('state', 'in', ('cleared', 'consumed')),
            ], limit=1)
            # non-lowest recommendation requires a mandatory justification
            non_lowest = rec._non_lowest_lines()
            if non_lowest and not (rec.non_lowest_justification or '').strip():
                Error.raise_error(
                    'THR-001',
                    reason=_('the recommendation is not the lowest '
                             'normalized price among qualified vendors '
                             '(%s) — a non-lowest justification is '
                             'MANDATORY.')
                           % ', '.join(non_lowest.mapped(
                               'vendor_profile_id.partner_id.display_name')),
                    required_action=_('Record the exceptional-award '
                                      'justification (side-by-side basis) '
                                      'on the award, then recommend again.'),
                    reference=rec.reference)
            # merge plan 4.6: open blocking follow-up tasks (committee
            # conditions / returns) must be discharged BEFORE the buyer
            # confirms a recommendation
            committee = rec.evaluation_id.sudo().committee_id
            open_blockers = self.env['beast.task'].sudo().search([
                ('model_name', '=', 'beast.committee'),
                ('res_id', '=', committee.id if committee else 0),
                ('status', 'in', ('open', 'in_progress', 'overdue')),
                ('evidence_required', '=', True),
            ])
            if open_blockers:
                Error.raise_error(
                    'THR-001',
                    reason=_('%d open committee condition/return task(s) '
                             'block the recommendation: %s.')
                           % (len(open_blockers),
                              ', '.join(open_blockers.mapped('name'))),
                    required_action=_('Discharge each task with its '
                                      'evidence, then recommend.'),
                    owner=_('Procurement Buyer'),
                    reference=rec.reference)
            rec.with_context(beast_award_lock=True).write(
                {'state': 'recommended'})
            rec.beast_audit(
                'AWD-RECOMMEND', new_value='recommended',
                reason=_('Buyer recommendation confirmed: %s line(s), basis '
                         '%s, allocations total 100%%, budget reservation '
                         '%s.%s')
                       % (len(rec.line_ids), rec.basis_type or '-',
                          reservation.reference,
                          non_lowest and _(' Non-lowest justification '
                                           'recorded.') or ''))
        return True

    def action_propose_lowest(self):
        """Merge plan 4.6: propose per LOWEST-COMPLIANT basis — the
        qualified vendor with the best commercial (price) score. Proposal
        only; the buyer confirms via Recommend."""
        self._assert_group('beast_proc_core.group_role_buyer',
                           _('Proposing an award basis'),
                           _('Procurement Buyer'))
        for rec in self:
            rec._assert_state(('draft',), _('Proposing'))
            rec._assert_evaluation_ready()
            qualified = rec.evaluation_id.sudo().qualified_invitation_ids
            ranking = rec.evaluation_id.sudo().ranking_line_ids.filtered(
                lambda r: r.invitation_id in qualified).sorted(
                key=lambda r: -(r.commercial_score or 0.0))
            if not ranking:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('no qualified ranking line exists — there is '
                             'nothing to propose from.'),
                    required_action=_('Complete the combined ranking '
                                      'first.'),
                    owner=_('Commercial Evaluator'),
                    reference=rec.reference)
            top = ranking[:1]
            rec.line_ids.unlink()
            rec.write({
                'basis_type': 'lowest_compliant',
                'line_ids': [(0, 0, {
                    'invitation_id': top.invitation_id.id,
                    'ranking_line_id': top.id,
                    'allocation_pct': 100.0,
                })],
                'recommendation_note': _(
                    'SYSTEM PROPOSAL (lowest compliant — never '
                    'auto-awarded): best commercial score %.2f among the '
                    'QUALIFIED vendors. Vendor: %s (combined %.2f, '
                    'technical %.2f). Calculation basis: %s')
                % (top.commercial_score or 0.0,
                   top.invitation_id.vendor_profile_id.partner_id
                   .display_name,
                   top.combined_score or 0.0, top.technical_score or 0.0,
                   top.calculation_basis or _('see evaluation record')),
            })
            rec.beast_audit(
                'AWD-PROPOSE', new_value='lowest_compliant',
                reason=_('System proposed the LOWEST-COMPLIANT basis from '
                         'locked evaluation %s (proposal only — no '
                         'award).') % rec.evaluation_id.display_name)
        return True

    def action_no_award(self):
        """Merge plan 4.6: first-class NO-AWARD — the tender concludes
        without a winner, guardian-flagged, reason mandatory; a RE-AWARD
        starts a fresh award record on the same tender."""
        self._assert_group('beast_proc_core.group_role_head_procurement',
                           _('Concluding with NO AWARD'),
                           _('Head of Procurement'), param_key='award_no_award')
        for rec in self:
            rec._assert_state(('draft', 'recommended', 'endorsed'),
                              _('No-award'))
            if not (rec.no_award_reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('a NO-AWARD decision carries a mandatory '
                             'documented reason.'),
                    required_action=_('Fill "No-Award Reason", then '
                                      'conclude.'),
                    owner=_('Head of Procurement'),
                    reference=rec.reference)
            rec.with_context(beast_award_lock=True).write(
                {'state': 'no_award'})
            rec.beast_audit(
                'AWD-NO-AWARD', new_value='no_award', guardian_flag=True,
                reason=_('NO AWARD concluded by %s: %s')
                       % (self.env.user.name, rec.no_award_reason))
            self.env['beast.notification.rule'].sudo().fire(
                'AWD-NO-AWARD', rec.pr_id,
                body=_('Tender %s concluded with NO AWARD: %s')
                % (rec.tender_id.reference, rec.no_award_reason))
        return True

    def action_reaward(self):
        """Merge plan 4.6: RE-AWARD after a no-award/cancellation — a
        NEW draft award on the same tender/evaluation; the closed record
        stays untouched as evidence."""
        self.ensure_one()
        self._assert_group('beast_proc_core.group_role_buyer',
                           _('Starting a re-award'),
                           _('Procurement Buyer'))
        self._assert_state(('no_award', 'cancelled'), _('Re-awarding'))
        # the closed state must hit the DB before the partial unique index
        # evaluates the new LIVE row (Odoo 14 delays field writes)
        self.flush(['state'])
        new_award = self.create({
            'tender_id': self.tender_id.id,
            'evaluation_id': self.evaluation_id.id,
        })
        for rec in (self, new_award):
            rec.beast_audit(
                'AWD-REAWARD',
                new_value=new_award.reference or str(new_award.id),
                reason=_('Re-award started by %s: %s -> %s.')
                       % (self.env.user.name, self.reference or self.id,
                          new_award.reference or new_award.id))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Re-Award'),
            'res_model': 'beast.award',
            'res_id': new_award.id,
            'view_mode': 'form',
        }

    def action_endorse_return(self):
        """Merge plan 4.6: the chair RETURNS the recommendation to the
        buyer with a correction note instead of endorsing."""
        self._assert_group('beast_proc_core.group_role_committee_chair',
                           _('Returning an award recommendation'),
                           _('Committee Chairperson'))
        for rec in self:
            rec._assert_state(('recommended',), _('Returning'))
            if not (rec.endorse_return_note or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('the endorsement return carries a mandatory '
                             'correction note for the buyer.'),
                    required_action=_('Fill "Endorsement Return Note", '
                                      'then return.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.reference)
            rec.with_context(beast_award_lock=True).write(
                {'state': 'draft'})
            rec.beast_audit(
                'AWD-ENDORSE-RETURN', new_value='draft',
                reason=_('Recommendation RETURNED to the buyer by %s: %s')
                       % (self.env.user.name, rec.endorse_return_note))
        return True

    # ------------------------------------------------------------------
    # Step 6 — Chair endorsement
    # ------------------------------------------------------------------
    def _assert_requester_not_actor(self, what):
        """SoD (V2608 §358 / policy §478): the PR requester can never
        endorse or submit the award for their own PR. ON by default;
        disabled via an inactive SOD-REQ-APPROVE rule."""
        self.ensure_one()
        requester = self.pr_id.requester_id
        if requester and self.env.user == requester and not self.env.su:
            sod = self.env['beast.sod.rule'].sudo().with_context(
                active_test=False).search(
                [('code', '=', 'SOD-REQ-APPROVE')], limit=1)
            if (not sod) or sod.active:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('%s is barred for the PR requester (%s) — the '
                             'requester cannot influence the award (SoD).')
                           % (what, requester.name),
                    required_action=_('Route the action to an independent '
                                      'authorized user.'),
                    owner=_('Head of Procurement'), reference=self.reference)

    def action_endorse(self):
        """Committee Chair only — the chair of ``evaluation.committee_id``.

        The Chair role group is always required; and when the lead committee
        has a chair (its member row with ``role == 'chair'``, or an active
        delegate) the acting user must BE that chair. Chair identity is
        resolved through the committee's own ``_chair_user_ids`` helper so
        the award and the committee never disagree on who the chair is.
        """
        self._assert_group('beast_proc_core.group_role_committee_chair',
                           _('Endorsing an award recommendation'),
                           _('Committee Chairperson'))
        for rec in self:
            rec._assert_state(('recommended',), _('Endorsing'))
            rec._assert_requester_not_actor(_('Endorsing the award'))
            committee = rec.evaluation_id.sudo().committee_id
            chair_users = (committee._chair_user_ids() if committee
                           else self.env['res.users'])
            if (chair_users and self.env.user not in chair_users
                    and not self.env.user.has_group(
                        'beast_proc_core.group_beast_admin')):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('only the chair of committee %s (%s) may '
                             'endorse this award recommendation.')
                           % (committee.display_name,
                              ', '.join(chair_users.mapped('name'))),
                    required_action=_('Route the endorsement to the '
                                      'committee chairperson.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.reference)
            rec.with_context(beast_award_lock=True).write(
                {'state': 'endorsed'})
            rec.beast_audit(
                'AWD-ENDORSE', new_value='endorsed',
                reason=_('Endorsed by the Committee Chair (%s).')
                       % self.env.user.name)
        return True

    # ------------------------------------------------------------------
    # Step 7 — DoA approval: THE final authority step (D9). The PR enters
    # its 'awarded' is_approval stage, which AUTO-OPENS the matrix request.
    # ------------------------------------------------------------------
    def action_submit_for_approval(self):
        for rec in self:
            rec._assert_state(('endorsed',), _('Submitting for DoA approval'))
            rec._assert_requester_not_actor(_('Submitting the award for approval'))
            pr = rec.pr_id
            instance = pr.beast_instance_id
            if not instance or instance.status != 'running' \
                    or instance.current_stage_id.code != 'evaluation':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('PR %s is not at its Evaluation stage (current: '
                             '%s) — the award submission moves the PR into '
                             'the Awarded approval stage.')
                           % (pr.reference,
                              instance and instance.current_stage_id.code
                              or _('no running workflow')),
                    required_action=_('Bring the PR to the Evaluation stage '
                                      'before submitting the award.'),
                    reference=rec.reference)
            # Entering 'awarded' (is_approval=True, protected) auto-opens
            # the matrix-resolved Approvals request — nothing else to do:
            # the approval decision advances the PR and locks this award.
            pr.beast_advance(
                reason=_('Award recommendation endorsed — DoA approval '
                         '(award %s)') % rec.reference)
            rec.beast_audit(
                'AWD-SUBMIT',
                reason=_('Submitted for DoA approval: PR %s entered the '
                         'Awarded approval stage; the approval matrix '
                         'resolved the authority (final authority step, '
                         'D9).') % pr.reference)
        return True

    def _lock_approved(self, request):
        """Called by the PR 'awarded'-stage approval callback
        (``approval_request_ext``): freeze the award record — vendors,
        basis, scores, values, reasons and approvals (flow 9.11 step 8)."""
        self.ensure_one()
        approvers = request.approver_ids.filtered(
            lambda a: a.status == 'approved').mapped('user_id.login')
        self.with_context(beast_award_lock=True).write({
            'state': 'approved',
            'approved_at': fields.Datetime.now(),
            'approved_by_ref': ', '.join(approvers),
        })
        # Sanctioned Phase-8 hook on the tender (system action driven by the
        # DoA decision — sudo: the approver need not hold the tender role).
        self.tender_id.sudo().action_mark_awarded()
        # engine-managed reservation lifecycle: re-size to the awarded amount
        if 'beast.budget.validation' in self.env:
            self.env['beast.budget.validation'].adjust_after_award(
                self.pr_id, self.amount_total)
        self.beast_audit(
            'AWD-APPROVED', new_value='approved',
            guardian_flag=bool(self.non_lowest_applicable),
            reason=_('Award approved per DoA through approval request %s '
                     '(approvers: %s). The award record is now immutable.')
                   % (request.display_name, ', '.join(approvers)),
            evidence_ref=request.display_name)
        self.env['beast.notification.rule'].sudo().fire(
            'AWD-APPROVED', self.pr_id,
            body=_('Award %s approved per DoA — the award record is now '
                   'immutable.') % self.reference)
        if self.non_lowest_applicable:
            self.env['beast.notification.rule'].sudo().fire(
                'AWD-NON-LOWEST', self.pr_id,
                body=_('EXCEPTION: award %s includes a non-lowest vendor '
                       'selection — justification: %s') % (
                    self.reference, self.non_lowest_justification or ''))
        return True

    # ------------------------------------------------------------------
    # BAFO (step 5) — original offers preserved; the round is tracked here,
    # the RESUBMISSION itself is a new sealed submission on the tender.
    # ------------------------------------------------------------------
    def action_open_bafo(self):
        """Open a BAFO round for the currently recommended (tied) vendors.
        Original bids stay sealed and preserved — the vendors' best-and-final
        resubmission happens as a NEW sealed submission on the tender
        (flow 9.7 machinery); this record tracks the round and its outcome."""
        self._assert_group('beast_proc_core.group_role_buyer',
                           _('Opening a BAFO round'), _('Procurement Buyer'))
        rounds = self.env['beast.bafo.round']
        for rec in self:
            rec._assert_state(('draft', 'recommended'),
                              _('Opening a BAFO round'))
            bafo = rounds.create({
                'award_id': rec.id,
                'invitation_ids': [(6, 0, rec.line_ids.mapped(
                    'invitation_id').ids)],
                'state': 'open',
            })
            rounds |= bafo
            rec.beast_audit(
                'AWD-BAFO',
                reason=_('BAFO round %s opened for %s vendor(s). Original '
                         'offers preserved (sealed); resubmissions arrive '
                         'as new sealed tender submissions.')
                       % (bafo.id, len(bafo.invitation_ids)))
        if len(rounds) == 1:
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'beast.bafo.round',
                'res_id': rounds.id,
                'view_mode': 'form',
                'target': 'new',
            }
        return True

    # ------------------------------------------------------------------
    # Administrator cancellation — the ONLY post-approval exception
    # ------------------------------------------------------------------
    def action_cancel(self, reason=None):
        # config-first: defaults to System Administrator, overridable via
        # 'beast_authority.award_cancel' (the only post-approval exception).
        if not self._beast_user_in_authority(
                'beast_proc_core.group_beast_admin',
                param_key='award_cancel'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('cancelling an award requires the System '
                         'Administrator role.'),
                required_action=_('Route the cancellation to an '
                                  'administrator.'),
                owner=_('System Administrator'))
        for rec in self:
            text = (reason or rec.cancel_reason or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a documented reason is mandatory for every '
                             'award cancellation.'),
                    required_action=_('Record the cancellation reason, '
                                      'then cancel.'),
                    reference=rec.reference)
            was_approved = rec.state == 'approved'
            rec.with_context(beast_award_lock=True).write({
                'state': 'cancelled', 'cancel_reason': text})
            rec.beast_audit(
                'AWD-CANCEL', old_value='approved' if was_approved else False,
                new_value='cancelled', reason=text, guardian_flag=True)
        return True


class BeastAwardLine(models.Model):
    _name = 'beast.award.line'
    _description = 'BEAST PROC Award Line'
    _inherit = ['beast.frozen.child.mixin']
    _order = 'award_id, id'
    _frozen_parent_field = 'award_id'

    award_id = fields.Many2one(
        'beast.award', required=True, ondelete='cascade', index=True)
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', string='Vendor Invitation', required=True,
        ondelete='restrict',
        help="Must be one of the evaluation's QUALIFIED invitations "
             "(QUO-001 at recommendation).")
    vendor_profile_id = fields.Many2one(
        related='invitation_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    # one-page flow item 11: the vendor snapshot travels with the vendor
    vendor_qualification = fields.Selection(
        related='vendor_profile_id.qualification_status', readonly=True,
        string='Qualification')
    vendor_restriction = fields.Selection(
        related='vendor_profile_id.restriction', readonly=True,
        string='Restriction')
    vendor_rolling_score = fields.Float(
        related='vendor_profile_id.rolling_score', readonly=True,
        string='Vendor Score')
    ranking_line_id = fields.Many2one(
        'beast.ranking.line', string='Ranking Line',
        help="The combined-ranking line backing this award line (basis "
             "visibility — no opaque automation).")
    rank = fields.Integer(related='ranking_line_id.rank', readonly=True)
    technical_score = fields.Float(
        related='ranking_line_id.technical_score', readonly=True)
    commercial_score = fields.Float(
        related='ranking_line_id.commercial_score', readonly=True)
    combined_score = fields.Float(
        related='ranking_line_id.combined_score', readonly=True)
    allocation_pct = fields.Float(
        string='Allocation %', default=100.0,
        help="Split award: the allocations of all lines must total exactly "
             "100%% (THR-001).")
    amount = fields.Monetary(
        currency_field='currency_id',
        help="Awarded value of this line (SAR).")
    currency_id = fields.Many2one(
        related='award_id.currency_id', store=True, readonly=True)
    scope_note = fields.Char(
        help="Which lots / items this vendor is awarded (split awards).")
    awarded_parent_line_ids = fields.Many2many(
        'beast.rfp.parent.line', string='Awarded Requirement Lines',
        help="SPLIT awards (§11.6): the sealed RFP parents THIS vendor "
             "package is awarded — its PO generates only from sub-items "
             "under these parents. Empty = the vendor's whole package "
             "(single-vendor award).")

    def _frozen_parent_assert(self, awards):
        if self.env.context.get('beast_award_lock'):
            return
        for award in awards:
            if award.state == 'approved':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the award record is immutable — the lines of '
                             'approved award %s are frozen.')
                           % award.reference,
                    required_action=_('An administrator may cancel the '
                                      'award; a new award requires a new '
                                      'recommendation cycle.'),
                    reference=award.reference)


class BeastBafoRound(models.Model):
    _name = 'beast.bafo.round'
    _description = 'BEAST PROC BAFO Round'
    _order = 'id desc'

    award_id = fields.Many2one(
        'beast.award', required=True, ondelete='cascade', index=True)
    invitation_ids = fields.Many2many(
        'beast.vendor.invitation', string='Invited Vendors (tied)',
        help="The tied vendors invited to submit their best and final "
             "offer. Their ORIGINAL offers stay sealed and preserved; the "
             "BAFO resubmission itself is a NEW sealed submission on the "
             "tender (flow 9.7 sealing machinery) — this record tracks the "
             "round and its outcome only.")
    deadline = fields.Datetime(
        help="BAFO resubmission deadline (BEAST server clock).")
    state = fields.Selection([
        ('open', 'Open'),
        ('closed', 'Closed'),
    ], default='open', required=True)
    note = fields.Text(
        string='Outcome Note',
        help="Documented outcome of the round (who improved, the resulting "
             "sealed submission references, the basis for the final "
             "recommendation).")

    def action_close_bafo(self):
        for rec in self:
            if rec.state != 'open':
                continue
            rec.write({'state': 'closed'})
            rec.award_id.beast_audit(
                'AWD-BAFO', new_value='closed',
                reason=_('BAFO round %s closed. Outcome: %s')
                       % (rec.id, rec.note or _('(no outcome note)')))
        return True
