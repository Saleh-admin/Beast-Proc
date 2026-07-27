# -*- coding: utf-8 -*-
"""Default scoring composition: when no manual assignment exists, every
VOTING member of each committee is auto-assigned every criterion of
that committee's kind (all bidders; auto-scored price criteria
excluded). Manual assignments always win — auto never adds on top."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestAutoAssignments(TransactionCase):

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

    def test_manual_assignments_win(self):
        self.env['beast.evaluation.assignment'].sudo().create({
            'evaluation_id': self.evaluation.id,
            'evaluator_id': self.users['t_vote'].id,
            'criterion_id': self.tender.criteria_ids[0].id})
        created = self.evaluation._auto_generate_assignments()
        self.assertFalse(created, 'a manual composition suppresses auto')
        self.assertEqual(len(self.evaluation.assignment_ids), 1)
