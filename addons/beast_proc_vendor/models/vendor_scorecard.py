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
    evaluator_id = fields.Many2one(
        'res.users', string='Assigned Evaluator', tracking=True,
        default=lambda self: self.env.uid,
        help="Merge plan 6.2: ONLY the assigned evaluator (or a Vendor "
             "Performance Owner) submits this scorecard.")
    template_id = fields.Many2one(
        'beast.vendor.kpi.template', string='KPI Template',
        domain="[('state', 'in', ('published', 'locked'))]",
        help="Versioned, locked KPI set — Apply Template copies its "
             "criteria; the template locks the first time a scorecard "
             "approves against it.")
    engagement_score = fields.Float(
        digits=(6, 2),
        help="Engagement metric (responsiveness/participation, 0-100) — "
             "recorded alongside the weighted performance total.")
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def action_apply_template(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the KPI template applies to DRAFT '
                             'scorecards only.'),
                    required_action=_('No action needed.'),
                    reference=rec.display_name)
            if not rec.template_id:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('no KPI template is selected.'),
                    required_action=_('Pick a published template.'),
                    reference=rec.display_name)
            rec.line_ids.unlink()
            rec.write({'line_ids': [(0, 0, {
                'criterion': line.criterion,
                'weight': line.weight,
            }) for line in rec.template_id.line_ids]})
        return True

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
            low = float(self.env['ir.config_parameter'].sudo().get_param(
                'beast_vendor.extreme_low', '20'))
            high = float(self.env['ir.config_parameter'].sudo().get_param(
                'beast_vendor.extreme_high', '95'))
            for line in rec.line_ids:
                if (line.score <= low or line.score >= high) \
                        and not (line.evidence_ref or '').strip():
                    self.env['beast.error.code'].raise_error(
                        'ATT-001',
                        reason=_('criterion "%s" carries an EXTREME score '
                                 '(%.1f) without an evidence reference.')
                               % (line.criterion, line.score),
                        required_action=_('Extreme scores are evidence-'
                                          'mandated — record the document '
                                          'reference.'),
                        reference=rec.display_name)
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
            # merge plan 6.2: only the ASSIGNED evaluator (or the
            # performance owner role) submits
            if not self.env.su and rec.evaluator_id \
                    and self.env.user != rec.evaluator_id \
                    and not self.env.user.has_group(
                        'beast_proc_core.'
                        'group_role_vendor_performance_owner') \
                    and not self.env.user.has_group(
                        'beast_proc_core.group_beast_admin'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('this scorecard is assigned to evaluator %s '
                             '— only they (or a Vendor Performance '
                             'Owner) submit it.') % rec.evaluator_id.name,
                    required_action=_('Route the scoring to the assigned '
                                      'evaluator.'),
                    owner=_('Assigned Evaluator'),
                    reference=rec.display_name)
            rec._validate_scoring()
            rec.write({'state': 'submitted'})
            rec.beast_audit('PERF-SUBMIT', new_value='%.2f' % rec.total_score)
        return True

    def action_approve(self):
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_vendor_performance_owner',
                param_key='vendor.scorecard_approve'):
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
            if rec.template_id and rec.template_id.state == 'published':
                rec.template_id.sudo().write({'state': 'locked'})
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
            # merge plan 6.1: the soft flag opens the governed follow-
            # through — one live improvement plan per vendor
            Plan = self.env['beast.vendor.improvement.plan'].sudo()
            if not Plan.search_count([
                    ('vendor_profile_id', '=', profile.id),
                    ('state', 'in', ('draft', 'active', 'review'))]):
                Plan.create({
                    'vendor_profile_id': profile.id,
                    'scorecard_id': self.id,
                    'reason': _('Scorecard %s total %.2f below threshold '
                                '%.2f — improvement plan opened '
                                'automatically (D10 soft flag).')
                              % (self.display_name, self.total_score,
                                 threshold),
                })
        return True

    # ------------------------------------------------------------------
    # Trigger cron (merge plan 6.2): quarterly + anniversary
    # ------------------------------------------------------------------
    @api.model
    def _cron_scorecard_triggers(self):
        from datetime import timedelta
        today = fields.Date.context_today(self)
        interval = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_vendor.scorecard_interval_days', '92'))
        Profile = self.env['beast.vendor.profile'].sudo()
        owner = self.env.ref(
            'beast_proc_core.group_role_vendor_performance_owner',
            raise_if_not_found=False)
        Task = self.env['beast.task'].sudo()
        for profile in Profile.search(
                [('qualification_status', '=', 'qualified')]):
            if self.sudo().search_count([
                    ('vendor_profile_id', '=', profile.id),
                    ('state', 'in', ('draft', 'submitted'))]):
                continue   # a review is already in flight
            last = self.sudo().search(
                [('vendor_profile_id', '=', profile.id),
                 ('state', '=', 'approved')],
                order='date desc', limit=1)
            trigger = False
            if not last or (today - last.date).days >= interval:
                trigger = 'quarterly'
            elif profile.qualification_expiry and \
                    (profile.qualification_expiry - today).days <= 30:
                trigger = 'anniversary'
            if not trigger:
                continue
            scorecard = self.sudo().create({
                'vendor_profile_id': profile.id,
                'trigger': trigger,
            })
            Task.create({
                'name': _('Score vendor %s (%s review due)')
                        % (profile.partner_id.name, trigger),
                'model_name': scorecard._name, 'res_id': scorecard.id,
                'role_group_id': owner and owner.id or False,
                'sla_hours': 40,
                'deadline': Task.add_working_hours(
                    fields.Datetime.now(), 40),
            })
            profile.beast_audit(
                'PERF-TRIGGER', new_value=trigger,
                reason=_('%s scorecard auto-opened by the trigger cron.')
                       % trigger)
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


