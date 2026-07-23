# -*- coding: utf-8 -*-
"""Committee decision (re-engineering batch): only APPROVING committees
decide; the chair (or a delegate) approves/rejects; a decision against the
criteria-engine outcome needs a reason. (The survey scoring layer this file
originally exercised was retired — Track C1 — so the pass/fail context now
comes from beast.evaluation.score criteria rows.)"""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestCommitteeDecision(TransactionCase):

    def setUp(self):
        super().setUp()
        base = self.env.ref('base.group_user').id
        beast = self.env.ref('beast_proc_core.group_beast_user').id
        chair_grp = self.env.ref(
            'beast_proc_core.group_role_committee_chair').id
        tech_grp = self.env.ref(
            'beast_proc_core.group_role_technical_evaluator').id
        self.chair = self.env['res.users'].create({
            'name': 'CD Chair', 'login': 'cd_chair', 'email': 'c@beast.test',
            'groups_id': [(6, 0, [base, beast, chair_grp])]})
        self.member = self.env['res.users'].create({
            'name': 'CD Member', 'login': 'cd_member', 'email': 'm@beast.test',
            'groups_id': [(6, 0, [base, beast])]})
        self.tech = self.env['res.users'].create({
            'name': 'CD Tech', 'login': 'cd_tech', 'email': 't@beast.test',
            'groups_id': [(6, 0, [base, beast, tech_grp])]})
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate'})
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        self.tender = self.env['beast.tender.event'].create(
            {'name': 'CD Tender', 'sourcing_case_id': case.id})
        # criteria-engine fixture: one technical criterion, one sealed
        # technical submission → scoring drives the pass/fail outcome.
        # Criteria freeze once the tender is released — build them in draft.
        self.criterion = self.env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': 'Fit',
            'kind': 'technical', 'weight': 100})
        partner = self.env['res.partner'].create({'name': 'CD Vendor'})
        profile = self.env['beast.vendor.profile'].create({
            'partner_id': partner.id, 'qualification_status': 'qualified'})
        self.invitation = self.env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id, 'vendor_profile_id': profile.id})
        submission = self.env['beast.bid.submission'].sudo().create({
            'invitation_id': self.invitation.id, 'envelope': 'technical'})
        self.tender.sudo().write({'state': 'evaluation'})
        submission.sudo().write({'state': 'sealed'})
        self.evaluation = self.env['beast.evaluation'].create(
            {'tender_id': self.tender.id})
        self.evaluation.sudo().write({'state': 'in_progress'})
        self.committee = self.env['beast.committee'].create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id, 'name': 'Tech',
            'committee_type': 'Technical', 'is_approving': True,
            'member_ids': [
                (0, 0, {'user_id': self.chair.id, 'role': 'chair'}),
                (0, 0, {'user_id': self.member.id, 'role': 'voting'})]})
        self.assignment = self.env['beast.evaluation.assignment'].sudo(
            ).create({'evaluation_id': self.evaluation.id,
                      'criterion_id': self.criterion.id,
                      'evaluator_id': self.tech.id})

    def _record_score(self, value):
        return self.env['beast.evaluation.score'].with_user(self.tech).create({
            'assignment_id': self.assignment.id,
            'invitation_id': self.invitation.id,
            'score': value,
            'reason': 'Assessed against the frozen criterion.'})

    def test_criteria_outcome_states(self):
        # nothing scored yet → undetermined
        self.assertEqual(self.committee._criteria_outcome(), 'undetermined')
        # a passing technical score (>= the 70 default threshold) → pass
        self._record_score(80.0)
        self.evaluation.invalidate_cache()
        self.assertEqual(self.committee._criteria_outcome(), 'pass')

    def test_chair_approve_aligned_needs_no_reason(self):
        self._record_score(80.0)
        self.evaluation.invalidate_cache()
        self.committee.with_user(self.chair).action_committee_approve()
        self.assertEqual(self.committee.decision, 'approved')
        self.assertEqual(self.committee.decided_by_id, self.chair)

    def test_chair_approve_against_failing_needs_reason(self):
        self._record_score(40.0)   # below the 70 threshold → fail
        self.evaluation.invalidate_cache()
        c = self.committee.with_user(self.chair)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            c.action_committee_approve()         # against a failing outcome
        c.action_committee_approve(
            reason='Sole qualified source for the event window')
        self.assertEqual(self.committee.decision, 'approved')

    def test_chair_reject_against_passing_needs_reason(self):
        self._record_score(80.0)
        self.evaluation.invalidate_cache()
        c = self.committee.with_user(self.chair)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            c.action_committee_reject()          # against a passing outcome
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
