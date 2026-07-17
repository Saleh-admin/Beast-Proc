# -*- coding: utf-8 -*-
"""Phase 2 core-framework tests (TESTPLAN T-AUD-1, T-SOD-1, T-VER-1 + engine)."""
from datetime import datetime

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from ..models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestAuditChain(TransactionCase):

    def test_chain_links_and_verifies(self):
        Audit = self.env['beast.audit.event']
        e1 = Audit.log('res.partner', 999901, 'PR-SUBMIT', reason='first')
        e2 = Audit.log('res.partner', 999901, 'PR-APPROVE', reason='second')
        self.assertEqual(e1.prev_hash, Audit.GENESIS)
        self.assertEqual(e2.prev_hash, e1.hash)
        self.assertEqual(e2.chain_sequence, 2)
        self.assertTrue(Audit.verify_chain('res.partner', 999901))

    def test_immutability_including_sudo(self):
        """T-AUD-1: write/unlink always raise, sudo included (directive 6)."""
        Audit = self.env['beast.audit.event']
        ev = Audit.log('res.partner', 999902, 'PR-SUBMIT')
        from odoo.exceptions import UserError
        with self.assertRaises(UserError):
            ev.write({'reason': 'tampered'})
        with self.assertRaises(UserError):
            ev.unlink()
        with self.assertRaises(UserError):
            ev.sudo().write({'reason': 'tampered'})
        with self.assertRaises(UserError):
            ev.sudo().unlink()

    def test_tamper_detection(self):
        """A payload manipulated at the SQL layer breaks verification."""
        Audit = self.env['beast.audit.event']
        ev = Audit.log('res.partner', 999903, 'PR-SUBMIT', reason='genuine')
        self.assertTrue(Audit.verify_chain('res.partner', 999903))
        # simulate hostile DB-level tampering (bypassing the ORM entirely)
        self.env.cr.execute(
            "UPDATE beast_audit_event SET payload = replace(payload, 'genuine', 'forged') "
            "WHERE id = %s", (ev.id,))
        Audit.invalidate_cache()
        self.assertFalse(Audit.verify_chain('res.partner', 999903))


