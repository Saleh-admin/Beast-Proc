# -*- coding: utf-8 -*-
"""Event model + EPA recommendation + Emergency Recovery Review
(procurement-automation batch 6, ticket reqs 8-10)."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestEventEpaErr(TransactionCase):

    def setUp(self):
        super().setUp()
        self.icp = self.env['ir.config_parameter'].sudo()
        self.guardian = self.env['res.users'].create({
            'name': 'ERR Guardian', 'login': 'err_guardian',
            'email': 'err_guardian@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref('beast_proc_core.group_role_guardian').id])]})
        self.rule = self.env['beast.guardian.rule'].create({
            'name': 'ERR Oversight',
            'guardian_user_ids': [(6, 0, [self.guardian.id])]})

    # ---- Event lifecycle (req 8) -------------------------------------
    def test_event_lifecycle_and_ref_sync(self):
        aa = self.env['account.analytic.account'].create(
            {'name': 'Soundstorm 2027', 'code': 'EVT-SS27'})
        event = self.env['beast.event'].create({
            'name': 'Soundstorm 2027', 'analytic_account_id': aa.id,
            'event_ref': 'EVT-SS27'})
        self.assertTrue(event.code.startswith('EVT/'))
        event.action_activate()
        self.assertEqual(event.state, 'active')
        pr = self.env['beast.proc.request'].create({'event_id': event.id})
        self.assertEqual(pr.event_ref, 'EVT-SS27')  # synced from the event
        event.action_close()
        self.assertEqual(event.state, 'closed')

    # ---- EPA recommendation (req 9) ----------------------------------
    def test_epa_recommendation_rules(self):
        self.icp.set_param('beast_fasttrack.epa_lead_days', '7')
        Ft = self.env['beast.fasttrack']
        today = fields.Date.context_today(self.env.user)
        urgent = self.env['beast.proc.request'].create(
            {'need_date': today + timedelta(days=3)})
        res = Ft.recommend_for(urgent)
        self.assertTrue(res['recommended'])
        self.assertIn('emergency lead window', res['basis'])

        cont = self.env['beast.proc.request'].create(
            {'need_date': today + timedelta(days=200),
             'business_continuity': True})
        self.assertTrue(Ft.recommend_for(cont)['recommended'])

        normal = self.env['beast.proc.request'].create(
            {'need_date': today + timedelta(days=200)})
        self.assertFalse(Ft.recommend_for(normal)['recommended'])
        # surfaced on the PR
        self.assertTrue(urgent.epa_recommended)
        self.assertFalse(normal.epa_recommended)

    # ---- ERR on event closure + close gate (req 10) ------------------
    def _active_epa_on(self, pr):
        ft = self.env['beast.fasttrack'].create({
            'model_name': 'beast.proc.request', 'res_id': pr.id,
            'justification': 'Emergency stage collapse.',
            'declaration': True,
            'guardian_rule_id': self.rule.id,
            'target_stage_code': 'awarded',
            'expiry_datetime': fields.Datetime.now() + timedelta(days=1)})
        ft.sudo().write({'state': 'active'})  # scaffold: not under test here
        return ft

    def test_err_raised_on_event_close_and_gates_ft_closure(self):
        event = self.env['beast.event'].create({'name': 'ERR Event'})
        event.action_activate()
        pr = self.env['beast.proc.request'].create({'event_id': event.id})
        ft = self._active_epa_on(pr)
        # closing the event with an active EPA raises the ERR automatically
        event.action_close()
        err = self.env['beast.err'].search([('event_id', '=', event.id)])
        self.assertEqual(len(err), 1)
        self.assertEqual(err.state, 'open')
        self.assertIn(ft, err.fasttrack_ids)
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.event'), ('res_id', '=', event.id),
            ('action_code', '=', 'ERR-OPEN')]))
        # the EPA cannot fully close while the ERR is open
        ft.sudo().action_start_post_use_review()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            ft.with_user(self.guardian).action_close_review(
                outcome='tried too early')
        # the ERR now auto-seeds a fillable root-cause record per EPA and
        # cannot close until each is explained (Batch F)
        self.assertEqual(len(err.reason_line_ids), 1)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            err.with_user(self.guardian).action_close_review(
                outcome='Recovery reviewed; controls restored.')
        err.reason_line_ids.sudo().write(
            {'why_it_happened': 'Late scope change by the BU; documented.'})
        # close the ERR, then the EPA post-use review can close
        err.with_user(self.guardian).action_close_review(
            outcome='Recovery reviewed; controls restored.')
        self.assertEqual(err.state, 'closed')
        ft.with_user(self.guardian).action_close_review(
            outcome='Post-use review complete.')
        self.assertEqual(ft.state, 'closed')

    def test_event_close_without_epa_raises_no_err(self):
        event = self.env['beast.event'].create({'name': 'Quiet Event'})
        event.action_activate()
        self.env['beast.proc.request'].create({'event_id': event.id})
        event.action_close()
        self.assertFalse(self.env['beast.err'].search(
            [('event_id', '=', event.id)]))
