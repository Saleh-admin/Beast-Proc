# -*- coding: utf-8 -*-
"""Phase 10 tests — Emergency Fast Track, Guardian oversight, registers
(Ticket §10.4 acceptance criteria)."""
import base64
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestFastTrackBase(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base_groups = [ref('base.group_user').id,
                       ref('beast_proc_core.group_beast_user').id]
        self.requester = self.env['res.users'].create({
            'name': 'FT Requester', 'login': 'beast_ft_requester', 'email': 'beast_ft_requester@beast.test',
            # head group too, so the self-approval test hits the SoD guard,
            # not the role guard
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_fasttrack_user').id,
                ref('beast_proc_core.group_role_head_procurement').id])],
        })
        self.head = self.env['res.users'].create({
            'name': 'FT Head', 'login': 'beast_ft_head', 'email': 'beast_ft_head@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_head_procurement').id])],
        })
        self.guardian1 = self.env['res.users'].create({
            'name': 'Guardian One', 'login': 'beast_guardian1', 'email': 'beast_guardian1@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_guardian').id])],
        })
        self.guardian2 = self.env['res.users'].create({
            'name': 'Guardian Two', 'login': 'beast_guardian2', 'email': 'beast_guardian2@beast.test',
            'groups_id': [(6, 0, base_groups + [
                ref('beast_proc_core.group_role_guardian').id])],
        })
        self.plain_user = self.env['res.users'].create({
            'name': 'Plain User', 'login': 'beast_ft_plain', 'email': 'beast_ft_plain@beast.test',
            'groups_id': [(6, 0, base_groups)],
        })
        self.guardian_rule = self.env['beast.guardian.rule'].create({
            'name': 'Emergency Oversight',
            'guardian_user_ids': [(6, 0, [self.guardian1.id, self.guardian2.id])],
        })
        attachment = self.env['ir.attachment'].create({
            'name': 'ft_evidence.pdf',
            'datas': base64.b64encode(b'emergency evidence'),
        })
        self.evidence = self.env['beast.document'].create({
            'name': 'FT Evidence',
            'attachment_id': attachment.id,
            'doc_type': 'evidence',
        })
        # governed transaction: same pattern as core TestWorkflowEngine
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.FTFLOW', 'name': 'FT Test Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted', 'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'review', 'name': 'Review'}),
                (0, 0, {'sequence': 3, 'code': 'sealed', 'name': 'Sealed Gate',
                        'protected': True}),
                (0, 0, {'sequence': 4, 'code': 'done', 'name': 'Done'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'FT Target'})
        self.instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.FTFLOW')

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------
    def _make_ft(self, **overrides):
        vals = {
            'model_name': 'res.partner',
            'res_id': self.record.id,
            'justification': 'Stage collapse 48h before show — emergency award needed',
            'declaration': True,
            'evidence_document_id': self.evidence.id,
            'guardian_rule_id': self.guardian_rule.id,
            'target_stage_code': 'sealed',
            'expiry_datetime': fields.Datetime.now() + timedelta(days=1),
        }
        vals.update(overrides)
        return self.env['beast.fasttrack'].with_user(self.requester).create(vals)

    def _activate(self, ft):
        ft.with_user(self.requester).action_submit()
        ft.with_user(self.head).action_approve()
        return ft

    def _audits(self, ft, action_code):
        return self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.fasttrack'),
            ('res_id', '=', ft.id),
            ('action_code', '=', action_code),
        ])