@tagged('post_install', '-at_install', 'beast_proc')
class TestConfigLifecycle(TransactionCase):

    def setUp(self):
        super().setUp()
        self.checker = self.env['res.users'].create({
            'name': 'Checker', 'login': 'beast_checker', 'email': 'beast_checker@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('base.group_system').id,
                                  self.env.ref('beast_proc_core.group_beast_admin').id])],
        })
        self.maker = self.env['res.users'].create({
            'name': 'Maker', 'login': 'beast_maker', 'email': 'beast_maker@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('base.group_system').id,
                                  self.env.ref('beast_proc_core.group_beast_admin').id])],
        })

    def _make_version(self):
        return self.env['beast.config.version'].with_user(self.maker).create({
            'code': 'TEST.POLICY', 'name': 'Test Policy', 'domain': 'policy',
            'rule_ids': [(0, 0, {'name': 'band', 'outcome': '100000'})],
        })

    def test_maker_checker_blocks_self_approval(self):
        """T-SOD-1 (SOD-07): the maker cannot approve/publish their own version."""
        version = self._make_version()
        version.with_user(self.maker).action_validate()
        version.with_user(self.maker).action_simulate()
        version.with_user(self.maker).action_submit_review()
        with self.assertRaises(BeastProcError):
            version.with_user(self.maker).action_approve()
        version.with_user(self.checker).action_approve()
        self.assertEqual(version.status, 'approved')
        self.assertEqual(version.checker_id, self.checker)
        version.with_user(self.checker).action_publish()
        self.assertEqual(version.status, 'published')
        self.assertTrue(version.checksum)

    def test_published_version_immutable_and_superseded(self):
        version = self._make_version()
        version.with_user(self.maker).action_validate()
        version.with_user(self.maker).action_simulate()
        version.with_user(self.maker).action_submit_review()
        version.with_user(self.checker).action_approve()
        version.with_user(self.checker).action_publish()
        with self.assertRaises(BeastProcError):
            version.write({'name': 'sneaky edit'})
        with self.assertRaises(BeastProcError):
            version.rule_ids[0].write({'outcome': '999999'})
        # new version supersedes on publish
        action = version.with_user(self.maker).action_new_version()
        v2 = self.env['beast.config.version'].browse(action['res_id'])
        self.assertEqual(v2.version, 2)
        v2.with_user(self.maker).action_validate()
        v2.with_user(self.maker).action_simulate()
        v2.with_user(self.maker).action_submit_review()
        v2.with_user(self.checker).action_approve()
        v2.with_user(self.checker).action_publish()
        self.assertEqual(version.status, 'superseded')

    def test_compare_export_and_sensitive_access(self):
        """Merge plan 7.2: rule diff vs the previous version, transport
        package with checksum, and the sensitive-config access audit."""
        version = self._make_version()
        version.with_user(self.maker).action_validate()
        version.with_user(self.maker).action_simulate()
        version.with_user(self.maker).action_submit_review()
        version.with_user(self.checker).action_approve()
        version.with_user(self.checker).action_publish()
        action = version.with_user(self.maker).action_new_version()
        v2 = self.env['beast.config.version'].browse(action['res_id'])
        band = v2.rule_ids.filtered(lambda r: r.name == 'band')
        if band:
            band.write({'outcome': '250000'})
        else:
            v2.write({'rule_ids': [(0, 0, {'name': 'band',
                                           'outcome': '250000'})]})
        v2.write({'rule_ids': [(0, 0, {'name': 'ceiling',
                                       'outcome': '900000'})]})
        v2.action_compare_previous()
        self.assertIn('CHANGED', v2.compare_html)
        self.assertIn('ADDED', v2.compare_html)
        self.assertIn('250000', v2.compare_html)
        # transport package: JSON controlled document with a checksum
        v2.with_user(self.checker).action_export_package()
        doc = self.env['beast.document'].search([
            ('res_model', '=', v2._name), ('res_id', '=', v2.id)])
        self.assertTrue(doc)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', v2._name), ('res_id', '=', v2.id),
            ('action_code', '=', 'CFG-EXPORT')]))
        # sensitive access audit fires on a wide (form) read
        v2.write({'sensitive': True})
        v2.with_user(self.maker).read()
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', v2._name), ('res_id', '=', v2.id),
            ('action_code', '=', 'CFG-ACCESS')]))

    def test_snapshot_refs(self):
        """T-VER-1: transactions can capture the published set in force."""
        version = self._make_version()
        version.with_user(self.maker).action_validate()
        version.with_user(self.maker).action_simulate()
        version.with_user(self.maker).action_submit_review()
        version.with_user(self.checker).action_approve()
        version.with_user(self.checker).action_publish()
        refs = self.env['beast.config.version'].snapshot_refs(['TEST.POLICY'])
        self.assertIn('TEST.POLICY v1', refs)