class BeastVendorKpiTemplate(models.Model):
    """Versioned, LOCKED KPI set (merge plan 6.2): the criteria a
    scorecard measures come from configuration, and a version that
    scored a vendor never mutates — changes are a NEW version."""
    _name = 'beast.vendor.kpi.template'
    _description = 'BEAST PROC Vendor KPI Template'
    _order = 'name, version desc'

    name = fields.Char(required=True)
    version = fields.Integer(default=1, readonly=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('locked', 'Locked (in use)'),
    ], default='draft', required=True, index=True)
    line_ids = fields.One2many(
        'beast.vendor.kpi.template.line', 'template_id', string='KPIs')

    def name_get(self):
        return [(t.id, '%s v%s' % (t.name, t.version)) for t in self]

    def action_publish(self):
        for rec in self:
            total = sum(rec.line_ids.mapped('weight'))
            if abs(total - 100.0) > 0.001:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('KPI weights total %.2f — they must total '
                             '100.') % total,
                    required_action=_('Adjust the weights.'),
                    reference=rec.display_name)
            rec.write({'state': 'published'})
        return True

    def action_new_version(self):
        self.ensure_one()
        new = self.copy({'version': self.version + 1, 'state': 'draft'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name, 'res_id': new.id,
            'view_mode': 'form',
        }

    def write(self, vals):
        blocked = {'line_ids', 'name'} & set(vals)
        for rec in self:
            if rec.state == 'locked' and blocked \
                    and not self.env.context.get('beast_kpi_admin'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('template %s is LOCKED — scorecards were '
                             'approved against it.') % rec.display_name,
                    required_action=_('Create a NEW VERSION instead.'),
                    reference=rec.display_name)
        return super().write(vals)


class BeastVendorKpiTemplateLine(models.Model):
    _name = 'beast.vendor.kpi.template.line'
    _description = 'BEAST PROC Vendor KPI Template Line'
    _order = 'id'

    template_id = fields.Many2one(
        'beast.vendor.kpi.template', required=True, ondelete='cascade',
        index=True)
    criterion = fields.Char(required=True)
    weight = fields.Float(required=True)