@tagged('post_install', '-at_install', 'beast_proc')
class TestFastTrackSubmit(TestFastTrackBase):

    def test_submit_validations_and_codes(self):
        ft = self._make_ft(justification=False, declaration=False,
                           evidence_document_id=False, guardian_rule_id=False,
                           expiry_datetime=False)
        as_requester = ft.with_user(self.requester)
        # justification
        with self.assertRaises(BeastProcError) as cm:
            as_requester.action_submit()
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        as_requester.justification = 'urgent'
        # declaration (D10)
        with self.assertRaises(BeastProcError) as cm:
            as_requester.action_submit()
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        as_requester.declaration = True
        # evidence → ATT-001 'Fast Track requires evidence'
        with self.assertRaises(BeastProcError) as cm:
            as_requester.action_submit()
        self.assertEqual(cm.exception.beast_code, 'ATT-001')
        self.assertIn('Fast Track requires evidence', str(cm.exception))
        as_requester.evidence_document_id = self.evidence
        # guardian rule
        with self.assertRaises(BeastProcError) as cm:
            as_requester.action_submit()
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        as_requester.guardian_rule_id = self.guardian_rule
        # expiry must be in the future
        as_requester.expiry_datetime = fields.Datetime.now() - timedelta(hours=1)
        with self.assertRaises(BeastProcError) as cm:
            as_requester.action_submit()
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        as_requester.expiry_datetime = fields.Datetime.now() + timedelta(days=1)
        # now submits
        as_requester.action_submit()
        self.assertEqual(ft.state, 'pending_approval')
        self.assertTrue(self._audits(ft, 'FT-SUBMIT'))
        # approver worklist task for the Head of Procurement role
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.fasttrack'), ('res_id', '=', ft.id),
            ('role_group_id', '=', self.env.ref(
                'beast_proc_core.group_role_head_procurement').id)])
        self.assertTrue(task)

    def test_reference_sequence(self):
        ft = self._make_ft()
        self.assertTrue(ft.reference.startswith('FT/'))


