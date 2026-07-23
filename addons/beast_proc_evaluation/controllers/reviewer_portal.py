# -*- coding: utf-8 -*-
"""External-reviewer portal (Track E5b).

A committee reviewer (typically an EXTERNAL portal user, member_kind='external')
sees only the scope they are cleared for and records their OWN per-criterion
scores. Two invariants shape this controller:

* **Least exposure.** Record rules scope every read to the reviewer's own
  assignments/evaluation; the templates render bidder IDENTITY only — never
  commercial cost data (external parties are barred from the commercial
  envelope, policy §3.3.3). Scope documents are listed by title, not served.
* **Scores act as the reviewer.** The score is created as the acting user (not
  sudo), so the model's APR-001 ("score only your assigned criteria/vendors")
  guard and the EVA-SCORE audit attribute to the reviewer, exactly as a
  back-office evaluator.
"""
import werkzeug

from odoo import http, _
from odoo.http import request
from odoo.exceptions import UserError, AccessError, ValidationError

OPEN_STATES = ('in_progress', 'moderation')


class BeastReviewerPortal(http.Controller):

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _my_assignments(self):
        """The acting user's assignments on evaluations open for scoring."""
        return request.env['beast.evaluation.assignment'].sudo().search([
            ('evaluator_id', '=', request.env.user.id),
            ('evaluation_id.state', 'in', OPEN_STATES)])

    def _scope_documents(self, evaluation):
        """Titles of documents the reviewer may know about: attachments on the
        originating PR plus the category package's required-document names.
        Titles only — no content is served through this portal."""
        pr = evaluation.tender_id.pr_id
        titles = []
        atts = request.env['ir.attachment'].sudo().search([
            ('res_model', '=', 'beast.proc.request'), ('res_id', '=', pr.id)])
        titles += atts.mapped('name')
        addendum = evaluation.tender_id.operational_addendum_id
        pkg = addendum.category_package_id if addendum else False
        if pkg:
            titles += ['%s (required)' % d.name
                       for d in pkg.line_ids if d.name]
        return titles

    def _slots_for(self, evaluation, assignments):
        """(assignment, invitation, already-scored) rows. An assignment with no
        invitation covers every invited bidder."""
        Invitation = request.env['beast.vendor.invitation'].sudo()
        Score = request.env['beast.evaluation.score'].sudo()
        invitations = Invitation.search(
            [('tender_id', '=', evaluation.tender_id.id)])
        slots = []
        for a in assignments:
            for inv in (a.invitation_id or invitations):
                done = Score.search_count([
                    ('assignment_id', '=', a.id),
                    ('invitation_id', '=', inv.id),
                    ('evaluator_id', '=', request.env.user.id),
                    ('is_revision', '=', False)])
                # Resolve the bidder LABEL under sudo: external reviewers have
                # no beast.vendor.profile ACL (least exposure), so the template
                # must never traverse invitation -> vendor_profile_id itself.
                slots.append({
                    'assignment': a, 'invitation_id': inv.id,
                    'bidder': inv.vendor_profile_id.partner_id.name
                    or inv.display_name,
                    'criterion': a.criterion_id.name,
                    'scored': bool(done)})
        return slots

    # ------------------------------------------------------------------
    # Routes
    # ------------------------------------------------------------------
    @http.route(['/reviewer/beast'], type='http', auth='user', website=True)
    def reviewer_home(self, **kw):
        assignments = self._my_assignments()
        rows = []
        for ev in assignments.mapped('evaluation_id'):
            mine = assignments.filtered(lambda a: a.evaluation_id == ev)
            scored = request.env['beast.evaluation.score'].sudo().search_count([
                ('evaluation_id', '=', ev.id),
                ('evaluator_id', '=', request.env.user.id),
                ('is_revision', '=', False)])
            rows.append({'evaluation': ev, 'criteria': len(mine),
                         'scored': scored})
        return request.render(
            'beast_proc_evaluation.portal_reviewer_home', {'rows': rows})

    @http.route(['/reviewer/beast/eval/<int:evaluation_id>'],
                type='http', auth='user', website=True)
    def reviewer_eval(self, evaluation_id, **kw):
        mine = self._my_assignments().filtered(
            lambda a: a.evaluation_id.id == evaluation_id)
        if not mine:
            return request.not_found()
        evaluation = mine[0].evaluation_id
        return request.render('beast_proc_evaluation.portal_reviewer_eval', {
            'evaluation': evaluation,
            'pr': evaluation.tender_id.pr_id,
            'tender': evaluation.tender_id,
            'slots': self._slots_for(evaluation, mine),
            'scope_docs': self._scope_documents(evaluation),
            'error': kw.get('error'),
            'saved': kw.get('saved'),
        })

    @http.route(['/reviewer/beast/eval/<int:evaluation_id>/score'],
                type='http', auth='user', website=True, methods=['POST'])
    def reviewer_score(self, evaluation_id, **post):
        mine = self._my_assignments().filtered(
            lambda a: a.evaluation_id.id == evaluation_id)
        if not mine:
            return request.not_found()
        Score = request.env['beast.evaluation.score']  # act AS the reviewer
        created = 0
        try:
            # all-or-nothing (hardening, external review 2026-07-23): one
            # invalid row must not leave the earlier rows committed — same
            # savepoint pattern as the sealed-submission controller.
            with request.env.cr.savepoint():
                for a in mine:
                    prefix = 's_%s_' % a.id
                    for key in [k for k in post
                                if k.startswith(prefix)
                                and k.endswith('_score')]:
                        raw = (post.get(key) or '').strip()
                        if raw == '':
                            continue  # left blank -> reviewer skipped it
                        inv_id = int(key[len(prefix):-len('_score')])
                        Score.create({
                            'assignment_id': a.id,
                            'invitation_id': inv_id,
                            'score': float(raw),
                            'reason': (post.get('s_%s_%s_reason'
                                                % (a.id, inv_id)) or '').strip(),
                            'evidence_ref': (post.get('s_%s_%s_ev'
                                                      % (a.id, inv_id))
                                             or '').strip() or False,
                            'is_disqualifying': post.get('s_%s_%s_dq'
                                                         % (a.id, inv_id))
                            in ('1', 'on', 'true'),
                        })
                        created += 1
        except (UserError, AccessError, ValidationError, ValueError) as exc:
            msg = exc.args[0] if exc.args else str(exc)
            return request.redirect('/reviewer/beast/eval/%s?error=%s' % (
                evaluation_id, werkzeug.urls.url_quote(str(msg))))
        return request.redirect('/reviewer/beast/eval/%s?saved=%s' % (
            evaluation_id, created))
