# -*- coding: utf-8 -*-
"""Committee decision + weighted scoring (re-engineering batch): only
APPROVING committees decide; the chair (or a delegate) approves/rejects; a
decision against the computed weighted score needs a reason; surveys are
weighted with a min-to-pass on the survey config."""
from odoo.tests.common import TransactionCase, tagged
from odoo.exceptions import ValidationError

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestCommitteeDecision(TransactionCase):

    def setUp(self):
        super().setUp()
        base = self.env.ref('base.group_user').id
        beast = self.env.ref('beast_proc_core.group_beast_user').id
        chair_grp = self.env.ref(
            'beast_proc_core.group_role_committee_chair').id
        self.chair = self.env['res.users'].create({
            'name': 'CD Chair', 'login': 'cd_chair', 'email': 'c@beast.test',
            'groups_id': [(6, 0, [base, beast, chair_grp])]})
        self.member = self.env['res.users'].create({
            'name': 'CD Member', 'login': 'cd_member', 'email': 'm@beast.test',
            'groups_id': [(6, 0, [base, beast])]})
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = self.env['beast.tender.event'].create(
            {'name': 'CD Tender', 'sourcing_case_id': case.id})
        ev = self.env['beast.evaluation'].create({'tender_id': tender.id})
        self.committee = self.env['beast.committee'].create({
            'tender_id': tender.id, 'evaluation_id': ev.id, 'name': 'Tech',
            'committee_type': 'Technical', 'is_approving': True,
            'member_ids': [
                (0, 0, {'user_id': self.chair.id, 'role': 'chair'}),
                (0, 0, {'user_id': self.member.id, 'role': 'voting'})]})
        self.survey = self.env['survey.survey'].create({
            'title': 'Tech survey', 'scoring_success_min': 70.0})
        self.line = self.env['beast.committee.survey'].create({
            'committee_id': self.committee.id, 'survey_id': self.survey.id,
            'kind': 'self', 'weight': 100.0, 'result_score': 80.0})

    def test_weighted_score_and_pass(self):
        self.committee.invalidate_cache()
        self.assertEqual(self.committee.weighted_score, 80.0)
        self.assertEqual(self.committee.score_threshold, 70.0)
        self.assertEqual(self.committee.score_pass, 'pass')

    def test_all_surveys_must_be_weighted(self):
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.env['beast.committee.survey'].create({
                'committee_id': self.committee.id, 'survey_id': self.survey.id,
                'kind': 'self', 'weight': 0.0})

    def test_chair_approve_aligned_needs_no_reason(self):
        self.committee.with_user(self.chair).action_committee_approve()
        self.assertEqual(self.committee.decision, 'approved')
        self.assertEqual(self.committee.decided_by_id, self.chair)

    def test_chair_reject_against_passing_needs_reason(self):
        c = self.committee.with_user(self.chair)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            c.action_committee_reject()          # against a passing score
        c.action_committee_reject(reason='Vendor withdrew from process')
        self.assertEqual(self.committee.decision, 'rejected')
        self.assertIn('withdrew', self.committee.decision_reason)

    def test_non_approving_committee_cannot_decide(self):
        self.committee.is_approving = False
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.committee.with_user(self.chair).action_committee_approve()

    def test_delegation_grants_chair_access(self):
        # a plain member cannot decide
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.committee.with_user(self.member).action_committee_approve()
        member_row = self.committee.member_ids.filtered(
            lambda m: m.user_id == self.member)
        self.committee.with_user(self.chair).action_delegate_chair(
            member=member_row)
        # the delegate now acts with the chair's access
        self.committee.with_user(self.member).action_committee_approve()
        self.assertEqual(self.committee.decision, 'approved')

    def test_template_committee_is_approving_flag(self):
        tmpl = self.env['beast.evaluation.template'].create({
            'code': 'CD-TPL', 'name': 'CD',
            'committee_ids': [(0, 0, {
                'name': 'Approving Cttee', 'weight': 100.0,
                'is_approving': True})]})
        self.assertTrue(tmpl.committee_ids.is_approving)
