# -*- coding: utf-8 -*-
"""Independent sealed scoring + moderation (flow 9.8 steps 2–5).

PROTECTED INVARIANT — no evaluator or Chair ever overwrites another's
score: a score row is IMMUTABLE after creation (``write`` on the scored
content raises TND-001; ``unlink`` always raises). The ONLY sanctioned
change path is moderation: the CHAIR requests it (never writes the score
— SOD-04), the ORIGINAL EVALUATOR resolves it, and the resolution appends
a NEW revision row (``is_revision=True``) while the original is retained
untouched. The effective score is the latest revision.

Scores exist only through assignments (``beast.evaluation.assignment``):
the acting user must BE the assigned evaluator (APR-001 — 'score only
your assigned criteria/vendors'). Every score carries a mandatory reason
(ATT-001) and extreme scores (<=20, >=95) or disqualifying flags demand
an evidence reference (ATT-001 — evidence mandate).
"""
from odoo import api, fields, models, _

from odoo.addons.beast_proc_core.models.scoring_rules import (
    EXTREME_LOW_DEFAULT as EXTREME_LOW,
    EXTREME_HIGH_DEFAULT as EXTREME_HIGH,
)


class BeastEvaluationScore(models.Model):
    _name = 'beast.evaluation.score'
    _description = 'BEAST PROC Evaluation Score'
    _order = 'id'

    evaluation_id = fields.Many2one(
        'beast.evaluation', related='assignment_id.evaluation_id',
        store=True, readonly=True, index=True)
    assignment_id = fields.Many2one(
        'beast.evaluation.assignment', string='Assignment', required=True,
        ondelete='restrict', index=True,
        help="Scores exist only through assignments.")
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', string='Bidder', required=True,
        ondelete='restrict', index=True)
    criterion_id = fields.Many2one(
        related='assignment_id.criterion_id', store=True, readonly=True,
        string='Criterion')
    criterion_kind = fields.Selection(
        related='criterion_id.kind', store=True, readonly=True,
        string='Kind')
    evaluator_id = fields.Many2one(
        related='assignment_id.evaluator_id', store=True, readonly=True,
        string='Evaluator', index=True)
    score = fields.Float(
        required=True,
        help="Metric scale 0–100 (THR-001 outside the scale).")
    reason = fields.Text(
        help="Mandatory for every score (ATT-001).")
    evidence_ref = fields.Char(
        string='Evidence Reference',
        help="Mandatory for disqualification or extreme scores (<=%s or "
             ">=%s): document reference supporting the score."
             % (EXTREME_LOW, EXTREME_HIGH))
    is_disqualifying = fields.Boolean(
        string='Disqualifying',
        help="Marks the vendor technically disqualified — evidence "
             "reference mandatory; the commercial envelope stays sealed "
             "forever.")
    is_revision = fields.Boolean(readonly=True, copy=False)
    original_score_id = fields.Many2one(
        'beast.evaluation.score', string='Original Score', readonly=True,
        copy=False, ondelete='restrict',
        help="Root original this revision supersedes — the original row "
             "is retained untouched (append-only).")
    revision_ids = fields.One2many(
        'beast.evaluation.score', 'original_score_id', string='Revisions')
    moderation_id = fields.Many2one(
        'beast.moderation.record', string='Moderation', readonly=True,
        copy=False, ondelete='restrict',
        help="The moderation record this revision resolves.")

    #: Fields whose post-creation change would be a hidden score
    #: alteration — blocked, moderation is the only path.
    IMMUTABLE_FIELDS = frozenset({
        'score', 'reason', 'is_disqualifying', 'is_revision',
        'original_score_id', 'moderation_id', 'assignment_id',
        'invitation_id',
    })

    def name_get(self):
        return [(rec.id, '%s / %s / %s: %s%s' % (
            rec.invitation_id.vendor_profile_id.partner_id.name,
            rec.criterion_id.name, rec.evaluator_id.name, rec.score,
            _(' (revision)') if rec.is_revision else '')) for rec in self]

    # ------------------------------------------------------------------
    # Validation constraints
    # ------------------------------------------------------------------
    @api.constrains('score')
    def _check_score_scale(self):
        for rec in self:
            if rec.score < 0.0 or rec.score > 100.0:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('score %s is outside the frozen metric scale '
                             '0-100.') % rec.score,
                    required_action=_('Score within the 0-100 scale.'),
                    owner=_('Evaluator'),
                    reference=rec.evaluation_id.tender_id.reference)

    @api.constrains('score', 'reason')
    def _check_reason(self):
        for rec in self:
            if not (rec.reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('every score carries a mandatory reason '
                             '(flow 9.8 blocking control).'),
                    required_action=_('Record the reason supporting the '
                                      'score.'),
                    owner=_('Evaluator'),
                    reference=rec.evaluation_id.tender_id.reference)

    @api.constrains('score', 'evidence_ref', 'is_disqualifying')
    def _check_evidence_mandate(self):
        low, high = self.env['beast.scoring.rules'].extreme_bounds()
        for rec in self:
            if rec.score < 0.0 or rec.score > 100.0:
                # out-of-scale is _check_score_scale's violation (THR-001);
                # constraint execution order is not guaranteed, so the
                # evidence mandate only judges in-scale scores.
                continue
            extreme = self.env['beast.scoring.rules'].is_extreme(
                rec.score, low, high)
            if ((extreme or rec.is_disqualifying)
                    and not (rec.evidence_ref or '').strip()):
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('an evidence reference is mandatory for '
                             'disqualification and extreme scores (<=%s '
                             'or >=%s) — score given: %s%s.')
                           % (low, high, rec.score,
                              _(' with disqualifying flag')
                              if rec.is_disqualifying else ''),
                    required_action=_('Attach/reference the supporting '
                                      'evidence, then score.'),
                    owner=_('Evaluator'),
                    reference=rec.evaluation_id.tender_id.reference)

    # ------------------------------------------------------------------
    # ORM guards — assignment ownership + immutability
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        Assignment = self.env['beast.evaluation.assignment']
        Invitation = self.env['beast.vendor.invitation']
        for vals in vals_list:
            assignment = Assignment.browse(vals.get('assignment_id')).sudo()
            invitation = Invitation.browse(vals.get('invitation_id')).sudo()
            evaluation = assignment.evaluation_id
            tender = evaluation.tender_id
            # Revisions come ONLY from the moderation resolution path.
            if vals.get('is_revision') and not self.env.context.get(
                    'beast_moderation_revision'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('score revisions are created only by the '
                             'moderation resolution flow — never '
                             'directly.'),
                    required_action=_('Have the chair request moderation; '
                                      'the original evaluator resolves '
                                      'it.'),
                    owner=_('Committee Chairperson'),
                    reference=tender.reference)
            # APR-001: score only your assigned criteria/vendors
            # (superuser exempt for fixtures).
            if not self.env.su and self.env.user != assignment.evaluator_id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('score only your assigned criteria/vendors — '
                             'assignment "%s" belongs to %s.')
                           % (assignment.display_name,
                              assignment.evaluator_id.name),
                    required_action=_('Score through your own assignments '
                                      'only.'),
                    owner=_('Evaluator'), reference=tender.reference)
            if (assignment.invitation_id
                    and invitation != assignment.invitation_id):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('score only your assigned criteria/vendors — '
                             'this assignment is restricted to %s.')
                           % assignment.invitation_id
                             .vendor_profile_id.partner_id.name,
                    required_action=_('Score the assigned bidder only.'),
                    owner=_('Evaluator'), reference=tender.reference)
            if invitation.tender_id != tender:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the scored bidder is not invited to tender '
                             '%s.') % tender.reference,
                    required_action=_('Score an invitation of this '
                                      'tender.'),
                    owner=_('Evaluator'), reference=tender.reference)
            if evaluation.state not in ('in_progress', 'moderation'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('scores are captured while the evaluation is '
                             'in progress (state: %s).')
                           % evaluation.state,
                    required_action=_('Start the evaluation first.'),
                    owner=_('Committee Chairperson'),
                    reference=tender.reference)
            if (assignment.criterion_id.kind == 'technical'
                    and evaluation.technical_locked
                    and not self.env.context.get(
                        'beast_moderation_revision')):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the technical stage is locked — new '
                             'technical scores are not accepted.'),
                    required_action=_('Changes after the lock go through '
                                      'moderation only.'),
                    owner=_('Committee Chairperson'),
                    reference=tender.reference)
        records = super().create(vals_list)
        Audit = self.env['beast.audit.event']
        for rec in records:
            Audit.log(
                self._name, rec.id, 'EVA-SCORE',
                new_value=str(rec.score),
                evidence_ref=rec.evidence_ref or False,
                reason=_('%s scored "%s" for %s: %s%s. Reason: %s')
                       % (rec.evaluator_id.name, rec.criterion_id.name,
                          # sudo: the bidder name is only a log-string detail —
                          # an external reviewer scoring their assignment has no
                          # beast.vendor.profile ACL (least exposure, E5b).
                          rec.invitation_id.sudo().vendor_profile_id
                          .partner_id.name, rec.score,
                          _(' (DISQUALIFYING)') if rec.is_disqualifying
                          else '', rec.reason))
        return records

    def write(self, vals):
        blocked = self.IMMUTABLE_FIELDS & set(vals)
        if blocked:
            for rec in self:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('scores are never edited — request moderation '
                             '(attempted change of %s on %s). Originals '
                             'are retained; revisions append.')
                           % (', '.join(sorted(blocked)),
                              rec.display_name),
                    required_action=_('Have the chair open a moderation; '
                                      'the original evaluator records the '
                                      'revision.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.evaluation_id.tender_id.reference)
        return super().write(vals)

    def unlink(self):
        for rec in self:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('score rows are append-only — originals and '
                         'revisions are retained forever.'),
                required_action=_('Never delete scores; moderation appends '
                                  'revisions.'),
                owner=_('Auditor'),
                reference=rec.evaluation_id.tender_id.reference)

    # ------------------------------------------------------------------
    # Effective score + revisions (moderation resolution path)
    # ------------------------------------------------------------------
    def effective(self):
        """The effective score row: the latest revision wins; the original
        stays retained and visible."""
        self.ensure_one()
        root = self.original_score_id if self.is_revision else self
        latest = self.search(
            [('original_score_id', '=', root.id),
             ('is_revision', '=', True)], order='id desc', limit=1)
        return latest or root

    def create_revision(self, new_score, reason, moderation,
                        evidence_ref=None):
        """Append a revision resolving ``moderation``. Called by the
        moderation resolution flow ONLY; the creating user must be the
        original assignment's evaluator (enforced in ``create``)."""
        self.ensure_one()
        root = self.original_score_id if self.is_revision else self
        revision = self.with_context(beast_moderation_revision=True).create({
            'assignment_id': root.assignment_id.id,
            'invitation_id': root.invitation_id.id,
            'score': new_score,
            'reason': reason,
            'evidence_ref': evidence_ref or root.evidence_ref,
            'is_disqualifying': root.is_disqualifying
            if new_score <= self.env['beast.scoring.rules'].extreme_bounds()[0]
            else False,
            'is_revision': True,
            'original_score_id': root.id,
            'moderation_id': moderation.id,
        })
        self.env['beast.audit.event'].log(
            self._name, root.id, 'EVA-SCORE-REVISE',
            old_value=str(root.score), new_value=str(new_score),
            reason=_('Moderated revision by the original evaluator %s '
                     '(moderation requested by %s): %s -> %s. Original '
                     'retained. Reason: %s')
                   % (root.evaluator_id.name,
                      moderation.requested_by_id.name,
                      root.score, new_score, reason))
        return revision


