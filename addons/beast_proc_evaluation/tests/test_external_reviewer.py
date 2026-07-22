# -*- coding: utf-8 -*-
"""Track E5 — external committee reviewers (member_kind), barred from the
commercial committee (policy §3.3.3)."""
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestExternalReviewer(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].sudo().create({'context_type': 'event'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'ER Tender', 'sourcing_case_id': case.id})
        self.ext = env['res.users'].create({
            'name': 'External Reviewer', 'login': 'beast_ext_reviewer',
            'email': 'beast_ext_reviewer@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('beast_proc_core.group_role_external_reviewer').id])]})

    def test_member_kind_stored(self):
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'committee_type': 'Technical'})
        m = self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.ext.id,
            'role': 'voting', 'member_kind': 'external'})
        self.assertEqual(m.member_kind, 'external')

    def test_external_barred_from_commercial_committee(self):
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'committee_type': 'Commercial'})
        self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.ext.id,
            'role': 'chair', 'member_kind': 'external'})
        with self.assertRaises(BeastProcError) as err:
            com.sudo().action_constitute()
        self.assertIn('APR-001', str(err.exception))
        self.assertIn('commercial', str(err.exception).lower())

    def test_external_allowed_on_technical_committee(self):
        """The commercial bar must NOT fire for a technical committee (it may
        still stop later for COI/quorum — just not the commercial-party rule)."""
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'committee_type': 'Technical'})
        self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.ext.id,
            'role': 'chair', 'member_kind': 'external'})
        try:
            com.sudo().action_constitute()
        except BeastProcError as exc:
            # allowed to fail on a LATER control, but never the commercial bar
            self.assertNotIn('commercial', str(exc).lower())

    # ------------------------------------------------------------------
    # Track E5b — reviewer portal access model (record rules + scoring)
    # ------------------------------------------------------------------
    def _open_evaluation_with_assignment(self, evaluator):
        """A minimal in-progress evaluation with a TECHNICAL criterion, one
        invited bidder and a scoring assignment for ``evaluator``."""
        env = self.env
        crit = env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': 'Method Statement',
            'kind': 'technical', 'weight': 100.0})
        partner = env['res.partner'].sudo().create({'name': 'ER Bidder'})
        profile = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        profile.sudo().write({'qualification_status': 'qualified'})
        inv = env['beast.vendor.invitation'].sudo().create({
            'tender_id': self.tender.id, 'vendor_profile_id': profile.id})
        ev = env['beast.evaluation'].sudo().create(
            {'tender_id': self.tender.id})
        ev.sudo().write({'state': 'in_progress'})
        assign = env['beast.evaluation.assignment'].sudo().create({
            'evaluation_id': ev.id, 'criterion_id': crit.id,
            'evaluator_id': evaluator.id, 'invitation_id': inv.id})
        return ev, assign, inv

    def test_reviewer_can_score_own_assignment(self):
        """The external reviewer records their own score AS themselves — the
        APR-001 owner check and the EVA-SCORE audit attribute to them."""
        ev, assign, inv = self._open_evaluation_with_assignment(self.ext)
        score = self.env['beast.evaluation.score'].with_user(self.ext).create({
            'assignment_id': assign.id, 'invitation_id': inv.id,
            'score': 72.0, 'reason': 'Solid, compliant method statement.'})
        self.assertEqual(score.evaluator_id, self.ext)
        self.assertAlmostEqual(score.score, 72.0, places=2)

    def test_reviewer_record_rule_scopes_reads(self):
        """A reviewer sees ONLY their own assignments/scores — never another
        evaluator's, even on the same evaluation."""
        ev, assign, inv = self._open_evaluation_with_assignment(self.ext)
        other = self.env['res.users'].create({
            'name': 'Other Reviewer', 'login': 'beast_ext_reviewer2',
            'email': 'beast_ext_reviewer2@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_external_reviewer').id])]})
        crit2 = self.env['beast.tender.criterion'].sudo().create({
            'tender_id': self.tender.id, 'name': 'HSE Plan',
            'kind': 'technical', 'weight': 0.0})
        self.env['beast.evaluation.assignment'].sudo().create({
            'evaluation_id': ev.id, 'criterion_id': crit2.id,
            'evaluator_id': other.id, 'invitation_id': inv.id})
        visible = self.env['beast.evaluation.assignment'].with_user(
            self.ext).search([('evaluation_id', '=', ev.id)])
        self.assertEqual(visible, assign,
                         "reviewer must see only their own assignment row")

    def test_reviewer_cannot_score_unassigned(self):
        """A reviewer cannot score through someone else's assignment
        (APR-001)."""
        ev, assign, inv = self._open_evaluation_with_assignment(self.ext)
        intruder = self.env['res.users'].create({
            'name': 'Intruder Reviewer', 'login': 'beast_ext_intruder',
            'email': 'beast_ext_intruder@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_external_reviewer').id])]})
        with self.assertRaises(Exception):
            self.env['beast.evaluation.score'].with_user(intruder).create({
                'assignment_id': assign.id, 'invitation_id': inv.id,
                'score': 50.0, 'reason': 'not my assignment'})
