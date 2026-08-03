# -*- coding: utf-8 -*-
"""Evaluation committee — composition, COI, quorum (flows 9.8/9.10).

PROTECTED INVARIANT — quorum + COI before access: no evaluation starts
before the committee is CONSTITUTED, and constitution demands a complete
COI declaration from EVERY member (ATT-001), a single chair, a single
non-voting secretary, and at least ``quorum_count`` voting members
(THR-001, configurable 3/5/7 — odd number recommended as a visible note,
never a block). Members with a declared conflict of interest MUST be
replaced by a declared alternate before constitution; the conflicted row
is deactivated but retained (append-only history — nothing is deleted).
"""
from odoo import api, fields, models, _

COMMITTEE_STATES = [
    ('draft', 'Draft'),
    ('constituted', 'Constituted'),
    ('closed', 'Closed'),
]

MEMBER_ROLES = [
    ('chair', 'Chairperson'),
    ('secretary', 'Secretary (non-voting)'),
    ('voting', 'Voting Member'),
    ('observer', 'Observer (read-only)'),
]

#: Roles that carry a vote (the chair votes; the secretary never does).
VOTING_ROLES = ('chair', 'voting')


class BeastCommittee(models.Model):
    # NB: the model id stays 'beast.committee' (no rename); the LABEL is
    # "Committee Review" — this record is what a committee DID on one tender
    # (its members-for-this-tender, votes, scores, COI, decision), not the
    # standing committee itself. The standing body is beast.committee.template
    # ("Committee").
    _name = 'beast.committee'
    _description = 'BEAST PROC Committee Review'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    tender_id = fields.Many2one(
        'beast.tender.event', string='Tender', required=True,
        ondelete='restrict', index=True)
    evaluation_id = fields.Many2one(
        'beast.evaluation', string='Evaluation', ondelete='cascade',
        index=True,
        help="The evaluation this committee belongs to. An evaluation may "
             "have several weighted committees (Technical, Commercial, "
             "Operations, Finance, Safety).")
    name = fields.Char(
        help="Committee name (e.g. Technical Committee). Multiple "
             "committees can serve one evaluation.")
    committee_type = fields.Char(
        help="e.g. Technical / Commercial / Operations / Finance / Safety.")
    weight = fields.Float(
        default=100.0,
        help="This committee's weight in the overall supplier score "
             "(scoring committee weights total 100 across the evaluation; "
             "the weighted aggregation is applied by the evaluation "
             "ranking). Weight 0 = a non-scoring ENGAGEMENT committee, "
             "excluded from the weighted score.")
    state = fields.Selection(
        COMMITTEE_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False)
    quorum_count = fields.Integer(
        string='Quorum (voting members)', default=3, required=True,
        tracking=True,
        help="Configurable 3/5/7 — the minimum number of voting members "
             "(chair included). Must be at least 3 (THR-001); an odd "
             "number is recommended (visible note, never a block).")
    quorum_note = fields.Char(
        compute='_compute_quorum_note', string='Quorum Recommendation',
        help="Non-blocking recommendation: committees decide better with "
             "an odd number of voting members.")
    source_template_id = fields.Many2one(
        'beast.committee.template', string='Standing Committee',
        help="Pick a standing (reusable) committee to load its members, "
             "head, type and quorum in one go — no re-adding people on "
             "every review. Loading REPLACES the current member lines "
             "(draft committees only). Members still declare COI per "
             "review.")
    member_ids = fields.One2many(
        'beast.committee.member', 'committee_id', string='Members')
    vote_ids = fields.One2many(
        'beast.committee.vote', 'committee_id', string='Votes')
    closure_pack_ids = fields.One2many(
        'beast.closure.pack', 'committee_id', string='Closure Pack')
    voting_closed = fields.Boolean(readonly=True, copy=False, tracking=True)
    endorsement = fields.Text(
        copy=False,
        help="Chair endorsement statement — mandatory to close the "
             "committee. The chair endorses the outcome; individual votes "
             "are never replaced (flow 9.10).")
    endorsed_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    endorsed_at = fields.Datetime(readonly=True, copy=False)
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)

    # --- approving committee + decision (req: not every committee approves;
    #     that is configured on the template) ---
    is_approving = fields.Boolean(
        string='Approving Committee',
        help="Configured on the committee template. Only an approving "
             "committee's chair can approve/reject the outcome; other "
             "committees are evaluate/score-only.")
    decision = fields.Selection(
        [('pending', 'Pending'), ('approved', 'Approved'),
         ('rejected', 'Rejected')], default='pending', copy=False,
        tracking=True)
    decision_reason = fields.Text(
        copy=False,
        help="Mandatory when the chair's decision goes AGAINST the computed "
             "weighted score.")
    decided_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    decided_at = fields.Datetime(readonly=True, copy=False)
    delegate_member_id = fields.Many2one(
        'beast.committee.member', string='Chair Delegate', copy=False,
        domain="[('committee_id', '=', id), ('active', '=', True)]",
        help="A member the chair has delegated to; the delegate then acts "
             "with the chair's level of access.")

    # Multiple committees per tender/evaluation are now supported (weighted
    # committee-based evaluation, reqs 13-14) — the old unique(tender_id)
    # constraint is intentionally removed.

    def init(self):
        """Drop the legacy one-committee-per-tender constraint (Odoo does
        not always reconcile removed _sql_constraints); multiple weighted
        committees per tender/evaluation are now the model."""
        self.env.cr.execute(
            "ALTER TABLE beast_committee DROP CONSTRAINT IF EXISTS "
            "beast_committee_tender_uniq")

    def name_get(self):
        result = []
        for rec in self:
            label = rec.name or _('Committee %s') % (
                rec.tender_id.reference or rec.id)
            result.append((rec.id, label))
        return result

    @api.depends('quorum_count')
    def _compute_quorum_note(self):
        for rec in self:
            if rec.quorum_count and rec.quorum_count % 2 == 0:
                rec.quorum_note = _(
                    'An even quorum (%s) is configured — an odd number '
                    '(3/5/7) is recommended to avoid tied votes.'
                ) % rec.quorum_count
            else:
                rec.quorum_note = False

    @api.constrains('quorum_count')
    def _check_quorum_count(self):
        for rec in self:
            if rec.quorum_count < 3:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('the committee quorum is %s — the configurable '
                             'minimum is 3 voting members (3/5/7).')
                           % rec.quorum_count,
                    required_action=_('Set the quorum to at least 3 voting '
                                      'members.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.tender_id.reference)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _vote_tiebreak_only(self):
        """Config beast_evaluation.vote_tiebreak_only: committee voting is
        demanded only as a TIE-BREAKER. The members' judgement already
        lives in their scores — every vendor is fully scored by closure
        time — so when the ranking has a clear leader, voting is waived
        (audited). Chair endorsement stays mandatory either way."""
        return (self.env['ir.config_parameter'].sudo().get_param(
            'beast_evaluation.vote_tiebreak_only', '0').strip().lower()
            in ('1', 'true', 'yes'))

    def _tied_top_vendors(self):
        """Vendor names tied at the top of the qualified ranking — empty
        when the scores decide. With no ranking yet (or fewer than two
        qualified lines) there is nothing a vote could break."""
        self.ensure_one()
        evaluation = self.evaluation_id or self.env[
            'beast.evaluation'].sudo().search(
            [('tender_id', '=', self.tender_id.id)], limit=1)
        if not evaluation:
            return []
        # search, not the one2many: closure may run right after the
        # ranking is (re)computed and the o2many cache can lag
        lines = self.env['beast.ranking.line'].sudo().search([
            ('evaluation_id', '=', evaluation.id),
            ('qualified', '=', True)])
        if len(lines) < 2:
            return []
        ordered = lines.sorted(key=lambda l: -l.combined_score)
        top = ordered[0].combined_score
        tied = ordered.filtered(
            lambda l: abs(l.combined_score - top) < 0.005)
        if len(tied) < 2:
            return []
        return [l.vendor_name or l.invitation_id.display_name
                for l in tied]

    def voting_members(self):
        """Active chair + voting members (the secretary never votes).
        Fetched via search so replaced (deactivated) members are always
        excluded, regardless of one2many cache state."""
        self.ensure_one()
        return self.env['beast.committee.member'].search([
            ('committee_id', '=', self.id),
            ('role', 'in', list(VOTING_ROLES))])

    def _all_members(self):
        """Every member row including replaced (inactive) ones."""
        self.ensure_one()
        return self.env['beast.committee.member'].with_context(
            active_test=False).search([('committee_id', '=', self.id)])

    def _raise(self, code, reason, required_action, owner):
        self.env['beast.error.code'].raise_error(
            code, reason=reason, required_action=required_action,
            owner=owner, reference=self.tender_id.reference)

    # ------------------------------------------------------------------
    # Constitution (flow 9.8 step 1 — COI before access; quorum)
    # ------------------------------------------------------------------
    @api.onchange('source_template_id')
    def _onchange_source_template(self):
        """Load the standing committee's composition (live finding: 'I
        should not need to add the committee every time')."""
        for rec in self:
            tpl = rec.source_template_id
            if not tpl:
                continue
            if rec.state != 'draft':
                continue  # constituted membership is append-only
            rec.name = tpl.name
            rec.committee_type = tpl.committee_type or rec.committee_type
            rec.is_approving = tpl.is_approving
            rec.quorum_count = max(3, tpl.quorum_count or 0)
            rec.member_ids = [(5, 0, 0)] + [
                (0, 0, {'user_id': member.user_id.id,
                        'role': member.role,
                        'member_kind': member.member_kind})
                for member in tpl.member_ids.sorted(
                    lambda m: (m.sequence, m.id))]

    def action_constitute(self):
        for rec in self:
            if rec.state != 'draft':
                rec._raise(
                    'TND-001',
                    _('only a draft committee can be constituted (current '
                      'state: %s).') % rec.state,
                    _('No action needed.'), _('Committee Chairperson'))
            members = rec.member_ids
            if not members:
                rec._raise(
                    'THR-001',
                    _('the committee has no members.'),
                    _('Add the chair, the secretary and the voting members '
                      'first.'), _('Committee Chairperson'))
            # SoD (V2608 §358 / policy §478): the PR requester may not sit on
            # the evaluation committee — the requester must never influence
            # the result. ON by default; disabled via an inactive SOD-REQ-APPROVE rule.
            pr = rec.tender_id.pr_id if rec.tender_id else False
            requester = pr.requester_id if pr else False
            if requester and not self.env.su:
                sod = self.env['beast.sod.rule'].sudo().with_context(
                    active_test=False).search(
                    [('code', '=', 'SOD-REQ-APPROVE')], limit=1)
                if (not sod) or sod.active:
                    clash = members.filtered(
                        lambda m: m.active and m.user_id == requester)
                    if clash:
                        rec._raise(
                            'APR-001',
                            _('the PR requester (%s) cannot be a member of '
                              'the evaluation committee — the requester must '
                              'not influence the result (SoD).')
                            % requester.name,
                            _('Replace the requester with an independent '
                              'committee member.'),
                            _('Committee Chairperson'))
            # External reviewers may NEVER sit on a COMMERCIAL committee
            # (policy §3.3.3: no external party in commercial evaluation
            # unless the Head of Procurement approves).
            if 'commercial' in (rec.committee_type or '').lower():
                external = members.filtered(
                    lambda m: m.active and m.member_kind == 'external')
                if external:
                    rec._raise(
                        'APR-001',
                        _('external reviewer(s) %s cannot sit on a COMMERCIAL '
                          'committee (policy §3.3.3).')
                        % ', '.join(external.mapped('user_id.name')),
                        _('Use external reviewers on the technical committee '
                          'only, or remove them.'),
                        _('Head of Procurement'))
            # 1. COI declaration incomplete → ATT-001 (protected invariant:
            #    quorum + COI before access).
            undeclared = members.filtered(lambda m: not m.coi_declared)
            if undeclared:
                rec._raise(
                    'ATT-001',
                    _('COI declaration incomplete — every member must '
                      'declare before the committee constitutes. Missing: '
                      '%s.') % ', '.join(undeclared.mapped('user_id.name')),
                    _('Each listed member declares their conflict-of-'
                      'interest status from the committee form.'),
                    _('Committee Secretary'))
            # 2. Conflicted members must be replaced by a DECLARED,
            #    non-conflicted alternate.
            for member in members.filtered('coi_conflict'):
                alternate = member.replaced_by_id
                if not alternate:
                    rec._raise(
                        'ATT-001',
                        _('%s declared a conflict of interest and has no '
                          'alternate — conflicted members must be replaced '
                          'before constitution.') % member.user_id.name,
                        _('Assign a declared alternate on the conflicted '
                          'member row.'), _('Committee Chairperson'))
                if not alternate.coi_declared or alternate.coi_conflict:
                    rec._raise(
                        'ATT-001',
                        _('the alternate %s replacing %s must have declared '
                          'COI and be conflict-free.')
                        % (alternate.user_id.name, member.user_id.name),
                        _('Have the alternate declare (and be conflict-'
                          'free), or pick another alternate.'),
                        _('Committee Chairperson'))
            # 3. Deactivate conflicted members (rows retained, append-only).
            conflicted = members.filtered('coi_conflict')
            replaced_note = ''
            if conflicted:
                replaced_note = _(' Replaced for COI: %s.') % '; '.join(
                    '%s -> %s' % (m.user_id.name, m.replaced_by_id.user_id.name)
                    for m in conflicted)
                conflicted.write({'active': False})
            # Fresh search: active members only, replaced ones excluded
            # (the one2many cache may still hold the pre-replacement list).
            active_members = self.env['beast.committee.member'].search(
                [('committee_id', '=', rec.id)])
            # 4. Exactly one chair, exactly one (non-voting) secretary.
            chairs = active_members.filtered(lambda m: m.role == 'chair')
            if len(chairs) != 1:
                rec._raise(
                    'THR-001',
                    _('the committee needs exactly one chairperson '
                      '(found %s).') % len(chairs),
                    _('Assign a single chair.'), _('Committee Chairperson'))
            secretaries = active_members.filtered(
                lambda m: m.role == 'secretary')
            if len(secretaries) != 1:
                rec._raise(
                    'THR-001',
                    _('the committee needs exactly one secretary — non-'
                      'voting (found %s).') % len(secretaries),
                    _('Assign a single secretary.'),
                    _('Committee Chairperson'))
            # 5. Quorum: voting members (chair + voting) >= quorum_count.
            voting = rec.voting_members()
            if len(voting) < rec.quorum_count:
                rec._raise(
                    'THR-001',
                    _('%s voting member(s) present — the configured quorum '
                      'is %s.') % (len(voting), rec.quorum_count),
                    _('Add voting members (or replaced alternates) until '
                      'the quorum is met.'), _('Committee Chairperson'))
            rec.write({'state': 'constituted'})
            rec.beast_audit(
                'COM-CONSTITUTE',
                new_value='constituted',
                reason=_('Committee constituted: chair %s, secretary %s, '
                         '%s voting member(s), quorum %s. COI declared by '
                         'every member.%s')
                       % (chairs.user_id.name, secretaries.user_id.name,
                          len(voting), rec.quorum_count, replaced_note))
        return True

    # ------------------------------------------------------------------
    # Voting closure + chair endorsement (flow 9.10 steps 5)
    # ------------------------------------------------------------------
    def action_close_voting(self):
        for rec in self:
            if rec.state != 'constituted' or rec.voting_closed:
                rec._raise(
                    'TND-001',
                    _('voting closes once, on a constituted committee '
                      '(state: %s, voting closed: %s).')
                    % (rec.state, rec.voting_closed),
                    _('No action needed.'), _('Committee Chairperson'))
            tiebreak = rec._vote_tiebreak_only()
            tied = rec._tied_top_vendors() if tiebreak else []
            if tiebreak and not tied:
                # scores decide — voting waived, endorsement still due
                rec.sudo().beast_audit(
                    'COM-VOTE-WAIVED',
                    new_value='%d voluntary vote(s)' % len(rec.vote_ids),
                    reason=_('No tie at the top of the ranking — the '
                             'members\' scores decide; committee voting '
                             'waived per configuration '
                             '(beast_evaluation.vote_tiebreak_only). '
                             'Chair endorsement remains mandatory.'))
                rec.write({'voting_closed': True})
                rec.beast_audit(
                    'COM-VOTE-CLOSE',
                    reason=_('Voting closed: %s vote(s); requirement '
                             'waived — scores decide (no tie).')
                    % len(rec.vote_ids))
                continue
            voting = rec.voting_members()
            voted_members = rec.vote_ids.mapped('member_id')
            missing = voting.filtered(lambda m: m not in voted_members)
            if missing and tied:
                rec._raise(
                    'ATT-001',
                    _('TIE-BREAKER vote required: %s are tied at the top '
                      'of the ranking — the scores alone cannot decide. '
                      'Missing votes: %s.')
                    % (', '.join(tied),
                       ', '.join(missing.mapped('user_id.name'))),
                    _('Each voting member casts a tie-breaking vote '
                      '(mandatory reason), then close the voting again.'),
                    _('Committee Chairperson'))
            if missing:
                rec._raise(
                    'ATT-001',
                    _('every voting member must vote (or abstain for '
                      'conflict) before voting closes. Missing: %s.')
                    % ', '.join(missing.mapped('user_id.name')),
                    _('Collect the missing votes — every vote carries a '
                      'mandatory reason.'), _('Committee Chairperson'))
            effective_votes = rec.vote_ids.filtered(
                lambda v: v.member_id.active
                and v.decision != 'abstain_conflict')
            if len(effective_votes) < rec.quorum_count:
                rec._raise(
                    'THR-001',
                    _('%s non-abstain vote(s) cast — the configured quorum '
                      'is %s. Abstentions for conflict do not count toward '
                      'quorum.') % (len(effective_votes), rec.quorum_count),
                    _('The composition must be revisited (replace '
                      'conflicted members with alternates) before the '
                      'committee can decide.'), _('Committee Chairperson'))
            rec.write({'voting_closed': True})
            rec.beast_audit(
                'COM-VOTE-CLOSE',
                reason=_('Voting closed: %s vote(s), %s non-abstain '
                         '(quorum %s).') % (len(rec.vote_ids),
                                            len(effective_votes),
                                            rec.quorum_count))
        return True

    def _chair_user_ids(self):
        """The users entitled to act AS this committee's chair: the active
        chair member(s) plus an active delegated member (flow 9.10).

        Single source of truth for "who is the chair" — consumed by the
        committee's own chair gate AND by the award endorsement gate
        (beast_proc_award) so both agree on chair identity."""
        self.ensure_one()
        chair = self.member_ids.filtered(
            lambda m: m.role == 'chair' and m.active)
        allowed = chair.mapped('user_id')
        # a delegated member acts with the chair's level of access
        if self.delegate_member_id and self.delegate_member_id.active:
            allowed |= self.delegate_member_id.user_id
        return allowed

    def _assert_chair(self, what):
        """APR-001 unless the acting user is THE active chair (su exempt)."""
        self.ensure_one()
        if self.env.su or self.env.user.has_group(
                'beast_proc_core.group_beast_admin'):
            return
        if self.env.user not in self._chair_user_ids():
            self._raise(
                'APR-001',
                _('%s is reserved to the committee chairperson (or a '
                  'delegated member).') % what,
                _('Route the action to the chair or their delegate.'),
                _('Committee Chairperson'))

    def action_endorse(self, endorsement=None):
        """Chair endorsement — the chair endorses the committee outcome but
        can NEVER replace or alter individual votes (flow 9.10 AC)."""
        for rec in self:
            rec._assert_chair(_('Endorsing the committee outcome'))
            if not rec.voting_closed or rec.state != 'constituted':
                rec._raise(
                    'TND-001',
                    _('endorsement follows voting closure (state: %s, '
                      'voting closed: %s).') % (rec.state, rec.voting_closed),
                    _('Close the voting first (all votes + quorum).'),
                    _('Committee Chairperson'))
            text = (endorsement or rec.endorsement or '').strip()
            if not text:
                rec._raise(
                    'ATT-001',
                    _('the chair endorsement statement is mandatory.'),
                    _('Record the endorsement text, then endorse.'),
                    _('Committee Chairperson'))
            rec.write({
                'state': 'closed',
                'endorsement': text,
                'endorsed_by_id': self.env.uid,
                'endorsed_at': fields.Datetime.now(),
            })
            rec.beast_audit(
                'COM-ENDORSE', new_value='closed', reason=text)
        return True

    # ------------------------------------------------------------------
    # Chair approve/reject against the AUTHORITATIVE criteria engine (the
    # parallel committee-survey scoring layer is retired): a chair acting
    # against the computed outcome needs a reason; only approving
    # committees decide.
    # ------------------------------------------------------------------
    def _criteria_outcome(self):
        """Pass/fail/undetermined from the criteria engine: 'pass' when at
        least one vendor clears the frozen technical threshold, 'fail' when
        criterion scores exist but no vendor does, 'undetermined' before any
        criterion score is recorded. Read under sudo — the outcome is an
        aggregate gate input, and committee members need not hold the
        evaluation read ACL (same rationale as the retired survey compute)."""
        self.ensure_one()
        ev = self.evaluation_id.sudo()
        if not ev or not ev.score_ids:
            return 'undetermined'
        return 'pass' if ev.qualified_invitation_ids else 'fail'

    def _assert_approving(self):
        self.ensure_one()
        if not self.is_approving:
            self._raise(
                'APR-001',
                _('This committee is not configured as an approving '
                  'committee — it is evaluate/score-only.'),
                _('Mark the committee (or its template) as approving.'),
                _('Tender Administrator'))

    def action_committee_approve(self, reason=None):
        """Chair (or delegate) approves the committee outcome. A reason is
        mandatory when approving AGAINST a failing computed score."""
        for rec in self:
            rec._assert_approving()
            rec._assert_chair(_('Approving the committee outcome'))
            text = (reason or rec.decision_reason or '').strip()
            if rec._criteria_outcome() == 'fail' and not text:
                rec._raise(
                    'ATT-001',
                    _('Approving against a FAILING technical evaluation (no '
                      'vendor met the %.1f%% pass threshold) requires a '
                      'documented reason.')
                    % rec.evaluation_id.sudo().technical_pass_threshold,
                    _('State why the failing outcome is being approved.'),
                    _('Committee Chairperson'))
            rec.sudo().write({'decision': 'approved',
                              'decision_reason': text or False,
                              'decided_by_id': self.env.uid,
                              'decided_at': fields.Datetime.now()})
            rec.sudo().beast_audit('COM-DECIDE', new_value='approved',
                                   reason=text or _('score-aligned'))
        return True

    def action_committee_reject(self, reason=None):
        """Chair (or delegate) rejects the committee outcome. A reason is
        mandatory when rejecting AGAINST a passing computed score."""
        for rec in self:
            rec._assert_approving()
            rec._assert_chair(_('Rejecting the committee outcome'))
            text = (reason or rec.decision_reason or '').strip()
            if rec._criteria_outcome() == 'pass' and not text:
                rec._raise(
                    'ATT-001',
                    _('Rejecting against a PASSING technical evaluation '
                      '(%d vendor(s) met the %.1f%% pass threshold) requires '
                      'a documented reason.')
                    % (len(rec.evaluation_id.sudo().qualified_invitation_ids),
                       rec.evaluation_id.sudo().technical_pass_threshold),
                    _('State why the passing outcome is being rejected.'),
                    _('Committee Chairperson'))
            rec.sudo().write({'decision': 'rejected',
                              'decision_reason': text or False,
                              'decided_by_id': self.env.uid,
                              'decided_at': fields.Datetime.now()})
            rec.sudo().beast_audit('COM-DECIDE', new_value='rejected',
                                   reason=text or _('score-aligned'))
        return True

    def action_delegate_chair(self, member=None):
        """The chair delegates their authority to a committee member, who
        then acts with the chair's level of access."""
        self.ensure_one()
        # only the (real) chair may delegate — not an existing delegate
        chair = self.member_ids.filtered(
            lambda m: m.role == 'chair' and m.active)
        if not (self.env.su
                or self.env.user.has_group('beast_proc_core.group_beast_admin')
                or self.env.user in chair.mapped('user_id')):
            self._raise(
                'APR-001', _('Only the chair may delegate.'),
                _('Route to the chair.'), _('Committee Chairperson'))
        member = member or self.delegate_member_id
        if not member or member.committee_id != self or not member.active:
            self._raise(
                'THR-001',
                _('Select an active member of this committee to delegate to.'),
                _('Pick a valid committee member.'),
                _('Committee Chairperson'))
        self.sudo().write({'delegate_member_id': member.id})
        self.sudo().beast_audit('COM-DELEGATE',
                                new_value=member.user_id.display_name,
                                reason=_('Chair delegated to %s')
                                % member.user_id.display_name)
        return True


class BeastCommitteeMember(models.Model):
    _name = 'beast.committee.member'
    _description = 'BEAST PROC Committee Review Member'
    _order = 'committee_id, id'

    committee_id = fields.Many2one(
        'beast.committee', required=True, ondelete='cascade', index=True)
    user_id = fields.Many2one(
        'res.users', string='Member', required=True, ondelete='restrict')
    role = fields.Selection(MEMBER_ROLES, required=True, default='voting')
    member_kind = fields.Selection(
        [('internal', 'Internal'), ('external', 'External')],
        default='internal', required=True,
        help="External reviewers are portal users with read-only, "
             "committee-scoped access (technical only — barred from the "
             "commercial committee, policy §3.3.3).")
    coi_declared = fields.Boolean(
        string='COI Declared', copy=False,
        help="Conflict-of-interest declaration accepted — mandatory for "
             "EVERY member before constitution (protected invariant).")
    coi_conflict = fields.Boolean(
        string='Conflict of Interest', copy=False,
        help="The member declared an actual conflict: they must be "
             "replaced by a declared alternate and are deactivated at "
             "constitution (abstain-for-conflict path for late conflicts).")
    coi_note = fields.Text(string='COI Note')
    coi_declared_at = fields.Datetime(readonly=True, copy=False)
    replaced_by_id = fields.Many2one(
        'beast.committee.member', string='Alternate (replaces this member)',
        copy=False,
        help="The declared alternate who replaces this conflicted member.")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('committee_user_uniq', 'unique(committee_id, user_id)',
         'This user is already a member of this committee.'),
    ]

    def name_get(self):
        roles = dict(MEMBER_ROLES)
        return [(rec.id, '%s (%s)' % (rec.user_id.name,
                                      roles.get(rec.role, rec.role)))
                for rec in self]

    def action_declare_coi(self, conflict=False, note=None):
        """A member declares their own COI status. Only the member's own
        user may declare (APR-001; su exempt for fixtures). The write runs
        under sudo — the identity guard, not the ACL, is the control."""
        for rec in self:
            if not self.env.su and rec.user_id != self.env.user \
                    and not self.env.user.has_group(
                        'beast_proc_core.group_beast_admin'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a conflict-of-interest declaration is '
                             'personal — only %s can declare it.')
                           % rec.user_id.name,
                    required_action=_('Each member declares from their own '
                                      'session.'),
                    owner=_('Committee Member'),
                    reference=rec.committee_id.tender_id.reference)
            rec.sudo().write({
                'coi_declared': True,
                'coi_conflict': bool(conflict),
                'coi_note': note or rec.coi_note,
                'coi_declared_at': fields.Datetime.now(),
            })
            self.env['beast.audit.event'].log(
                rec.committee_id._name, rec.committee_id.id, 'COM-COI',
                new_value='conflict' if conflict else 'no_conflict',
                reason=_('COI declared by %s (%s).%s')
                       % (rec.user_id.name, dict(MEMBER_ROLES)[rec.role],
                          _(' Note: %s') % note if note else ''))
        return True

    def action_declare_coi_conflict(self):
        """Row-button variant of ``action_declare_coi``: declare WITH a
        conflict (the row's COI Note carries the detail)."""
        return self.action_declare_coi(conflict=True)
