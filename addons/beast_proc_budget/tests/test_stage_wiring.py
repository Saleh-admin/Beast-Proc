# -*- coding: utf-8 -*-
"""Flow 9.3 wiring: the budget_check stage cannot complete without a cleared
reservation (all-or-nothing, both modes → same gate)."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetStageWiring(TransactionCase):

    def setUp(self):
        super().setUp()
        # pin the config this class is written for (external = Day-1
        # default, no evidence mandate); beast_test persists other values
        # and the param ormcache survives sibling-test rollbacks
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.mode', 'external')
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.external_evidence_required', 'False')
        self.workflow = self.env['beast.workflow.definition'].create({
            'code': 'TEST.BUDWIRE', 'name': 'Budget Wire Flow', 'model_name': 'res.partner',
            'entry_state': 'draft', 'exit_state': 'closed',
            'stage_ids': [
                (0, 0, {'sequence': 1, 'code': 'budget_check', 'name': 'Budget Check',
                        'protected': True}),
                (0, 0, {'sequence': 2, 'code': 'approved', 'name': 'Approved'}),
            ],
        })
        self.record = self.env['res.partner'].create({'name': 'Budget Wire Target'})

    def test_advance_blocked_without_clearance(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.BUDWIRE')
        self.assertEqual(instance.current_stage_id.code, 'budget_check')
        with self.assertRaises(BeastProcError) as cm:
            instance.advance(reason='try to skip funding')
        self.assertEqual(cm.exception.beast_code, 'BUD-001')
        self.assertEqual(instance.current_stage_id.code, 'budget_check')  # unmoved

    def test_advance_passes_with_external_clearance(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.BUDWIRE')
        # external mode is the Day-1 default (D10)
        self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='ERP-REF-77', attestation='Confirmed against FY26 budget')
        instance.advance(reason='funded')
        self.assertEqual(instance.current_stage_id.code, 'approved')

    def test_released_reservation_does_not_satisfy_gate(self):
        instance = self.env['beast.workflow.instance'].start(self.record, 'TEST.BUDWIRE')
        reservation = self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='ERP-REF-78', attestation='Confirmed')
        reservation.action_release()
        with self.assertRaises(BeastProcError):
            instance.advance(reason='funding was released')

    # ------------------------------------------------------------------
    # FP&A is actively notified when budget_check opens with NO budget
    # ------------------------------------------------------------------
    def _fpa_user(self, login='fpa_wire_notify'):
        return self.env['res.users'].create({
            'name': 'FPA Wire Reviewer', 'login': login,
            'email': '%s@beast.test' % login,
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_budget_approver').id])]})

    def _activities_for(self, record, user):
        model_id = self.env['ir.model']._get_id(record._name)
        return self.env['mail.activity'].sudo().search([
            ('res_model_id', '=', model_id),
            ('res_id', '=', record.id),
            ('user_id', '=', user.id)])

    def test_no_budget_entry_notifies_fpa(self):
        fpa = self._fpa_user()
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.BUDWIRE')
        # to-do activity lands on the FP&A member
        acts = self._activities_for(self.record, fpa)
        self.assertTrue(any('Clear budget' in (a.summary or '')
                            for a in acts))
        # audited
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.record._name),
            ('res_id', '=', self.record.id),
            ('action_code', '=', 'BUD-FPA-NOTIFIED')])
        self.assertTrue(audit)
        # journey rail: the current Budget Check node names the pending party
        event = self.env['beast.timeline.event'].sudo().search([
            ('instance_id', '=', instance.id),
            ('stage_code', '=', 'budget_check'),
            ('status', '=', 'current')], order='id desc', limit=1)
        self.assertIn('Waiting on FP&A', event.note or '')

    def test_no_fpa_notification_when_budget_already_cleared(self):
        fpa = self._fpa_user('fpa_wire_precleared')
        self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='ERP-REF-79', attestation='Confirmed')
        self.env['beast.workflow.instance'].start(
            self.record, 'TEST.BUDWIRE')
        self.assertFalse(self._activities_for(self.record, fpa))
        self.assertFalse(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', self.record._name),
            ('res_id', '=', self.record.id),
            ('action_code', '=', 'BUD-FPA-NOTIFIED')]))

    def test_clearing_closes_fpa_activities(self):
        fpa = self._fpa_user('fpa_wire_activity')
        self.env['beast.workflow.instance'].start(
            self.record, 'TEST.BUDWIRE')
        self.assertTrue(any('Clear budget' in (a.summary or '')
                            for a in self._activities_for(self.record, fpa)))
        # the real action happens → the to-dos close themselves
        self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='ERP-REF-81', attestation='Confirmed')
        self.assertFalse(any('Clear budget' in (a.summary or '')
                             for a in self._activities_for(self.record,
                                                           fpa)))

    def test_sod08_submitter_cannot_clear_own_budget(self):
        """Batch 2.1: the user who submitted the record never clears its
        budget (SOD-08, audit-based engine)."""
        # uid 1 is always superuser in Odoo 14 (sanctioned system path) —
        # exercise the control as REAL users
        submitter = self._fpa_user('fpa_sod08_submitter')
        self.env['beast.audit.event'].log(
            self.record._name, self.record.id, 'PR-SUBMIT',
            user_id=submitter.id)
        with self.assertRaises(BeastProcError) as cm:
            self.env['beast.budget.reservation'].with_user(
                submitter).clear_for(
                self.record, 1000.0,
                external_reference='SOD-REF', attestation='self-clear')
        self.assertIn('SOD-08', str(cm.exception))
        # a DIFFERENT user clears normally
        fpa = self._fpa_user('fpa_sod08')
        reservation = self.env['beast.budget.reservation'].with_user(
            fpa).clear_for(
            self.record, 1000.0,
            external_reference='SOD-REF-2', attestation='independent clear')
        self.assertEqual(reservation.state, 'cleared')

    def test_expired_reservation_blocks_the_gate(self):
        """Batch 2.1: sourcing/advance cannot proceed on an expired
        reservation — re-clear first (Ticket 9.4 blocking control)."""
        instance = self.env['beast.workflow.instance'].start(
            self.record, 'TEST.BUDWIRE')
        reservation = self.env['beast.budget.reservation'].clear_for(
            self.record, 5000.0,
            external_reference='EXP-REF', attestation='Confirmed')
        reservation.write({'expiry_date': fields.Date.context_today(
            self.env.user) - timedelta(days=1)})
        with self.assertRaises(BeastProcError) as cm:
            instance.advance(reason='expired budget')
        self.assertIn('EXPIRED', str(cm.exception))

    def test_mode_rule_overrides_global_param(self):
        """Batch 2.2: per-entity mode rule beats the global param."""
        Reservation = self.env['beast.budget.reservation']
        self.assertEqual(
            Reservation._resolve_mode(self.record, self.env.company),
            'external')   # global default
        rule = self.env['beast.budget.mode.rule'].create({
            'company_id': self.env.company.id, 'mode': 'internal'})
        self.assertEqual(
            Reservation._resolve_mode(self.record, self.env.company),
            'internal')
        rule.active = False
        self.assertEqual(
            Reservation._resolve_mode(self.record, self.env.company),
            'external')

    def test_external_indicative_balance(self):
        """Batch 2.2: external reservations carry an indicative
        before/after balance from prior active confirmations."""
        icp = self.env['ir.config_parameter'].sudo()
        icp.set_param('beast_budget.external_indicative_budget', '100000')
        try:
            r1 = self.env['beast.budget.reservation'].clear_for(
                self.record, 5000.0,
                external_reference='BAL-1', attestation='first')
            self.assertEqual(r1.before_balance, 100000.0)
            self.assertEqual(r1.after_balance, 95000.0)
            other = self.env['res.partner'].create({'name': 'Balance Two'})
            r2 = self.env['beast.budget.reservation'].clear_for(
                other, 10000.0,
                external_reference='BAL-2', attestation='second')
            self.assertEqual(r2.before_balance, 95000.0)
            self.assertEqual(r2.after_balance, 85000.0)
        finally:
            icp.set_param('beast_budget.external_indicative_budget', '0')

    def test_pending_external_confirmation_notifies_approver(self):
        fpa = self._fpa_user('fpa_wire_mandate')
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_budget.external_evidence_required', 'True')
        evidence = self.env['ir.attachment'].create({
            'name': 'budget-evidence.pdf',
            'datas': b'ZXZpZGVuY2U=',
        })
        try:
            reservation = self.env['beast.budget.reservation'].clear_for(
                self.record, 5000.0,
                external_reference='ERP-REF-80',
                attestation='Confirmed with evidence',
                evidence_attachment_id=evidence.id)
            self.assertEqual(reservation.state, 'draft')
            acts = self._activities_for(self.record, fpa)
            self.assertTrue(any('Approve external budget confirmation'
                                in (a.summary or '') for a in acts))
        finally:
            self.env['ir.config_parameter'].sudo().set_param(
                'beast_budget.external_evidence_required', 'False')
