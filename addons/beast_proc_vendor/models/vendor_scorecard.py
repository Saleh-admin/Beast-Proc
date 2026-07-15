# -*- coding: utf-8 -*-
"""Vendor scorecards — performance foundation (flow 9.16, ZSCO01).

Foundation only: trigger wiring (milestone/PO-closure/serious-NCR events)
lands in Phase 10; the model, controls and profile feedback are built here.

Controls:

* Weights must total 100 at submit (THR-001); no scored line without a
  documented reason (ATT-001).
* Approval requires the Vendor Performance Owner role AND a different user
  than the creator (no self-scoring — SoD ``assert_different_user``).
* Approval writes the profile rolling score (simple mean of approved
  scorecards) and audits PERF-SCORE.
* Low score is a SOFT flag (D10): below the configured threshold the profile
  classification moves to 'improvement_plan' ONLY when currently 'approved';
  the system never auto-restricts.

The ``state`` field is a plain selection by design: the scorecard is not an
engine-driven transaction (no ``beast.workflow.instance``); every transition
is still audited through the immutable trail.
"""
from odoo import api, fields, models, _
from odoo.tools import float_compare


class BeastVendorScorecard(models.Model):
    _name = 'beast.vendor.scorecard'
    _description = 'BEAST PROC Vendor Scorecard'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor Profile', required=True,
        ondelete='restrict', index=True)
    partner_id = fields.Many2one(
        related='vendor_profile_id.partner_id', string='Vendor', store=True)
    date = fields.Date(default=fields.Date.context_today, required=True)
    trigger = fields.Selection([
        ('milestone', 'Milestone'),
        ('event', 'Event Completion'),
        ('quarterly', 'Quarterly'),
        ('anniversary', 'Anniversary'),
        ('po_closure', 'PO Closure'),
        ('serious_ncr', 'Serious NCR'),
        ('manual', 'Manual'),
    ], default='manual', required=True,
        help="What launched this scorecard. Automatic trigger wiring lands in "
             "Phase 10; 'manual' covers ad-hoc reviews.")
    line_ids = fields.One2many(
        'beast.vendor.scorecard.line', 'scorecard_id', string='Criteria')
    total_score = fields.Float(
        compute='_compute_total_score', store=True, digits=(6, 2),
        help="Weighted total: sum(weight × score) / sum(weight).")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
    ], default='draft', required=True, tracking=True, index=True)
    notes = fields.Text()
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def name_get(self):
        return [(rec.id, '%s / %s' % (rec.partner_id.display_name or _('Vendor'),
                                      rec.date or '')) for rec in self]

    @api.depends('line_ids.weight', 'line_ids.score')
    def _compute_total_score(self):
        for rec in self:
            total_weight = sum(rec.line_ids.mapped('weight'))
            rec.total_score = (
                sum(line.weight * line.score for line in rec.line_ids)
                / total_weight) if total_weight else 0.0

    # ------------------------------------------------------------------
    # Controls
    # ------------------------------------------------------------------
    def _validate_scoring(self):
        for rec in self:
            total_weight = sum(rec.line_ids.mapped('weight'))
            if float_compare(total_weight, 100.0, precision_digits=2) != 0:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('Scorecard criteria weights must total 100 '
                             '(current total: %.2f).') % total_weight,
                    required_action=_('Adjust the criterion weights so they '
                                      'sum to exactly 100.'),
                    reference=rec.display_name)
            for line in rec.line_ids:
                if not (line.reason and line.reason.strip()):
                    self.env['beast.error.code'].raise_error(
                        'ATT-001',
                        reason=_('Criterion "%s" carries a score without a '
                                 'documented reason.') % line.criterion,
                        required_action=_('Record the reason (and evidence '
                                          'reference) for every scored '
                                          'criterion.'),
                        reference=rec.display_name)

    def action_submit(self):
        for rec in self:
            if rec.state != 'draft':
                continue
            rec._validate_scoring()
            rec.write({'state': 'submitted'})
            rec.beast_audit('PERF-SUBMIT', new_value='%.2f' % rec.total_score)
        return True

    def action_approve(self):
        if not self.env.user.has_group(
                'beast_proc_core.group_role_vendor_performance_owner'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Scorecard approval requires the Vendor Performance '
                         'Owner role.'),
                required_action=_('Route the scorecard to a Vendor Performance '
                                  'Owner for approval.'),
                owner=_('Vendor Performance Owner'))
        for rec in self:
            if rec.state != 'submitted':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only submitted scorecards can be approved '
                             '(current state: %s).') % rec.state,
                    required_action=_('Submit the scorecard first.'),
                    reference=rec.display_name)
            # No self-scoring approval (flow 9.16 control)
            self.env['beast.sod.rule'].assert_different_user(
                rec, rec.create_uid, 'SOD-VND', _('Scorecard approval'))
            rec._validate_scoring()
            rec.write({'state': 'approved'})
            rec.beast_audit('PERF-APPROVE', new_value='%.2f' % rec.total_score)
            rec._apply_to_profile()
        return True

    def _apply_to_profile(self):
        """Rolling score + soft low-score flag (D10) on the vendor profile.
        Scoped, audited system write (sudo: the performance owner does not
        hold profile-master write ACL)."""
        self.ensure_one()
        profile = self.vendor_profile_id.sudo()
        approved = self.sudo().search([
            ('vendor_profile_id', '=', profile.id),
            ('state', '=', 'approved'),
        ])
        rolling = (sum(approved.mapped('total_score')) / len(approved)
                   if approved else 0.0)
        profile.write({'rolling_score': rolling, 'last_scorecard_id': self.id})
        profile.beast_audit(
            'PERF-SCORE', new_value='%.2f' % rolling,
            reason=_('Approved scorecard %s (total %.2f); rolling score is the '
                     'simple mean of %d approved scorecard(s).')
                   % (self.display_name, self.total_score, len(approved)),
            evidence_ref='%s,%s' % (self._name, self.id))
        threshold = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_vendor.low_score_threshold', '60'))
        if float_compare(self.total_score, threshold, precision_digits=2) < 0:
            # D10: low score is a SOFT flag — improvement plan only when the
            # vendor is plainly 'approved'; NEVER auto-restrict/auto-suspend.
            if profile.classification == 'approved':
                profile.with_context(
                    beast_audit_reason=_(
                        'Scorecard total %.2f below configured threshold %.2f '
                        '— soft flag (D10).') % (self.total_score, threshold)
                ).write({'classification': 'improvement_plan'})
            profile.beast_audit(
                'PERF-LOW-SCORE', new_value='%.2f' % self.total_score,
                reason=_('Total below the configured low-score threshold '
                         '(%.2f). Soft flag only — restriction requires an '
                         'independent Head of Procurement decision.') % threshold,
                guardian_flag=False)
        return True


class BeastVendorScorecardLine(models.Model):
    _name = 'beast.vendor.scorecard.line'
    _description = 'BEAST PROC Vendor Scorecard Line'
    _order = 'scorecard_id, id'

    scorecard_id = fields.Many2one(
        'beast.vendor.scorecard', required=True, ondelete='cascade', index=True)
    criterion = fields.Char(required=True)
    weight = fields.Float(help="Relative weight; all weights must total 100.")
    score = fields.Float(help="0–100.")
    reason = fields.Text(
        help="Mandatory once the criterion is scored (flow 9.16 control).")
    evidence_ref = fields.Char(
        help="beast.document / record reference backing the score.")

    @api.constrains('score')
    def _check_score_range(self):
        for line in self:
            if line.score < 0 or line.score > 100:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('Criterion "%s": score %.2f is outside the 0–100 '
                             'range.') % (line.criterion, line.score),
                    required_action=_('Enter a score between 0 and 100.'))
