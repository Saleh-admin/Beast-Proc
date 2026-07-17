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
    _name = 'beast.committee'
    _description = 'BEAST PROC Evaluation Committee'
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
             "(committee weights total 100 across the evaluation; the "
             "weighted aggregation is applied by the evaluation ranking).")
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
            voting = rec.voting_members()
            voted_members = rec.vote_ids.mapped('member_id')
            missing = voting.filtered(lambda m: m not in voted_members)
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

    def _assert_chair(self, what):
        """APR-001 unless the acting user is THE active chair (su exempt)."""
        self.ensure_one()
        if self.env.su or self.env.user.has_group(
                'beast_proc_core.group_beast_admin'):
            return
        chair = self.member_ids.filtered(
            lambda m: m.role == 'chair' and m.active)
        if self.env.user not in chair.mapped('user_id'):
            self._raise(
                'APR-001',
                _('%s is reserved to the committee chairperson.') % what,
                _('Route the action to the chair.'),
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


class BeastCommitteeMember(models.Model):
    _name = 'beast.committee.member'
    _description = 'BEAST PROC Committee Member'
    _order = 'committee_id, id'

    committee_id = fields.Many2one(
        'beast.committee', required=True, ondelete='cascade', index=True)
    user_id = fields.Many2one(
        'res.users', string='Member', required=True, ondelete='restrict')
    role = fields.Selection(MEMBER_ROLES, required=True, default='voting')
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
