# -*- coding: utf-8 -*-
"""Default scoring composition: when no manual assignment exists, every
VOTING member of each committee is auto-assigned every criterion of
that committee's kind (all bidders; auto-scored price criteria
excluded). Manual assignments always win — auto never adds on top."""
from odoo.tests.common import TransactionCase, tagged


class AutoAssignFixture(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].sudo().create(
            {'context_type': 'corporate'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'Auto-Assign Tender', 'sourcing_case_id': case.id,
            'criteria_ids': [
                (0, 0, {'name': 'T1', 'kind': 'technical', 'weight': 60}),
                (0, 0, {'name': 'T2', 'kind': 'technical', 'weight': 40}),
                (0, 0, {'name': 'C1 Price', 'kind': 'commercial',
                        'weight': 60, 'is_price': True}),
                (0, 0, {'name': 'C2 Payment terms', 'kind': 'commercial',
                        'weight': 40}),
            ]})
        self.evaluation = env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        Users = env['res.users'].sudo().with_context(
            no_reset_password=True)
        self.users = {
            login: Users.create({
                'name': login, 'login': 'auto_%s' % login,
                'email': 'auto_%s@beast.test' % login,
                'groups_id': [(6, 0, [env.ref('base.group_user').id])]})
            for login in ('t_chair', 't_vote', 't_secr', 'c_chair',
                          'c_vote')}
        Committee = env['beast.committee'].sudo()
        Member = env['beast.committee.member'].sudo()
        self.tech = Committee.create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id,
            'name': 'Technical Evaluation Committee',
            'committee_type': 'technical'})
        Member.create([
            {'committee_id': self.tech.id,
             'user_id': self.users['t_chair'].id, 'role': 'chair'},
            {'committee_id': self.tech.id,
             'user_id': self.users['t_vote'].id, 'role': 'voting'},
            {'committee_id': self.tech.id,
             'user_id': self.users['t_secr'].id, 'role': 'secretary'},
        ])
        self.comm = Committee.create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id,
            'name': 'Commercial Evaluation Committee',
            'committee_type': 'commercial'})
        Member.create([
            {'committee_id': self.comm.id,
             'user_id': self.users['c_chair'].id, 'role': 'chair'},
            {'committee_id': self.comm.id,
             'user_id': self.users['c_vote'].id, 'role': 'voting'},
        ])

@tagged('post_install', '-at_install', 'beast_proc')
class TestAutoAssignments(AutoAssignFixture):

    def test_every_voting_member_scores_their_committee_kind(self):
        created = self.evaluation._auto_generate_assignments()
        # technical: 2 voting members x 2 criteria; commercial: 2 voting
        # members x 1 non-price criterion — the secretary never scores,
        # the auto-scored price criterion takes no assignment
        self.assertEqual(len(created), 2 * 2 + 2 * 1)
        tech = created.filtered(lambda a: a.criterion_kind == 'technical')
        self.assertEqual(
            set(tech.mapped('evaluator_id')),
            {self.users['t_chair'], self.users['t_vote']})
        self.assertEqual(set(tech.mapped('criterion_id.name')),
                         {'T1', 'T2'})
        comm = created.filtered(
            lambda a: a.criterion_kind == 'commercial')
        self.assertEqual(comm.mapped('criterion_id.name'), ['C2 Payment '
                                                            'terms'])
        self.assertFalse(created.mapped('invitation_id'),
                         'auto assignments cover every bidder')

    def test_start_accepts_already_advanced_tender(self):
        """The tender-side hook may have moved the tender to
        'evaluation' already — the evaluation's own Start must accept
        the hand-off instead of demanding submission_closed (live
        finding, TND/2026/00027)."""
        self.evaluation.sudo().write({'committee_id': self.tech.id})
        self.tech.sudo().write({'state': 'constituted'})
        self.tender.sudo().write({'state': 'evaluation'})
        self.evaluation.action_start()
        self.assertEqual(self.evaluation.state, 'in_progress')
        self.assertTrue(self.evaluation.assignment_ids,
                        'auto-assignments still compose on start')

    def test_confirm_qualified_has_a_ui_caller(self):
        """P-2's recorded confirmation gates the opening ceremony, so
        the action must be reachable from the evaluation form (live
        finding: action_confirm_qualified had NO caller anywhere)."""
        arch = self.env['beast.evaluation'].fields_view_get(
            view_id=self.env.ref(
                'beast_proc_evaluation.view_beast_evaluation_form').id,
            view_type='form')['arch']
        self.assertIn('action_confirm_qualified', arch)
        self.assertIn('action_authorize_opening', arch)

    def test_standing_committee_loads_composition(self):
        """Picking a standing committee on a draft review loads its
        members/head/type/quorum — no re-adding people every time."""
        env = self.env
        tpl = env['beast.committee.template'].sudo().create({
            'name': 'Standing Technical Committee',
            'committee_type': 'technical', 'quorum_count': 3,
            'is_approving': True,
            'member_ids': [
                (0, 0, {'user_id': self.users['t_chair'].id,
                        'role': 'chair'}),
                (0, 0, {'user_id': self.users['t_vote'].id,
                        'role': 'voting'}),
                (0, 0, {'user_id': self.users['t_secr'].id,
                        'role': 'secretary'}),
            ]})
        committee = env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'name': 'ad-hoc'})
        committee.source_template_id = tpl
        committee._onchange_source_template()
        self.assertEqual(committee.name, 'Standing Technical Committee')
        self.assertTrue(committee.is_approving)
        self.assertEqual(committee.quorum_count, 3)
        self.assertEqual(
            {(m.user_id.login, m.role) for m in committee.member_ids},
            {(self.users['t_chair'].login, 'chair'),
             (self.users['t_vote'].login, 'voting'),
             (self.users['t_secr'].login, 'secretary')})

    def test_manual_assignments_win(self):
        self.env['beast.evaluation.assignment'].sudo().create({
            'evaluation_id': self.evaluation.id,
            'evaluator_id': self.users['t_vote'].id,
            'criterion_id': self.tender.criteria_ids[0].id})
        created = self.evaluation._auto_generate_assignments()
        self.assertFalse(created, 'a manual composition suppresses auto')
        self.assertEqual(len(self.evaluation.assignment_ids), 1)