@tagged('post_install', '-at_install', 'beast_proc')
class TestSodEngine(TransactionCase):

    def test_seed_rules_present(self):
        codes = set(self.env['beast.sod.rule'].search([]).mapped('code'))
        self.assertTrue({'SOD-01', 'SOD-02', 'SOD-03', 'SOD-04',
                         'SOD-05', 'SOD-06', 'SOD-07'} <= codes)

    def test_block_and_warn(self):
        """T-SOD-1: block rules raise; warn rules return warnings; both audit."""
        user = self.env['res.users'].create({
            'name': 'SoD User', 'login': 'beast_sod_user', 'email': 'beast_sod_user@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        record = self.env['res.partner'].create({'name': 'SoD Target'})
        Audit = self.env['beast.audit.event']
        Sod = self.env['beast.sod.rule']
        # user performed PR-SUBMIT → PR-APPROVE by same user must block (SOD-01)
        Audit.log(record._name, record.id, 'PR-SUBMIT', user_id=user.id)
        with self.assertRaises(BeastProcError):
            Sod.check_action(record, 'PR-APPROVE', user=user)
        # warn-level rule returns a warning without raising (SOD-06)
        Audit.log(record._name, record.id, 'FT-ACTIVATE', user_id=user.id)
        warnings = Sod.check_action(record, 'GDN-REVIEW', user=user)
        self.assertTrue(any('SOD-06' in w for w in warnings))
        # unrelated user passes clean
        self.assertEqual(Sod.check_action(record, 'PR-APPROVE'), [])


@tagged('post_install', '-at_install', 'beast_proc')
class TestWorkflowEngine(TransactionCase):

    def setUp(self):
        super().setUp()
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.FLOW', 'name': 'Test Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted', 'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'review', 'name': 'Review', 'sla_hours': 8}),
                (0, 0, {'sequence': 3, 'code': 'sealed', 'name': 'Sealed Gate', 'protected': True}),
                (0, 0, {'sequence': 4, 'code': 'done', 'name': 'Done'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'WF Target'})

    def test_lifecycle_timeline_and_audit(self):
        Instance = self.env['beast.workflow.instance']
        instance = Instance.start(self.record, 'TEST.FLOW')
        self.assertEqual(instance.current_stage_id.code, 'submitted')
        self.assertTrue(instance.config_snapshot is not False)
        timeline = Instance.get_timeline('res.partner', self.record.id)
        self.assertEqual([t['status'] for t in timeline],
                         ['current', 'pending', 'pending', 'pending'])
        self.assertTrue(timeline[0]['is_here'])  # YOU ARE HERE NOW
        instance.advance(reason='ok')
        timeline = Instance.get_timeline('res.partner', self.record.id)
        self.assertEqual([t['status'] for t in timeline],
                         ['completed', 'current', 'pending', 'pending'])
        # audit trail written and chained
        self.assertTrue(self.env['beast.audit.event'].verify_chain(
            'res.partner', self.record.id))

    def test_fast_track_cannot_skip_protected(self):
        Instance = self.env['beast.workflow.instance']
        instance = Instance.start(self.record, 'TEST.FLOW')
        # skipping without fast track refused
        with self.assertRaises(BeastProcError):
            instance.skip_to('done', fast_track=None, reason='hurry')
        # skipping across the protected stage refused even with fast track
        with self.assertRaises(BeastProcError):
            instance.skip_to('done', fast_track=object(), reason='emergency')
        # skipping a non-protected stage works and is stamped on the timeline
        instance.skip_to('sealed', fast_track=object(), reason='emergency')
        timeline = Instance.get_timeline('res.partner', self.record.id)
        by_code = {t['code']: t['status'] for t in timeline}
        self.assertEqual(by_code['review'], 'skipped_fast_track')
        self.assertEqual(by_code['sealed'], 'current')

    def test_return_requires_reason(self):
        Instance = self.env['beast.workflow.instance']
        instance = Instance.start(self.record, 'TEST.FLOW')
        instance.advance()
        with self.assertRaises(BeastProcError):
            instance.return_to('submitted', reason=None)
        instance.return_to('submitted', reason='fix line 2')
        self.assertEqual(instance.current_stage_id.code, 'submitted')

    def test_timeline_append_only(self):
        Instance = self.env['beast.workflow.instance']
        instance = Instance.start(self.record, 'TEST.FLOW')
        event = instance.timeline_ids[:1]
        with self.assertRaises(BeastProcError):
            event.write({'note': 'tampered'})
        with self.assertRaises(BeastProcError):
            event.unlink()

    def test_integration_event_idempotent_retry_and_dead_letter(self):
        """V-2608 batch 1.3: idempotent keys, retry backoff to dead letter,
        resolve-without-delete."""
        Event = self.env['beast.integration.event']
        e1 = Event.log_event('test.evt', 'IT-KEY-1', 'TestSys',
                             payload={'a': 1})
        e2 = Event.log_event('test.evt', 'IT-KEY-1', 'TestSys',
                             payload={'a': 2})
        self.assertEqual(e1, e2)   # same key → same event, no duplicate
        self.assertEqual(e1.state, 'queued')
        e1.sudo().write({'max_attempts': 2})
        e1.action_retry()          # no handler registered → failed
        self.assertEqual(e1.state, 'failed')
        self.assertEqual(e1.attempt_count, 1)
        self.assertTrue(e1.next_retry_at)
        e1.action_retry()          # attempt 2 of 2 → dead letter
        self.assertEqual(e1.state, 'dead_letter')
        with self.assertRaises(BeastProcError):
            e1.unlink()            # evidence — never deleted
        e1.action_resolve(note='handled offline')
        self.assertEqual(e1.state, 'resolved')

    def test_notification_engine_is_live(self):
        """V-2608 batch 1.1/1.2: fire() lands one inbox row per recipient
        with the delivery outcome and a deep link."""
        group = self.env.ref('beast_proc_core.group_role_buyer')
        user = self.env['res.users'].create({
            'name': 'NTF Target', 'login': 'ntf_target',
            'email': 'ntf_target@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  group.id])]})
        self.env['beast.notification.rule'].create({
            'code': 'NTF-T1', 'name': 'Test trigger fired',
            'model_name': 'res.partner', 'trigger_code': 'TEST-TRIG',
            'channel': 'inapp', 'recipient_mode': 'role',
            'role_group_id': group.id})
        record = self.env['res.partner'].create({'name': 'NTF Record'})
        self.env['beast.notification.rule'].fire(
            'TEST-TRIG', record, body='hello from the engine')
        note = self.env['beast.notification'].sudo().search([
            ('user_id', '=', user.id),
            ('trigger_code', '=', 'TEST-TRIG')])
        self.assertEqual(len(note), 1)
        self.assertFalse(note.is_read)
        self.assertEqual(note.body, 'hello from the engine')
        self.assertEqual(note.delivery_status, 'delivered')
        action = note.action_open_record()
        self.assertEqual(action['res_model'], 'res.partner')
        self.assertEqual(action['res_id'], record.id)
        self.assertTrue(note.is_read)   # opening marks read

    def test_sla_pre_breach_reminder_fires_once(self):
        user = self.env['res.users'].create({
            'name': 'SLA Reminder Target', 'login': 'sla_rem_target',
            'email': 'sla_rem_target@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])]})
        task = self.env['beast.task'].sudo().create({
            'name': 'Reminder task', 'assignee_id': user.id,
            'deadline': fields.Datetime.add(fields.Datetime.now(), hours=1),
        })
        self.env['beast.task']._cron_check_sla()
        self.assertTrue(task.sla_reminded)
        note = self.env['beast.notification'].sudo().search([
            ('user_id', '=', user.id),
            ('trigger_code', '=', 'SLA-APPROACHING'),
            ('res_id', '=', task.id)])
        self.assertEqual(len(note), 1)
        # second cron run does not duplicate
        self.env['beast.task']._cron_check_sla()
        self.assertEqual(self.env['beast.notification'].sudo().search_count([
            ('user_id', '=', user.id),
            ('trigger_code', '=', 'SLA-APPROACHING'),
            ('res_id', '=', task.id)]), 1)

    def test_sla_company_calendar_and_holidays(self):
        """Merge plan 1.4: a configured company SLA calendar (incl. its
        public holidays) governs the deadline math; without one the D10
        Sun-Thu constants stay in force."""
        from datetime import datetime
        Task = self.env['beast.task']
        calendar = self.env['resource.calendar'].create(
            {'name': 'SLA Test Calendar', 'tz': 'UTC'})  # Mon-Fri 8-17
        self.env.company.beast_sla_calendar_id = calendar
        start = datetime(2026, 7, 13, 9, 0)   # a Monday
        base = Task.add_working_hours(start, 8)
        self.assertGreater(base, start)
        # a public holiday on the Tuesday pushes the same span later
        self.env['resource.calendar.leaves'].create({
            'name': 'Test Holiday', 'calendar_id': calendar.id,
            'date_from': datetime(2026, 7, 14, 0, 0),
            'date_to': datetime(2026, 7, 14, 23, 59, 59)})
        with_holiday = Task.add_working_hours(start, 16)
        self.assertGreaterEqual(with_holiday.date(),
                                datetime(2026, 7, 15, 0, 0).date())
        # unset → the built-in Sun-Thu fallback answers again
        self.env.company.beast_sla_calendar_id = False
        friday = datetime(2026, 7, 17, 12, 0)  # Friday is a weekend day
        fallback = Task.add_working_hours(friday, 1)
        self.assertEqual(fallback.weekday(), 6)  # lands on Sunday

    def test_sla_escalation_ladder(self):
        """Merge plan 1.4: breach -> level 1 (owner role alerted, priority
        High); still open after the ladder delay -> level 2 (admin group,
        guardian-flagged audit, priority Critical)."""
        now = fields.Datetime.now()
        task = self.env['beast.task'].sudo().create({
            'name': 'Ladder task',
            'role_group_id': self.env.ref(
                'beast_proc_core.group_beast_admin').id,
            'deadline': fields.Datetime.subtract(now, hours=1),
        })
        self.env['beast.task']._cron_check_sla()
        self.assertEqual(task.status, 'overdue')
        self.assertEqual(task.escalation_level, 1)
        self.assertEqual(task.priority, '1')
        # second run inside the delay window: no double escalation
        self.env['beast.task']._cron_check_sla()
        self.assertEqual(task.escalation_level, 1)
        # ladder delay elapsed → level 2
        task.sudo().write({'last_escalated_at':
                           fields.Datetime.subtract(now, hours=48)})
        self.env['beast.task']._cron_check_sla()
        self.assertEqual(task.escalation_level, 2)
        self.assertEqual(task.priority, '2')
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.task'), ('res_id', '=', task.id),
            ('action_code', '=', 'TASK-SLA-ESCALATE-2')])
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)

    def test_comments_mentions_and_convert_to_task(self):
        """Merge plan 8.1: append-only comments, mention activities,
        convert-to-task linkage."""
        colleague = self.env['res.users'].create({
            'name': 'Comment Colleague', 'login': 'cmt_colleague',
            'email': 'cmt_colleague@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])]})
        comment = self.env['beast.comment'].create({
            'model_name': 'res.partner', 'res_id': self.record.id,
            'body': 'Please double-check the delivery window.',
            'mention_ids': [(6, 0, colleague.ids)],
        })
        activity = self.env['mail.activity'].sudo().search([
            ('res_model', '=', 'res.partner'),
            ('res_id', '=', self.record.id),
            ('user_id', '=', colleague.id)])
        self.assertTrue(activity)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'res.partner'),
            ('res_id', '=', self.record.id),
            ('action_code', '=', 'COMMENT')]))
        with self.assertRaises(BeastProcError):
            comment.write({'body': 'sneaky edit'})
        comment.action_convert_to_task()
        self.assertTrue(comment.task_id)
        self.assertEqual(comment.task_id.assignee_id, colleague)
        self.assertEqual(comment.task_id.model_name, 'res.partner')

    def test_document_validation_and_scan_verdict(self):
        """Merge plan 8.2: human validation status + recorded virus-scan
        verdict (infected = guardian-flagged)."""
        attachment = self.env['ir.attachment'].create({
            'name': 'val.txt', 'datas': b'ZG9j',
            'res_model': 'res.partner', 'res_id': self.record.id})
        document = self.env['beast.document'].create({
            'name': 'Validation target', 'attachment_id': attachment.id,
            'res_model': 'res.partner', 'res_id': self.record.id})
        self.assertEqual(document.validation_status, 'pending')
        self.assertEqual(document.virus_scan_status, 'pending')
        document.action_mark_validated()
        self.assertEqual(document.validation_status, 'validated')
        document.record_scan_verdict('infected')
        self.assertEqual(document.virus_scan_status, 'infected')
        scan = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', document._name),
            ('res_id', '=', document.id),
            ('action_code', '=', 'DOC-SCAN')])
        self.assertTrue(scan)
        self.assertTrue(scan.guardian_flag)

    def test_task_delegate_and_extend(self):
        """Merge plan 8.2: per-task delegation with history + audited
        deadline extension resetting the reminder."""
        target = self.env['res.users'].create({
            'name': 'Task Delegate', 'login': 'task_delegate',
            'email': 'task_delegate@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])]})
        task = self.env['beast.task'].sudo().create({
            'name': 'Delegable task',
            'deadline': fields.Datetime.now(),
        })
        task.action_delegate_task(target.id, reason='On leave.')
        self.assertEqual(task.assignee_id, target)
        self.assertIn('delegated to Task Delegate',
                      task.assignment_history)
        with self.assertRaises(BeastProcError):
            task.action_extend_deadline(8, reason='  ')
        old_deadline = task.deadline
        task.action_extend_deadline(8, reason='Vendor slippage agreed.')
        self.assertGreater(task.deadline, old_deadline)
        self.assertFalse(task.sla_reminded)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('action_code', '=', 'TASK-EXTEND'),
            ('res_id', '=', task.id)]))

    def test_config_simulator_resolves_read_only(self):
        """Merge plan 7.1: the simulator resolves stages, matrix rows,
        SoD pairs, notifications and screen access WITHOUT creating
        anything — and audits the run."""
        approver = self.env['res.users'].create({
            'name': 'SIM Approver', 'login': 'sim_approver',
            'email': 'sim_approver@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref(
                                      'beast_proc_core.group_beast_user'
                                  ).id])]})
        self.env['beast.approval.matrix'].create({
            'stage_code': 'review', 'value_from': 0, 'value_to': 0,
            'approver_user_id': approver.id})
        self.env['beast.workflow.definition'].create({
            'code': 'TEST.SIM', 'name': 'Sim Flow',
            'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted',
                        'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'review', 'name': 'Review',
                        'is_approval': True}),
            ],
        })
        before_partners = self.env['res.partner'].search_count([])
        simulator = self.env['beast.config.simulator'].create({
            'workflow_code': 'TEST.SIM',
            'amount_sar': 50000.0,
            'user_id': approver.id,
        })
        simulator.action_simulate()
        html = simulator.result_html
        self.assertIn('submitted', html)          # stage table
        self.assertIn('sim_approver', html)       # matrix resolution
        self.assertIn('Segregation', html)        # SoD section
        self.assertEqual(self.env['res.partner'].search_count([]),
                         before_partners)         # read-only
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.config.simulator'),
            ('action_code', '=', 'CONFIG-SIMULATE')]))

    def test_timeline_cycle_time_projection(self):
        """One-page flow item 12: the projection carries per-stage elapsed
        time and the SLA verdict for the cycle-time chips."""
        Instance = self.env['beast.workflow.instance']
        instance = Instance.start(self.record, 'TEST.FLOW')
        instance.advance(reason='ok')
        by_code = {t['code']: t for t in Instance.get_timeline(
            'res.partner', self.record.id)}
        self.assertIn('elapsed_hours', by_code['submitted'])
        self.assertGreaterEqual(by_code['submitted']['elapsed_hours'], 0.0)
        # 'review' just opened with an 8h SLA — inside the window
        self.assertFalse(by_code['review']['over_sla'])
        # never-entered stages carry no clock
        self.assertEqual(by_code['done']['elapsed_hours'], 0.0)

    def test_stage_tasks_mirror_the_stage(self):
        """The workspace mirrors reality: stage worklist entries deep-link
        into the record, refuse meaningless manual completion, and close
        themselves when the stage completes."""
        workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.MIRROR', 'name': 'Mirror Flow',
            'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted',
                        'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'review', 'name': 'Review',
                        'owner_group_xmlid':
                            'beast_proc_core.group_role_buyer'}),
                (0, 0, {'sequence': 3, 'code': 'done', 'name': 'Done'}),
            ],
        })
        record = self.env['res.partner'].create({'name': 'Mirror Target'})
        instance = self.env['beast.workflow.instance'].start(
            record, 'TEST.MIRROR')
        instance.advance(reason='to review')
        task = self.env['beast.task'].sudo().search([
            ('instance_id', '=', instance.id),
            ('stage_code', '=', 'review')])
        self.assertEqual(task.status, 'open')
        # manual completion of a stage mirror is refused with a redirect
        with self.assertRaises(BeastProcError) as cm:
            task.action_complete()
        self.assertIn('completes automatically', str(cm.exception))
        # deep-link opens the governed record
        action = task.action_open_record()
        self.assertEqual(action['res_model'], 'res.partner')
        self.assertEqual(action['res_id'], record.id)
        # the stage completes → the mirror closes itself
        instance.advance(reason='review done')
        self.assertEqual(task.status, 'completed')

    def test_stage_tasks_cancelled_on_reject(self):
        record = self.env['res.partner'].create({'name': 'Reject Target'})
        # TEST.FLOW 'review' stage has no owner group — reuse TEST.MIRROR
        # semantics via a task created by hand against this instance
        instance = self.env['beast.workflow.instance'].start(
            record, 'TEST.FLOW')
        task = self.env['beast.task'].sudo().create({
            'name': 'Mirror to cancel',
            'model_name': 'res.partner', 'res_id': record.id,
            'instance_id': instance.id, 'stage_code': 'submitted',
        })
        instance.reject(reason='not needed')
        self.assertEqual(task.status, 'cancelled')

    def test_auto_advance_pass_through(self):
        """A stage flagged auto_advance is recorded, then the engine moves
        on immediately — no waiting room, no worklist task."""
        workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.PASS', 'name': 'Pass-Through Flow',
            'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'submitted',
                        'name': 'Submitted'}),
                (0, 0, {'sequence': 2, 'code': 'milestone',
                        'name': 'Milestone', 'auto_advance': True,
                        'owner_group_xmlid':
                            'beast_proc_core.group_role_buyer'}),
                (0, 0, {'sequence': 3, 'code': 'working', 'name': 'Working'}),
            ],
        })
        record = self.env['res.partner'].create({'name': 'Pass Target'})
        instance = self.env['beast.workflow.instance'].start(
            record, 'TEST.PASS')
        instance.advance(reason='go')
        # landed beyond the milestone in ONE advance
        self.assertEqual(instance.current_stage_id.code, 'working')
        # the milestone is recorded on the timeline as completed
        timeline = self.env['beast.workflow.instance'].get_timeline(
            'res.partner', record.id)
        by_code = {t['code']: t['status'] for t in timeline}
        self.assertEqual(by_code['milestone'], 'completed')
        self.assertEqual(by_code['working'], 'current')
        # no worklist task was opened for the pass-through stage
        self.assertFalse(self.env['beast.task'].sudo().search([
            ('instance_id', '=', instance.id),
            ('stage_code', '=', 'milestone')]))


