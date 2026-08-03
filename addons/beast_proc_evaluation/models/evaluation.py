# -*- coding: utf-8 -*-
"""Evaluation control record (flows 9.8/9.9, ZEVAL01).

CONTROL RECORD NESTED IN THE TENDER LIFECYCLE
---------------------------------------------
``beast.evaluation`` is a control record nested in the tender lifecycle:
the governing PR sits at its ``evaluation`` stage (workflow engine) and
the tender at state ``evaluation`` for the whole of it. The evaluation's
own ``state`` is therefore a plain selection carrying EXACTLY the Ticket
§18.2 evaluation status set (Not Started / In Progress / Moderation /
Completed / Locked), managed by the explicit, audited actions of THIS
model — the same sanctioned pattern as ``beast.tender.event``. The
workflow ENGINE remains the sole state mutator of the PR itself.

PROTECTED INVARIANTS (hard-coded — no configuration or Fast Track bypass)
-------------------------------------------------------------------------
* Sealed technical/commercial envelope separation: commercial data stays
  sealed until ``technical_locked`` (TND-001 on early opening attempts);
  record rules + ``check_envelope_access`` hide it from technical
  evaluators, attempts are guardian-logged (SoD-03).
* The Bid Opener — never the tender preparer — opens envelopes
  (``beast.sod.rule`` SoD-02 keyed on the TND-RELEASE audit event).
* Commercial envelopes of technically NON-qualified vendors are never
  opened — they stay sealed forever.
* Quorum + COI before access: evaluation starts only on a CONSTITUTED
  committee.
"""
import json
import threading

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from odoo.tools import html_escape

from .common import assert_group
from .committee import VOTING_ROLES

EVALUATION_STATES = [
    ('not_started', 'Not Started'),
    ('in_progress', 'In Progress'),
    ('moderation', 'Moderation'),
    ('completed', 'Completed'),
    ('locked', 'Locked'),
]

PARAM_TECH_THRESHOLD = 'beast_evaluation.tech_pass_threshold'
PARAM_PRICE_FIELD = 'beast_evaluation.price_field'
PARAM_COMBINED_WEIGHTS = 'beast_evaluation.combined_weights'