@tagged('post_install', '-at_install', 'beast_proc')
class TestFastTrackApprove(TestFastTrackBase):

    def test_self_approval_blocked(self):
        """Requester (even holding the Head role) cannot approve their own FT."""
        ft = self._make_ft()
        ft.with_user(self.requester).action_submit()
        with self.assertRaises(BeastProcError):
            ft.with_user(self.requester).action_approve()

    def test_non_head_cannot_approve(self):
        ft = self._make_ft()
        ft.with_user(self.requester).action_submit()
        with self.assertRaises(BeastProcError):
            ft.with_user(self.plain_user).action_approve()

    def test_approve_activates_alerts_and_registers(self):
        ft = self._make_ft()
        self._activate(ft)
        self.assertEqual(ft.state, 'active')
        self.assertEqual(ft.approved_by_id, self.head)
        # ONE alert per Guardian user of the rule, all sent simultaneously
        self.assertEqual(len(ft.guardian_alert_ids), 2)
        self.assertEqual(set(ft.guardian_alert_ids.mapped('guardian_user_id.id')),
                         {self.guardian1.id, self.guardian2.id})
        self.assertEqual(set(ft.guardian_alert_ids.mapped('state')), {'sent'})
        # FT-ACTIVATE audited with fast_track + guardian_flag
        activate = self._audits(ft, 'FT-ACTIVATE')
        self.assertTrue(activate)
        self.assertTrue(all(activate.mapped('fast_track')))
        self.assertTrue(all(activate.mapped('guardian_flag')))
        # one GDN-ALERT audit event per Guardian, guardian-flagged
        alerts = self._audits(ft, 'GDN-ALERT')
        self.assertEqual(len(alerts), 2)
        self.assertTrue(all(alerts.mapped('guardian_flag')))
        # exception register entry, kind fast_track, created automatically
        entry = self.env['beast.exception.register'].sudo().search([
            ('kind', '=', 'fast_track'),
            ('model_name', '=', 'res.partner'),
            ('res_id', '=', self.record.id)])
        self.assertEqual(len(entry), 1)
        self.assertEqual(entry.severity, 'high')
        self.assertEqual(entry.state, 'open')

    def test_ack_modes_and_route_snapshot(self):
        """Merge plan 7.2: ack_mode any/lead/all satisfaction; the
        original route freezes at approval; Simulate Route renders the
        read-only preview."""
        ft = self._make_ft()
        self._activate(ft)
        # the original route was frozen at approval
        self.assertTrue(ft.original_route_snapshot)
        self.assertIn('TEST.FTFLOW', ft.original_route_snapshot)
        # any-mode: one acknowledgement satisfies
        self.assertFalse(ft.guardian_ack_satisfied)
        first = ft.guardian_alert_ids[0]
        first.with_user(first.guardian_user_id).action_acknowledge()
        self.assertTrue(ft.guardian_ack_satisfied)
        # all-mode: every alert must acknowledge
        self.guardian_rule.write({'ack_mode': 'all'})
        ft.invalidate_cache(['guardian_ack_satisfied'], ft.ids)
        self.assertFalse(ft.guardian_ack_satisfied)
        second = ft.guardian_alert_ids - first
        second.with_user(second.guardian_user_id).action_acknowledge()
        ft.invalidate_cache(['guardian_ack_satisfied'], ft.ids)
        self.assertTrue(ft.guardian_ack_satisfied)
        # lead-mode: lead must be one of the rule's guardians
        with self.assertRaises(BeastProcError):
            self.guardian_rule.write({'ack_mode': 'lead',
                                      'lead_guardian_id': self.head.id})
        self.guardian_rule.write({'ack_mode': 'lead',
                                  'lead_guardian_id': self.guardian1.id})
        ft.invalidate_cache(['guardian_ack_satisfied'], ft.ids)
        self.assertEqual(
            ft.guardian_ack_satisfied,
            self.guardian1 in ft.guardian_alert_ids.filtered(
                lambda a: a.state == 'acknowledged'
            ).mapped('guardian_user_id'))
        # simulate route renders (read-only)
        ft.action_simulate_route()
        self.assertIn('<table', ft.route_simulation_html)
        self.assertTrue(self._audits(ft, 'FT-SIMULATE'))

    def test_exception_register_structured_fields(self):
        """Merge plan 7.2: the exception register carries the structured
        category / root-cause / remediation group."""
        ft = self._make_ft()
        self._activate(ft)
        entry = self.env['beast.exception.register'].sudo().search([
            ('kind', '=', 'fast_track'),
            ('res_id', '=', self.record.id)])
        entry.write({'category': 'authority',
                     'root_cause': 'Genuine emergency — venue change.',
                     'remediation': 'Residual actions tracked on the FT.',
                     'remediation_target_date':
                         fields.Date.context_today(entry)})
        self.assertEqual(entry.category, 'authority')

    def test_reject_requires_reason(self):
        ft = self._make_ft()
        ft.with_user(self.requester).action_submit()
        with self.assertRaises(BeastProcError):
            ft.with_user(self.head).action_reject()
        ft.with_user(self.head).action_reject(reason='No genuine emergency')
        self.assertEqual(ft.state, 'rejected')
        self.assertTrue(self._audits(ft, 'FT-REJECT'))

    def test_reject_carries_the_same_authority_as_approve(self):
        """Hardening (external review 2026-07-23): rejection used to be
        RPC-callable by any writer — it now carries the HoP authority gate
        and the SoD rule, exactly like approval."""
        ft = self._make_ft()
        ft.with_user(self.requester).action_submit()
        # a plain user holds no decision authority
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            ft.with_user(self.plain_user).action_reject(
                reason='drive-by rejection')
        # the requester (who carries the HoP group in this fixture) is
        # stopped by SoD — nobody decides their own fast track
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            ft.with_user(self.requester).action_reject(
                reason='self-withdrawal')
        self.assertEqual(ft.state, 'pending_approval')