@tagged('post_install', '-at_install', 'beast_proc')
class TestScoringSession(AutoAssignFixture):
    """My Scoring: the evaluator's pre-built worklist — type score +
    reason, submit; the immutable score rows are created as the acting
    user so every model guard applies."""

    def setUp(self):
        super().setUp()
        env = self.env
        self.users['t_vote'].sudo().write({'groups_id': [
            (4, env.ref('beast_proc_core.group_beast_user').id),
            (4, env.ref(
                'beast_proc_core.group_role_technical_evaluator').id)]})
        partner = env['res.partner'].sudo().create({'name': 'MS Vendor'})
        profile = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        profile.sudo().write({'qualification_status': 'qualified'})
        self.invitation = env['beast.vendor.invitation'].sudo().create({
            'tender_id': self.tender.id,
            'vendor_profile_id': profile.id})
        submission = env['beast.bid.submission'].sudo().create({
            'invitation_id': self.invitation.id,
            'envelope': 'technical'})
        submission.sudo().write({'state': 'sealed'})
        self.evaluation._auto_generate_assignments()
        self.evaluation.sudo().write({'state': 'in_progress'})

    def test_session_prebuilds_and_records(self):
        Session = self.env['beast.evaluation.scoring.session'] \
            .with_user(self.users['t_vote'])
        session = Session.create({})
        # t_vote holds 2 technical assignments x 1 eligible bidder
        self.assertEqual(len(session.line_ids), 2)
        self.assertEqual(set(session.line_ids.mapped(
            'criterion_id.name')), {'T1', 'T2'})
        line = session.line_ids.filtered(
            lambda l: l.criterion_id.name == 'T1')
        line.write({'score': 85.0, 'reason': 'Solid track record.'})
        session.action_submit_scores()
        score = self.env['beast.evaluation.score'].sudo().search([
            ('evaluation_id', '=', self.evaluation.id)])
        self.assertEqual(len(score), 1, 'only the filled line records')
        self.assertEqual(score.evaluator_id, self.users['t_vote'])
        self.assertEqual(score.score, 85.0)
        # the recorded slot drops out of the next session
        session2 = Session.create({})
        self.assertEqual(session2.line_ids.mapped('criterion_id.name'),
                         ['T2'])

    def test_commercial_evaluator_sees_only_own_until_completion(self):
        """Independent scoring is symmetric: a commercial evaluator
        must not read other evaluators' (technical) scores before the
        evaluation completes."""
        env = self.env
        self.users['c_vote'].sudo().write({'groups_id': [
            (4, env.ref('beast_proc_core.group_beast_user').id),
            (4, env.ref(
                'beast_proc_core.group_role_commercial_evaluator').id)]})
        session = env['beast.evaluation.scoring.session'] \
            .with_user(self.users['t_vote']).create({})
        line = session.line_ids[0]
        line.write({'score': 70.0, 'reason': 'Meets the spec.'})
        session.action_submit_scores()
        Score = env['beast.evaluation.score']
        self.assertTrue(Score.sudo().search_count(
            [('evaluation_id', '=', self.evaluation.id)]))
        visible = Score.with_user(self.users['c_vote']).search([])
        self.assertFalse(visible.filtered(
            lambda s: s.evaluator_id != self.users['c_vote']),
            'a commercial evaluator must not see other evaluators\' '
            'scores before completion')
        # after completion the scores open up (same as technical rule)
        self.evaluation.sudo().write({'state': 'completed'})
        visible = Score.with_user(self.users['c_vote']).search(
            [('evaluation_id', '=', self.evaluation.id)])
        self.assertTrue(visible)

    def test_scoped_launch_from_evaluation(self):
        """The evaluation form's My Scoring button scopes the session
        to that evaluation."""
        action = self.evaluation.with_user(
            self.users['t_vote']).action_open_my_scoring()
        session = self.env['beast.evaluation.scoring.session'] \
            .with_user(self.users['t_vote']) \
            .with_context(**action['context']).create({})
        self.assertEqual(len(session.line_ids), 2)
        self.assertTrue(all(
            line.assignment_id.evaluation_id == self.evaluation
            for line in session.line_ids))