@tagged('post_install', '-at_install', 'beast_proc')
class TestSlaCalendar(TransactionCase):

    def test_sun_thu_calendar(self):
        """D10: SLA hours consume Sun–Thu only (Fri/Sat never count)."""
        Task = self.env['beast.task']
        # Thursday 2026-07-16 10:00 + 8h → skips Fri 17 & Sat 18 → Sunday
        start = datetime(2026, 7, 16, 10, 0, 0)   # Thursday
        deadline = Task.add_working_hours(start, 8)
        self.assertEqual(deadline.weekday(), 6)   # Sunday
        self.assertEqual(deadline.day, 19)
        # Friday start normalizes to Sunday
        deadline = Task.add_working_hours(datetime(2026, 7, 17, 12, 0, 0), 1)
        self.assertEqual(deadline.weekday(), 6)


@tagged('post_install', '-at_install', 'beast_proc')
class TestApprovalMatrix(TransactionCase):

    def test_resolution_band_and_alternate(self):
        approver = self.env['res.users'].create({'name': 'A1', 'login': 'beast_appr1'})
        alt = self.env['res.users'].create({'name': 'A2', 'login': 'beast_appr2'})
        row = self.env['beast.approval.matrix'].create({
            'stage_code': 'business_review',
            'value_from': 0, 'value_to': 100000,
            'approver_user_id': approver.id,
            'alt_user_id': alt.id,
        })
        rows = self.env['beast.approval.matrix'].resolve('business_review', 50000)
        self.assertIn(row, rows)
        # out of band → not matched
        self.assertFalse(self.env['beast.approval.matrix'].resolve('business_review', 500000))
        # no alternate window → primary approver
        self.assertEqual(row.get_approver_users(), approver)
        # active alternate window → alternate substitutes
        row.write({'alt_date_from': '2026-01-01 00:00:00', 'alt_date_to': '2099-01-01 00:00:00'})
        self.assertEqual(row.get_approver_users(), alt)
        # include_both → both
        row.include_both = True
        self.assertEqual(row.get_approver_users(), approver | alt)
