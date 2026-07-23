# -*- coding: utf-8 -*-
"""Emergency request redesign (policy §8.3): emergency treatment is a
REQUEST made on the PR itself — the red button — gated by a mandatory
reason and an eligibility window (the event's production dates for event
PRs, the configured lead time for corporate PRs). The request opens a
draft Emergency Fast Track (EPA) and puts the 24h written-HoP-decision
clock on the worklist. The old procurement-only wizard is retired."""
from datetime import timedelta

from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEmergencyRequest(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        base = [ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id,
                ref('beast_proc_core.group_role_requester').id]
        self.requester = self.env['res.users'].create({
            'name': 'EMG Requester', 'login': 'beast_emg_requester',
            'email': 'beast_emg_requester@beast.test',
            'groups_id': [(6, 0, base)]})
        self.today = fields.Date.context_today(self.env.user)

    def _pr(self, **vals):
        base = {'description': 'Emergency site cleaning crew',
                'context_type': 'corporate',
                'emergency_reason': 'Incumbent vendor pulled out; safety '
                                    'risk if unresolved.',
                'need_date': self.today + timedelta(days=2)}
        base.update(vals)
        return self.env['beast.proc.request'].create(base)

    def _event(self, lead_days=0, offset_days=5):
        """An event whose pre-production starts offset_days from today
        (live/load-out follow)."""
        return self.env['beast.event'].create({
            'name': 'EMG Event',
            'preprod_date_start': self.today + timedelta(days=offset_days),
            'preprod_date_end': self.today + timedelta(days=offset_days + 5),
            'live_date_start': self.today + timedelta(days=offset_days + 6),
            'live_date_end': self.today + timedelta(days=offset_days + 8),
            'loadout_date_start': self.today + timedelta(days=offset_days + 9),
            'loadout_date_end': self.today + timedelta(days=offset_days + 12),
            'emergency_lead_days': lead_days,
        })

    def test_reason_is_mandatory(self):
        pr = self._pr(emergency_reason=False)
        with self.assertRaises(BeastProcError) as err, self.env.cr.savepoint():
            pr.action_request_emergency()
        self.assertIn('ATT-001', str(err.exception))

    def test_corporate_lead_time_gate(self):
        # inside the (default 7-day) lead window → eligible
        pr = self._pr()
        pr.action_request_emergency()
        self.assertTrue(pr.business_continuity)
        self.assertTrue(pr.emergency_initiated)
        self.assertTrue(pr.emergency_hop_deadline)  # 24h HoP clock set
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id),
            ('action_code', '=', 'PR-EMERGENCY-INIT')]))
        # a comfortable need-by leaves time for the normal cycle → refused
        late = self._pr(need_date=self.today + timedelta(days=60))
        with self.assertRaises(BeastProcError) as err, self.env.cr.savepoint():
            late.action_request_emergency()
        self.assertIn('THR-001', str(err.exception))

    def test_event_window_gate(self):
        event = self._event(lead_days=10, offset_days=5)
        # need-by inside [preprod-10d .. loadout end] → eligible
        pr = self._pr(context_type='event', event_id=event.id,
                      need_date=self.today + timedelta(days=3))
        pr.action_request_emergency()
        self.assertTrue(pr.emergency_initiated)
        # need-by after load-out → not an event emergency
        outside = self._pr(context_type='event', event_id=event.id,
                           need_date=self.today + timedelta(days=40))
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            outside.action_request_emergency()

    def test_event_without_dates_blocks(self):
        bare = self.env['beast.event'].create({'name': 'Bare Event'})
        pr = self._pr(context_type='event', event_id=bare.id)
        with self.assertRaises(BeastProcError) as err, self.env.cr.savepoint():
            pr.action_request_emergency()
        self.assertIn('THR-001', str(err.exception))

    def test_request_opens_draft_epa_and_hop_task(self):
        if 'beast.fasttrack' not in self.env:
            self.skipTest('beast_proc_fasttrack not installed')
        pr = self._pr()
        pr.action_request_emergency()
        epa = self.env['beast.fasttrack'].sudo().search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id)])
        self.assertEqual(len(epa), 1)
        self.assertEqual(epa.state, 'draft')
        self.assertIn('Incumbent vendor', epa.justification)
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id),
            ('name', 'like', 'Emergency request%')])
        self.assertTrue(task)
        self.assertEqual(task.deadline, pr.emergency_hop_deadline)

    def test_double_request_blocked(self):
        pr = self._pr()
        pr.action_request_emergency()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            pr.action_request_emergency()

    def test_requester_may_request(self):
        # ANY requester may ask (decision 2026-07-23) — HoP still approves
        pr = self._pr(requester_id=self.requester.id)
        pr.with_user(self.requester).action_request_emergency()
        self.assertTrue(pr.emergency_initiated)

    def test_terminal_state_blocks_request_server_side(self):
        """Hardening (external review 2026-07-23): the button's visibility
        rule is UX — the STATE gate lives on the server, so an RPC call on
        an awarded/terminal PR is refused too."""
        for state in ('awarded', 'closed', 'cancelled'):
            pr = self._pr()
            # state is the engine's alone — use its sanctioned context
            pr.sudo().with_context(beast_workflow_engine=True).write(
                {'state': state})
            with self.assertRaises(BeastProcError), self.env.cr.savepoint():
                pr.action_request_emergency()

    def test_late_hop_decision_is_a_guardian_flagged_breach(self):
        """Policy §8.3: a written HoP decision AFTER the 24h deadline is not
        blocked (a decision beats none) but is audited as a breach."""
        if 'beast.fasttrack' not in self.env:
            self.skipTest('beast_proc_fasttrack not installed')
        ref = self.env.ref
        head = self.env['res.users'].create({
            'name': 'EMG Head', 'login': 'beast_emg_head',
            'email': 'beast_emg_head@beast.test',
            'groups_id': [(6, 0, [
                ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id,
                ref('beast_proc_core.group_role_head_procurement').id])]})
        pr = self._pr()
        pr.action_request_emergency()
        epa = self.env['beast.fasttrack'].sudo().search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id)])
        # decision arrives after the 24h window
        pr.sudo().write({'emergency_hop_deadline':
                         fields.Datetime.now() - timedelta(hours=1)})
        epa.sudo().write({'state': 'pending_approval'})
        epa.with_user(head).action_approve()
        self.assertEqual(epa.state, 'active')
        breach = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.fasttrack'),
            ('res_id', '=', epa.id),
            ('action_code', '=', 'FT-APPROVE-LATE')])
        self.assertTrue(breach)
        self.assertTrue(breach.guardian_flag)
