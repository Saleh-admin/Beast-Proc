# -*- coding: utf-8 -*-
"""Budget Validation Engine tests — structured results, policy-driven
severities/tolerances, Odoo budget location + availability math, and the
engine-managed reservation lifecycle, reused across checkpoints."""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestBudgetValidation(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.Engine = env['beast.budget.validation']
        self.Reservation = env['beast.budget.reservation']
        self.today = fields.Date.context_today(env['res.users'].browse(env.uid))
        self.aa = env['account.analytic.account'].create(
            {'name': 'BVE Cost Center', 'code': 'BVE-CC'})
        self.expense_acc = env['account.account'].search(
            [('user_type_id.internal_group', '=', 'expense')], limit=1)
        self.asset_acc = env['account.account'].search(
            [('user_type_id.internal_group', '=', 'asset')], limit=1)

    def _pr(self, amount=50000.0, gl=None, extra_line=None):
        lines = [(0, 0, {
            'name': 'BVE line', 'quantity': 1.0,
            'uom_id': self.env.ref('uom.product_uom_unit').id,
            'price_estimate': amount,
            'gl_account_id': (gl or self.expense_acc).id,
            'analytic_account_ids_level_1': self.aa.id,
        })]
        if extra_line:
            lines.append((0, 0, extra_line))
        return self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'BVE-BU',
            'need_date': self.today + timedelta(days=30),
            'line_ids': lines,
        })

    def _clear(self, pr):
        return self.Reservation.clear_for(
            pr, pr.amount_total, external_reference='BVE-%d' % pr.id,
            attestation='BVE test attestation')

    def _odoo_budget(self, planned=-100000.0):
        budget = self.env['crossovered.budget'].create({
            'name': 'BVE Budget',
            'date_from': self.today.replace(month=1, day=1),
            'date_to': self.today.replace(month=12, day=31),
            'crossovered_budget_line': [(0, 0, {
                'analytic_account_id': self.aa.id,
                'date_from': self.today.replace(month=1, day=1),
                'date_to': self.today.replace(month=12, day=31),
                'planned_amount': planned,
            })],
        })
        budget.action_budget_confirm()
        return budget

    def _check(self, result, code):
        return next(c for c in result['checks'] if c['code'] == code)

    # ------------------------------------------------------------------
    def test_structured_result_and_missing_reservation_fails(self):
        pr = self._pr()
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertEqual(result['status'], 'fail')
        self.assertEqual(result['checkpoint'], 'pr')
        self.assertIn('BVE-RESERVATION_STATUS', result['reason_codes'])
        self.assertEqual(self._check(result, 'reservation_status')['status'],
                         'fail')
        self.assertEqual(result['context']['org_unit'], 'BVE-BU')
        self.assertTrue(result['context']['dimensions'])
        # persisted, procurement-friendly
        self.assertEqual(pr.budget_validation_status, 'fail')
        self.assertIn('Reservation', pr.budget_validation_summary)
        with self.assertRaises(BeastProcError) as cm:
            self.Engine.assert_valid(pr, checkpoint='pr')
        self.assertIn('BVE-RESERVATION_STATUS', str(cm.exception))

    def test_pass_with_cleared_reservation(self):
        pr = self._pr()
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertNotIn(result['status'], ('fail', 'rebudget'))
        self.assertEqual(self._check(result, 'reservation_status')['status'],
                         'pass')
        self.assertEqual(self._check(result, 'duplicate_reservation')['status'],
                         'pass')
        # assert_valid does not raise on pass/warning
        self.Engine.assert_valid(pr, checkpoint='pr')

    def test_duplicate_reservations_fail(self):
        pr = self._pr()
        for _i in range(2):
            self.Reservation.create({
                'model_name': pr._name, 'res_id': pr.id,
                'amount': pr.amount_total, 'state': 'cleared',
                'kind': 'provisional'})
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertEqual(self._check(result, 'duplicate_reservation')['status'],
                         'fail')
        self.assertIn('BVE-DUPLICATE_RESERVATION', result['reason_codes'])

    def test_odoo_budget_location_and_availability_tolerance(self):
        self._odoo_budget(planned=-100000.0)
        pr = self._pr(amount=50000.0)
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        self.assertEqual(self._check(result, 'odoo_budget_line')['status'],
                         'pass')
        avail = self._check(result, 'availability')
        self.assertEqual(avail['status'], 'pass')
        self.assertIn('planned 100000.00', avail['message'])

        # overshoot within the 10% tolerance → WARNING, not blocking
        pr2 = self._pr(amount=105000.0)
        self._clear(pr2)
        result2 = self.Engine.validate(pr2, checkpoint='pr')
        self.assertEqual(self._check(result2, 'availability')['status'],
                         'warning')
        self.Engine.assert_valid(pr2, checkpoint='pr')  # does not raise

        # tighten policy: 1% tolerance, severity Rebudget → BLOCKS
        self.env.ref('beast_proc_budget.policy_availability').write(
            {'tolerance_pct': 1.0, 'severity': 'rebudget'})
        result3 = self.Engine.validate(pr2, checkpoint='pr')
        self.assertEqual(self._check(result3, 'availability')['status'],
                         'rebudget')
        self.assertEqual(result3['status'], 'rebudget')
        with self.assertRaises(BeastProcError) as cm:
            self.Engine.assert_valid(pr2, checkpoint='pr')
        self.assertIn('REBUDGET', str(cm.exception))

    def test_period_check_flags_out_of_window_need_date(self):
        self._odoo_budget()
        version = self.env['beast.budget.version'].create({
            'code': 'BVE-FY', 'name': 'BVE FY',
            'fiscal_year': str(self.today.year)})
        version.action_activate()
        pr = self._pr()
        pr.write({'need_date': self.today + timedelta(days=800)})
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        # the need date's fiscal year disagrees with the active version
        period = self._check(result, 'period_fiscal')
        self.assertEqual(period['status'], 'warning')
        self.assertIn('FY', period['message'])
        # and no Odoo budget line covers that date
        located = self._check(result, 'odoo_budget_line')
        self.assertNotEqual(located['status'], 'pass')

    def test_capex_opex_classification(self):
        if not self.asset_acc:
            self.skipTest('no asset account in the chart')
        pr = self._pr(gl=self.expense_acc, extra_line={
            'name': 'BVE capex line', 'quantity': 1.0,
            'uom_id': self.env.ref('uom.product_uom_unit').id,
            'price_estimate': 1000.0,
            'gl_account_id': self.asset_acc.id,
            'analytic_account_ids_level_1': self.aa.id,
        })
        self._clear(pr)
        result = self.Engine.validate(pr, checkpoint='pr')
        capex = self._check(result, 'capex_opex')
        self.assertEqual(capex['status'], 'info')   # mixed → policy severity
        self.assertIn('Mixed CAPEX', capex['message'])
        self.assertTrue(result['context']['capex'])
        self.assertTrue(result['context']['opex'])

    def test_reservation_lifecycle_adjust_commit_release(self):
        pr = self._pr(amount=50000.0)
        reservation = self._clear(pr)
        # adjust after award (re-sized + audited)
        self.Engine.adjust_after_award(pr, 42000.0)
        self.assertEqual(reservation.amount, 42000.0)
        audit = self.env['beast.audit.event'].search([
            ('model_name', '=', pr._name), ('res_id', '=', pr.id),
            ('action_code', '=', 'BUD-ADJUST')])
        self.assertTrue(audit)
        # commit on PO confirmation
        self.Engine.commit_for_po(pr)
        self.assertEqual(reservation.state, 'consumed')
        # release on cancellation/closure
        self.Engine.release_for(pr, reason='test cancel')
        self.assertEqual(reservation.state, 'released')

    def test_same_engine_reused_at_award_and_po_checkpoints(self):
        pr = self._pr()
        self._clear(pr)
        for checkpoint in ('award', 'po'):
            result = self.Engine.assert_valid(pr, checkpoint=checkpoint)
            self.assertEqual(result['checkpoint'], checkpoint)
            self.assertNotIn(result['status'], ('fail', 'rebudget'))
        # and the blocking behavior is identical once the reservation dies
        self.Engine.release_for(pr)
        for checkpoint in ('award', 'po'):
            with self.assertRaises(BeastProcError):
                self.Engine.assert_valid(pr, checkpoint=checkpoint)