class BeastEvaluation(models.Model):
    _name = 'beast.evaluation'
    _description = 'BEAST PROC Evaluation'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    def _default_tech_threshold(self):
        raw = self.env['ir.config_parameter'].sudo().get_param(
            PARAM_TECH_THRESHOLD, '70')
        try:
            return float(raw)
        except (TypeError, ValueError):
            return 70.0

    tender_id = fields.Many2one(
        'beast.tender.event', string='Tender', required=True,
        ondelete='restrict', index=True)
    pr_id = fields.Many2one(
        'beast.proc.request', string='Purchase Request',
        related='tender_id.pr_id', store=True, index=True, readonly=True)
    # Reviewer context (live finding): the package the reviewer judges,
    # visible ON the evaluation — the PR link, its scope statement and
    # the sealed requested lines.
    pr_description = fields.Text(
        related='pr_id.description', string='Requested Scope (PR)',
        readonly=True)
    pr_event_id = fields.Many2one(
        related='pr_id.event_id', string='Event', readonly=True)
    rfp_line_ids = fields.One2many(
        related='tender_id.rfp_parent_line_ids',
        string='Requested Lines (sealed)', readonly=True)
    applied_template_id = fields.Many2one(
        'beast.evaluation.template', string='Tender Template',
        help="The tender configuration template (committees / weights / "
             "surveys). The buyer picks it on the tender space and clicks "
             "Apply to (re)generate the configuration — allowed only before "
             "vendors are invited.")
    route_allowed_template_ids = fields.Many2many(
        'beast.evaluation.template',
        compute='_compute_route_allowed_template_ids',
        string='Route-Allowed Tender Templates',
        help="The tender templates the governing request's workflow route "
             "permits — used to constrain the buyer's pick. When the route "
             "pins no set, every template is allowed.")
    template_confirmed = fields.Boolean(
        readonly=True, copy=False,
        help="The buyer confirmed the tender template during tendering.")
    template_confirmed_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False)
    committee_id = fields.Many2one(
        'beast.committee', string='Lead Committee', ondelete='restrict',
        tracking=True,
        help="The lead committee that endorses the overall recommendation "
             "and owns the closure pack. Additional weighted committees are "
             "in committee_ids.")
    committee_ids = fields.One2many(
        'beast.committee', 'evaluation_id', string='Committees',
        help="All weighted committees serving this evaluation (Technical, "
             "Commercial, ...). The lead committee is also listed here.")

    # --- tender-engagement RULING VOTE: the "primary shareholder" (highest-
    #     weight approving committee) decides; a lower-weight head's yes/no
    #     cannot override it. Weights come from the template (config-first). ---
    ruling_committee_id = fields.Many2one(
        'beast.committee', compute='_compute_engagement_verdict',
        string='Ruling Committee (Primary Shareholder)',
        help="Among the APPROVING committees, the one with the highest "
             "configured weight. Its head's decision is the binding "
             "engagement verdict — lower-weight heads are advisory.")
    engagement_verdict = fields.Selection(
        [('pending', 'Pending'), ('approved', 'Approved'),
         ('rejected', 'Rejected')],
        compute='_compute_engagement_verdict', string='Engagement Verdict',
        help="The tender-engagement outcome = the ruling (highest-weight "
             "approving) committee's decision. The primary shareholder wins, "
             "regardless of how lower-weight committees voted.")
    engagement_verdict_html = fields.Html(
        compute='_compute_engagement_verdict', sanitize=False,
        string='Engagement Verdict Detail')

    @api.depends('committee_ids.is_approving', 'committee_ids.weight',
                 'committee_ids.decision', 'committee_id')
    def _compute_engagement_verdict(self):
        from odoo.tools import html_escape as esc
        for rec in self:
            approving = rec.committee_ids.filtered('is_approving')
            # primary shareholder = highest weight; ties break to the lead
            # committee, then to the lowest id (deterministic)
            ruling = approving.sorted(
                key=lambda c: (c.weight,
                               1 if c == rec.committee_id else 0, -c.id),
                reverse=True)[:1]
            rec.ruling_committee_id = ruling.id
            rec.engagement_verdict = ruling.decision if ruling else 'pending'
            rows = []
            for c in approving.sorted(key=lambda c: c.weight, reverse=True):
                is_ruler = c == ruling
                dlabel = dict(c._fields['decision'].selection).get(
                    c.decision, c.decision)
                rows.append(
                    '<tr style="%s"><td>%s%s</td><td>%.0f</td><td>%s</td></tr>'
                    % ('font-weight:700;background:#f3f0fa;'
                       if is_ruler else '',
                       esc(c.display_name),
                       _(' — PRIMARY SHAREHOLDER') if is_ruler else '',
                       c.weight, esc(dlabel)))
            if not rows:
                rec.engagement_verdict_html = (
                    '<div class="text-muted">%s</div>'
                    % _('No approving committee configured yet — configure '
                        'at least one on the template.'))
                continue
            vlabel = dict(rec._fields['engagement_verdict'].selection).get(
                rec.engagement_verdict)
            tone = ('#28a745' if rec.engagement_verdict == 'approved'
                    else '#dc3545' if rec.engagement_verdict == 'rejected'
                    else '#856404')
            rec.engagement_verdict_html = (
                '<div style="font-size:16px;font-weight:700;color:%s;">'
                '%s: %s</div>'
                '<table class="table table-sm"><thead><tr><th>%s</th>'
                '<th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table>'
                % (tone, _('Engagement Verdict'), esc(vlabel),
                   _('Approving Committee'), _('Weight'), _('Head Decision'),
                   ''.join(rows)))
    state = fields.Selection(
        EVALUATION_STATES, default='not_started', required=True, index=True,
        tracking=True, copy=False,
        help="Ticket §18.2 evaluation status set — managed by this model's "
             "explicit audited actions (control record nested in the tender "
             "lifecycle; see class docstring).")
    technical_locked = fields.Boolean(
        readonly=True, copy=False, tracking=True,
        help="Technical scoring is complete and frozen — the precondition "
             "for any commercial opening (protected invariant).")
    technical_locked_at = fields.Datetime(readonly=True, copy=False)
    reopen_reason = fields.Text(
        copy=False, string='Reopen Reason',
        help="Documented correction reason — mandatory for the "
             "approved-correction reopen of a locked technical stage "
             "(merge plan 4.4).")
    evaluation_currency_id = fields.Many2one(
        'res.currency', string='Evaluation Currency',
        default=lambda self: self.env.company.currency_id,
        help="Commercial figures convert INTO this currency for the "
             "ranking/comparison (merge plan 4.4); conversions are "
             "audited (EVA-FX-CONVERT).")
    commercial_comparison_html = fields.Html(
        compute='_compute_commercial_comparison', sanitize=False,
        string='Commercial Comparison',
        help="Commercial line × vendor grid over the OPENED envelopes "
             "(merge plan 4.4).")
    opening_authorized_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False,
        string='Opening Authorized By',
        help="Dual control (merge plan 4.2): a FIRST Bid Opener authorizes "
             "the ceremony; a DIFFERENT Bid Opener executes it.")
    opening_authorized_at = fields.Datetime(readonly=True, copy=False)
    commercial_opened = fields.Boolean(readonly=True, copy=False,
                                       tracking=True)
    commercial_opened_at = fields.Datetime(readonly=True, copy=False)
    commercial_opened_by_id = fields.Many2one(
        'res.users', string='Commercial Opened By (Bid Opener)',
        readonly=True, copy=False,
        help="The Bid Opener — must differ from the tender preparer "
             "(released_by_id): SoD-02.")
    technical_pass_threshold = fields.Float(
        default=_default_tech_threshold,
        help="Weighted technical score required to qualify for commercial "
             "opening. Seeded from ir.config_parameter "
             "beast_evaluation.tech_pass_threshold (configuration, never "
             "hardcoded).")
    qualified_invitation_ids = fields.Many2many(
        'beast.vendor.invitation', string='Technically Qualified',
        compute='_compute_qualified_invitations',
        help="Invitations whose weighted technical score meets the "
             "threshold with no effective disqualifying score. "
             "Authoritative once technical_locked.")
    # R7 (policy ruling P-2): commercial opening consumes a RECORDED
    # Procurement confirmation of the qualifying vendors — never a live
    # recomputation.
    confirmed_qualified_ids = fields.Many2many(
        'beast.vendor.invitation',
        'beast_eval_confirmed_qualified_rel', 'evaluation_id',
        'invitation_id', string='Confirmed Qualified (Procurement)',
        readonly=True, copy=False,
        help="The qualifying vendors CONFIRMED BY PROCUREMENT after the "
             "technical conclusion — the ceremony opens exactly this "
             "set (policy: pre-qualification pass → technical ≥ floor → "
             "Procurement confirmation → commercial opening).")
    qualification_confirmed_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False)
    qualification_confirmed_at = fields.Datetime(readonly=True,
                                                 copy=False)

    def action_confirm_qualified(self):
        """P-2: Procurement records the confirmed qualifying set after
        the technical stage formally concludes."""
        for rec in self:
            if not rec.technical_locked:
                rec._raise(
                    'TND-001',
                    _('the technical evaluation of %s is not formally '
                      'concluded (locked) — confirmation follows the '
                      'recorded technical results.')
                    % rec.tender_id.reference,
                    _('Lock the technical evaluation first.'),
                    _('Procurement'))
            if rec.commercial_opened:
                rec._raise(
                    'TND-001',
                    _('the commercial envelopes are already opened.'),
                    _('No action needed.'), _('Procurement'))
            assert_group(
                self.env, 'beast_proc_core.group_role_tender_admin',
                _('Confirming the qualifying vendors'),
                _('Procurement (Tender Administrator)'),
                reference=rec.tender_id.reference)
            qualified = rec._get_qualified_invitations()
            rec.write({
                'confirmed_qualified_ids': [(6, 0, qualified.ids)],
                'qualification_confirmed_by_id': self.env.uid,
                'qualification_confirmed_at': fields.Datetime.now(),
            })
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'EVA-QUAL-CONFIRM',
                new_value=str(len(qualified)),
                reason=_('Procurement confirmed %d qualifying vendor(s) '
                         'after technical conclusion: %s.')
                % (len(qualified), ', '.join(
                    qualified.mapped(
                        'vendor_profile_id.partner_id.name'))
                    or _('none')))
        return True
    assignment_ids = fields.One2many(
        'beast.evaluation.assignment', 'evaluation_id', string='Assignments')
    score_ids = fields.One2many(
        'beast.evaluation.score', 'evaluation_id', string='Scores')
    technical_score_ids = fields.One2many(
        'beast.evaluation.score', 'evaluation_id',
        string='Technical Scores',
        domain=[('criterion_kind', '=', 'technical')])
    commercial_score_ids = fields.One2many(
        'beast.evaluation.score', 'evaluation_id',
        string='Commercial Scores',
        domain=[('criterion_kind', '=', 'commercial')])
    moderation_ids = fields.One2many(
        'beast.moderation.record', 'evaluation_id', string='Moderations')
    ranking_line_ids = fields.One2many(
        'beast.ranking.line', 'evaluation_id', string='Ranking')
    score_breakdown_html = fields.Html(
        compute='_compute_score_breakdown', sanitize=False,
        string='Score Breakdown',
        help="Fully transparent weighted-score hierarchy per ranked "
             "vendor: criterion → section → committee → committee weight "
             "→ overall. Every number reconciles by hand (req 14).")
    dashboard_html = fields.Html(
        compute='_compute_dashboard', sanitize=False,
        string='Evaluation Command Centre',
        help="Live evaluation dashboard (req 15): scoring progress, "
             "committee & reviewer completion, outstanding reviews, "
             "ranking, recommendation and committee comments.")
    committee_vote_ids = fields.One2many(
        related='committee_id.vote_ids', string='Committee Votes',
        readonly=True)
    closure_pack_id = fields.Many2one(
        'beast.closure.pack', compute='_compute_closure_pack',
        string='Closure Pack')
    closure_pack_summary = fields.Text(
        related='closure_pack_id.content_summary', readonly=True,
        string='Closure Pack Summary')
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)

    _sql_constraints = [
        ('tender_uniq', 'unique(tender_id)',
         'A tender has exactly one evaluation control record.'),
    ]

    def name_get(self):
        return [(rec.id, _('Evaluation %s')
                 % (rec.tender_id.reference or rec.id)) for rec in self]

    def _compute_closure_pack(self):
        Pack = self.env['beast.closure.pack']
        for rec in self:
            # NB: `committee_id and Pack.search(...)` would short-circuit to the
            # EMPTY beast.committee recordset when no committee is set, which is
            # the wrong model for this Many2one — assign a real (possibly empty)
            # closure-pack recordset instead.
            rec.closure_pack_id = Pack.search(
                [('committee_id', '=', rec.committee_id.id)], limit=1) \
                if rec.committee_id else Pack

    def _raise(self, code, reason, required_action, owner):
        self.env['beast.error.code'].raise_error(
            code, reason=reason, required_action=required_action,
            owner=owner, reference=self.tender_id.reference)

    # ------------------------------------------------------------------
    # Scoring aggregation (effective score = latest revision wins)
    # ------------------------------------------------------------------
    def _eligible_invitations(self):
        """Invitations holding a sealed, current technical submission —
        the population under technical evaluation."""
        self.ensure_one()
        return self.tender_id.submission_ids.filtered(
            lambda s: s.envelope == 'technical' and not s.superseded
            and s.state == 'sealed').mapped('invitation_id')

    def _original_scores(self, invitation=None, criterion=None):
        self.ensure_one()
        scores = self.score_ids.filtered(lambda s: not s.is_revision)
        if invitation is not None:
            scores = scores.filtered(
                lambda s: s.invitation_id == invitation)
        if criterion is not None:
            scores = scores.filtered(lambda s: s.criterion_id == criterion)
        return scores

    def _is_disqualified(self, invitation):
        """True when ANY effective score of the invitation carries the
        disqualifying flag (a moderation revision can clear it — the
        original is retained either way)."""
        self.ensure_one()
        return any(o.effective().is_disqualifying
                   for o in self._original_scores(invitation=invitation))

    def _technical_score(self, invitation, trace=None):
        """Weighted technical score = Σ(avg effective score ×
        criterion.weight / 100) over the tender's technical criteria.
        When several evaluators scored the same criterion the effective
        scores are averaged (documented in the calculation basis)."""
        self.ensure_one()
        total = 0.0
        for criterion in self.tender_id.criteria_ids.filtered(
                lambda c: c.kind == 'technical'):
            originals = self._original_scores(invitation, criterion)
            if originals:
                effs = [o.effective().score for o in originals]
                avg = sum(effs) / len(effs)
            else:
                avg = 0.0
            contribution = avg * (criterion.weight or 0.0) / 100.0
            total += contribution
            if trace is not None:
                trace.append(
                    "'%s': avg effective %.2f (over %s evaluator score(s)) "
                    "x %.1f%% = %.2f"
                    % (criterion.name, avg, len(originals) or 0,
                       criterion.weight or 0.0, contribution))
        return total

    def _commercial_score(self, invitation, price, lowest, trace=None):
        """Weighted COMMERCIAL score across the tender's commercial criteria
        (policy §3.4.2 C1–C5 + any lead-time criterion). The is_price
        criterion (C1) is auto-scored from the normalized/true cost
        (lowest = 100); every other commercial criterion is scored by the
        commercial committee like a technical criterion.

        Backward compatible: a tender with NO commercial criteria configured
        keeps the legacy price-only commercial score (lowest / price x 100)."""
        self.ensure_one()
        price_ratio = (lowest / price * 100.0) if price else 0.0
        comm_criteria = self.tender_id.criteria_ids.filtered(
            lambda c: c.kind == 'commercial')
        if not comm_criteria:
            if trace is not None:
                trace.append(
                    _('no commercial criteria configured — commercial score '
                      '= price competitiveness only: lowest %.2f / %.2f x 100 '
                      '= %.2f') % (lowest, price, price_ratio))
            return price_ratio
        total = 0.0
        for criterion in comm_criteria:
            if criterion.is_price:
                score = price_ratio
                detail = _('price competitiveness (lowest %.2f / %.2f x 100)'
                           ) % (lowest, price)
            else:
                originals = self._original_scores(invitation, criterion)
                score = (sum(o.effective().score for o in originals)
                         / len(originals)) if originals else 0.0
                detail = _('avg effective %.2f over %s committee score(s)'
                           ) % (score, len(originals) or 0)
            contribution = score * (criterion.weight or 0.0) / 100.0
            total += contribution
            if trace is not None:
                trace.append("'%s': %s x %.1f%% = %.2f" % (
                    criterion.name, detail, criterion.weight or 0.0,
                    contribution))
        return total

    def _get_qualified_invitations(self):
        self.ensure_one()
        qualified = self.env['beast.vendor.invitation']
        for invitation in self._eligible_invitations():
            if self._is_disqualified(invitation):
                continue
            if (self._technical_score(invitation)
                    >= self.technical_pass_threshold - 1e-9):
                qualified |= invitation
        return qualified

    @api.depends('score_ids.score', 'score_ids.is_disqualifying',
                 'technical_pass_threshold', 'technical_locked')
    def _compute_qualified_invitations(self):
        for rec in self:
            rec.qualified_invitation_ids = [
                (6, 0, rec._get_qualified_invitations().ids)]

    # ------------------------------------------------------------------
    # Route-allowed tender templates (task #38, config-first): the WORKFLOW
    # pins which tender templates apply; the buyer picks one of that set.
    # ------------------------------------------------------------------
    def _allowed_template_ids(self):
        """The tender templates the governing request's route permits (may be
        empty = no restriction). Delegates to the PR resolver."""
        self.ensure_one()
        return self.pr_id._allowed_evaluation_template_ids() if self.pr_id \
            else self.env['beast.evaluation.template']

    @api.depends('pr_id', 'pr_id.route_id')
    def _compute_route_allowed_template_ids(self):
        all_templates = self.env['beast.evaluation.template'].search([])
        for rec in self:
            allowed = rec._allowed_template_ids()
            rec.route_allowed_template_ids = allowed or all_templates

    @api.constrains('applied_template_id')
    def _check_applied_template_allowed(self):
        for rec in self:
            tmpl = rec.applied_template_id
            if not tmpl:
                continue
            allowed = rec._allowed_template_ids()
            if allowed and tmpl not in allowed:
                raise ValidationError(_(
                    "The tender template '%s' is not permitted by this "
                    "request's workflow route. Allowed: %s.")
                    % (tmpl.display_name,
                       ', '.join(allowed.mapped('code')) or _('(none)')))

    # ------------------------------------------------------------------
    # Lifecycle actions (explicit, audited — see class docstring)
    # ------------------------------------------------------------------
    def action_confirm_template(self):
        """Buyer confirms the tender configuration template during tendering
        (req: requester suggests, buyer confirms). Records the confirmation;
        the template was already applied at auto-generation."""
        for rec in self:
            if not (self._beast_user_in_authority(
                        'beast_proc_core.group_role_buyer',
                        param_key='evaluation.template_confirm')
                    or self._beast_user_in_authority(
                        'beast_proc_core.group_role_tender_admin',
                        param_key='evaluation.template_confirm')):
                rec._raise(
                    'APR-001',
                    _('Confirming the tender template requires the Buyer or '
                      'Tender Administrator role.'),
                    _('Route the confirmation to the buyer.'),
                    _('Procurement Buyer'))
            rec.sudo().write({'template_confirmed': True,
                              'template_confirmed_by_id': self.env.uid})
            rec.sudo().beast_audit(
                'EVA-TEMPLATE-CONFIRM',
                new_value=rec.applied_template_id.code or '',
                reason=_('Tender template %s confirmed by %s during '
                         'tendering.')
                % (rec.applied_template_id.display_name or _('(none)'),
                   self.env.user.name))
        return True

    # ------------------------------------------------------------------
    # Tender-configuration template application (buyer picks on the tender
    # space; re-applies while pre-invite, then locks)
    # ------------------------------------------------------------------
    def _resolve_committee_reviewers(self, line):
        """Named reviewers if configured, else the members of the committee's
        reviewer role group (active users)."""
        users = self.env['res.users']
        if line.reviewer_user_ids:
            users |= line.reviewer_user_ids
        elif line.reviewer_role_xmlid:
            group = self.env.ref(line.reviewer_role_xmlid,
                                 raise_if_not_found=False)
            if group:
                users |= group.users.filtered('active')
        return users

    def _apply_template(self, template, playbook=None, regenerate=False):
        """Apply a tender-configuration template: response template + criteria
        + committees (with reviewers, is_approving). regenerate=True
        clears the existing draft criteria/committees first (used when the
        buyer re-picks the template on the tender space, pre-invite only)."""
        self.ensure_one()
        tender = self.tender_id
        Criterion = self.env['beast.tender.criterion'].sudo()
        Committee = self.env['beast.committee'].sudo()
        Member = self.env['beast.committee.member'].sudo()
        if regenerate:
            self.committee_ids.sudo().unlink()
            tender.sudo().criteria_ids.unlink()
        if template and template.response_template_code and (
                regenerate or not tender.template_id):
            rt = self.env['beast.response.template'].sudo().resolve_by_code(
                template.response_template_code)
            if rt:
                tender.sudo().write({'template_id': rt.id})
        if template and not tender.criteria_ids:
            for crit in template.criterion_ids:
                Criterion.create({
                    'tender_id': tender.id, 'name': crit.name,
                    'kind': crit.kind, 'weight': crit.weight,
                    'section': crit.section, 'sequence': crit.sequence,
                    'is_price': crit.is_price})
        if template:
            self.sudo().write({
                'technical_pass_threshold': template.technical_pass_threshold,
                'applied_template_id': template.id})
        committee_lines = list(template.committee_ids) if template else []
        if not committee_lines and playbook and playbook.committee_required:
            committee_lines = [None]
        lead = None
        for line in committee_lines:
            # a reusable committee template supplies the members + head + type
            # + quorum; the methodology line supplies the weighting
            ctpl = line.committee_template_id if line else False
            committee = Committee.create({
                'tender_id': tender.id, 'evaluation_id': self.id,
                'name': (ctpl.name if ctpl else line.name) if line
                else _('Evaluation Committee'),
                'committee_type': (ctpl.committee_type if ctpl
                                   else line.committee_type) if line else False,
                'weight': line.weight if line else 100.0,
                'is_approving': (ctpl.is_approving if ctpl
                                 else bool(line.is_approving))
                if line else False,
                'quorum_count': max(3, (ctpl.quorum_count if ctpl
                                        else line.quorum_count)
                                    if line else 3)})
            if ctpl:
                # preserve the reusable committee's members + designated head
                for m in ctpl.member_ids.sorted(lambda x: (x.sequence, x.id)):
                    Member.create({
                        'committee_id': committee.id, 'user_id': m.user_id.id,
                        'role': m.role,
                        'member_kind': m.member_kind})
            else:
                reviewers = self._resolve_committee_reviewers(line) if line \
                    else self.env['res.users']
                for index, user in enumerate(reviewers):
                    Member.create({
                        'committee_id': committee.id, 'user_id': user.id,
                        'role': 'chair' if index == 0 else 'voting'})
            is_technical = line and (line.committee_type or '').lower() \
                == 'technical'
            if lead is None or is_technical:
                lead = committee
        if lead:
            self.sudo().write({'committee_id': lead.id})
        return True

    def action_apply_template(self):
        """Buyer re-picks/applies the tender-configuration template on the
        tender space. Allowed only pre-invitation + before the evaluation
        starts (regenerating committees is destructive)."""
        self.ensure_one()
        if not (self._beast_user_in_authority(
                    'beast_proc_core.group_role_buyer',
                    param_key='evaluation.template_apply')
                or self._beast_user_in_authority(
                    'beast_proc_core.group_role_tender_admin',
                    param_key='evaluation.template_apply')):
            self._raise('APR-001',
                        _('Applying the tender template is a buyer action.'),
                        _('Route to the buyer / tender admin.'),
                        _('Procurement Buyer'))
        if self.state != 'not_started':
            self._raise('THR-001',
                        _('The template can only be (re)applied before the '
                          'evaluation starts.'),
                        _('Apply it earlier in the flow.'),
                        _('Procurement Buyer'))
        if self.tender_id.invitation_ids:
            self._raise('THR-001',
                        _('Vendors have already been invited — the tender '
                          'configuration is locked.'),
                        _('Cancel invitations to change the template.'),
                        _('Procurement Buyer'))
        if not self.applied_template_id:
            self._raise('ATT-001',
                        _('Select a tender-configuration template first.'),
                        _('Pick a template.'), _('Procurement Buyer'))
        allowed = self._allowed_template_ids()
        if allowed and self.applied_template_id not in allowed:
            self._raise(
                'ATT-001',
                _('The selected tender template is not permitted by this '
                  "request's workflow route (allowed: %s).")
                % (', '.join(allowed.mapped('code')) or _('(none)')),
                _('Pick a template allowed by the route, or update the route '
                  'configuration.'),
                _('Procurement Buyer'))
        self._apply_template(self.applied_template_id, regenerate=True)
        self.sudo().beast_audit(
            'EVA-TEMPLATE-APPLY',
            new_value=self.applied_template_id.code or '',
            reason=_('Tender template %s applied on the tender space by %s '
                     '(committees/criteria regenerated).')
            % (self.applied_template_id.display_name, self.env.user.name))
        return True

    def action_refresh_dashboard(self):
        """No-op whose button click makes the web client reload the
        record — the non-stored dashboard compute re-runs on read
        (scores recorded in the My Scoring dialog don't refresh the
        already-rendered form otherwise)."""
        return True

    def action_open_my_scoring(self):
        """The reviewer's scoring worklist, scoped to THIS evaluation."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('My Scoring — %s') % self.display_name,
            'res_model': 'beast.evaluation.scoring.session',
            'view_mode': 'form',
            'target': 'new',
            'context': {'beast_scoring_evaluation_id': self.id},
        }

    def _auto_generate_assignments(self):
        """Default scoring composition (runs only when NO manual
        assignment exists — a manual composition always wins): every
        VOTING member (chair + voting) of each committee scores every
        criterion of that committee's kind for every bidder. Each
        reviewer gets a say; the engine then averages the effective
        scores per criterion, weights them per criterion, and combines
        the committees through the configured technical/commercial
        split. Auto-scored price criteria (is_price) take no
        assignment."""
        Assignment = self.env['beast.evaluation.assignment'].sudo()
        created = self.env['beast.evaluation.assignment'].sudo().browse()
        for rec in self:
            if rec.assignment_ids:
                continue
            for committee in (rec.committee_ids or rec.committee_id):
                kind = 'commercial' if 'commercial' in (
                    committee.committee_type or committee.name or ''
                ).strip().lower() else 'technical'
                members = committee.member_ids.filtered(
                    lambda m: m.active and m.role in VOTING_ROLES)
                criteria = rec.tender_id.criteria_ids.filtered(
                    lambda c: c.kind == kind and not c.is_price)
                for criterion in criteria:
                    for member in members:
                        created |= Assignment.create({
                            'evaluation_id': rec.id,
                            'evaluator_id': member.user_id.id,
                            'criterion_id': criterion.id,
                        })
        return created

    def action_start(self):
        """Start the evaluation: submissions closed, committee CONSTITUTED
        (quorum + COI before access — protected invariant). Advances the
        tender through its sanctioned ``action_start_evaluation()`` hook
        (which asserts the Bid Opener role). Audits EVA-START plus one
        EVA-TECH-ASSIGN per technical assignment on the tender, attributed
        to the assigned evaluator — SoD-03 keys on those events."""
        Audit = self.env['beast.audit.event']
        for rec in self:
            if rec.state != 'not_started':
                rec._raise(
                    'TND-001',
                    _('the evaluation already started (state: %s).')
                    % rec.state,
                    _('No action needed.'), _('Bid Opener'))
            # 'evaluation' is fine too: the TENDER-side hook may already
            # have advanced the tender (live finding — the evaluation's
            # own Start then refused with a misleading 'close the
            # window' message even though envelopes were sealed)
            if rec.tender_id.state not in ('submission_closed',
                                           'evaluation'):
                rec._raise(
                    'TND-001',
                    _('evaluation starts after the submission window '
                      'closes (tender %s is %s).')
                    % (rec.tender_id.reference, rec.tender_id.state),
                    _('Close the submission window first.'),
                    _('Tender Administrator'))
            if not rec.committee_id or rec.committee_id.state != 'constituted':
                rec._raise(
                    'TND-001',
                    _('quorum + COI before access: the evaluation committee '
                      'must be CONSTITUTED before any evaluation access '
                      '(committee state: %s).')
                    % (rec.committee_id.state if rec.committee_id
                       else _('missing')),
                    _('Constitute the committee (single chair, single '
                      'secretary, quorum met, every COI declared).'),
                    _('Committee Chairperson'))
            # default composition: every voting member of each committee
            # scores their committee's criteria (manual assignments win)
            rec._auto_generate_assignments()
            if rec.tender_id.state == 'submission_closed':
                rec.tender_id.action_start_evaluation()
            else:
                # the tender already advanced — the Bid Opener role
                # gate still applies to starting the evaluation itself
                rec.tender_id._assert_group(
                    'beast_proc_core.group_role_bid_opener',
                    _('Starting evaluation'), _('Bid Opener'))
            rec.write({'state': 'in_progress'})
            rec.beast_audit(
                'EVA-START',
                new_value='in_progress',
                reason=_('Evaluation started: committee %s, %s '
                         'assignment(s), technical pass threshold %s.')
                       % (rec.committee_id.display_name,
                          len(rec.assignment_ids),
                          rec.technical_pass_threshold))
            # SoD-03 keys on EVA-TECH-ASSIGN, attributed to the evaluator,
            # on the tender record.
            for assignment in rec.assignment_ids.filtered(
                    lambda a: a.criterion_kind == 'technical'):
                Audit.log(
                    rec.tender_id._name, rec.tender_id.id,
                    'EVA-TECH-ASSIGN',
                    user_id=assignment.evaluator_id.id,
                    new_value='%s -> %s' % (assignment.evaluator_id.login,
                                            assignment.criterion_id.name),
                    reason=_('Technical evaluation assignment: %s scores '
                             '"%s" for %s (SoD-03: no commercial data '
                             'before technical lock).')
                           % (assignment.evaluator_id.name,
                              assignment.criterion_id.name,
                              assignment.invitation_id.display_name
                              if assignment.invitation_id
                              else _('all bidders')))
        return True

    def action_lock_technical(self):
        """Freeze the technical stage: every technical assignment must be
        fully scored (ATT-001 listing what is missing). The state stays
        ``in_progress`` — the lock is the gate the commercial opening
        keys on."""
        for rec in self:
            if rec.state != 'in_progress':
                rec._raise(
                    'TND-001',
                    _('the technical lock applies to an in-progress '
                      'evaluation (state: %s) — resolve any open '
                      'moderation first.') % rec.state,
                    _('Complete/resolve the current stage first.'),
                    _('Committee Chairperson'))
            if rec.technical_locked:
                rec._raise(
                    'TND-001',
                    _('the technical stage is already locked.'),
                    _('No action needed.'), _('Committee Chairperson'))
            eligible = rec._eligible_invitations()
            missing = []
            for assignment in rec.assignment_ids.filtered(
                    lambda a: a.criterion_kind == 'technical'):
                scope = (assignment.invitation_id
                         if assignment.invitation_id else eligible)
                for invitation in scope:
                    scored = rec.score_ids.filtered(
                        lambda s: not s.is_revision
                        and s.assignment_id == assignment
                        and s.invitation_id == invitation)
                    if not scored:
                        missing.append('%s / "%s" / %s' % (
                            assignment.evaluator_id.name,
                            assignment.criterion_id.name,
                            invitation.vendor_profile_id.partner_id.name))
            if missing:
                rec._raise(
                    'ATT-001',
                    _('technical scoring is incomplete — missing '
                      '(evaluator / criterion / vendor): %s.')
                    % '; '.join(missing),
                    _('Every assigned evaluator submits every missing '
                      'score (with its mandatory reason) before the lock.'),
                    _('Committee Chairperson'))
            # merge plan 4.4: evaluator spread beyond the configured
            # tolerance auto-opens moderation on the outlier scores —
            # the lock waits until the ORIGINAL evaluators resolve them.
            # The moderations are committed in their OWN transaction:
            # the TND-001 below rolls this request back, and the
            # auto-opened moderations must survive that rollback (live
            # finding — they used to vanish with it, leaving the
            # Moderation tab empty for everyone).
            flagged_names = rec._persist_variance_moderations()
            if flagged_names:
                rec._raise(
                    'TND-001',
                    _('%d score(s) were AUTO-FLAGGED for moderation: the '
                      'evaluator spread exceeds the configured tolerance '
                      '(%.0f points, beast_evaluation.variance_tolerance). '
                      'Flagged: %s.')
                    % (len(flagged_names), rec._variance_tolerance(),
                       '; '.join(flagged_names)),
                    _('The original evaluators resolve the auto-opened '
                      'moderations (revision + reason), then lock again.'),
                    _('Committee Chairperson'))
            qualified = rec._get_qualified_invitations()
            rec.write({
                'technical_locked': True,
                'technical_locked_at': fields.Datetime.now(),
            })
            rec.beast_audit(
                'EVA-TECH-LOCK',
                new_value='technical_locked',
                reason=_('Technical stage locked. Threshold %s; qualified: '
                         '%s; not qualified (commercial stays sealed '
                         'forever): %s.')
                       % (rec.technical_pass_threshold,
                          ', '.join(qualified.mapped(
                              'vendor_profile_id.partner_id.name'))
                          or _('none'),
                          ', '.join((rec._eligible_invitations() - qualified)
                                    .mapped('vendor_profile_id.partner_id'
                                            '.name')) or _('none')))
        return True

    def _variance_tolerance(self):
        return float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_evaluation.variance_tolerance', '25'))

    def _persist_variance_moderations(self):
        """Run the variance auto-flag in an independent transaction and
        return the flagged scores' display names.

        action_lock_technical raises TND-001 when scores are flagged;
        the exception rolls the request back, so without the separate
        commit that rollback would erase the very moderations the error
        asks the evaluators to resolve. In tests the registry hands out
        a savepoint-backed cursor, so test isolation is preserved."""
        self.ensure_one()
        if getattr(threading.currentThread(), 'testing', False):
            # tests run inside a single rolled-back transaction — a real
            # second connection could not see the fixtures. The flagger
            # runs in-transaction; the cross-transaction persistence is
            # a production-only concern.
            flagged = self.with_env(
                self.env(su=True))._auto_flag_variance_moderations()
            return [m.score_id.display_name for m in flagged]
        with self.pool.cursor() as cr:
            # su: the flagger is a system control — it must read EVERY
            # evaluator's scores to compute the spread, which the acting
            # user's own visibility may not allow. requested_by_id and
            # the audit keep attributing to the acting user (uid stays).
            other = self.with_env(self.env(cr=cr, su=True))
            names = [m.score_id.display_name
                     for m in other._auto_flag_variance_moderations()]
        if names:
            # the committed rows are new to this transaction's cache
            self.env['beast.moderation.record'].invalidate_cache()
            self.invalidate_cache(['moderation_ids', 'state'], self.ids)
        return names

    def _auto_flag_variance_moderations(self):
        """Merge plan 4.4: for every (technical criterion × vendor) scored
        by 2+ evaluators, a spread beyond the configured tolerance
        auto-opens a moderation on the OUTLIER score (max deviation from
        the mean). A score that already carries a moderation — open or
        resolved — is never re-flagged (the chair's judgement stands)."""
        self.ensure_one()
        tolerance = self._variance_tolerance()
        Moderation = self.env['beast.moderation.record']
        if tolerance <= 0:
            return Moderation
        created = Moderation
        for criterion in self.tender_id.criteria_ids.filtered(
                lambda c: c.kind == 'technical'):
            for invitation in self._eligible_invitations():
                originals = self._original_scores(invitation, criterion)
                if len(originals) < 2:
                    continue
                effs = {o: o.effective().score for o in originals}
                spread = max(effs.values()) - min(effs.values())
                if spread <= tolerance:
                    continue
                mean = sum(effs.values()) / len(effs)
                outlier = max(originals,
                              key=lambda o: abs(effs[o] - mean))
                if self.moderation_ids.filtered(
                        lambda m: m.score_id == outlier):
                    continue
                created |= Moderation.sudo().create({
                    'evaluation_id': self.id,
                    'score_id': outlier.id,
                    'requested_by_id': self.env.uid,
                    'reason': _(
                        'AUTO-FLAGGED at technical lock: evaluator spread '
                        '%.1f on "%s" / %s exceeds the configured '
                        'tolerance %.1f — outlier %.1f vs mean %.1f.')
                    % (spread, criterion.name,
                       invitation.vendor_profile_id.partner_id.name,
                       tolerance, effs[outlier], mean),
                })
        if created:
            self.beast_audit(
                'EVA-VARIANCE-FLAG',
                new_value='%d auto-moderation(s)' % len(created),
                reason=_('Variance beyond tolerance %.1f auto-flagged %d '
                         'score(s) for moderation at technical lock.')
                       % (tolerance, len(created)))
        return created

    @api.depends('commercial_opened')
    def _compute_commercial_comparison(self):
        for rec in self:
            if not rec.commercial_opened:
                rec.commercial_comparison_html = False
                continue
            template_fields = rec.tender_id.template_id.field_ids.filtered(
                lambda f: f.envelope == 'commercial').sorted(
                key=lambda f: (f.sequence, f.id))
            subs = rec.tender_id.submission_ids.filtered(
                lambda s: s.envelope == 'commercial' and not s.superseded
                and s.opened)
            if not (template_fields and subs):
                rec.commercial_comparison_html =                     '<p class="text-muted">%s</p>' % _(
                        'Nothing opened to compare yet.')
                continue
            vendors = subs.mapped('invitation_id')
            data = {}
            for sub in subs:
                try:
                    data[sub.invitation_id] = json.loads(
                        sub.response_json or '{}')
                except ValueError:
                    data[sub.invitation_id] = {}
            head = ''.join(
                '<th>%s</th>' % html_escape(
                    v.vendor_profile_id.partner_id.name or '?')
                for v in vendors)
            rows = []
            for field in template_fields:
                cells = ''.join(
                    '<td>%s</td>' % html_escape(str(
                        data.get(v, {}).get(field.name, '—')))
                    for v in vendors)
                rows.append('<tr><td><b>%s</b></td>%s</tr>'
                            % (html_escape(field.name), cells))
            rec.commercial_comparison_html = (
                '<table class="table table-sm table-striped">'
                '<thead><tr><th>%s</th>%s</tr></thead>'
                '<tbody>%s</tbody></table>'
                % (_('Commercial Line'), head, ''.join(rows)))

    @api.depends('ranking_line_ids.combined_score',
                 'ranking_line_ids.rank', 'committee_ids.weight',
                 'score_ids.score')
    def _compute_score_breakdown(self):
        """Render the transparent weighted-score hierarchy (req 14): for
        each ranked vendor, criterion → section → committee → committee
        weight → overall. Every figure reconciles with the ranking line."""
        from odoo.tools import html_escape as esc
        for rec in self:
            lines = rec.ranking_line_ids.filtered('qualified').sorted(
                lambda l: (l.rank or 999, -l.combined_score))
            if not lines:
                rec.score_breakdown_html = (
                    '<p class="text-muted">%s</p>'
                    % esc(_('The breakdown appears once the ranking is '
                            'computed.')))
                continue
            tech_w, comm_w = rec._combined_weights()
            comms = rec.committee_ids.sorted(
                lambda c: (rec._committee_kind(c) != 'technical', c.id))
            blocks = []
            for line in lines:
                inv = line.invitation_id
                # technical detail grouped by section
                sections = {}
                for crit in rec.tender_id.criteria_ids.filtered(
                        lambda c: c.kind == 'technical'):
                    originals = rec._original_scores(inv, crit)
                    avg = (sum(o.effective().score for o in originals)
                           / len(originals)) if originals else 0.0
                    contrib = avg * (crit.weight or 0.0) / 100.0
                    sec = crit.section or _('(unsectioned)')
                    sections.setdefault(sec, {'rows': [], 'sub': 0.0})
                    sections[sec]['rows'].append(
                        '<tr><td style="padding-left:18px;">%s</td>'
                        '<td class="text-right">%.2f</td>'
                        '<td class="text-right">%g%%</td>'
                        '<td class="text-right">%.2f</td></tr>'
                        % (esc(crit.name), avg, crit.weight or 0.0, contrib))
                    sections[sec]['sub'] += contrib
                sec_html = ''
                for sec, data in sections.items():
                    sec_html += (
                        '<tr class="table-active"><td colspan="3"><b>%s</b>'
                        '</td><td class="text-right"><b>%.2f</b></td></tr>%s'
                        % (esc(sec), data['sub'], ''.join(data['rows'])))
                # committee weighting table
                comm_rows = ''
                for c in comms:
                    kind = rec._committee_kind(c)
                    bucket = (line.technical_score if kind == 'technical'
                              else line.commercial_score)
                    weight = c.weight or 0.0
                    comm_rows += (
                        '<tr><td>%s</td><td>%s</td>'
                        '<td class="text-right">%g%%</td>'
                        '<td class="text-right">%.2f</td></tr>'
                        % (esc(c.name or c.committee_type or ''),
                           esc(kind), weight, bucket))
                blocks.append(
                    '<div style="margin-bottom:16px;border:1px solid #e5e7eb;'
                    'border-radius:6px;padding:10px;">'
                    '<h4 style="margin:0 0 6px;">#%s &nbsp; %s '
                    '&nbsp;—&nbsp; overall <b>%.2f</b> '
                    '(technical %.2f × %g%% + commercial %.2f × %g%%)</h4>'
                    '<table class="table table-sm">'
                    '<thead><tr><th>%s</th><th class="text-right">%s</th>'
                    '<th class="text-right">%s</th>'
                    '<th class="text-right">%s</th></tr></thead>'
                    '<tbody>%s</tbody></table>'
                    '%s'
                    '<p class="small text-muted">%s</p>'
                    % (line.rank or '—', esc(line.vendor_name or ''),
                       line.combined_score, line.technical_score, tech_w,
                       line.commercial_score, comm_w,
                       _('Technical criterion / section'), _('Avg'),
                       _('Weight'), _('Contribution'), sec_html,
                       ('<table class="table table-sm"><thead><tr>'
                        '<th>%s</th><th>%s</th><th class="text-right">%s</th>'
                        '<th class="text-right">%s</th></tr></thead>'
                        '<tbody>%s</tbody></table>'
                        % (_('Committee'), _('Bucket'), _('Weight'),
                           _('Bucket score'), comm_rows)) if comm_rows
                       else '',
                       esc(_('Commercial score = lowest normalized price / '
                             'this price × 100. Weights are committee-'
                             'derived when committees exist, else the '
                             'configured combined weighting.'))))
            rec.score_breakdown_html = ''.join(blocks)

    @api.depends('state', 'technical_locked', 'commercial_opened',
                 'assignment_ids', 'score_ids.score', 'score_ids.is_revision',
                 'committee_ids.state', 'committee_ids.vote_ids',
                 'ranking_line_ids.rank', 'ranking_line_ids.combined_score')
    def _compute_dashboard(self):
        """The evaluation command centre (req 15): a live operational
        dashboard rather than a static report."""
        from odoo.tools import html_escape as esc

        def chip(label, tone):
            colors = {'ok': ('#d4edda', '#155724'),
                      'warn': ('#fff3cd', '#856404'),
                      'bad': ('#f8d7da', '#721c24'),
                      'muted': ('#e2e3e5', '#41464b')}
            bg, fg = colors.get(tone, colors['muted'])
            return ('<span style="display:inline-block;padding:1px 10px;'
                    'border-radius:10px;font-size:11px;font-weight:600;'
                    'background:%s;color:%s;">%s</span>'
                    % (bg, fg, esc(label)))

        def bar(done, total):
            pct = int(round(100.0 * done / total)) if total else 0
            tone = '#17a2b8' if pct < 100 else '#28a745'
            return ('<div style="background:#eef2f7;border-radius:6px;'
                    'height:16px;width:100%%;overflow:hidden;">'
                    '<div style="width:%d%%;background:%s;height:16px;">'
                    '</div></div>'
                    '<div class="small text-muted">%d / %d (%d%%)</div>'
                    % (pct, tone, done, total, pct))

        def donut(pct):
            """Inline SVG completion donut (r=15.915 -> circumference
            ~100, so the dash length IS the percentage)."""
            tone = ('#28a745' if pct >= 100
                    else '#17a2b8' if pct else '#adb5bd')
            return ('<svg width="40" height="40" viewBox="0 0 36 36">'
                    '<circle cx="18" cy="18" r="15.915" fill="none" '
                    'stroke="#eef2f7" stroke-width="5"/>'
                    '<circle cx="18" cy="18" r="15.915" fill="none" '
                    'stroke="%s" stroke-width="5" '
                    'stroke-dasharray="%d,100" stroke-linecap="round" '
                    'transform="rotate(-90 18 18)"/>'
                    '<text x="18" y="21.5" text-anchor="middle" '
                    'font-size="9" font-weight="700" fill="#41464b">'
                    '%d%%</text></svg>'
                    % (tone, min(pct, 100), pct))

        def committee_kind(committee):
            return 'commercial' if 'commercial' in (
                committee.committee_type or committee.name or ''
            ).strip().lower() else 'technical'

        for rec in self:
            eligible = rec._eligible_invitations()
            # scoring progress per (reviewer, criterion kind) — the kind
            # maps each reviewer's share onto their committee
            expected = 0
            exp_by, done_by = {}, {}
            for a in rec.assignment_ids:
                targets = a.invitation_id or eligible
                n = len(targets) or 0
                expected += n
                key = (a.evaluator_id, a.criterion_kind)
                exp_by[key] = exp_by.get(key, 0) + n
            originals = rec.score_ids.filtered(lambda s: not s.is_revision)
            done = len(originals)
            for s in originals:
                key = (s.evaluator_id, s.criterion_kind)
                done_by[key] = done_by.get(key, 0) + 1

            def slot(user, kind):
                exp = exp_by.get((user, kind), 0)
                return min(done_by.get((user, kind), 0), exp), exp

            # committees (+ overall scoring % per committee)
            comm_rows = ''
            for c in rec.committee_ids:
                kind = committee_kind(c)
                voting = c.voting_members()
                voted = c.vote_ids.mapped('member_id')
                cast = len(voting.filtered(lambda m: m in voted))
                c_done = c_exp = 0
                for m in voting:
                    d, exp = slot(m.user_id, kind)
                    c_done, c_exp = c_done + d, c_exp + exp
                c_pct = int(round(100.0 * c_done / c_exp)) if c_exp else 0
                state_tone = {'draft': 'muted', 'constituted': 'warn',
                              'closed': 'ok'}.get(c.state, 'muted')
                comm_rows += (
                    '<tr><td>%s</td><td>%s</td>'
                    '<td class="text-right">%g%%</td><td>%s</td>'
                    '<td class="text-right">%d / %d</td>'
                    '<td class="text-right">%d%%</td></tr>'
                    % (esc(c.name or c.committee_type or ''),
                       esc(c.committee_type or ''), c.weight or 0.0,
                       chip(dict(c._fields['state'].selection).get(
                           c.state, c.state), state_tone),
                       cast, len(voting), c_pct))

            # reviewers, grouped per committee, donut per reviewer
            def member_row(name, d, exp):
                pct = int(round(100.0 * d / exp)) if exp else 0
                return ('<tr><td style="width:48px;">%s</td><td>%s</td>'
                        '<td class="text-right">%d / %d</td><td>%s</td>'
                        '</tr>'
                        % (donut(pct), esc(name), d, exp,
                           chip(_('complete'), 'ok') if d >= exp and exp
                           else chip(_('outstanding'), 'warn')))

            rev_rows, seen = '', set()
            for c in rec.committee_ids:
                kind = committee_kind(c)
                member_rows = ''
                for m in c.voting_members():
                    d, exp = slot(m.user_id, kind)
                    if not exp:
                        continue
                    seen.add((m.user_id, kind))
                    member_rows += member_row(m.user_id.name or '', d, exp)
                if member_rows:
                    rev_rows += (
                        '<tr><td colspan="4" style="background:#f6f8fa;">'
                        '<b>%s</b></td></tr>%s'
                        % (esc(c.name or ''), member_rows))
            extra = ''
            for (user, kind) in sorted(
                    exp_by, key=lambda k: (k[0].name or '', k[1] or '')):
                if (user, kind) in seen:
                    continue
                d, exp = slot(user, kind)
                if exp:
                    extra += member_row(
                        '%s (%s)' % (user.name or '', kind or ''), d, exp)
            if extra:
                rev_rows += (
                    '<tr><td colspan="4" style="background:#f6f8fa;">'
                    '<b>%s</b></td></tr>%s'
                    % (esc(_('Assigned outside a committee')), extra))

            # ranking + recommendation
            ranked = rec.ranking_line_ids.filtered('qualified').sorted(
                lambda l: (l.rank or 999, -l.combined_score))
            rank_rows = ''
            for l in ranked:
                rank_rows += (
                    '<tr%s><td class="text-right">%s</td><td>%s</td>'
                    '<td class="text-right">%.2f</td>'
                    '<td class="text-right">%.2f</td>'
                    '<td class="text-right"><b>%.2f</b></td></tr>'
                    % (' style="background:#f3fbf5;"' if l.rank == 1 else '',
                       l.rank or '—', esc(l.vendor_name or ''),
                       l.technical_score, l.commercial_score,
                       l.combined_score))
            top = ranked[:1]
            if top:
                rec_banner = (
                    '<div style="border-left:5px solid #155724;'
                    'background:#d4edda;padding:10px 14px;border-radius:4px;'
                    'margin-bottom:12px;"><b>%s</b> %s — combined %.2f. %s'
                    '</div>'
                    % (_('Procurement recommendation:'),
                       esc(top.vendor_name or ''), top.combined_score,
                       esc(_('Subject to committee endorsement and award '
                             'approval.'))))
            else:
                rec_banner = (
                    '<div style="border-left:5px solid #856404;'
                    'background:#fff3cd;padding:10px 14px;border-radius:4px;'
                    'margin-bottom:12px;">%s</div>'
                    % esc(_('No ranked recommendation yet — complete '
                            'scoring and compute the ranking.')))

            # committee comments (endorsements + vote reasons)
            comments = []
            for c in rec.committee_ids:
                if c.endorsement:
                    comments.append('<li><b>%s</b> (%s): %s</li>' % (
                        esc(c.name or _('Committee')), esc(_('endorsement')),
                        esc(c.endorsement)))
                for v in c.vote_ids:
                    if v.reason:
                        comments.append('<li>%s — <i>%s</i>: %s</li>' % (
                            esc(c.name or ''),
                            esc(v.member_id.user_id.name or ''),
                            esc(v.reason)))
            comments_html = ('<ul>%s</ul>' % ''.join(comments)) if comments \
                else ('<p class="text-muted">%s</p>'
                      % esc(_('No committee comments yet.')))

            state_label = dict(rec._fields['state'].selection).get(
                rec.state, rec.state)
            rec.dashboard_html = (
                '%(rec_banner)s'
                '<div style="display:flex;gap:10px;flex-wrap:wrap;'
                'margin-bottom:12px;">%(kpis)s</div>'
                '<div style="display:flex;gap:20px;flex-wrap:wrap;">'
                '<div style="flex:1;min-width:280px;">'
                '<h4>%(prog_t)s</h4>%(prog)s'
                '<h4 style="margin-top:14px;">%(rev_t)s</h4>'
                '<table class="table table-sm"><thead><tr><th></th>'
                '<th>%(c_rev)s</th>'
                '<th class="text-right">%(c_done)s</th><th></th></tr></thead>'
                '<tbody>%(rev_rows)s</tbody></table></div>'
                '<div style="flex:1;min-width:280px;">'
                '<h4>%(comm_t)s</h4>'
                '<table class="table table-sm"><thead><tr><th>%(c_comm)s</th>'
                '<th>%(c_type)s</th><th class="text-right">%(c_w)s</th>'
                '<th>%(c_state)s</th><th class="text-right">%(c_votes)s</th>'
                '<th class="text-right">%(c_scored)s</th>'
                '</tr></thead><tbody>%(comm_rows)s</tbody></table></div>'
                '</div>'
                '<h4 style="margin-top:14px;">%(rank_t)s</h4>'
                '<table class="table table-sm"><thead><tr>'
                '<th class="text-right">#</th><th>%(c_vendor)s</th>'
                '<th class="text-right">%(c_tech)s</th>'
                '<th class="text-right">%(c_com)s</th>'
                '<th class="text-right">%(c_combined)s</th></tr></thead>'
                '<tbody>%(rank_rows)s</tbody></table>'
                '<h4 style="margin-top:14px;">%(comm_c_t)s</h4>%(comments)s'
            ) % {
                'rec_banner': rec_banner,
                'kpis': ''.join([
                    chip(_('State: %s') % state_label, 'muted'),
                    chip(_('Technical locked')
                         if rec.technical_locked
                         else _('Technical open'),
                         'ok' if rec.technical_locked else 'warn'),
                    chip(_('Commercial opened')
                         if rec.commercial_opened
                         else _('Commercial sealed'),
                         'ok' if rec.commercial_opened else 'muted'),
                    chip(_('%d bidder(s)') % len(eligible), 'muted'),
                    chip(_('%d qualified') % len(ranked), 'ok'),
                ]),
                'prog_t': _('Scoring progress'), 'prog': bar(done, expected),
                'rev_t': _('Reviewer completion'),
                'c_rev': _('Reviewer'), 'c_done': _('Scored'),
                'rev_rows': rev_rows or (
                    '<tr><td colspan="4" class="text-muted">%s</td></tr>'
                    % esc(_('No assignments yet.'))),
                'comm_t': _('Committees'),
                'c_comm': _('Committee'), 'c_type': _('Type'),
                'c_w': _('Weight'), 'c_state': _('State'),
                'c_votes': _('Votes'), 'c_scored': _('Scored'),
                'comm_rows': comm_rows or (
                    '<tr><td colspan="6" class="text-muted">%s</td></tr>'
                    % esc(_('No committees.'))),
                'rank_t': _('Vendor ranking'),
                'c_vendor': _('Vendor'), 'c_tech': _('Technical'),
                'c_com': _('Commercial'), 'c_combined': _('Combined'),
                'rank_rows': rank_rows or (
                    '<tr><td colspan="5" class="text-muted">%s</td></tr>'
                    % esc(_('No ranking computed yet.'))),
                'comm_c_t': _('Committee comments'),
                'comments': comments_html,
            }

    def action_reopen_technical(self):
        """Merge plan 4.4: APPROVED-CORRECTION reopen — the chair unlocks
        a locked technical stage BEFORE any commercial opening, with a
        documented correction reason; guardian-flagged (the lock is a
        protected event)."""
        for rec in self:
            if not rec.technical_locked:
                rec._raise('TND-001',
                           _('the technical stage is not locked.'),
                           _('No action needed.'),
                           _('Committee Chairperson'))
            if rec.commercial_opened or rec.opening_authorized_by_id:
                rec._raise(
                    'TND-001',
                    _('the bid-opening ceremony already started — the '
                      'technical stage can no longer reopen.'),
                    _('Corrections after opening require a new evaluation '
                      'cycle with its own governance.'),
                    _('Committee Chairperson'))
            chair = rec.committee_id.member_ids.filtered(
                lambda m: m.role == 'chair' and m.active)
            if not self.env.su \
                    and self.env.user not in chair.mapped('user_id') \
                    and not self.env.user.has_group(
                        'beast_proc_core.group_beast_admin'):
                rec._raise(
                    'APR-001',
                    _('reopening the locked technical stage is the '
                      'committee chairperson\'s decision.'),
                    _('Route the correction to the chair.'),
                    _('Committee Chairperson'))
            reason = (rec.reopen_reason or '').strip()
            if not reason:
                rec._raise(
                    'ATT-001',
                    _('an approved correction requires a documented '
                      'reason.'),
                    _('Fill "Reopen Reason", then reopen.'),
                    _('Committee Chairperson'))
            rec.write({'technical_locked': False,
                       'technical_locked_at': False})
            rec.beast_audit(
                'EVA-TECH-REOPEN', guardian_flag=True,
                new_value='reopened',
                reason=_('Locked technical stage REOPENED (approved '
                         'correction) by %s: %s')
                       % (self.env.user.name, reason))
        return True

    def action_authorize_opening(self):
        """Dual control step 1 (merge plan 4.2): a Bid Opener AUTHORIZES
        the ceremony; a DIFFERENT Bid Opener executes it. SoD-02 applies
        to the authorizer too."""
        now = fields.Datetime.now()
        for rec in self:
            if not rec.technical_locked:
                rec._raise(
                    'TND-001',
                    _('commercial opening before technical lock is '
                      'forbidden — the technical stage of %s is not '
                      'locked.') % rec.tender_id.reference,
                    _('Complete and lock the technical evaluation first.'),
                    _('Bid Opener'))
            if rec.commercial_opened:
                rec._raise(
                    'TND-001',
                    _('the commercial envelopes were already opened.'),
                    _('No action needed.'), _('Bid Opener'))
            if rec.opening_authorized_by_id:
                rec._raise(
                    'TND-001',
                    _('the opening is already authorized by %s — a '
                      'DIFFERENT Bid Opener now executes it.')
                    % rec.opening_authorized_by_id.name,
                    _('Run "Open Commercial Envelopes" as another Bid '
                      'Opener.'), _('Bid Opener'))
            assert_group(
                self.env, 'beast_proc_core.group_role_bid_opener',
                _('Authorizing the bid opening'), _('Bid Opener'),
                reference=rec.tender_id.reference)
            self.env['beast.sod.rule'].assert_different_user(
                rec.tender_id, rec.tender_id.released_by_id, 'SOD-02',
                _('Authorizing the bid-opening ceremony'))
            rec.write({'opening_authorized_by_id': self.env.uid,
                       'opening_authorized_at': now})
            rec.beast_audit(
                'EVA-OPEN-AUTH',
                reason=_('Bid-opening ceremony AUTHORIZED by %s (dual '
                         'control step 1 of 2) — a different Bid Opener '
                         'executes the opening.') % self.env.user.name)
        return True

    def action_open_commercial(self):
        """The Bid Opener ceremony (flow 9.9 step 1) — protected invariants:

        * requires ``technical_locked`` (TND-001: no commercial opening
          before technical lock);
        * acting user must be a Bid Opener (APR-001);
        * SoD-02: never the tender preparer —
          ``beast.sod.rule.check_action(tender, 'OPEN-BID')`` blocks the
          user who wrote the TND-RELEASE audit event;
        * ONLY technically qualified invitations are opened; every other
          commercial envelope stays sealed forever;
        * each opening writes an immutable OPEN-BID audit event carrying
          the sealed payload hash.
        """
        Audit = self.env['beast.audit.event']
        now = fields.Datetime.now()
        for rec in self:
            if not rec.technical_locked:
                rec._raise(
                    'TND-001',
                    _('commercial opening before technical lock is '
                      'forbidden — the technical stage of %s is not '
                      'locked.') % rec.tender_id.reference,
                    _('Complete and lock the technical evaluation first.'),
                    _('Bid Opener'))
            if rec.commercial_opened:
                rec._raise(
                    'TND-001',
                    _('the commercial envelopes were already opened — the '
                      'opening event is immutable.'),
                    _('No action needed.'), _('Bid Opener'))
            assert_group(
                self.env, 'beast_proc_core.group_role_bid_opener',
                _('Opening commercial envelopes'), _('Bid Opener'),
                reference=rec.tender_id.reference)
            # SoD-02: the preparer (TND-RELEASE author) never opens bids.
            self.env['beast.sod.rule'].check_action(
                rec.tender_id, 'OPEN-BID')
            self.env['beast.sod.rule'].assert_different_user(
                rec.tender_id, rec.tender_id.released_by_id, 'SOD-02',
                _('Opening the sealed commercial envelopes'))
            # dual control (merge plan 4.2): authorized first, executed by
            # a DIFFERENT Bid Opener
            if not rec.opening_authorized_by_id:
                rec._raise(
                    'TND-001',
                    _('dual control: the ceremony requires a PRIOR '
                      'authorization by a Bid Opener.'),
                    _('Use "Authorize Opening" first — a DIFFERENT Bid '
                      'Opener then executes.'), _('Bid Opener'))
            if rec.opening_authorized_by_id.id == self.env.uid:
                rec._raise(
                    'TND-001',
                    _('dual control: %s authorized the ceremony and cannot '
                      'also execute it.') % self.env.user.name,
                    _('A DIFFERENT Bid Opener executes the opening.'),
                    _('Bid Opener'))
            # P-2: the ceremony consumes the RECORDED confirmation —
            # confirmed-vs-recomputed divergence blocks with a guardian
            # flag (a score/threshold change after confirmation must be
            # re-confirmed, never silently absorbed).
            if not rec.qualification_confirmed_at:
                rec._raise(
                    'TND-001',
                    _('the qualifying vendors of %s are not yet '
                      'CONFIRMED BY PROCUREMENT — policy sequence: '
                      'technical conclusion → recorded confirmation → '
                      'commercial opening.') % rec.tender_id.reference,
                    _('Run "Confirm Qualified" first.'),
                    _('Procurement'))
            live = rec._get_qualified_invitations()
            qualified = rec.confirmed_qualified_ids
            if set(live.ids) != set(qualified.ids):
                Audit.log(
                    rec._name, rec.id, 'EVA-QUAL-DIVERGENCE',
                    guardian_flag=True,
                    reason=_('Confirmed qualifying set differs from the '
                             'live recomputation at opening (confirmed: '
                             '%s / live: %s) — opening blocked.')
                    % (', '.join(qualified.mapped(
                        'vendor_profile_id.partner_id.name')) or '-',
                       ', '.join(live.mapped(
                           'vendor_profile_id.partner_id.name')) or '-'))
                rec._raise(
                    'TND-001',
                    _('the confirmed qualifying set no longer matches '
                      'the technical results — something changed after '
                      'confirmation (Guardian alerted).'),
                    _('Procurement re-confirms the qualifying vendors, '
                      'then the ceremony reruns.'),
                    _('Procurement'))
            opened_subs = self.env['beast.bid.submission']
            for invitation in qualified:
                submissions = rec.tender_id.submission_ids.filtered(
                    lambda s: s.invitation_id == invitation
                    and s.envelope == 'commercial' and not s.superseded
                    and s.state == 'sealed')
                for submission in submissions:
                    # checksum reconciliation against the seal (4.2):
                    # tampered content NEVER opens silently
                    if not submission.verify_seal():
                        Audit.log(
                            submission._name, submission.id,
                            'SUB-SEAL-MISMATCH', guardian_flag=True,
                            new_value=submission.payload_hash,
                            reason=_('CHECKSUM MISMATCH at opening: the '
                                     'stored content of %s no longer '
                                     'matches the sealed hash — opening '
                                     'aborted, Guardian alerted.')
                                   % submission.display_name)
                        rec._raise(
                            'TND-001',
                            _('checksum mismatch on %s — the stored '
                              'content does not match the hash sealed at '
                              'close. The opening is aborted and the '
                              'incident is guardian-flagged.')
                            % submission.display_name,
                            _('Investigate the integrity incident before '
                              'any envelope opens.'), _('Bid Opener'))
                    submission.with_context(beast_bid_opening=True).write({
                        'opened': True,
                        'opened_at': now,
                        'opened_by_id': self.env.uid,
                    })
                    # Immutable opening record (hash reconciliation).
                    Audit.log(
                        submission._name, submission.id, 'OPEN-BID',
                        new_value=submission.payload_hash,
                        reason=_('Commercial envelope opened by %s '
                                 '(technically qualified vendor %s). '
                                 'Sealed payload hash recorded for '
                                 'reconciliation.')
                               % (self.env.user.name,
                                  invitation.vendor_profile_id
                                  .partner_id.name))
                    opened_subs |= submission
                # Track E: the COST SHEET is the cost-sheet-era price
                # vehicle — it joins the same ceremony (hardening, external
                # review 2026-07-23): its fingerprint is stamped here and
                # ranking consumes the anticipated true cost only while the
                # live content still matches (sealed-hash reconciliation
                # equivalent).
                if invitation.sudo().cost_line_ids:
                    fingerprint = invitation.sudo()._cost_sheet_fingerprint()
                    invitation.sudo().write(
                        {'cost_sheet_hash': fingerprint})
                    Audit.log(
                        invitation._name, invitation.id, 'OPEN-COSTSHEET',
                        new_value=fingerprint,
                        reason=_('Cost sheet opened with the commercial '
                                 'ceremony by %s (technically qualified '
                                 'vendor %s) — fingerprint recorded for '
                                 'reconciliation at ranking.')
                               % (self.env.user.name,
                                  invitation.vendor_profile_id
                                  .partner_id.name))
            sealed_forever = rec._eligible_invitations() - qualified
            rec.write({
                'commercial_opened': True,
                'commercial_opened_at': now,
                'commercial_opened_by_id': self.env.uid,
            })
            rec.beast_audit(
                'EVA-COMM-OPEN',
                new_value='%s submission(s) opened' % len(opened_subs),
                reason=_('Commercial opening ceremony by %s (Bid Opener, '
                         'SoD-02 verified against the preparer). Opened: '
                         '%s. NOT opened — commercial envelopes stay '
                         'sealed forever: %s.')
                       % (self.env.user.name,
                          ', '.join(qualified.mapped(
                              'vendor_profile_id.partner_id.name'))
                          or _('none'),
                          ', '.join(sealed_forever.mapped(
                              'vendor_profile_id.partner_id.name'))
                          or _('none')))
        return True

    # ------------------------------------------------------------------
    # Combined ranking (flow 9.9 — no black-box scoring)
    # ------------------------------------------------------------------
    @staticmethod
    def _committee_kind(committee):
        """Which score bucket a committee contributes to: 'commercial' when
        its type says so, else 'technical' (Operations/Finance/Safety/… all
        assess the technical envelope)."""
        label = (committee.committee_type or committee.name or '').lower()
        return 'commercial' if 'commercial' in label else 'technical'

    def _committee_weight_split(self):
        """When the evaluation has weighted committees (req 14), the
        committee weights ARE the technical/commercial split — one
        authoritative weighting, not a second system. Returns
        (tech_w, comm_w) normalised to 100, or None when there are no
        committees covering both buckets (then the configured
        combined_weights applies)."""
        self.ensure_one()
        comms = self.committee_ids
        if not comms:
            return None
        tech = sum(c.weight or 0.0 for c in comms
                   if self._committee_kind(c) == 'technical')
        comm = sum(c.weight or 0.0 for c in comms
                   if self._committee_kind(c) == 'commercial')
        total = tech + comm
        if total <= 0 or tech <= 0 or comm <= 0:
            return None  # not a clean tech+commercial split → use the param
        return tech / total * 100.0, comm / total * 100.0

    def _combined_weights(self):
        # Frozen goalposts win: once the tender froze the T/C split at release
        # approval, an admin editing the live config param (or reconfiguring
        # committee weights) cannot move the ranking weighting after release.
        frozen = (self.tender_id.combined_weights or '').strip()
        if frozen:
            try:
                parts = [float(p) for p in frozen.split(',')[:2]]
                if len(parts) == 2 and parts[0] > 0 and parts[1] > 0:
                    return parts[0], parts[1]
            except (TypeError, ValueError):
                pass
        # R7 (amendment A1): the committee split NO LONGER overrides the
        # final ratio — the policy 60/40 lives in the config param (the
        # config-first escape hatch); committee weights stay what they
        # are: internal committee structure.
        raw = self.env['ir.config_parameter'].sudo().get_param(
            PARAM_COMBINED_WEIGHTS, '60,40')
        try:
            parts = [float(p) for p in raw.split(',')[:2]]
            if len(parts) != 2:
                raise ValueError(raw)
            return parts[0], parts[1]
        except (TypeError, ValueError):
            return 60.0, 40.0

    def _commercial_price(self, invitation, price_field):
        """Extract the bid price from the OPENED commercial submission's
        structured response (field name is configuration)."""
        self.ensure_one()
        submission = self.tender_id.submission_ids.filtered(
            lambda s: s.invitation_id == invitation
            and s.envelope == 'commercial' and not s.superseded
            and s.opened)[:1]
        if not submission:
            self._raise(
                'ATT-001',
                _('no opened commercial submission exists for %s — the '
                  'commercial opening ceremony must precede ranking.')
                % invitation.vendor_profile_id.partner_id.name,
                _('Run the commercial opening first.'), _('Bid Opener'))
        try:
            raw = json.loads(submission.response_json or '{}').get(
                price_field)
            price = float(raw)
        except (TypeError, ValueError):
            price = None
        if price is None or price <= 0:
            self._raise(
                'ATT-001',
                _('the commercial response of %s carries no usable price '
                  'in field "%s" (configuration '
                  'beast_evaluation.price_field).')
                % (invitation.vendor_profile_id.partner_id.name,
                   price_field),
                _('Record a manual normalized price on the ranking line '
                  '(price notes mandatory), or fix the configured price '
                  'field.'), _('Commercial Evaluator'))
        # merge plan 4.4: FX conversion into the evaluation currency —
        # the bid's currency answer (configurable field) drives it
        currency_field = self.env['ir.config_parameter'].sudo().get_param(
            'beast_evaluation.currency_field', 'Currency')
        target = self.evaluation_currency_id             or self.tender_id.company_id.currency_id
        code = str(json.loads(submission.response_json or '{}').get(
            currency_field) or '').strip().upper()
        if code and target and code != target.name:
            source = self.env['res.currency'].with_context(
                active_test=False).search([('name', '=', code)], limit=1)
            if not source:
                self._raise(
                    'ATT-001',
                    _('the commercial response of %s names an unknown '
                      'currency "%s" — conversion into %s is impossible.')
                    % (invitation.vendor_profile_id.partner_id.name,
                       code, target.name),
                    _('Fix the currency answer via moderation/manual '
                      'normalization, or extend the currency list.'),
                    _('Commercial Evaluator'))
            original = price
            rate_date = (submission.submitted_at
                         or fields.Datetime.now()).date()
            price = source._convert(
                original, target,
                self.tender_id.company_id or self.env.company, rate_date)
            self.beast_audit(
                'EVA-FX-CONVERT',
                new_value='%.2f %s' % (price, target.name),
                reason=_('Commercial figure of %s converted for '
                         'comparison: %.2f %s -> %.2f %s (company rate of '
                         '%s).')
                       % (invitation.vendor_profile_id.partner_id.name,
                          original, code, price, target.name, rate_date))
        return price, submission

    def action_compute_ranking(self):
        """Compute the technical / commercial / combined ranking with a
        full human-readable calculation basis per line (AC: no black-box
        scoring; arithmetic reconciles). Only technically qualified
        invitations receive commercial + combined scores; the others get
        a technical-only line whose basis documents the disqualification.
        """
        Line = self.env['beast.ranking.line']
        for rec in self:
            if not rec.technical_locked or not rec.commercial_opened:
                rec._raise(
                    'TND-001',
                    _('the combined ranking requires the technical lock '
                      'AND the commercial opening (locked: %s, opened: '
                      '%s).') % (rec.technical_locked,
                                 rec.commercial_opened),
                    _('Lock the technical stage, open the commercial '
                      'envelopes, then rank.'), _('Committee Chairperson'))
            if rec.state not in ('in_progress',):
                rec._raise(
                    'TND-001',
                    _('the ranking is recalculated only while the '
                      'evaluation is in progress (state: %s) — after '
                      'completion it changes only through an approved '
                      'correction.') % rec.state,
                    _('No action needed.'), _('Committee Chairperson'))
            price_field = self.env['ir.config_parameter'].sudo().get_param(
                PARAM_PRICE_FIELD, 'total_price')
            tech_w, comm_w = rec._combined_weights()
            qualified = rec._get_qualified_invitations()
            eligible = rec._eligible_invitations()
            existing = {l.invitation_id: l for l in rec.ranking_line_ids}

            def upsert(invitation, vals):
                line = existing.get(invitation)
                if line:
                    line.with_context(beast_ranking_engine=True).write(vals)
                else:
                    line = Line.with_context(
                        beast_ranking_engine=True).create(dict(
                            vals, evaluation_id=rec.id,
                            invitation_id=invitation.id))
                    existing[invitation] = line
                return line

            # Prices (respecting documented manual normalization overrides)
            prices = {}
            for invitation in qualified:
                line = existing.get(invitation)
                if line and line.price_override:
                    prices[invitation] = (line.normalized_price, None)
                elif invitation.sudo().cost_line_ids:
                    # Track E: the priced bid is the ANTICIPATED TRUE COST
                    # (direct quoted + operational/indirect cost lines). sudo:
                    # engine computation over bid content — the ranking actor
                    # (committee chair) holds no beast.cost.line ACL.
                    # Hardening (external review 2026-07-23): the cost sheet
                    # is consumed ONLY through the ceremony fingerprint —
                    # unstamped = never opened (sealed forever, like an
                    # unopened envelope); a mismatch = tampering after the
                    # opening and never prices silently.
                    inv_sudo = invitation.sudo()
                    if not inv_sudo.cost_sheet_hash:
                        rec._raise(
                            'TND-001',
                            _('the cost sheet of %s was never opened with '
                              'the commercial ceremony — it has no C1 '
                              'price basis.')
                            % invitation.vendor_profile_id.partner_id.name,
                            _('Only ceremony-opened bid content is '
                              'rankable.'), _('Bid Opener'))
                    if inv_sudo._cost_sheet_fingerprint() \
                            != inv_sudo.cost_sheet_hash:
                        rec.beast_audit(
                            'SEC-COSTSHEET-TAMPER', guardian_flag=True,
                            new_value=inv_sudo.cost_sheet_hash,
                            reason=_('FINGERPRINT MISMATCH at ranking: the '
                                     'cost sheet of %s no longer matches '
                                     'the hash stamped at the commercial '
                                     'opening — ranking aborted, Guardian '
                                     'alerted.')
                                   % invitation.vendor_profile_id
                                   .partner_id.name)
                        rec._raise(
                            'TND-001',
                            _('fingerprint mismatch on the cost sheet of '
                              '%s — the content changed after the '
                              'commercial opening. Ranking is aborted and '
                              'the incident is guardian-flagged.')
                            % invitation.vendor_profile_id.partner_id.name,
                            _('Investigate the integrity incident before '
                              'ranking.'), _('Committee Chairperson'))
                    prices[invitation] = (
                        inv_sudo.anticipated_true_cost, 'true_cost')
                else:
                    prices[invitation] = rec._commercial_price(
                        invitation, price_field)
            lowest = min(p[0] for p in prices.values()) if prices else 0.0

            ranked = []
            for invitation in eligible:
                trace = []
                tech_score = rec._technical_score(invitation, trace=trace)
                basis = [
                    _('Technical score = sum(avg effective score x '
                      'criterion weight / 100) over technical criteria '
                      '(effective score = latest moderation revision, '
                      'original retained):'),
                    '; '.join(trace),
                    _('=> technical %.2f (pass threshold %.2f from '
                      'configuration %s).')
                    % (tech_score, rec.technical_pass_threshold,
                       PARAM_TECH_THRESHOLD),
                ]
                if invitation not in qualified:
                    why = (_('effective disqualifying score present')
                           if rec._is_disqualified(invitation)
                           else _('weighted technical score %.2f is below '
                                  'the pass threshold %.2f')
                           % (tech_score, rec.technical_pass_threshold))
                    basis.append(
                        _('NOT TECHNICALLY QUALIFIED — %s. The commercial '
                          'envelope remains sealed forever; no commercial '
                          'or combined score is computed.') % why)
                    upsert(invitation, {
                        'technical_score': tech_score,
                        'commercial_score': 0.0,
                        'combined_score': 0.0,
                        'rank': 0,
                        'qualified': False,
                        'calculation_basis': '\n'.join(basis),
                    })
                    continue
                price, price_src = prices[invitation]
                if price_src is None:
                    line = existing.get(invitation)
                    basis.append(
                        _('Commercial price basis: MANUAL NORMALIZED PRICE '
                          '%.2f (override — assumptions documented in the '
                          'price notes: %s).')
                        % (price, line.price_notes or ''))
                elif price_src == 'true_cost':
                    basis.append(
                        _('Commercial price basis: ANTICIPATED TRUE COST '
                          '%.2f (direct quoted cost + operational/indirect '
                          'cost lines — Track E cost sheet).') % price)
                else:
                    basis.append(
                        _('Commercial price basis: normalized price %.2f '
                          'taken from the opened commercial response field '
                          '"%s" (configuration %s).')
                        % (price, price_field, PARAM_PRICE_FIELD))
                comm_trace = []
                comm_score = rec._commercial_score(
                    invitation, price, lowest, trace=comm_trace)
                basis.append(
                    _('Commercial score (weighted commercial scorecard, '
                      'C1 price + committee-scored C2..): %s => %.2f.')
                    % ('; '.join(comm_trace), comm_score))
                combined = (tech_score * tech_w / 100.0
                            + comm_score * comm_w / 100.0)
                weight_source = (
                    _('the tender-frozen split')
                    if (rec.tender_id.combined_weights or '').strip()
                    else _('configuration %s (policy 60/40)')
                    % PARAM_COMBINED_WEIGHTS)
                basis.append(
                    _('Combined = technical %.2f x %.1f%% + commercial '
                      '%.2f x %.1f%% = %.2f (weights from %s — never '
                      'hardcoded).')
                    % (tech_score, tech_w, comm_score, comm_w, combined,
                       weight_source))
                line = upsert(invitation, {
                    'technical_score': tech_score,
                    'normalized_price': price,
                    'commercial_score': comm_score,
                    'combined_score': combined,
                    'qualified': True,
                    'calculation_basis': '\n'.join(basis),
                })
                ranked.append(line)
            # Rank the qualified lines by combined score (descending).
            ranked.sort(key=lambda l: (-l.combined_score,
                                       -l.technical_score, l.id))
            for position, line in enumerate(ranked, start=1):
                line.with_context(beast_ranking_engine=True).write(
                    {'rank': position})
            rec.beast_audit(
                'EVA-RANKING',
                new_value='; '.join(
                    '%s: combined %.2f (rank %s)'
                    % (l.vendor_name, l.combined_score, l.rank)
                    for l in ranked) or _('no qualified line'),
                reason=_('Combined ranking computed: weights %s/%s '
                         '(configuration), price field "%s", threshold '
                         '%s. Full calculation basis recorded on every '
                         'line — no black-box scoring.')
                       % (('%g' % tech_w), ('%g' % comm_w), price_field,
                          rec.technical_pass_threshold))
        return True

    def action_complete(self):
        for rec in self:
            if rec.state != 'in_progress':
                rec._raise(
                    'TND-001',
                    _('completion applies to an in-progress evaluation '
                      '(state: %s) — open moderations must be resolved '
                      'first.') % rec.state,
                    _('Resolve the current stage first.'),
                    _('Committee Chairperson'))
            if not rec.ranking_line_ids:
                rec._raise(
                    'TND-001',
                    _('the combined ranking has not been computed.'),
                    _('Compute the ranking, then complete.'),
                    _('Committee Chairperson'))
            rec.write({'state': 'completed'})
            rec.beast_audit('EVA-COMPLETE', new_value='completed')
        return True

    def action_lock(self):
        """Final lock — the record the award module (Phase 8) builds on."""
        for rec in self:
            if rec.state != 'completed':
                rec._raise(
                    'TND-001',
                    _('only a completed evaluation can be locked '
                      '(state: %s).') % rec.state,
                    _('Complete the evaluation first.'),
                    _('Committee Chairperson'))
            rec.write({'state': 'locked'})
            rec.beast_audit(
                'EVA-LOCK', new_value='locked',
                reason=_('Evaluation locked — final; feeds the award '
                         'flow.'))
        return True

    def action_view_committee(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Committee'),
            'res_model': 'beast.committee',
            'view_mode': 'form',
            'res_id': self.committee_id.id,
        }

    def action_view_closure_pack(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Closure Pack'),
            'res_model': 'beast.closure.pack',
            'view_mode': 'tree,form',
            'domain': [('committee_id', '=', self.committee_id.id)],
            'context': {'default_committee_id': self.committee_id.id},
        }


class BeastEvaluationAssignment(models.Model):
    """Scoring assignment — scores exist ONLY through assignments: an
    evaluator may score exactly the criteria (and optionally the single
    bidder) assigned here (APR-001 elsewhere)."""
    _name = 'beast.evaluation.assignment'
    _description = 'BEAST PROC Evaluation Assignment'
    _order = 'evaluation_id, id'

    evaluation_id = fields.Many2one(
        'beast.evaluation', required=True, ondelete='cascade', index=True)
    evaluator_id = fields.Many2one(
        'res.users', string='Evaluator', required=True, ondelete='restrict')
    criterion_id = fields.Many2one(
        'beast.tender.criterion', string='Criterion', required=True,
        ondelete='restrict')
    criterion_kind = fields.Selection(
        related='criterion_id.kind', store=True, readonly=True,
        string='Kind')
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', string='Bidder (empty = all)',
        ondelete='restrict',
        help="Restrict the assignment to a single bidder; empty means the "
             "evaluator scores this criterion for every bidder.")

    def name_get(self):
        return [(rec.id, '%s / %s%s' % (
            rec.evaluator_id.name, rec.criterion_id.name,
            ' / %s' % rec.invitation_id.vendor_profile_id.partner_id.name
            if rec.invitation_id else '')) for rec in self]

    @api.constrains('evaluation_id', 'criterion_id', 'invitation_id')
    def _check_tender_consistency(self):
        for rec in self:
            tender = rec.evaluation_id.tender_id
            if rec.criterion_id.tender_id != tender:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('criterion "%s" belongs to another tender — '
                             'assignments only reference the evaluated '
                             'tender\'s frozen criteria.')
                           % rec.criterion_id.name,
                    required_action=_('Pick a criterion of tender %s.')
                                    % tender.reference,
                    owner=_('Tender Administrator'),
                    reference=tender.reference)
            if rec.invitation_id and rec.invitation_id.tender_id != tender:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the assigned bidder is not invited to tender '
                             '%s.') % tender.reference,
                    required_action=_('Pick an invitation of this tender.'),
                    owner=_('Tender Administrator'),
                    reference=tender.reference)

    def _assert_not_locked(self, evaluations):
        for evaluation in evaluations:
            if evaluation.technical_locked:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the technical stage of %s is locked — '
                             'assignments are frozen with it.')
                           % evaluation.tender_id.reference,
                    required_action=_('Assignments change only before the '
                                      'technical lock.'),
                    owner=_('Committee Chairperson'),
                    reference=evaluation.tender_id.reference)

    @api.model_create_multi
    def create(self, vals_list):
        evaluations = self.env['beast.evaluation'].browse(
            [v['evaluation_id'] for v in vals_list
             if v.get('evaluation_id')])
        self._assert_not_locked(evaluations)
        return super().create(vals_list)

    def write(self, vals):
        self._assert_not_locked(self.mapped('evaluation_id'))
        return super().write(vals)

    def unlink(self):
        self._assert_not_locked(self.mapped('evaluation_id'))
        return super().unlink()
