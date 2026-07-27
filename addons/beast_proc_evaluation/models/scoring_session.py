# -*- coding: utf-8 -*-
"""My Scoring — the evaluator's worklist (live finding: the Technical
Scores tab is an audit grid; reviewers had to hand-add rows and pick
their own assignment/bidder).

The session pre-builds ONE line per pending (assignment × bidder) slot
of the logged-in evaluator: the evaluator just types the score and the
mandatory reason. Submitting creates the immutable score rows AS THE
ACTING USER, so every model guard (own-assignment APR-001, reason
ATT-001, evidence mandate, immutability) applies unchanged. Lines left
without a reason are simply not submitted — partial sessions are fine.
Commercial slots only appear once the commercial envelopes are opened.
"""
from odoo import api, fields, models, _


class BeastScoringSession(models.TransientModel):
    _name = 'beast.evaluation.scoring.session'
    _description = 'BEAST PROC My Scoring Session'

    line_ids = fields.One2many(
        'beast.evaluation.scoring.session.line', 'session_id',
        string='Pending Scores')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'line_ids' not in fields_list:
            return res
        Score = self.env['beast.evaluation.score'].sudo()
        domain = [('evaluator_id', '=', self.env.uid),
                  ('evaluation_id.state', 'in',
                   ('in_progress', 'moderation'))]
        # scoped launch from an evaluation form's My Scoring button
        scoped = self.env.context.get('beast_scoring_evaluation_id')
        if scoped:
            domain.append(('evaluation_id', '=', scoped))
        assignments = self.env['beast.evaluation.assignment'].sudo() \
            .search(domain)
        lines = []
        for assignment in assignments:
            evaluation = assignment.evaluation_id
            if assignment.criterion_kind == 'commercial' \
                    and not evaluation.commercial_opened:
                continue  # sealed until the opening ceremony
            invitations = assignment.invitation_id \
                or evaluation._eligible_invitations()
            for invitation in invitations:
                if Score.search_count([
                        ('assignment_id', '=', assignment.id),
                        ('invitation_id', '=', invitation.id),
                        ('is_revision', '=', False)]):
                    continue  # already scored — immutable
                lines.append((0, 0, {
                    'assignment_id': assignment.id,
                    'invitation_id': invitation.id}))
        res['line_ids'] = lines
        return res

    def action_submit_scores(self):
        """Create the immutable score rows for every line the evaluator
        filled (reason present). Runs as the ACTING user — the score
        model's guards are the control."""
        self.ensure_one()
        Score = self.env['beast.evaluation.score']
        filled = self.line_ids.filtered(
            lambda l: (l.reason or '').strip())
        for line in filled:
            Score.create({
                'assignment_id': line.assignment_id.id,
                'invitation_id': line.invitation_id.id,
                'score': line.score,
                'reason': line.reason,
                'evidence_ref': line.evidence_ref or False,
                'is_disqualifying': line.is_disqualifying,
            })
        remaining = len(self.line_ids) - len(filled)
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Scores recorded'),
                'message': _('%d score(s) recorded (immutable — changes '
                             'only via moderation). %d slot(s) still '
                             'pending.') % (len(filled), remaining),
                'type': 'success' if filled else 'warning',
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }


class BeastScoringSessionLine(models.TransientModel):
    _name = 'beast.evaluation.scoring.session.line'
    _description = 'BEAST PROC My Scoring Session Line'

    session_id = fields.Many2one(
        'beast.evaluation.scoring.session', required=True,
        ondelete='cascade')
    # NB: NOT model-readonly — the web client strips readonly fields
    # from the save payload, which would drop the prefilled assignment
    # (live finding). Tampering is harmless: the score model's APR-001
    # guard rejects any assignment not belonging to the acting user.
    assignment_id = fields.Many2one(
        'beast.evaluation.assignment', required=True,
        ondelete='cascade')
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', required=True,
        ondelete='cascade')
    tender_ref = fields.Char(
        related='assignment_id.evaluation_id.tender_id.reference',
        string='Tender', readonly=True)
    bidder_name = fields.Char(
        related='invitation_id.vendor_profile_id.partner_id.name',
        string='Bidder', readonly=True)
    criterion_id = fields.Many2one(
        related='assignment_id.criterion_id', string='Criterion',
        readonly=True)
    criterion_kind = fields.Selection(
        related='assignment_id.criterion_kind', string='Kind',
        readonly=True)
    criterion_weight = fields.Float(
        related='assignment_id.criterion_id.weight', string='Weight %',
        readonly=True)
    score = fields.Float(
        help="Metric scale 0-100.")
    reason = fields.Text(
        help="Mandatory — a line without a reason is not submitted.")
    evidence_ref = fields.Char(
        string='Evidence Ref',
        help="Mandatory for disqualification or extreme scores.")
    is_disqualifying = fields.Boolean(string='Disqualifying')
