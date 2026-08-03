# -*- coding: utf-8 -*-
"""Evaluation & committee tests (flows 9.8/9.9/9.10 acceptance criteria).

Covers: committee constitution (COI completeness ATT-001, conflicted
member replacement, quorum THR-001, composition); independent scoring
(assignment ownership APR-001, mandatory reason ATT-001, extreme-score
evidence mandate ATT-001, immutability TND-001); moderation (chair
requests, ORIGINAL evaluator resolves appending a revision — original
retained, chair blocked SOD-04); the sealed-envelope protected invariants
(no commercial opening before technical lock TND-001, Bid Opener only
APR-001, SoD-02 blocks the tender preparer, non-qualified commercial
envelopes stay sealed forever); transparent combined ranking (exact
arithmetic, configured weights in the basis, normalization override
mandates); committee voting (mandatory reasons, one immutable vote per
member, non-abstain quorum, chair endorsement) and the frozen closure
pack (content completeness + stage-locked document).
"""
from datetime import timedelta

from psycopg2 import IntegrityError

from odoo import fields
from odoo.tests.common import TransactionCase, tagged
from odoo.tools import mute_logger

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

PRICE_FIELD = 'Total Bid Price (SAR)'


@tagged('post_install', '-at_install', 'beast_proc')
class TestEvaluation(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Tender = self.env['beast.tender.event']
        self.Invitation = self.env['beast.vendor.invitation']
        self.Submission = self.env['beast.bid.submission']
        self.Committee = self.env['beast.committee']
        self.Member = self.env['beast.committee.member']
        self.Vote = self.env['beast.committee.vote']
        self.Evaluation = self.env['beast.evaluation']
        self.Assignment = self.env['beast.evaluation.assignment']
        self.Score = self.env['beast.evaluation.score']
        self.Moderation = self.env['beast.moderation.record']
        self.RankingLine = self.env['beast.ranking.line']
        self.Pack = self.env['beast.closure.pack']
        self.Audit = self.env['beast.audit.event']
        self.item = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')
        self.uom_unit = self.env.ref('uom.product_uom_unit')
        # The price field name is CONFIGURATION — pointed at the frozen
        # template's commercial field for these fixtures.
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.price_field', PRICE_FIELD)

        group_user = self.env.ref('base.group_user')
        beast_user = self.env.ref('beast_proc_core.group_beast_user')

        def make_user(name, login, *group_xmlids):
            return self.env['res.users'].create({
                'name': name, 'login': login,
                'email': '%s@test.example' % login,
                'groups_id': [(6, 0, [group_user.id, beast_user.id] + [
                    self.env.ref(x).id for x in group_xmlids])],
            })
        self.tender_admin = make_user(
            'EVA Tender Admin', 'eva_tnd_admin',
            'beast_proc_core.group_role_tender_admin')
        self.bid_opener = make_user(
            'EVA Bid Opener', 'eva_bid_opener',
            'beast_proc_core.group_role_bid_opener')
        self.bid_opener2 = make_user(
            'EVA Bid Opener Two', 'eva_bid_opener2',
            'beast_proc_core.group_role_bid_opener')
        self.chair_user = make_user(
            'EVA Chair', 'eva_chair',
            'beast_proc_core.group_role_committee_chair')
        self.chair2_user = make_user(
            'EVA Other Chair', 'eva_chair2',
            'beast_proc_core.group_role_committee_chair')
        self.secretary_user = make_user(
            'EVA Secretary', 'eva_secretary',
            'beast_proc_core.group_role_committee_secretary')
        self.tech1 = make_user(
            'EVA Tech One', 'eva_tech1',
            'beast_proc_core.group_role_technical_evaluator')
        self.tech2 = make_user(
            'EVA Tech Two', 'eva_tech2',
            'beast_proc_core.group_role_technical_evaluator')
        self.com1 = make_user(
            'EVA Comm One', 'eva_com1',
            'beast_proc_core.group_role_commercial_evaluator')
        self.alt_user = make_user(
            'EVA Alternate', 'eva_alt',
            'beast_proc_core.group_role_technical_evaluator')
        self.outsider = make_user('EVA Outsider', 'eva_outsider')
        # Dual-role preparer+opener for the SoD-02 scenario.
        self.dual = make_user(
            'EVA Preparer Opener', 'eva_dual',
            'beast_proc_core.group_role_tender_admin',
            'beast_proc_core.group_role_bid_opener')
        self._seq = 0

    # ------------------------------------------------------------------
    # Fixture helpers (the tender lifecycle is driven by its REAL actions)
    # ------------------------------------------------------------------
    def _make_template(self, admin):
        template = self.env['beast.response.template'].create({
            'name': 'EVA RFP Template %s' % self._seq,
            'field_ids': [
                (0, 0, {'name': 'Delivery Approach', 'field_type': 'text',
                        'envelope': 'technical', 'mandatory': True,
                        'sequence': 1}),
                (0, 0, {'name': PRICE_FIELD, 'field_type': 'number',
                        'envelope': 'commercial', 'mandatory': True,
                        'sequence': 2}),
            ],
        })
        template.with_user(admin).action_publish()
        return template

    def _make_tender(self, released=True, closed=True, preparer=None,
                     prices=None, commercial_extra=None):
        """RFP tender with technical criteria Fit(60)/Team(40) and a
        commercial Price(100) criterion, three invited vendors A/B/C and
        sealed technical + commercial submissions."""
        self._seq += 1
        preparer = preparer or self.tender_admin
        prices = prices or {'A': 400000, 'B': 350000, 'C': 500000}
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'org_unit_ref': 'OU-EVA-%02d' % self._seq,
            'need_date': fields.Date.today() + timedelta(days=90),
            'line_ids': [(0, 0, {
                'name': 'Evaluation test line',
                'catalogue_item_id': self.item.id,
                'quantity': 1.0,
                'uom_id': self.uom_unit.id,
                'price_estimate': 400000.0,
            })],
        })
        case = self.env['beast.sourcing.case'].create({'pr_id': pr.id})
        case.write({'selected_route': 'rfp', 'min_vendor_threshold': 3})
        tender = self.Tender.create({
            'name': 'EVA Test Tender %s' % self._seq,
            'sourcing_case_id': case.id,
            'template_id': self._make_template(preparer).id,
            'submission_deadline': fields.Datetime.now()
            + timedelta(hours=48),
            'criteria_ids': [
                (0, 0, {'name': 'Fit', 'kind': 'technical', 'weight': 60.0,
                        'sequence': 1}),
                (0, 0, {'name': 'Team', 'kind': 'technical',
                        'weight': 40.0, 'sequence': 2}),
                (0, 0, {'name': 'Price', 'kind': 'commercial',
                        'weight': 100.0, 'sequence': 3, 'is_price': True}),
            ],
        })
        invitations = {}
        for key in prices:
            partner = self.env['res.partner'].create(
                {'name': 'Vendor %s-%s' % (key, self._seq)})
            profile = self.env['beast.vendor.profile'].create({
                'partner_id': partner.id,
                'qualification_status': 'qualified',
            })
            invitations[key] = self.Invitation.create({
                'tender_id': tender.id, 'vendor_profile_id': profile.id})
        if not released:
            return tender, invitations
        attachment = self.env['ir.attachment'].create({
            'name': 'tender_pack.pdf', 'datas': b'dGVuZGVyIHBhY2s=',
            'res_model': 'beast.tender.event', 'res_id': tender.id})
        tender.beast_attach_document(attachment, doc_type='specification')
        tender.with_user(preparer).action_approve_release()
        tender.with_user(preparer).action_release()
        for key, invitation in invitations.items():
            tech = self.Submission.create({
                'invitation_id': invitation.id, 'envelope': 'technical'})
            tech.action_vendor_submit(
                {'Delivery Approach': 'Approach %s' % key})
            comm = self.Submission.create({
                'invitation_id': invitation.id, 'envelope': 'commercial'})
            payload = {PRICE_FIELD: str(prices[key])}
            payload.update((commercial_extra or {}).get(key, {}))
            comm.action_vendor_submit(payload)
        if closed:
            # Test-only clock simulation through the sanctioned addendum
            # flag (the only path the freeze guard accepts).
            tender.with_context(beast_addendum_change=True).write({
                'submission_deadline':
                    fields.Datetime.now() - timedelta(minutes=5)})
            tender.with_user(preparer).action_close_submissions()
        return tender, invitations

    def _make_committee(self, tender, quorum=3, declare=True,
                        constitute=True, extra_members=None):
        committee = self.Committee.create({
            'tender_id': tender.id, 'quorum_count': quorum})
        members = {}
        composition = [
            (self.chair_user, 'chair'),
            (self.secretary_user, 'secretary'),
            (self.tech1, 'voting'),
            (self.tech2, 'voting'),
            (self.com1, 'voting'),
        ] + (extra_members or [])
        for user, role in composition:
            members[user.login] = self.Member.create({
                'committee_id': committee.id, 'user_id': user.id,
                'role': role})
        if declare:
            for member in members.values():
                member.with_user(member.user_id).action_declare_coi()
        if constitute:
            committee.with_user(self.tender_admin).action_constitute()
        return committee, members

    def _make_evaluation(self, tender, committee):
        evaluation = self.Evaluation.create({
            'tender_id': tender.id, 'committee_id': committee.id})
        criteria = {c.name: c for c in tender.criteria_ids}
        assignments = {
            'fit': self.Assignment.create({
                'evaluation_id': evaluation.id,
                'evaluator_id': self.tech1.id,
                'criterion_id': criteria['Fit'].id}),
            'team': self.Assignment.create({
                'evaluation_id': evaluation.id,
                'evaluator_id': self.tech2.id,
                'criterion_id': criteria['Team'].id}),
            'price': self.Assignment.create({
                'evaluation_id': evaluation.id,
                'evaluator_id': self.com1.id,
                'criterion_id': criteria['Price'].id}),
        }
        return evaluation, assignments

    def _score(self, assignment, invitation, score, user=None,
               reason='Assessed against the frozen criterion.', **extra):
        user = user or assignment.evaluator_id
        return self.Score.with_user(user).create(dict({
            'assignment_id': assignment.id,
            'invitation_id': invitation.id,
            'score': score,
            'reason': reason,
        }, **extra))

    def _score_technical(self, assignments, invitations, matrix):
        """matrix: {'A': (fit, team), ...} — evidence auto-added for
        extreme scores so fixtures satisfy the evidence mandate."""
        for key, (fit, team) in matrix.items():
            for assignment, value in ((assignments['fit'], fit),
                                      (assignments['team'], team)):
                extra = {}
                if value <= 20 or value >= 95:
                    extra['evidence_ref'] = 'DOC/EVID/%s' % key
                self._score(assignment, invitations[key], value, **extra)

    def _full_technical(self, prices=None, matrix=None, preparer=None,
                        commercial_extra=None):
        """Closed tender + constituted committee + started evaluation with
        completed technical scoring."""
        tender, invitations = self._make_tender(
            preparer=preparer, prices=prices,
            commercial_extra=commercial_extra)
        committee, members = self._make_committee(tender)
        evaluation, assignments = self._make_evaluation(tender, committee)
        evaluation.with_user(self.bid_opener).action_start()
        self._score_technical(assignments, invitations, matrix or {
            'A': (90, 80), 'B': (75, 70), 'C': (50, 40)})
        return tender, invitations, committee, members, evaluation, \
            assignments

    def _audit(self, record, action_code):
        return self.Audit.search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('action_code', '=', action_code)])

    # ------------------------------------------------------------------
    # Committee constitution
    # ------------------------------------------------------------------
    def test_quorum_minimum_is_three(self):
        tender, _inv = self._make_tender(released=False)
        # api.constrains fires after insert — the savepoint purges the row
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Committee.create({'tender_id': tender.id,
                                   'quorum_count': 2})
        self.assertEqual(ctx.exception.beast_code, 'THR-001')

    def test_even_quorum_is_a_note_not_a_block(self):
        tender, _inv = self._make_tender(released=False)
        committee = self.Committee.create({
            'tender_id': tender.id, 'quorum_count': 4})
        self.assertTrue(committee.quorum_note)  # recommendation only
        committee.write({'quorum_count': 5})
        self.assertFalse(committee.quorum_note)

    def test_constitution_requires_full_coi(self):
        tender, _inv = self._make_tender(released=False)
        committee, members = self._make_committee(
            tender, declare=False, constitute=False)
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.tender_admin).action_constitute()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('COI declaration incomplete', str(ctx.exception))
        # a member cannot declare for someone else
        with self.assertRaises(BeastProcError) as ctx:
            members['eva_tech1'].with_user(self.tech2).action_declare_coi()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        # everyone declares -> constitutes + audited
        for member in members.values():
            member.with_user(member.user_id).action_declare_coi()
        committee.with_user(self.tender_admin).action_constitute()
        self.assertEqual(committee.state, 'constituted')
        self.assertEqual(len(self._audit(committee, 'COM-CONSTITUTE')), 1)
        self.assertEqual(len(committee.voting_members()), 4)

    def test_conflicted_member_requires_declared_alternate(self):
        tender, _inv = self._make_tender(released=False)
        committee, members = self._make_committee(
            tender, constitute=False)
        conflicted = members['eva_tech2']
        conflicted.with_user(self.tech2).action_declare_coi(
            conflict=True, note='Relative employed by Vendor B.')
        # no alternate -> blocked
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.tender_admin).action_constitute()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('alternate', str(ctx.exception))
        # alternate exists but has not declared -> blocked
        alternate = self.Member.create({
            'committee_id': committee.id, 'user_id': self.alt_user.id,
            'role': 'voting'})
        conflicted.write({'replaced_by_id': alternate.id})
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.tender_admin).action_constitute()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        # declared alternate -> constitutes; conflicted member deactivated
        alternate.with_user(self.alt_user).action_declare_coi()
        committee.with_user(self.tender_admin).action_constitute()
        self.assertEqual(committee.state, 'constituted')
        self.assertFalse(conflicted.active)
        self.assertNotIn(conflicted, committee.voting_members())
        self.assertIn(alternate, committee.voting_members())

    def test_constitution_composition_and_quorum(self):
        # missing secretary
        tender, _inv = self._make_tender(released=False)
        committee = self.Committee.create({'tender_id': tender.id})
        for user, role in ((self.chair_user, 'chair'),
                           (self.tech1, 'voting'),
                           (self.tech2, 'voting'),
                           (self.com1, 'voting')):
            member = self.Member.create({
                'committee_id': committee.id, 'user_id': user.id,
                'role': role})
            member.with_user(user).action_declare_coi()
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.tender_admin).action_constitute()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        self.assertIn('secretary', str(ctx.exception))
        # voting members below quorum
        tender2, _inv2 = self._make_tender(released=False)
        committee2 = self.Committee.create({'tender_id': tender2.id,
                                            'quorum_count': 3})
        for user, role in ((self.chair_user, 'chair'),
                           (self.secretary_user, 'secretary'),
                           (self.tech1, 'voting')):
            member = self.Member.create({
                'committee_id': committee2.id, 'user_id': user.id,
                'role': role})
            member.with_user(user).action_declare_coi()
        with self.assertRaises(BeastProcError) as ctx:
            committee2.with_user(self.tender_admin).action_constitute()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        self.assertIn('quorum', str(ctx.exception))

    # ------------------------------------------------------------------
    # Evaluation start (quorum + COI before access)
    # ------------------------------------------------------------------
    def test_start_requires_constituted_committee_and_closed_tender(self):
        tender, _inv = self._make_tender()
        committee, _members = self._make_committee(
            tender, constitute=False, declare=True)
        evaluation, _assignments = self._make_evaluation(tender, committee)
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.bid_opener).action_start()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('CONSTITUTED', str(ctx.exception))
        committee.with_user(self.tender_admin).action_constitute()
        evaluation.with_user(self.bid_opener).action_start()
        self.assertEqual(evaluation.state, 'in_progress')
        self.assertEqual(tender.state, 'evaluation')
        self.assertEqual(len(self._audit(evaluation, 'EVA-START')), 1)
        # one EVA-TECH-ASSIGN per technical assignment, attributed to the
        # evaluator (SoD-03 keys on these events)
        assigns = self._audit(tender, 'EVA-TECH-ASSIGN')
        self.assertEqual(len(assigns), 2)
        self.assertEqual(set(assigns.mapped('user_id')),
                         {self.tech1, self.tech2})

    # ------------------------------------------------------------------
    # Independent scoring
    # ------------------------------------------------------------------
    def test_score_only_by_assigned_evaluator(self):
        tender, invitations, _c, _m, evaluation, assignments = \
            self._full_technical(matrix={'A': (90, 80), 'B': (75, 70),
                                         'C': (50, 40)})
        # another evaluator on someone else's assignment -> APR-001
        with self.assertRaises(BeastProcError) as ctx:
            self._score(assignments['fit'], invitations['A'], 60,
                        user=self.tech2)
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        self.assertIn('assigned', str(ctx.exception))
        # invitation-scoped assignment: scoring another bidder -> APR-001
        criteria = {c.name: c for c in tender.criteria_ids}
        scoped = self.Assignment.create({
            'evaluation_id': evaluation.id,
            'evaluator_id': self.tech1.id,
            'criterion_id': criteria['Fit'].id,
            'invitation_id': invitations['A'].id})
        with self.assertRaises(BeastProcError) as ctx:
            self._score(scoped, invitations['B'], 55)
        self.assertEqual(ctx.exception.beast_code, 'APR-001')

    def test_score_reason_and_evidence_mandates(self):
        _t, invitations, _c, _m, _e, assignments = self._full_technical(
            matrix={'B': (75, 70), 'C': (50, 40)})
        # api.constrains fire after insert — savepoints purge the rows.
        # reason mandatory
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self._score(assignments['fit'], invitations['A'], 80,
                        reason='')
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('reason', str(ctx.exception))
        # extreme score without evidence
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self._score(assignments['fit'], invitations['A'], 10)
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('evidence', str(ctx.exception))
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self._score(assignments['fit'], invitations['A'], 97)
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        # disqualifying flag without evidence
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self._score(assignments['fit'], invitations['A'], 45,
                        is_disqualifying=True)
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        # out-of-scale -> THR-001
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self._score(assignments['fit'], invitations['A'], 130)
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        # valid extreme score with evidence passes and audits EVA-SCORE
        score = self._score(assignments['fit'], invitations['A'], 10,
                            evidence_ref='DOC/EVID/A-LOW')
        self.assertEqual(len(self._audit(score, 'EVA-SCORE')), 1)

    def test_scores_are_immutable(self):
        _t, invitations, _c, _m, _e, assignments = self._full_technical()
        score = self.Score.search([
            ('assignment_id', '=', assignments['fit'].id),
            ('invitation_id', '=', invitations['A'].id)])
        with self.assertRaises(BeastProcError) as ctx:
            score.with_user(self.tech1).write({'score': 99})
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('moderation', str(ctx.exception))
        with self.assertRaises(BeastProcError):
            score.with_user(self.tech1).write({'reason': 'changed my mind'})
        with self.assertRaises(BeastProcError):
            score.sudo().unlink()
        # direct revision creation outside moderation is blocked
        with self.assertRaises(BeastProcError) as ctx:
            self._score(assignments['fit'], invitations['A'], 85,
                        is_revision=True)
        self.assertEqual(ctx.exception.beast_code, 'TND-001')

    # ------------------------------------------------------------------
    # Moderation (chair requests, original evaluator resolves)
    # ------------------------------------------------------------------
    def test_moderation_flow(self):
        _t, invitations, _c, _m, evaluation, assignments = \
            self._full_technical()
        original = self.Score.search([
            ('assignment_id', '=', assignments['fit'].id),
            ('invitation_id', '=', invitations['A'].id)])
        # requested by a chair-group user who is NOT the committee chair
        with self.assertRaises(BeastProcError) as ctx:
            self.Moderation.with_user(self.chair2_user).create({
                'evaluation_id': evaluation.id, 'score_id': original.id,
                'reason': 'Variance beyond tolerance.'})
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        # the committee chair requests
        moderation = self.Moderation.with_user(self.chair_user).create({
            'evaluation_id': evaluation.id, 'score_id': original.id,
            'reason': 'Variance beyond tolerance across evaluators.'})
        self.assertEqual(evaluation.state, 'moderation')
        self.assertTrue(self._audit(evaluation, 'EVA-MODERATE'))
        # reason is append-only
        with self.assertRaises(BeastProcError):
            moderation.with_user(self.chair_user).write(
                {'reason': 'rewritten'})
        # the chair can NEVER write the score (SOD-04)
        with self.assertRaises(BeastProcError) as ctx:
            moderation.with_user(self.chair_user).action_resolve(
                80, 'Chair override attempt')
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        self.assertIn('original evaluator', str(ctx.exception))
        # the ORIGINAL evaluator resolves -> revision appended
        moderation.with_user(self.tech1).action_resolve(
            85, 'Aligned with the committee discussion.')
        self.assertEqual(moderation.state, 'resolved')
        revision = moderation.resolved_score_id
        self.assertTrue(revision.is_revision)
        self.assertEqual(revision.original_score_id, original)
        self.assertEqual(revision.score, 85)
        self.assertEqual(revision.moderation_id, moderation)
        # original retained untouched; effective = latest revision
        self.assertEqual(original.score, 90)
        self.assertFalse(original.is_revision)
        self.assertEqual(original.effective(), revision)
        self.assertTrue(self._audit(original, 'EVA-SCORE-REVISE'))
        # no more open moderations -> back to in_progress
        self.assertEqual(evaluation.state, 'in_progress')
        # a resolved moderation cannot resolve twice
        with self.assertRaises(BeastProcError):
            moderation.with_user(self.tech1).action_resolve(70, 'again')

    # ------------------------------------------------------------------
    # Technical lock
    # ------------------------------------------------------------------
    def test_lock_requires_complete_scoring(self):
        tender, invitations = self._make_tender()
        committee, _members = self._make_committee(tender)
        evaluation, assignments = self._make_evaluation(tender, committee)
        evaluation.with_user(self.bid_opener).action_start()
        # only one score submitted -> ATT-001 listing the missing matrix
        self._score(assignments['fit'], invitations['A'], 90)
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.chair_user).action_lock_technical()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('incomplete', str(ctx.exception))
        self.assertIn('Team', str(ctx.exception))
        # complete the matrix -> lock succeeds
        self._score(assignments['fit'], invitations['B'], 75)
        self._score(assignments['fit'], invitations['C'], 50)
        self._score(assignments['team'], invitations['A'], 80)
        self._score(assignments['team'], invitations['B'], 70)
        self._score(assignments['team'], invitations['C'], 40)
        evaluation.with_user(self.chair_user).action_lock_technical()
        self.assertTrue(evaluation.technical_locked)
        self.assertTrue(evaluation.technical_locked_at)
        # the evaluation stays in progress: the lock is a gate, not a state
        self.assertEqual(evaluation.state, 'in_progress')
        # new technical scores after the lock are blocked
        with self.assertRaises(BeastProcError) as ctx:
            self._score(assignments['fit'], invitations['A'], 91)
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        # assignments are frozen with the lock
        with self.assertRaises(BeastProcError):
            assignments['fit'].write({'evaluator_id': self.tech2.id})

    def _open_commercial(self, evaluation):
        """Dual-control ceremony (merge plan 4.2): opener TWO authorizes,
        opener ONE executes."""
        evaluation.with_user(self.bid_opener2).action_authorize_opening()
        return evaluation.with_user(
            self.bid_opener).action_open_commercial()

    # ------------------------------------------------------------------
    # Commercial opening (protected invariants)
    # ------------------------------------------------------------------
    def test_commercial_opening_guards(self):
        _t, invitations, _c, _m, evaluation, _a = self._full_technical()
        # before technical lock -> TND-001
        with self.assertRaises(BeastProcError) as ctx:
            self._open_commercial(evaluation)
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('technical lock', str(ctx.exception))
        evaluation.with_user(self.chair_user).action_lock_technical()
        self.assertTrue(evaluation.technical_locked)
        self.assertTrue(self._audit(evaluation, 'EVA-TECH-LOCK'))
        # non-bid-opener -> APR-001
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.tech1).action_open_commercial()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        self.assertIn('Bid Opener', str(ctx.exception))

    def test_sod02_blocks_the_tender_preparer(self):
        """The dual-role user released the tender (TND-RELEASE audit) —
        SoD-02 blocks their opening even though they hold the Bid Opener
        role."""
        _t, _inv, _c, _m, evaluation, _a = self._full_technical(
            preparer=self.dual)
        evaluation.with_user(self.chair_user).action_lock_technical()
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.dual).action_open_commercial()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        self.assertIn('SoD', str(ctx.exception))
        self.assertTrue(self._audit(evaluation.tender_id, 'SEC-SOD-HIT'))
        self.assertFalse(evaluation.commercial_opened)
        # an independent Bid Opener passes
        self._open_commercial(evaluation)
        self.assertTrue(evaluation.commercial_opened)
        self.assertNotEqual(evaluation.commercial_opened_by_id,
                            evaluation.tender_id.released_by_id)

    def test_variance_beyond_tolerance_autoflags_moderation(self):
        """Merge plan 4.4: evaluator spread beyond the configured
        tolerance auto-opens moderation on the outlier — the lock waits
        for the ORIGINAL evaluator's resolution."""
        _t, invitations, _c, _m, evaluation, assignments = \
            self._full_technical()
        criteria = {c.name: c
                    for c in evaluation.tender_id.criteria_ids}
        extra = self.Assignment.create({
            'evaluation_id': evaluation.id,
            'evaluator_id': self.alt_user.id,
            'criterion_id': criteria['Fit'].id})
        # vendor A: 90 vs 30 → spread 60 (beyond tolerance 25);
        # B/C stay inside the tolerance
        for key, value in (('A', 30), ('B', 70), ('C', 45)):
            self._score(extra, invitations[key], value)
        # the auto-flag opens ONE moderation on the outlier (vendor A);
        # note: odoo's assertRaises runs in a savepoint, so the flag is
        # exercised directly and the blocked lock separately
        flagged = evaluation.with_user(
            self.chair_user)._auto_flag_variance_moderations()
        self.assertEqual(len(flagged), 1)
        self.assertIn('AUTO-FLAGGED', flagged.reason)
        self.assertEqual(evaluation.state, 'moderation')
        self.assertTrue(self._audit(evaluation, 'EVA-VARIANCE-FLAG'))
        with self.assertRaises(BeastProcError):
            evaluation.with_user(self.chair_user).action_lock_technical()
        moderation = flagged
        # the ORIGINAL evaluator resolves → the lock passes
        moderation.with_user(
            moderation.score_id.evaluator_id).action_resolve(
            new_score=60, reason='Consensus reached in moderation.')
        evaluation.with_user(self.chair_user).action_lock_technical()
        self.assertTrue(evaluation.technical_locked)

    def test_variance_moderation_survives_failed_lock(self):
        """Live finding: the TND-001 raised at lock rolls the request
        back — the auto-opened moderations are committed independently
        so they SURVIVE the rollback (the tab used to end up empty for
        everyone, including the original evaluator)."""
        _t, invitations, _c, _m, evaluation, assignments = \
            self._full_technical()
        criteria = {c.name: c
                    for c in evaluation.tender_id.criteria_ids}
        extra = self.Assignment.create({
            'evaluation_id': evaluation.id,
            'evaluator_id': self.alt_user.id,
            'criterion_id': criteria['Fit'].id})
        for key, value in (('A', 30), ('B', 70), ('C', 45)):
            self._score(extra, invitations[key], value)
        # the lock-path persister commits the moderation and reports it
        names = evaluation.with_user(
            self.chair_user)._persist_variance_moderations()
        self.assertEqual(len(names), 1)
        # visible from a FRESH read in the main environment — for the
        # chair and, crucially, for the original evaluator who resolves
        moderations = self.env['beast.moderation.record'].search(
            [('evaluation_id', '=', evaluation.id),
             ('state', '=', 'open')])
        self.assertEqual(len(moderations), 1)
        self.assertIn('AUTO-FLAGGED', moderations.reason)
        evaluator = moderations.score_id.assignment_id.evaluator_id
        self.assertTrue(moderations.with_user(evaluator).read(['reason']))
        # idempotent: a second lock attempt re-reports without duplicating
        names_again = evaluation.with_user(
            self.chair_user)._persist_variance_moderations()
        self.assertFalse(names_again)
        self.assertEqual(self.env['beast.moderation.record'].search_count(
            [('evaluation_id', '=', evaluation.id)]), 1)

    def test_fx_conversion_and_comparison_grid(self):
        """Merge plan 4.4: a bid answering in another currency converts
        into the evaluation currency (audited); the comparison grid
        renders line × vendor over the OPENED envelopes."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.currency_field', 'Bid Currency')
        # a synthetic currency: deterministic rate, no demo-data noise
        bst = self.env['res.currency'].create(
            {'name': 'BST', 'symbol': 'B'})
        self.env['res.currency.rate'].create({
            'currency_id': bst.id, 'rate': 4.0,
            'name': '2026-01-01',
            'company_id': self.env.company.id})
        _t, invitations, _c, _m, evaluation, _a = self._full_technical(
            prices={'A': 100000, 'B': 350000, 'C': 500000},
            commercial_extra={'A': {'Bid Currency': 'BST'}})
        evaluation.with_user(self.chair_user).action_lock_technical()
        self._open_commercial(evaluation)
        sub_a = evaluation.tender_id.submission_ids.filtered(
            lambda s: s.invitation_id == invitations['A']
            and s.envelope == 'commercial' and not s.superseded)
        self.assertIn('Bid Currency', sub_a.response_json or '')
        price, _sub = evaluation._commercial_price(
            invitations['A'],
            self.env['ir.config_parameter'].sudo().get_param(
                'beast_evaluation.price_field'))
        # 100000 BST at rate 4 (BST per evaluation-currency unit) → 25000
        self.assertAlmostEqual(price, 25000.0, places=2)
        self.assertTrue(self._audit(evaluation, 'EVA-FX-CONVERT'))
        # the grid carries every opened vendor and the price line
        html = evaluation.commercial_comparison_html
        self.assertIn(PRICE_FIELD, html)
        for key in ('A', 'B'):
            self.assertIn(
                invitations[key].vendor_profile_id.partner_id.name, html)

    def test_approved_correction_reopens_technical(self):
        """Merge plan 4.4: the chair reopens a LOCKED technical stage with
        a documented reason (guardian-flagged) — impossible once the
        opening ceremony started."""
        _t, _inv, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        # reason is mandatory
        with self.assertRaises(BeastProcError):
            evaluation.with_user(self.chair_user).action_reopen_technical()
        evaluation.reopen_reason = 'Score of vendor B keyed against the ' \
                                   'wrong criterion.'
        # only the chair (tech1 is refused)
        with self.assertRaises(BeastProcError):
            evaluation.with_user(self.tech1).action_reopen_technical()
        evaluation.with_user(self.chair_user).action_reopen_technical()
        self.assertFalse(evaluation.technical_locked)
        audit = self._audit(evaluation, 'EVA-TECH-REOPEN')
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)
        # once the ceremony starts, the reopen door closes
        evaluation.with_user(self.chair_user).action_lock_technical()
        evaluation.with_user(self.bid_opener2).action_authorize_opening()
        evaluation.reopen_reason = 'too late'
        with self.assertRaises(BeastProcError):
            evaluation.with_user(self.chair_user).action_reopen_technical()

    def test_dual_control_authorize_then_execute(self):
        """Merge plan 4.2: the ceremony needs TWO Bid Openers — one
        authorizes, a different one executes."""
        _t, _inv, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.bid_opener).action_open_commercial()
        self.assertIn('dual control', str(ctx.exception))
        evaluation.with_user(self.bid_opener2).action_authorize_opening()
        self.assertEqual(evaluation.opening_authorized_by_id,
                         self.bid_opener2)
        self.assertTrue(self._audit(evaluation, 'EVA-OPEN-AUTH'))
        # the authorizer cannot also execute
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.bid_opener2).action_open_commercial()
        self.assertIn('dual control', str(ctx.exception))
        evaluation.with_user(self.bid_opener).action_open_commercial()
        self.assertTrue(evaluation.commercial_opened)

    def test_checksum_mismatch_aborts_opening(self):
        """Merge plan 4.2: tampered stored content NEVER opens — the
        ceremony aborts with a guardian-flagged integrity audit."""
        _t, invitations, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        sub = evaluation.tender_id.submission_ids.filtered(
            lambda s: s.invitation_id == invitations['A']
            and s.envelope == 'commercial' and not s.superseded)
        sub.sudo().with_context(beast_bid_opening=True).write(
            {'response_json': '{"total_price": 1}'})
        evaluation.with_user(self.bid_opener2).action_authorize_opening()
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.bid_opener).action_open_commercial()
        self.assertIn('checksum mismatch', str(ctx.exception))
        self.assertTrue(self._audit(sub, 'SUB-SEAL-MISMATCH'))
        self.assertFalse(sub.opened)
        self.assertFalse(evaluation.commercial_opened)

    def test_only_qualified_commercial_envelopes_open(self):
        _t, invitations, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        # A: 90*0.6+80*0.4=86, B: 75*0.6+70*0.4=73, C: 50*0.6+40*0.4=46
        self.assertEqual(
            set(evaluation.qualified_invitation_ids.ids),
            {invitations['A'].id, invitations['B'].id})
        self._open_commercial(evaluation)
        self.assertTrue(evaluation.commercial_opened)
        self.assertEqual(evaluation.commercial_opened_by_id,
                         self.bid_opener)
        self.assertTrue(self._audit(evaluation, 'EVA-COMM-OPEN'))

        def commercial_sub(inv):
            return evaluation.tender_id.submission_ids.filtered(
                lambda s: s.invitation_id == inv
                and s.envelope == 'commercial' and not s.superseded)
        for key in ('A', 'B'):
            sub = commercial_sub(invitations[key])
            self.assertTrue(sub.opened)
            self.assertEqual(sub.opened_by_id, self.bid_opener)
            opened_audit = self._audit(sub, 'OPEN-BID')
            self.assertEqual(len(opened_audit), 1)
            self.assertEqual(opened_audit.new_value, sub.payload_hash)
        # C failed the threshold: its commercial envelope stays SEALED
        # forever — never opened, state untouched.
        sub_c = commercial_sub(invitations['C'])
        self.assertFalse(sub_c.opened)
        self.assertEqual(sub_c.state, 'sealed')
        self.assertFalse(self._audit(sub_c, 'OPEN-BID'))
        # the opening event is immutable: reopening raises
        with self.assertRaises(BeastProcError):
            self._open_commercial(evaluation)

    def test_disqualifying_score_excludes_vendor(self):
        _t, invitations, _c, _m, evaluation, assignments = \
            self._full_technical(matrix={'A': (90, 80), 'B': (75, 70)})
        # C scores above threshold but carries a disqualifying flag
        self._score(assignments['fit'], invitations['C'], 85,
                    is_disqualifying=True,
                    evidence_ref='DOC/EVID/C-DISQ')
        self._score(assignments['team'], invitations['C'], 80)
        evaluation.with_user(self.chair_user).action_lock_technical()
        self.assertNotIn(invitations['C'].id,
                         evaluation.qualified_invitation_ids.ids)
        self._open_commercial(evaluation)
        sub_c = evaluation.tender_id.submission_ids.filtered(
            lambda s: s.invitation_id == invitations['C']
            and s.envelope == 'commercial')
        self.assertFalse(sub_c.opened)
        self.assertEqual(sub_c.state, 'sealed')

    # ------------------------------------------------------------------
    # Combined ranking — transparent arithmetic
    # ------------------------------------------------------------------
    def test_ranking_arithmetic_and_basis(self):
        _t, invitations, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        self._open_commercial(evaluation)
        evaluation.with_user(self.chair_user).action_compute_ranking()
        self.assertTrue(self._audit(evaluation, 'EVA-RANKING'))
        lines = {l.invitation_id: l for l in evaluation.ranking_line_ids}
        line_a = lines[invitations['A']]
        line_b = lines[invitations['B']]
        line_c = lines[invitations['C']]
        # technical: A=90*.6+80*.4=86, B=75*.6+70*.4=73, C=46
        self.assertAlmostEqual(line_a.technical_score, 86.0, places=4)
        self.assertAlmostEqual(line_b.technical_score, 73.0, places=4)
        self.assertAlmostEqual(line_c.technical_score, 46.0, places=4)
        # commercial: lowest qualified price 350000 -> B=100,
        # A=350000/400000*100=87.5
        self.assertAlmostEqual(line_a.normalized_price, 400000.0, places=2)
        self.assertAlmostEqual(line_b.commercial_score, 100.0, places=4)
        self.assertAlmostEqual(line_a.commercial_score, 87.5, places=4)
        # combined (70/30 from configuration):
        # A=86*.7+87.5*.3=86.45, B=73*.7+100*.3=81.1
        self.assertAlmostEqual(line_a.combined_score, 86.45, places=4)
        self.assertAlmostEqual(line_b.combined_score, 81.1, places=4)
        self.assertEqual(line_a.rank, 1)
        self.assertEqual(line_b.rank, 2)
        # disqualified vendor: technical only, no rank, basis explains why
        self.assertFalse(line_c.qualified)
        self.assertEqual(line_c.rank, 0)
        self.assertEqual(line_c.commercial_score, 0.0)
        self.assertIn('NOT TECHNICALLY QUALIFIED', line_c.calculation_basis)
        # the basis is a full trace mentioning the configured weights
        for fragment in ('70', '30', '86.45', 'Fit', 'Team',
                         'beast_evaluation.combined_weights'):
            self.assertIn(fragment, line_a.calculation_basis)

    def test_normalization_override_requires_notes(self):
        _t, invitations, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        self._open_commercial(evaluation)
        evaluation.with_user(self.chair_user).action_compute_ranking()
        line_b = evaluation.ranking_line_ids.filtered(
            lambda l: l.invitation_id == invitations['B'])
        # override without documented assumptions -> ATT-001
        with self.assertRaises(BeastProcError) as ctx:
            line_b.with_user(self.com1).write({'normalized_price': 300000})
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        # documented override sticks and the engine respects it
        line_b.with_user(self.com1).write({
            'normalized_price': 300000,
            'price_notes': 'Excluded optional maintenance items (TCO '
                           'alignment).'})
        self.assertTrue(line_b.price_override)
        evaluation.with_user(self.chair_user).action_compute_ranking()
        self.assertAlmostEqual(line_b.normalized_price, 300000.0, places=2)
        self.assertIn('MANUAL NORMALIZED PRICE', line_b.calculation_basis)
        line_a = evaluation.ranking_line_ids.filtered(
            lambda l: l.invitation_id == invitations['A'])
        # new lowest 300000: A = 300000/400000*100 = 75
        self.assertAlmostEqual(line_a.commercial_score, 75.0, places=4)

    # ------------------------------------------------------------------
    # Completion + final lock
    # ------------------------------------------------------------------
    def test_complete_and_lock(self):
        _t, _inv, _c, _m, evaluation, _a = self._full_technical()
        evaluation.with_user(self.chair_user).action_lock_technical()
        self._open_commercial(evaluation)
        # completion requires the ranking
        with self.assertRaises(BeastProcError) as ctx:
            evaluation.with_user(self.chair_user).action_complete()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        evaluation.with_user(self.chair_user).action_compute_ranking()
        evaluation.with_user(self.chair_user).action_complete()
        self.assertEqual(evaluation.state, 'completed')
        self.assertTrue(self._audit(evaluation, 'EVA-COMPLETE'))
        # ranking is frozen after completion (approved correction only)
        with self.assertRaises(BeastProcError):
            evaluation.with_user(self.chair_user).action_compute_ranking()
        evaluation.with_user(self.chair_user).action_lock()
        self.assertEqual(evaluation.state, 'locked')
        self.assertTrue(self._audit(evaluation, 'EVA-LOCK'))

    # ------------------------------------------------------------------
    # Committee voting
    # ------------------------------------------------------------------
    def test_vote_tiebreak_only_waives_voting_without_tie(self):
        """Config beast_evaluation.vote_tiebreak_only: the members'
        judgement lives in their scores — with a clear ranking leader,
        voting closure is waived (audited) and endorsement proceeds."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.vote_tiebreak_only', '1')
        _t, _inv, committee, _m, evaluation, _a = self._full_technical()
        self.assertFalse(committee.vote_ids)
        committee.with_user(self.chair_user).action_close_voting()
        self.assertTrue(committee.voting_closed)
        self.assertFalse(committee.vote_ids)
        self.assertTrue(self._audit(committee, 'COM-VOTE-WAIVED'))
        committee.with_user(self.chair_user).action_endorse(
            endorsement='Outcome endorsed; the scores decide.')
        self.assertEqual(committee.state, 'closed')

    def test_vote_tiebreak_only_demands_votes_on_tie(self):
        """Config beast_evaluation.vote_tiebreak_only: a tie at the top of
        the qualified ranking demands the tie-breaking votes — the waiver
        never silences a decision the scores cannot make."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.vote_tiebreak_only', '1')
        _t, invitations, committee, _m, evaluation, _a = \
            self._full_technical()
        Line = self.env['beast.ranking.line'].sudo()
        for key in ('A', 'B'):
            Line.create({
                'evaluation_id': evaluation.id,
                'invitation_id': invitations[key].id,
                'qualified': True, 'rank': 1,
                'combined_score': 88.0})
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.chair_user).action_close_voting()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('TIE-BREAKER', str(ctx.exception))
        # the tie-breaking votes unblock the closure (su casts for the
        # fixture members; live, each member votes from their own login)
        for member in committee.voting_members():
            self.env['beast.committee.vote'].sudo().create({
                'committee_id': committee.id,
                'member_id': member.id,
                'decision': 'approve',
                'reason': 'Tie-break: prefer vendor A on delivery risk.'})
        committee.with_user(self.chair_user).action_close_voting()
        self.assertTrue(committee.voting_closed)

    def test_votes_reasons_membership_and_quorum(self):
        tender, _inv = self._make_tender(released=False)
        committee, members = self._make_committee(tender)
        chair_member = members['eva_chair']
        # reason mandatory (api.constrains fires after insert — the
        # savepoint purges the row so the member can still cast the real,
        # single vote afterwards)
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Vote.with_user(self.chair_user).create({
                'committee_id': committee.id,
                'member_id': chair_member.id,
                'decision': 'approve', 'reason': ''})
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        # nobody casts another member's vote
        with self.assertRaises(BeastProcError) as ctx:
            self.Vote.with_user(self.outsider).create({
                'committee_id': committee.id,
                'member_id': chair_member.id,
                'decision': 'approve', 'reason': 'not mine to cast'})
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        # the secretary never votes
        with self.assertRaises(BeastProcError) as ctx:
            self.Vote.with_user(self.secretary_user).create({
                'committee_id': committee.id,
                'member_id': members['eva_secretary'].id,
                'decision': 'approve', 'reason': 'minutes only'})
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        # conditions note mandatory for approve-with-conditions
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Vote.with_user(self.chair_user).create({
                'committee_id': committee.id,
                'member_id': chair_member.id,
                'decision': 'approve_conditions',
                'reason': 'ok with conditions'})
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        # chair votes; closing with missing votes -> ATT-001
        self.Vote.with_user(self.chair_user).create({
            'committee_id': committee.id, 'member_id': chair_member.id,
            'decision': 'approve', 'reason': 'Best combined outcome.'})
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.chair_user).action_close_voting()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('Missing', str(ctx.exception))
        # remaining members vote; two abstain for conflict -> only 2
        # non-abstain votes < quorum 3 -> THR-001
        self.Vote.with_user(self.tech1).create({
            'committee_id': committee.id,
            'member_id': members['eva_tech1'].id,
            'decision': 'approve', 'reason': 'Technically strongest.'})
        self.Vote.with_user(self.tech2).create({
            'committee_id': committee.id,
            'member_id': members['eva_tech2'].id,
            'decision': 'abstain_conflict',
            'reason': 'Conflict surfaced during evaluation.'})
        self.Vote.with_user(self.com1).create({
            'committee_id': committee.id,
            'member_id': members['eva_com1'].id,
            'decision': 'abstain_conflict',
            'reason': 'Conflict surfaced during evaluation.'})
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.chair_user).action_close_voting()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        self.assertIn('quorum', str(ctx.exception))

    def test_condition_vote_spawns_blocking_task_and_attachment_mandate(self):
        """Merge plan 4.5: a conditions/return vote opens an SLA'd,
        evidence-blocked task; the configurable attachment mandate
        requires a document reference on every vote."""
        tender, _inv = self._make_tender(released=False)
        committee, members = self._make_committee(tender)
        vote = self.Vote.with_user(self.tech1).create({
            'committee_id': committee.id,
            'member_id': members['eva_tech1'].id,
            'decision': 'approve_conditions',
            'condition_note': 'Provide the updated insurance certificate.',
            'reason': 'Approvable once the insurance gap closes.'})
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', committee._name),
            ('res_id', '=', committee.id),
            ('status', '=', 'open')])
        self.assertEqual(len(task), 1)
        self.assertTrue(task.evidence_required)
        self.assertTrue(task.deadline)
        self.assertIn('CONDITIONS', task.name)
        # evidence-blocked: completion without evidence refuses
        with self.assertRaises(BeastProcError):
            task.action_complete()
        task.action_complete(evidence_ref='DOC/2026/00042')
        self.assertEqual(task.status, 'completed')
        # attachment mandate (config): votes now need a document reference
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.vote_attachment_required', 'True')
        with self.assertRaises(BeastProcError) as ctx:
            self.Vote.with_user(self.tech2).create({
                'committee_id': committee.id,
                'member_id': members['eva_tech2'].id,
                'decision': 'approve', 'reason': 'All fine.'})
        self.assertIn('attachment', str(ctx.exception).lower())
        vote2 = self.Vote.with_user(self.com1).create({
            'committee_id': committee.id,
            'member_id': members['eva_com1'].id,
            'decision': 'approve', 'reason': 'All fine.',
            'evidence_ref': 'DOC/2026/00043'})
        self.assertTrue(vote2.exists())
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_evaluation.vote_attachment_required', 'False')
        self.assertTrue(vote.exists())

    def test_closure_pack_distribution_and_ack_log(self):
        """Merge plan 4.5: the FROZEN pack distributes to named
        recipients; access and acknowledgement stamp the per-recipient
        log; the pack content carries criteria/tasks/audit sections."""
        tender, _inv = self._make_tender(released=False)
        committee, members = self._make_committee(tender)
        for login, user, decision in (
                ('eva_chair', self.chair_user, 'approve'),
                ('eva_tech1', self.tech1, 'approve'),
                ('eva_tech2', self.tech2, 'approve'),
                ('eva_com1', self.com1, 'approve')):
            self.Vote.with_user(user).create({
                'committee_id': committee.id,
                'member_id': members[login].id,
                'decision': decision,
                'reason': 'Documented position of %s.' % login})
        committee.with_user(self.chair_user).action_close_voting()
        pack = self.Pack.create({'committee_id': committee.id})
        pack.with_user(self.secretary_user).action_generate()
        # merge plan 4.5 pack sections present
        for section in ('== CRITERIA', '== FOLLOW-UP TASKS',
                        '== AUDIT TRAIL'):
            self.assertIn(section, pack.content_summary)
        # distribution requires the freeze
        pack.write({'distribution_user_ids': [(6, 0, self.tech1.ids)]})
        with self.assertRaises(BeastProcError):
            pack.with_user(self.secretary_user).action_distribute()
        pack.with_user(self.secretary_user).action_freeze()
        pack.write({'distribution_user_ids': [(6, 0, self.tech1.ids)]})
        pack.with_user(self.secretary_user).action_distribute()
        recipient = pack.recipient_ids
        self.assertEqual(recipient.user_id, self.tech1)
        self.assertTrue(recipient.sent_at)
        self.assertTrue(self._audit(pack, 'COM-PACK-DISTRIBUTE'))
        # first access stamps the log
        pack.with_user(self.tech1).action_open_document()
        self.assertTrue(recipient.first_accessed_at)
        # acknowledgement is personal
        with self.assertRaises(BeastProcError):
            recipient.with_user(self.tech2).action_acknowledge()
        recipient.with_user(self.tech1).action_acknowledge()
        self.assertTrue(recipient.acknowledged_at)
        self.assertTrue(self._audit(pack, 'COM-PACK-ACK'))

    def test_votes_immutable_single_and_endorsement(self):
        tender, _inv = self._make_tender(released=False)
        committee, members = self._make_committee(tender)
        votes = {}
        for login, user, decision in (
                ('eva_chair', self.chair_user, 'approve'),
                ('eva_tech1', self.tech1, 'approve'),
                ('eva_tech2', self.tech2, 'reject'),
                ('eva_com1', self.com1, 'approve')):
            votes[login] = self.Vote.with_user(user).create({
                'committee_id': committee.id,
                'member_id': members[login].id,
                'decision': decision,
                'reason': 'Documented committee position of %s.' % login})
            self.assertTrue(self._audit(votes[login], 'COM-VOTE'))
            self.assertTrue(votes[login].cast_at)
        # one vote per member — SQL unique
        with mute_logger('odoo.sql_db'), \
                self.assertRaises(IntegrityError), \
                self.env.cr.savepoint():
            self.Vote.with_user(self.chair_user).create({
                'committee_id': committee.id,
                'member_id': members['eva_chair'].id,
                'decision': 'reject', 'reason': 'second thoughts'})
        # immutable after casting
        with self.assertRaises(BeastProcError) as ctx:
            votes['eva_tech2'].with_user(self.tech2).write(
                {'decision': 'approve'})
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        with self.assertRaises(BeastProcError):
            votes['eva_tech2'].sudo().unlink()
        # close voting (4 non-abstain >= quorum 3)
        committee.with_user(self.chair_user).action_close_voting()
        self.assertTrue(committee.voting_closed)
        # voting after closure is blocked
        with self.assertRaises(BeastProcError):
            self.Vote.with_user(self.chair_user).create({
                'committee_id': committee.id,
                'member_id': members['eva_chair'].id,
                'decision': 'approve', 'reason': 'too late anyway'})
        # endorsement: secretary blocked, empty text blocked, chair passes
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.secretary_user).action_endorse(
                'I endorse')
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        with self.assertRaises(BeastProcError) as ctx:
            committee.with_user(self.chair_user).action_endorse()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        committee.with_user(self.chair_user).action_endorse(
            'The committee recommendation stands as voted; conditions '
            'tracked.')
        self.assertEqual(committee.state, 'closed')
        self.assertEqual(committee.endorsed_by_id, self.chair_user)
        self.assertTrue(self._audit(committee, 'COM-ENDORSE'))

    # ------------------------------------------------------------------
    # Closure pack
    # ------------------------------------------------------------------
    def test_closure_pack_generation_and_freeze(self):
        _t, invitations, committee, members, evaluation, assignments = \
            self._full_technical()
        # moderation history for the pack
        original = self.Score.search([
            ('assignment_id', '=', assignments['fit'].id),
            ('invitation_id', '=', invitations['A'].id)])
        moderation = self.Moderation.with_user(self.chair_user).create({
            'evaluation_id': evaluation.id, 'score_id': original.id,
            'reason': 'Variance beyond tolerance.'})
        moderation.with_user(self.tech1).action_resolve(
            85, 'Aligned after moderation.')
        evaluation.with_user(self.chair_user).action_lock_technical()
        self._open_commercial(evaluation)
        evaluation.with_user(self.chair_user).action_compute_ranking()
        evaluation.with_user(self.chair_user).action_complete()
        for login, user in (('eva_chair', self.chair_user),
                            ('eva_tech1', self.tech1),
                            ('eva_tech2', self.tech2),
                            ('eva_com1', self.com1)):
            self.Vote.with_user(user).create({
                'committee_id': committee.id,
                'member_id': members[login].id,
                'decision': 'approve',
                'reason': 'Ranking basis reviewed and reconciled.'})
        committee.with_user(self.chair_user).action_close_voting()
        committee.with_user(self.chair_user).action_endorse(
            'Endorsed as voted.')
        # generation is secretary/chair only
        pack = self.Pack.with_user(self.secretary_user).create({
            'committee_id': committee.id})
        with self.assertRaises(BeastProcError) as ctx:
            pack.with_user(self.tech1).action_generate()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        pack.with_user(self.secretary_user).action_generate()
        self.assertTrue(pack.generated_at)
        self.assertTrue(self._audit(pack, 'COM-PACK-GENERATE'))
        summary = pack.content_summary
        # composition + COI, effective scores with reasons, moderation,
        # ranking basis and votes with reasons are all in the pack
        self.assertIn('EVA Chair', summary)
        self.assertIn('COI declared', summary)
        self.assertIn('Aligned after moderation.', summary)
        self.assertIn('moderated revision of original 90', summary)
        self.assertIn('Variance beyond tolerance.', summary)
        self.assertIn('combined', summary.lower())
        self.assertIn('Ranking basis reviewed and reconciled.', summary)
        self.assertIn('Endorsed as voted.', summary)
        # confidential controlled report document
        document = pack.document_id
        self.assertEqual(document.doc_type, 'report')
        self.assertEqual(document.confidentiality, 'confidential')
        # distribution is logged through the document access log
        pack.with_user(self.chair_user).action_open_document()
        self.assertTrue(document.access_ids)
        # freeze: document stage-locked, pack frozen, regeneration blocked
        pack.with_user(self.secretary_user).action_freeze()
        self.assertEqual(pack.state, 'frozen')
        self.assertTrue(document.stage_locked)
        self.assertTrue(self._audit(pack, 'COM-PACK-FREEZE'))
        with self.assertRaises(BeastProcError) as ctx:
            document.sudo().write({'doc_type': 'general'})
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        with self.assertRaises(BeastProcError) as ctx:
            pack.with_user(self.secretary_user).action_generate()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