@tagged('post_install', '-at_install', 'beast_proc')
class TestGuardianRuleConstraint(TestFastTrackBase):

    def test_more_than_three_guardians_refused(self):
        extra = self.env['res.users'].create({
            'name': 'Guardian Three', 'login': 'beast_guardian3', 'email': 'beast_guardian3@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id,
                                  self.env.ref('beast_proc_core.group_role_guardian').id])],
        })
        extra2 = self.env['res.users'].create({
            'name': 'Guardian Four', 'login': 'beast_guardian4', 'email': 'beast_guardian4@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id,
                                  self.env.ref('beast_proc_core.group_role_guardian').id])],
        })
        with self.assertRaises(BeastProcError):
            self.env['beast.guardian.rule'].create({
                'name': 'Too many',
                'guardian_user_ids': [(6, 0, [self.guardian1.id, self.guardian2.id,
                                              extra.id, extra2.id])],
            })

    def test_zero_guardians_refused(self):
        with self.assertRaises(BeastProcError):
            self.env['beast.guardian.rule'].create({
                'name': 'Nobody', 'guardian_user_ids': [(6, 0, [])],
            })

    def test_non_guardian_member_refused(self):
        with self.assertRaises(BeastProcError):
            self.env['beast.guardian.rule'].create({
                'name': 'Outsider',
                'guardian_user_ids': [(6, 0, [self.plain_user.id])],
            })


@tagged('post_install', '-at_install', 'beast_proc')
class TestFastTrackExecute(TestFastTrackBase):

    def test_execute_requires_active(self):
        ft = self._make_ft()
        with self.assertRaises(BeastProcError):
            ft.with_user(self.requester).action_execute_skip()

    def test_expired_ft_cannot_execute_before_cron(self):
        """Hardening (external review 2026-07-23): expiry is enforced
        synchronously at execution — the cron is housekeeping, never the
        authority boundary."""
        ft = self._activate(self._make_ft())
        ft.sudo().write({'expiry_datetime':
                         fields.Datetime.now() - timedelta(minutes=1)})
        # plain try/except: Odoo's assertRaises wraps the block in a
        # SAVEPOINT, which would roll back the synchronous expire-write we
        # are asserting persists alongside the refusal
        try:
            ft.with_user(self.requester).action_execute_skip()
            self.fail('an expired Fast Track must not execute')
        except BeastProcError as exc:
            self.assertIn('unexpired', str(exc))
        self.assertEqual(ft.state, 'expired')
        self.assertTrue(self._audits(ft, 'FT-EXPIRE'))

    def _ack_one_guardian(self, ft):
        """Satisfy the default 'any' ack mode so the skip may execute."""
        alert = ft.guardian_alert_ids[0]
        alert.with_user(alert.guardian_user_id).action_acknowledge()

    def test_skip_blocked_until_guardian_ack(self):
        """Merge plan 7.2: an active Fast Track cannot redirect the
        transaction until the assigned Guardians acknowledge."""
        ft = self._activate(self._make_ft(target_stage_code='sealed'))
        self.assertTrue(ft.guardian_alert_ids)
        self.assertFalse(ft.guardian_ack_satisfied)
        with self.assertRaises(BeastProcError) as cm:
            ft.with_user(self.head).action_execute_skip()
        self.assertEqual(cm.exception.beast_code, 'APR-001')
        self._ack_one_guardian(ft)
        ft.with_user(self.head).action_execute_skip()
        self.assertTrue(self._audits(ft, 'FT-EXECUTE'))

    def test_skip_non_protected_stamps_timeline(self):
        ft = self._activate(self._make_ft(target_stage_code='sealed'))
        self._ack_one_guardian(ft)
        ft.with_user(self.head).action_execute_skip()
        timeline = self.env['beast.workflow.instance'].get_timeline(
            'res.partner', self.record.id)
        by_code = {t['code']: t['status'] for t in timeline}
        self.assertEqual(by_code['review'], 'skipped_fast_track')
        self.assertEqual(by_code['sealed'], 'current')
        self.assertTrue(self._audits(ft, 'FT-EXECUTE'))
        # every skipped stage got its own immutable event (Ticket 10.4)
        skip_audits = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'res.partner'), ('res_id', '=', self.record.id),
            ('action_code', '=', 'FT-SKIP')])
        self.assertEqual(len(skip_audits), 1)

    def test_protected_stage_never_skipped_even_with_approved_ft(self):
        """The ENGINE invariant: an approved, active Fast Track still cannot
        cross a protected stage."""
        ft = self._activate(self._make_ft(target_stage_code='done'))
        self.assertEqual(ft.state, 'active')
        self._ack_one_guardian(ft)   # reach the engine's protected-stage check
        with self.assertRaises(BeastProcError):
            ft.with_user(self.head).action_execute_skip()
        self.assertEqual(self.instance.current_stage_id.code, 'submitted')


