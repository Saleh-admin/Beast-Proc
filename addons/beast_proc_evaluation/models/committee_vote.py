# -*- coding: utf-8 -*-
"""Committee votes (flow 9.10 steps 2–3).

Every vote carries a MANDATORY reason (ATT-001) and a timestamp; only the
member's own user may cast it (APR-001); one vote per member (SQL); votes
are IMMUTABLE after casting — no hidden alteration, ever (write/unlink
always raise). Abstain-for-conflict is a first-class decision that does
not count toward the decision quorum.
"""
from odoo import api, fields, models, _

VOTE_DECISIONS = [
    ('approve', 'Approve'),
    ('approve_conditions', 'Approve with Conditions'),
    ('return', 'Return'),
    ('reject', 'Reject'),
    ('abstain_conflict', 'Abstain for Conflict'),
]


class BeastCommitteeVote(models.Model):
    _name = 'beast.committee.vote'
    _description = 'BEAST PROC Committee Vote'
    _order = 'committee_id, id'

    committee_id = fields.Many2one(
        'beast.committee', required=True, ondelete='restrict', index=True)
    member_id = fields.Many2one(
        'beast.committee.member', string='Member', required=True,
        ondelete='restrict')
    decision = fields.Selection(VOTE_DECISIONS, required=True)
    reason = fields.Text(
        help="Mandatory for every vote (flow 9.10 blocking control).")
    condition_note = fields.Text(
        string='Conditions',
        help="Mandatory when approving with conditions — the conditions "
             "become tracked follow-up items.")
    cast_at = fields.Datetime(
        readonly=True, default=fields.Datetime.now, copy=False)

    _sql_constraints = [
        ('committee_member_uniq', 'unique(committee_id, member_id)',
         'One vote per member: votes are immutable — a member never votes '
         'twice.'),
    ]

    def name_get(self):
        decisions = dict(VOTE_DECISIONS)
        return [(rec.id, '%s: %s' % (
            rec.member_id.user_id.name,
            decisions.get(rec.decision, rec.decision))) for rec in self]

    @api.constrains('reason', 'decision', 'condition_note')
    def _check_reason(self):
        for rec in self:
            if not (rec.reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('every vote carries a mandatory reason.'),
                    required_action=_('Record the reason for the vote.'),
                    owner=_('Committee Member'),
                    reference=rec.committee_id.tender_id.reference)
            if rec.decision == 'approve_conditions' \
                    and not (rec.condition_note or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('approving with conditions requires the '
                             'conditions to be stated.'),
                    required_action=_('Record the conditions in the '
                                      'condition note.'),
                    owner=_('Committee Member'),
                    reference=rec.committee_id.tender_id.reference)

    @api.model_create_multi
    def create(self, vals_list):
        Member = self.env['beast.committee.member']
        for vals in vals_list:
            member = Member.browse(vals.get('member_id')).sudo()
            committee = member.committee_id
            if vals.get('committee_id') != committee.id:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the vote committee does not match the '
                             'member\'s committee.'),
                    required_action=_('Cast the vote on the member\'s own '
                                      'committee.'),
                    owner=_('Committee Member'),
                    reference=committee.tender_id.reference)
            if committee.state != 'constituted' or committee.voting_closed:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('votes are cast on a constituted committee '
                             'while voting is open (state: %s, voting '
                             'closed: %s).')
                           % (committee.state, committee.voting_closed),
                    required_action=_('Constitute the committee / do not '
                                      'vote after closure.'),
                    owner=_('Committee Chairperson'),
                    reference=committee.tender_id.reference)
            if not member.active or member.role not in ('chair', 'voting'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('%s is not an active voting member — the '
                             'secretary and observers never vote.')
                           % member.user_id.name,
                    required_action=_('Only active voting members (chair '
                                      'included) cast votes.'),
                    owner=_('Committee Chairperson'),
                    reference=committee.tender_id.reference)
            if not self.env.su and self.env.user != member.user_id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a vote is personal — only %s may cast this '
                             'vote.') % member.user_id.name,
                    required_action=_('Each member votes from their own '
                                      'session.'),
                    owner=_('Committee Member'),
                    reference=committee.tender_id.reference)
        records = super().create(vals_list)
        Audit = self.env['beast.audit.event']
        for rec in records:
            Audit.log(
                self._name, rec.id, 'COM-VOTE',
                new_value=rec.decision,
                reason=_('%s voted "%s" on committee %s. Reason: %s%s')
                       % (rec.member_id.user_id.name, rec.decision,
                          rec.committee_id.display_name, rec.reason,
                          _(' Conditions: %s') % rec.condition_note
                          if rec.condition_note else ''))
            # Mirror on the committee chain for the drill-down timeline.
            Audit.log(
                rec.committee_id._name, rec.committee_id.id, 'COM-VOTE',
                new_value=rec.decision,
                reason=_('Vote cast by %s: %s (reason recorded on the '
                         'vote).') % (rec.member_id.user_id.name,
                                      rec.decision))
        return records

    def write(self, vals):
        for rec in self:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('votes are immutable after casting — no hidden '
                         'alteration (attempted on %s).')
                       % rec.display_name,
                required_action=_('A vote is never edited or replaced; '
                                  'the chair endorses but cannot alter '
                                  'votes.'),
                owner=_('Committee Chairperson'),
                reference=rec.committee_id.tender_id.reference)

    def unlink(self):
        for rec in self:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('votes are immutable — deletion is never '
                         'permitted.'),
                required_action=_('None — votes are retained forever.'),
                owner=_('Auditor'),
                reference=rec.committee_id.tender_id.reference)