class BeastModerationRecord(models.Model):
    """Chair-requested moderation (flow 9.8 step 5).

    The CHAIR requests (APR-001 — only the chair), the ORIGINAL EVALUATOR
    resolves: the chair can never write the score (SOD-04 — no overwrite
    of another member's score). Resolution appends a revision row; the
    original score is retained untouched.
    """
    _name = 'beast.moderation.record'
    _description = 'BEAST PROC Moderation Record'
    _order = 'id desc'

    evaluation_id = fields.Many2one(
        'beast.evaluation', required=True, ondelete='restrict', index=True)
    requested_by_id = fields.Many2one(
        'res.users', string='Requested By (Chair)', readonly=True,
        default=lambda self: self.env.uid)
    score_id = fields.Many2one(
        'beast.evaluation.score', string='Original Score', required=True,
        ondelete='restrict',
        help="The ORIGINAL score under moderation — retained untouched; "
             "the resolution appends a revision.")
    reason = fields.Text(
        help="Mandatory: why moderation is required (e.g. variance beyond "
             "tolerance).")
    state = fields.Selection(
        [('open', 'Open'), ('resolved', 'Resolved')], default='open',
        required=True, readonly=True, copy=False, index=True)
    resolved_score_id = fields.Many2one(
        'beast.evaluation.score', string='Revision', readonly=True,
        copy=False)
    resolved_at = fields.Datetime(readonly=True, copy=False)
    resolved_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    # Staging fields for the resolution form (the API signature
    # action_resolve(new_score, reason) remains the contract).
    proposed_score = fields.Float(
        help="Staged revised score the evaluator submits via Resolve.")
    resolution_reason = fields.Text(
        help="Staged revision reason the evaluator submits via Resolve.")
    resolution_evidence_ref = fields.Char(
        help="Staged evidence reference for extreme revised scores.")

    @api.constrains('reason')
    def _check_reason(self):
        for rec in self:
            if not (rec.reason or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('a moderation request carries a mandatory '
                             'reason.'),
                    required_action=_('State why the score needs '
                                      'moderation.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.evaluation_id.tender_id.reference)

    @api.model_create_multi
    def create(self, vals_list):
        Evaluation = self.env['beast.evaluation']
        Score = self.env['beast.evaluation.score']
        for vals in vals_list:
            evaluation = Evaluation.browse(
                vals.get('evaluation_id')).sudo()
            score = Score.browse(vals.get('score_id')).sudo()
            # APR-001 pre-insert: only the committee chair requests
            # moderation (and the chair still never writes the score —
            # SOD-04).
            if not self.env.su and not self.env.user.has_group(
                    'beast_proc_core.group_beast_admin'):
                committee = evaluation.committee_id
                chair = committee.member_ids.filtered(
                    lambda m: m.role == 'chair' and m.active)
                if self.env.user not in chair.mapped('user_id'):
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('moderation is requested by the committee '
                                 'chairperson only (the chair still never '
                                 'writes the score — SOD-04).'),
                        required_action=_('Route the request to the '
                                          'chair.'),
                        owner=_('Committee Chairperson'),
                        reference=evaluation.tender_id.reference)
            if score.is_revision:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('moderation targets the ORIGINAL score row; '
                             'revisions are its resolution output.'),
                    required_action=_('Select the original score.'),
                    owner=_('Committee Chairperson'),
                    reference=evaluation.tender_id.reference)
            if score.evaluation_id != evaluation:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the moderated score belongs to another '
                             'evaluation.'),
                    required_action=_('Select a score of this '
                                      'evaluation.'),
                    owner=_('Committee Chairperson'),
                    reference=evaluation.tender_id.reference)
        records = super().create(vals_list)
        for rec in records:
            # The evaluation enters Moderation (Ticket status set). State
            # flip runs under sudo — the chair guard above is the control;
            # audit attribution stays on the acting user.
            if rec.evaluation_id.state == 'in_progress':
                rec.evaluation_id.sudo().write({'state': 'moderation'})
            self.env['beast.audit.event'].log(
                rec.evaluation_id._name, rec.evaluation_id.id,
                'EVA-MODERATE', new_value='open',
                reason=_('Moderation requested by %s on %s. Reason: %s')
                       % (rec.requested_by_id.name,
                          rec.score_id.display_name, rec.reason))
        return records

    def write(self, vals):
        blocked = {'reason', 'score_id', 'requested_by_id',
                   'evaluation_id'} & set(vals)
        if blocked:
            for rec in self:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('a moderation request is append-only — %s '
                             'cannot change after creation.')
                           % ', '.join(sorted(blocked)),
                    required_action=_('Open a new moderation request '
                                      'instead.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.evaluation_id.tender_id.reference)
        return super().write(vals)

    def action_resolve(self, new_score=None, reason=None,
                       evidence_ref=None):
        """The ORIGINAL EVALUATOR resolves the moderation by appending a
        revision (SOD-04: the chair can never write the score)."""
        for rec in self:
            if rec.state != 'open':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('this moderation is already resolved.'),
                    required_action=_('No action needed.'),
                    owner=_('Committee Chairperson'),
                    reference=rec.evaluation_id.tender_id.reference)
            evaluator = rec.score_id.assignment_id.evaluator_id
            if not self.env.su and self.env.user != evaluator:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('only the original evaluator (%s) resolves a '
                             'moderation — no one, including the chair, '
                             'ever writes another member\'s score '
                             '(SOD-04).') % evaluator.name,
                    required_action=_('Route the resolution to the '
                                      'original evaluator.'),
                    owner=_('Evaluator'),
                    reference=rec.evaluation_id.tender_id.reference)
            score = new_score if new_score is not None \
                else rec.proposed_score
            text = (reason or rec.resolution_reason or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('a revised score carries a mandatory '
                             'reason.'),
                    required_action=_('State the revision reason.'),
                    owner=_('Evaluator'),
                    reference=rec.evaluation_id.tender_id.reference)
            revision = rec.score_id.create_revision(
                score, text, rec,
                evidence_ref=evidence_ref or rec.resolution_evidence_ref)
            rec.write({
                'state': 'resolved',
                'resolved_score_id': revision.id,
                'resolved_at': fields.Datetime.now(),
                'resolved_by_id': self.env.uid,
            })
            evaluation = rec.evaluation_id
            others_open = self.search_count([
                ('evaluation_id', '=', evaluation.id),
                ('state', '=', 'open'), ('id', '!=', rec.id)])
            if evaluation.state == 'moderation' and not others_open:
                evaluation.sudo().write({'state': 'in_progress'})
            self.env['beast.audit.event'].log(
                evaluation._name, evaluation.id, 'EVA-MODERATE',
                new_value='resolved',
                reason=_('Moderation resolved by the original evaluator '
                         '%s: revision %s appended (original retained).')
                       % (self.env.user.name, revision.display_name))
        return True