@tagged('post_install', '-at_install', 'beast_proc')
class TestErrReasonRecords(TestFastTrackBase):
    """Batch F — the Emergency Recovery Review is event-period-linked and
    auto-seeds a fillable 'why it happened' record per emergency procurement;
    it cannot close until each root cause is recorded."""

    def test_err_seeds_reasons_and_gates_close(self):
        event = self.env['beast.event'].create({
            'name': 'SS Test Event',
            'date_start': '2026-12-11', 'date_end': '2026-12-13'})
        ft = self._make_ft()
        err = self.env['beast.err'].create({
            'event_id': event.id, 'fasttrack_ids': [(6, 0, ft.ids)]})
        # auto-seeded one reason per EPA + event period linked
        self.assertEqual(len(err.reason_line_ids), 1)
        self.assertEqual(err.reason_line_ids.fasttrack_id, ft)
        self.assertEqual(err.event_date_start, fields.Date.to_date('2026-12-11'))
        self.assertEqual(err.event_date_end, fields.Date.to_date('2026-12-13'))
        # close blocked until the root cause is recorded
        with self.assertRaises(BeastProcError) as cm:
            err.action_close_review(outcome='Recovered; documented.')
        self.assertEqual(cm.exception.beast_code, 'ATT-001')
        err.reason_line_ids.why_it_happened = 'Late scope change by the BU.'
        err.action_close_review(outcome='Recovered; documented.')
        self.assertEqual(err.state, 'closed')


@tagged('post_install', '-at_install', 'beast_proc')
class TestPostUseReview(TestFastTrackBase):

    def _reviewable_ft(self):
        ft = self._activate(self._make_ft())
        self.env['beast.fasttrack.residual'].create({
            'fasttrack_id': ft.id,
            'name': 'Regularize committee approval',
            'deadline': fields.Date.today() + timedelta(days=7),
        })
        ft.with_user(self.head).action_start_post_use_review()
        self.assertEqual(ft.state, 'post_use_review')
        return ft

    def test_review_task_created_for_guardian_role(self):
        ft = self._reviewable_ft()
        # the guardian worklist may also hold alert-acknowledgement tasks
        # (fire_for) — the assertion targets the post-use REVIEW task,
        # which carries the evidence mandate.
        tasks = self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.fasttrack'), ('res_id', '=', ft.id),
            ('role_group_id', '=', self.env.ref(
                'beast_proc_core.group_role_guardian').id)])
        self.assertTrue(tasks)
        review_tasks = tasks.filtered(
            lambda t: 'review' in (t.name or '').lower())
        self.assertTrue(review_tasks)
        self.assertTrue(all(review_tasks.mapped('evidence_required')))

    def test_close_blocked_for_non_guardian(self):
        ft = self._reviewable_ft()
        with self.assertRaises(BeastProcError) as cm:
            ft.with_user(self.head).action_close_review(outcome='looks fine')
        self.assertEqual(cm.exception.beast_code, 'APR-001')

    def test_close_blocked_while_residuals_undone(self):
        ft = self._reviewable_ft()
        with self.assertRaises(BeastProcError) as cm:
            ft.with_user(self.guardian1).action_close_review(outcome='done')
        self.assertEqual(cm.exception.beast_code, 'THR-001')
        self.assertIn('Residual controls incomplete', str(cm.exception))

    def test_close_by_guardian_with_residuals_done(self):
        ft = self._reviewable_ft()
        ft.residual_action_ids.with_user(self.guardian1).write({
            'done': True, 'evidence_ref': 'BDOC/2026/00042'})
        with self.assertRaises(BeastProcError):
            # outcome is mandatory
            ft.with_user(self.guardian1).action_close_review()
        ft.with_user(self.guardian1).action_close_review(
            outcome='Controls regularized; no breach.')
        self.assertEqual(ft.state, 'closed')
        self.assertTrue(self._audits(ft, 'GDN-REVIEW-CLOSE'))


