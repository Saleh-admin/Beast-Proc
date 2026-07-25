# -*- coding: utf-8 -*-
"""Flow 9.11 — Award Recommendation & Approval (ZAWD01).

FIXTURE NOTE. The tender/evaluation/ranking backdrop is built MINIMALLY by
direct creates and sanctioned direct writes (``state`` values, committee
closure): the upstream lifecycle actions (bid opening ceremony, scoring,
moderation, committee voting) are heavy multi-role flows owned by Phases
6/7 and are exercised by THEIR test suites. The evaluation-side models
(``beast.evaluation`` / ``beast.ranking.line`` / ``beast.committee``) are
consumed strictly through the §6 interface contract (built in parallel), so
fixture creates filter their vals to the fields the installed model actually
declares — extra contract fields degrade gracefully, required ones are
provided.
"""
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestAward(TransactionCase):

    # ------------------------------------------------------------------
    # Fixture
    # ------------------------------------------------------------------
    def setUp(self):
        super().setUp()
        env = self.env
        group = lambda xmlid: env.ref(xmlid).id  # noqa: E731
        base_groups = [group('base.group_user'),
                       group('beast_proc_core.group_beast_user'),
                       group('approvals.group_approval_user'),
                       group('purchase.group_purchase_user')]
        self.buyer = env['res.users'].create({
            'name': 'AWD Buyer', 'login': 'beast_awd_buyer', 'email': 'beast_awd_buyer@beast.test',
            'groups_id': [(6, 0, base_groups + [
                group('beast_proc_core.group_role_buyer')])],
        })
        self.chair = env['res.users'].create({
            'name': 'AWD Chair', 'login': 'beast_awd_chair', 'email': 'beast_awd_chair@beast.test',
            'groups_id': [(6, 0, base_groups + [
                group('beast_proc_core.group_role_committee_chair')])],
        })
        self.approver = env['res.users'].create({
            'name': 'AWD DoA Approver', 'login': 'beast_awd_approver', 'email': 'beast_awd_approver@beast.test',
            'groups_id': [(6, 0, base_groups + [
                group('beast_proc_core.group_role_award_approver')])],
        })
        # matrix rows — the PR walk crosses two approval stages before the
        # award stage; the 'awarded' row is THE DoA authority (D9)
        for stage in ('business_review', 'budget_check', 'doa_approval',
                      'awarded'):
            env['beast.approval.matrix'].create({
                'stage_code': stage,
                'value_from': 0, 'value_to': 0,
                'approver_user_id': self.approver.id,
            })

        # vendors (qualified — sanctioned audited write)
        self.profile_a = self._make_profile('AWD Vendor A')
        self.profile_b = self._make_profile('AWD Vendor B')

        # PR walked to its Evaluation stage through the real engine
        self.pr = env['beast.proc.request'].create({})
        self._walk_pr_to_evaluation()

        # tender (sub-transaction; state set by sanctioned direct write —
        # the release/close lifecycle is Phase 6's suite)
        # entering the sourcing stage auto-creates the case (workflow_ext
        # intake hook) — reuse it; one case per PR is a hard constraint
        case = env['beast.sourcing.case'].search([('pr_id', '=', self.pr.id)]) \
            or env['beast.sourcing.case'].create({'pr_id': self.pr.id})
        self.tender = env['beast.tender.event'].create({
            'name': 'AWD Test Tender', 'sourcing_case_id': case.id})
        self.inv_a = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': self.profile_a.id})
        self.inv_b = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': self.profile_b.id})
        self.tender.write({'state': 'evaluation'})

        # evaluation backdrop (§6 interface contract, field-filtered creates)
        self.committee = self._contract_create('beast.committee', {
            'name': 'AWD Test Committee', 'tender_id': self.tender.id})
        self.committee.sudo().write({'state': 'closed'})
        self.evaluation = self._contract_create('beast.evaluation', {
            'name': 'AWD Test Evaluation',
            'tender_id': self.tender.id,
            'committee_id': self.committee.id,
            'technical_pass_threshold': 0.0,
        })
        # The qualified set is DERIVED (compute over sealed technical
        # submissions + scores — a direct write is discarded): seed one
        # sealed technical submission per invitation; with threshold 0 and
        # no disqualifying scores both vendors qualify.
        Submission = env['beast.bid.submission'].sudo()
        self.sub_a = Submission.create({
            'invitation_id': self.inv_a.id, 'envelope': 'technical',
            'state': 'sealed'})
        self.sub_b = Submission.create({
            'invitation_id': self.inv_b.id, 'envelope': 'technical',
            'state': 'sealed'})
        # A wins rank 1 (best combined AND best commercial); B is rank 2
        # with a worse commercial score → awarding B is a NON-LOWEST case.
        self.rank_a = self._contract_create('beast.ranking.line', {
            'evaluation_id': self.evaluation.id,
            'invitation_id': self.inv_a.id,
            'technical_score': 90.0, 'commercial_score': 90.0,
            'combined_score': 90.0, 'rank': 1,
            'calculation_basis': '70/30 weighted, price-normalized'})
        self.rank_b = self._contract_create('beast.ranking.line', {
            'evaluation_id': self.evaluation.id,
            'invitation_id': self.inv_b.id,
            'technical_score': 70.0, 'commercial_score': 80.0,
            'combined_score': 73.0, 'rank': 2,
            'calculation_basis': '70/30 weighted, price-normalized'})
        self._lock_evaluation()

        # budget already cleared by the PR walk (clear_for at budget_check)
        # — a second direct-create would trip the engine's duplicate check
        self.reservation = env['beast.budget.reservation'].search([
            ('model_name', '=', 'beast.proc.request'),
            ('res_id', '=', self.pr.id), ('state', '=', 'cleared')], limit=1)
        self.assertTrue(self.reservation)

        self.award = env['beast.award'].create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id,
        })

    def _make_profile(self, name):
        partner = self.env['res.partner'].create({'name': name})
        profile = self.env['beast.vendor.profile'].create(
            {'partner_id': partner.id})
        profile.write({'qualification_status': 'qualified'})
        return profile

    def _contract_create(self, model, vals):
        """Create honoring the §6 interface contract: only fields the
        (parallel-built) model actually declares are passed."""
        Model = self.env[model].sudo()
        return Model.create(
            {k: v for k, v in vals.items() if k in Model._fields})

    def _lock_evaluation(self, state='locked'):
        vals = {'state': state}
        if 'technical_locked' in self.evaluation._fields:
            vals['technical_locked'] = True
        self.evaluation.sudo().write(vals)

    def _approve_open_request(self, instance):
        # sudo: the test env (uid 1, su=False) is subject to the Approvals
        # app's owner/approver record rules — requests opened inside another
        # user's decision callback are invisible to it.
        request = instance.sudo().approval_request_ids.filtered(
            lambda r: r.request_status in ('new', 'pending',
                                           'under_approval'))
        self.assertEqual(len(request), 1)
        request.with_user(self.approver).action_approve()
        return request

    def _walk_pr_to_evaluation(self):
        self.pr.beast_start_workflow('BEAST.PR')
        instance = self.pr.beast_instance_id
        instance.advance(reason='test: to business review')
        self._approve_open_request(instance)   # business_review → budget
        # the budget_check stage cannot complete without a cleared
        # reservation (flow 9.3 gate) — clear before approving
        self.env['beast.budget.reservation'].clear_for(
            self.pr, self.pr.amount_total or 1.0,
            external_reference='TEST-BUD-%d' % self.pr.id,
            attestation='test: external budget confirmation')
        # S3: the budget approval opens the DoA band FOLLOW-ON approval
        # (approval-time authority — no doa_approval stage)
        self._approve_open_request(instance)   # budget_check approval
        # the DoA decision completes budget_check; 'approved' is a
        # pass-through milestone — the engine forwards into sourcing
        self._approve_open_request(instance)   # DoA follow-on → sourcing
        # flow 9.4 gate: sourcing exits only with an APPROVED strategy —
        # sanctioned direct write; the assess/confirm/approve lifecycle is
        # the sourcing suite's concern. A DIRECT route keeps this suite's
        # tender a backdrop (no live tender-chain gates).
        case = self.env['beast.sourcing.case'].search(
            [('pr_id', '=', self.pr.id)], limit=1)
        case.sudo().write({'state': 'completed',
                           'selected_route': 'direct_low'})
        instance.advance(reason='test: to tendering')
        instance.advance(reason='test: to bidding')
        instance.advance(reason='test: to evaluation')
        self.assertEqual(self.pr.state, 'evaluation')

    def _recommendable_award(self, invitation=None):
        """Propose, then optionally repoint the single line."""
        self.award.with_user(self.buyer).action_propose()
        if invitation is not None:
            self.award.line_ids.write({
                'invitation_id': invitation.id,
                'ranking_line_id': (self.rank_b if invitation == self.inv_b
                                    else self.rank_a).id})
        return self.award

    # ------------------------------------------------------------------
    # Propose — requires a LOCKED evaluation + CLOSED committee; proposal
    # only, never an award
    # ------------------------------------------------------------------
    def test_propose_requires_locked_evaluation(self):
        self._lock_evaluation(state='in_progress')
        with self.assertRaises(BeastProcError) as err:
            self.award.with_user(self.buyer).action_propose()
        self.assertIn('APR-001', str(err.exception))
        self._lock_evaluation()
        self.award.with_user(self.buyer).action_propose()
        self.assertEqual(self.award.basis_type, 'highest_combined')
        self.assertEqual(len(self.award.line_ids), 1)
        line = self.award.line_ids
        self.assertEqual(line.invitation_id, self.inv_a)
        self.assertEqual(line.allocation_pct, 100.0)
        self.assertIn('rank 1', self.award.recommendation_note)
        self.assertEqual(self.award.state, 'draft')          # NO auto-award
        self.assertEqual(self.pr.state, 'evaluation')        # nothing moved

    # ------------------------------------------------------------------
    # Recommend — the blocking validations
    # ------------------------------------------------------------------
    def test_recommend_allocation_must_total_100(self):
        award = self._recommendable_award()
        award.line_ids.write({'allocation_pct': 50.0})
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_recommend()
        self.assertIn('THR-001', str(err.exception))

    def test_recommend_rejects_unqualified_line(self):
        award = self._recommendable_award(invitation=self.inv_b)
        # drop B out of the derived qualified set: its only technical
        # submission becomes superseded (sanctioned direct write)
        self.sub_b.sudo().with_context(
            beast_bid_opening=True).write({'superseded': True})
        self.evaluation.invalidate_cache(['qualified_invitation_ids'])
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_recommend()
        self.assertIn('QUO-001', str(err.exception))

    def test_recommend_rechecks_vendor_restriction(self):
        award = self._recommendable_award()
        self.profile_a.sudo().with_context(
            beast_restriction_action=True).write({'restriction': 'suspended'})
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_recommend()
        self.assertIn('QUO-001', str(err.exception))

    def test_recommend_requires_cleared_budget(self):
        award = self._recommendable_award()
        # neutralize EVERY cleared reservation of the PR — the fixture walk
        # cleared the budget gate (flow 9.3), which created its own one
        self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', 'beast.proc.request'),
            ('res_id', '=', self.pr.id),
        ]).write({'state': 'draft'})
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_recommend()
        self.assertIn('BUD-001', str(err.exception))

    def test_recommend_non_lowest_requires_justification(self):
        award = self._recommendable_award(invitation=self.inv_b)
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_recommend()
        self.assertIn('THR-001', str(err.exception))
        award.write({'non_lowest_justification':
                     'Vendor B: highest combined technical fit for the '
                     'critical scope; side-by-side comparison attached.'})
        award.with_user(self.buyer).action_recommend()
        self.assertEqual(award.state, 'recommended')

    def test_recommend_lowest_passes_without_justification(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        self.assertEqual(award.state, 'recommended')

    # ------------------------------------------------------------------
    # Merge plan 4.6: no-award/re-award, endorsement return, blocker
    # guard, lowest-compliant proposal
    # ------------------------------------------------------------------
    def _make_head(self):
        group = lambda x: self.env.ref(x).id  # noqa: E731
        return self.env['res.users'].create({
            'name': 'AWD Head', 'login': 'awd_head',
            'email': 'awd_head@beast.test',
            'groups_id': [(6, 0, [
                group('base.group_user'),
                group('beast_proc_core.group_beast_user'),
                group('beast_proc_core.group_role_head_procurement')])],
        })

    def test_no_award_then_reaward(self):
        head = self._make_head()
        award = self._recommendable_award()
        with self.assertRaises(BeastProcError):
            award.with_user(self.buyer).action_no_award()   # role gate
        with self.assertRaises(BeastProcError):
            award.with_user(head).action_no_award()         # reason gate
        award.write({'no_award_reason':
                     'Every offer exceeded the budget envelope.'})
        award.with_user(head).action_no_award()
        self.assertEqual(award.state, 'no_award')
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', award._name), ('res_id', '=', award.id),
            ('action_code', '=', 'AWD-NO-AWARD')])
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)
        # re-award: a NEW draft record on the same tender/evaluation
        action = award.with_user(self.buyer).action_reaward()
        new_award = self.env['beast.award'].browse(action['res_id'])
        self.assertEqual(new_award.state, 'draft')
        self.assertEqual(new_award.tender_id, award.tender_id)
        self.assertEqual(new_award.evaluation_id, award.evaluation_id)
        self.assertEqual(award.state, 'no_award')   # evidence untouched

    def test_endorse_return_to_buyer(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        with self.assertRaises(BeastProcError):
            award.with_user(self.chair).action_endorse_return()
        award.write({'endorse_return_note':
                     'Rework the allocation between the two lots.'})
        award.with_user(self.chair).action_endorse_return()
        self.assertEqual(award.state, 'draft')
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', award._name), ('res_id', '=', award.id),
            ('action_code', '=', 'AWD-ENDORSE-RETURN')]))

    def test_open_committee_condition_blocks_recommend(self):
        award = self._recommendable_award()
        Task = self.env['beast.task'].sudo()
        blocker = Task.create({
            'name': 'Discharge committee CONDITIONS — insurance gap',
            'model_name': 'beast.committee',
            'res_id': self.committee.id,
            'evidence_required': True,
        })
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_recommend()
        self.assertIn('condition', str(err.exception).lower())
        blocker.with_user(self.buyer).action_complete(
            evidence_ref='DOC/2026/00099')
        award.with_user(self.buyer).action_recommend()
        self.assertEqual(award.state, 'recommended')

    def test_propose_lowest_compliant_basis(self):
        self._lock_evaluation()
        self.award.with_user(self.buyer).action_propose_lowest()
        self.assertEqual(self.award.basis_type, 'lowest_compliant')
        self.assertEqual(len(self.award.line_ids), 1)
        self.assertIn('LOWEST', self.award.recommendation_note.upper())

    # ------------------------------------------------------------------
    # Endorse — Committee Chair only
    # ------------------------------------------------------------------
    def test_endorse_chair_only(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_endorse()
        self.assertIn('APR-001', str(err.exception))
        award.with_user(self.chair).action_endorse()
        self.assertEqual(award.state, 'endorsed')

    def test_endorse_requires_the_actual_committee_chair(self):
        """Holding the Chair ROLE is not enough — when the lead committee
        names a chair member, only that chair (or delegate) may endorse.
        Guards the previously-dead chair-identity check (SoD)."""
        group = lambda x: self.env.ref(x).id  # noqa: E731
        other_chair = self.env['res.users'].create({
            'name': 'AWD Other Chair', 'login': 'awd_other_chair',
            'email': 'awd_other_chair@beast.test',
            'groups_id': [(6, 0, [
                group('base.group_user'),
                group('beast_proc_core.group_beast_user'),
                group('beast_proc_core.group_role_committee_chair')])],
        })
        # self.chair becomes THE chair member of the lead committee
        self.env['beast.committee.member'].sudo().create({
            'committee_id': self.committee.id,
            'user_id': self.chair.id, 'role': 'chair'})
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        # other_chair holds the role group but is NOT this committee's chair
        with self.assertRaises(BeastProcError) as err:
            award.with_user(other_chair).action_endorse()
        self.assertIn('APR-001', str(err.exception))
        # the real committee chair can endorse
        award.with_user(self.chair).action_endorse()
        self.assertEqual(award.state, 'endorsed')

    def test_rejected_ruling_committee_blocks_award(self):
        """The binding engagement ruling vote is not decorative: a REJECTED
        ruling committee blocks award readiness."""
        self.committee.sudo().write({
            'evaluation_id': self.evaluation.id,
            'is_approving': True, 'weight': 100.0,
            'decision': 'rejected', 'state': 'closed'})
        self.evaluation.invalidate_cache()
        self.assertEqual(self.evaluation.engagement_verdict, 'rejected')
        with self.assertRaises(BeastProcError) as err:
            self.award.with_user(self.buyer).action_propose()
        self.assertIn('APR-001', str(err.exception))
        # clearing the rejection (approve) lets the award proceed
        self.committee.sudo().write({'decision': 'approved'})
        self.evaluation.invalidate_cache()
        self.award.with_user(self.buyer).action_propose()
        self.assertEqual(self.award.state, 'draft')

    # ------------------------------------------------------------------
    # Submit → PR 'awarded' approval stage auto-opens the matrix request;
    # the approval decision locks the award (THE final authority step, D9)
    # ------------------------------------------------------------------
    def test_submit_opens_doa_approval_and_approval_locks_award(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        award.with_user(self.chair).action_endorse()
        award.with_user(self.buyer).action_submit_for_approval()

        instance = self.pr.beast_instance_id
        self.assertEqual(self.pr.state, 'awarded')
        request = instance.sudo().approval_request_ids.filtered(
            lambda r: r.beast_stage_code == 'awarded'
            and r.request_status in ('new', 'pending', 'under_approval'))
        self.assertEqual(len(request), 1,
                         'entering the awarded stage must auto-open the '
                         'matrix-resolved approval request')

        request.with_user(self.approver).action_approve()

        self.assertEqual(award.state, 'approved')
        self.assertTrue(award.approved_at)
        self.assertIn(self.approver.login, award.approved_by_ref)
        self.assertEqual(self.tender.state, 'awarded')
        self.assertEqual(self.pr.state, 'contracted')
        # immutability: the approved award record is frozen
        with self.assertRaises(BeastProcError) as err:
            award.write({'recommendation_note': 'tamper'})
        self.assertIn('immutable', str(err.exception))
        with self.assertRaises(BeastProcError):
            award.line_ids.write({'allocation_pct': 40.0})
        with self.assertRaises(BeastProcError):
            award.unlink()

    def test_submit_requires_endorsement(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.buyer).action_submit_for_approval()
        self.assertIn('APR-001', str(err.exception))

    # ------------------------------------------------------------------
    # BAFO — round tracked; original offers preserved by the tender seal
    # ------------------------------------------------------------------
    def test_bafo_round_tracks_tied_vendors(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_open_bafo()
        bafo = award.bafo_round_ids
        self.assertEqual(len(bafo), 1)
        self.assertEqual(bafo.state, 'open')
        self.assertEqual(bafo.invitation_ids, self.inv_a)
        bafo.write({'note': 'Vendor A improved 3% — new sealed submission '
                            'SUB ref recorded on the tender.'})
        bafo.action_close_bafo()
        self.assertEqual(bafo.state, 'closed')

    # ------------------------------------------------------------------
    # P1-DoA — department-head resolution + standing delegate + requester SoD
    # ------------------------------------------------------------------
    def test_doa_department_head_resolution_and_delegate(self):
        dept = self.env['hr.department'].sudo().create({'name': 'DoA Dept'})
        emp = self.env['hr.employee'].sudo().create({
            'name': 'DoA Head', 'user_id': self.approver.id,
            'department_id': dept.id})
        dept.sudo().write({'manager_id': emp.id})
        pr = self.env['beast.proc.request'].sudo().create(
            {'department_id': dept.id})
        row = self.env['beast.approval.matrix'].sudo().create({
            'stage_code': 'business_review', 'value_from': 0, 'value_to': 0,
            'approver_source': 'department_head'})
        # department_head resolves the requesting department's manager
        self.assertEqual(row.get_approver_users(record=pr), self.approver)
        # a standing DoA delegate substitutes for the head
        self.env['beast.doa.delegate'].sudo().create({
            'delegator_user_id': self.approver.id,
            'delegate_user_id': self.buyer.id})
        self.assertEqual(row.get_approver_users(record=pr), self.buyer)

    def test_requester_cannot_endorse_own_award(self):
        award = self._recommendable_award()
        award.with_user(self.buyer).action_recommend()
        self.pr.sudo().write({'requester_id': self.chair.id})
        with self.assertRaises(BeastProcError) as err:
            award.with_user(self.chair).action_endorse()
        self.assertIn('APR-001', str(err.exception))
        # an independent chair CAN endorse
        self.pr.sudo().write({'requester_id': self.buyer.id})
        award.with_user(self.chair).action_endorse()
        self.assertEqual(award.state, 'endorsed')

    def test_requester_cannot_be_committee_member(self):
        self.pr.sudo().write({'requester_id': self.buyer.id})
        com = self.env['beast.committee'].sudo().create({
            'tender_id': self.tender.id, 'name': 'SoD Committee'})
        self.env['beast.committee.member'].sudo().create({
            'committee_id': com.id, 'user_id': self.buyer.id,
            'role': 'chair', 'coi_declared': True})
        with self.assertRaises(BeastProcError) as err:
            com.action_constitute()
        self.assertIn('APR-001', str(err.exception))