@tagged('post_install', '-at_install', 'beast_proc')
class TestFastTrackCrons(TestFastTrackBase):

    def test_expiry_cron_expires_and_alerts_on_incomplete_residuals(self):
        ft = self._activate(self._make_ft())
        self.env['beast.fasttrack.residual'].create({
            'fasttrack_id': ft.id, 'name': 'Backfill budget check'})
        alerts_before = len(self._audits(ft, 'GDN-ALERT'))
        ft.sudo().write({'expiry_datetime': fields.Datetime.now() - timedelta(hours=1)})
        self.env['beast.fasttrack']._cron_expire()
        self.assertEqual(ft.state, 'expired')
        self.assertTrue(self._audits(ft, 'FT-EXPIRE'))
        # incomplete residuals → additional Guardian alert audit
        alerts_after = self._audits(ft, 'GDN-ALERT')
        self.assertEqual(len(alerts_after), alerts_before + 1)
        self.assertIn('incomplete residual', alerts_after[0].reason)

    def test_expiry_cron_silent_guardian_when_residuals_done(self):
        ft = self._activate(self._make_ft())
        alerts_before = len(self._audits(ft, 'GDN-ALERT'))
        ft.sudo().write({'expiry_datetime': fields.Datetime.now() - timedelta(hours=1)})
        self.env['beast.fasttrack']._cron_expire()
        self.assertEqual(ft.state, 'expired')
        self.assertEqual(len(self._audits(ft, 'GDN-ALERT')), alerts_before)

    def test_ack_escalation_cron(self):
        ft = self._activate(self._make_ft())
        alert = ft.guardian_alert_ids.filtered(
            lambda a: a.guardian_user_id == self.guardian1)
        alert.sudo().write({'ack_deadline': fields.Datetime.now() - timedelta(hours=1)})
        self.env['beast.guardian.alert']._cron_escalate()
        self.assertEqual(alert.state, 'escalated')
        escalations = self._audits(ft, 'GDN-ESCALATE')
        self.assertEqual(len(escalations), 1)
        # the other Guardian, still within SLA, is untouched
        other = ft.guardian_alert_ids - alert
        self.assertEqual(other.state, 'sent')

    def test_acknowledge_only_by_the_guardian(self):
        ft = self._activate(self._make_ft())
        alert = ft.guardian_alert_ids.filtered(
            lambda a: a.guardian_user_id == self.guardian1)
        with self.assertRaises(BeastProcError):
            alert.with_user(self.guardian2).action_acknowledge()
        alert.with_user(self.guardian1).action_acknowledge()
        self.assertEqual(alert.state, 'acknowledged')
        self.assertTrue(alert.acknowledged_at)
        self.assertTrue(self._audits(ft, 'GDN-ACK'))


@tagged('post_install', '-at_install', 'beast_proc')
class TestRegisters(TestFastTrackBase):

    def test_register_unlink_blocked_for_non_admin(self):
        entry = self.env['beast.exception.register'].log_exception(
            'other', 'res.partner', self.record.id, 'manual test entry', 'low')
        with self.assertRaises(BeastProcError):
            entry.with_user(self.head).unlink()

    def test_breach_register_fed_by_chain_failure_alert(self):
        before = self.env['beast.breach.register'].sudo().search_count([])
        self.env['beast.audit.event']._raise_guardian_alert([('res.partner', 424242)])
        entries = self.env['beast.breach.register'].sudo().search(
            [], order='id desc', limit=1)
        self.assertEqual(
            self.env['beast.breach.register'].sudo().search_count([]), before + 1)
        self.assertEqual(entries.breach_type, 'other')
        self.assertEqual(entries.severity, 'high')
        self.assertIn('res.partner#424242', entries.description)
