# -*- coding: utf-8 -*-
"""Track E1b — cost lines (Sheet-2 structure) + per-vendor true-cost totals.

Overall Cost = Qty × Duration × Unit; direct lines → Total Quoted, operational
lines → Total Operational, and Anticipated True Cost = quoted + operational.
The cost sheet is BID CONTENT: submission obeys the bid lifecycle
(acknowledged invitation, open window, deadline) and freezes after it.
"""
from datetime import timedelta

from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCostLine(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        pr = env['beast.proc.request'].sudo().create({'context_type': 'corporate'})
        case = env['beast.sourcing.case'].sudo().create({'pr_id': pr.id})
        self.tender = env['beast.tender.event'].sudo().create({
            'name': 'CL Tender', 'sourcing_case_id': case.id})
        partner = env['res.partner'].sudo().create({'name': 'CL Vendor'})
        profile = env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        profile.sudo().write({'qualification_status': 'qualified'})
        self.invitation = env['beast.vendor.invitation'].sudo().create({
            'tender_id': self.tender.id, 'vendor_profile_id': profile.id})
        # the sanctioned bid lifecycle: deadline set while draft (the freeze
        # guard), window open, invitation acknowledged
        self.tender.sudo().write({
            'submission_deadline':
                fields.Datetime.now() + timedelta(days=2)})
        self.tender.sudo().write({'state': 'released'})
        self.invitation.sudo().write({'state': 'acknowledged'})

    def test_overall_cost_formula(self):
        line = self.env['beast.cost.line'].sudo().create({
            'invitation_id': self.invitation.id, 'line_kind': 'direct',
            'name': 'Male Cleaners', 'qty_needed': 3.0,
            'duration_days': 10.0, 'unit_cost': 100.0})
        self.assertAlmostEqual(line.overall_cost, 3000.0, places=2)

    def test_true_cost_totals(self):
        Line = self.env['beast.cost.line'].sudo()
        Line.create({
            'invitation_id': self.invitation.id, 'line_kind': 'direct',
            'name': 'Male Cleaners', 'qty_needed': 3.0,
            'duration_days': 10.0, 'unit_cost': 100.0})           # 3000 quoted
        Line.create({
            'invitation_id': self.invitation.id, 'line_kind': 'direct',
            'name': 'Supervisor', 'qty_needed': 1.0,
            'duration_days': 10.0, 'unit_cost': 200.0})           # 2000 quoted
        Line.create({
            'invitation_id': self.invitation.id, 'line_kind': 'operational',
            'ops_category': 'accommodation', 'name': 'Hotel Room',
            'qty_needed': 2.0, 'duration_days': 5.0,
            'unit_cost': 850.0})                                  # 8500 operational
        inv = self.invitation
        inv.invalidate_cache()
        self.assertAlmostEqual(inv.total_quoted_cost, 5000.0, places=2)
        self.assertAlmostEqual(inv.total_operational_cost, 8500.0, places=2)
        self.assertAlmostEqual(inv.anticipated_true_cost, 13500.0, places=2)

    def test_ops_catalog_rate_variable(self):
        rate = self.env['beast.ops.cost.catalog.line'].sudo().create({
            'name': 'Flight (RT) - Region 3 (MENA, Sth Asia)',
            'ops_category': 'travel', 'unit_cost': 3376.0})
        self.assertEqual(rate.ops_category, 'travel')
        self.assertAlmostEqual(rate.unit_cost, 3376.0, places=2)

    def test_submit_cost_sheet_ingests_lines_and_answers(self):
        """Track E3: the vendor cost-sheet submission stores question answers
        and (re)builds the DIRECT priced lines; re-submitting replaces them."""
        inv = self.invitation
        inv.submit_cost_sheet(
            answers={'1': 'Riyadh, KSA'},
            cost_lines=[
                {'name': 'Manager', 'qty_needed': 1.0,
                 'duration_days': 10.0, 'unit_cost': 500.0},   # 5000
                {'name': 'Male Cleaner', 'qty_needed': 4.0,
                 'duration_days': 10.0, 'unit_cost': 100.0},   # 4000
            ])
        inv.invalidate_cache()
        direct = inv.cost_line_ids.filtered(lambda l: l.line_kind == 'direct')
        self.assertEqual(len(direct), 2)
        self.assertAlmostEqual(inv.total_quoted_cost, 9000.0, places=2)
        self.assertIn('Riyadh', inv.question_answers_json or '')
        # re-submitting replaces the prior direct lines
        inv.submit_cost_sheet(cost_lines=[
            {'name': 'Manager', 'qty_needed': 1.0,
             'duration_days': 10.0, 'unit_cost': 500.0}])
        inv.invalidate_cache()
        self.assertEqual(len(inv.cost_line_ids.filtered(
            lambda l: l.line_kind == 'direct')), 1)
        self.assertAlmostEqual(inv.total_quoted_cost, 5000.0, places=2)

    # ------------------------------------------------------------------
    # Bid-lifecycle gates (hardening, external review 2026-07-23): the
    # cost sheet feeds the C1 price criterion — it must be impossible to
    # rewrite it outside the submission window.
    # ------------------------------------------------------------------
    def _lines(self):
        return [{'name': 'Manager', 'qty_needed': 1.0,
                 'duration_days': 10.0, 'unit_cost': 500.0}]

    def test_costsheet_blocked_after_deadline(self):
        self.tender.sudo().with_context(beast_addendum_change=True).write({
            'submission_deadline':
                fields.Datetime.now() - timedelta(minutes=5)})
        with self.assertRaises(BeastProcError) as err, self.env.cr.savepoint():
            self.invitation.submit_cost_sheet(cost_lines=self._lines())
        self.assertIn('TND-001', str(err.exception))

    def test_costsheet_frozen_once_submissions_close(self):
        self.tender.sudo().write({'state': 'submission_closed'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.submit_cost_sheet(cost_lines=self._lines())
        self.tender.sudo().write({'state': 'evaluation'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.submit_cost_sheet(cost_lines=self._lines())

    def test_costsheet_requires_acknowledged_invitation(self):
        self.invitation.sudo().write({'state': 'invited'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.submit_cost_sheet(cost_lines=self._lines())
        self.invitation.sudo().write({'state': 'declined'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.invitation.submit_cost_sheet(cost_lines=self._lines())

    def test_lines_frozen_at_model_boundary_after_close(self):
        """Direct CRUD (any backend writer) freezes with the window — the
        submit-method gate alone is not the control (hardening, external
        review 2026-07-23)."""
        self.invitation.submit_cost_sheet(cost_lines=self._lines())
        line = self.invitation.cost_line_ids[0]
        self.tender.sudo().write({'state': 'submission_closed'})
        Line = self.env['beast.cost.line'].sudo()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            Line.create({'invitation_id': self.invitation.id,
                         'line_kind': 'direct', 'name': 'Injected',
                         'qty_needed': 1, 'duration_days': 1,
                         'unit_cost': 1.0})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            line.sudo().write({'unit_cost': 1.0})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            line.sudo().unlink()
        # the governed correction path: authority + reason → audited pass
        line.sudo().with_context(
            beast_cost_line_override_reason='Unit-cost typo, HoP-approved'
        ).write({'unit_cost': 450.0})
        self.assertTrue(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.vendor.invitation'),
            ('res_id', '=', self.invitation.id),
            ('action_code', '=', 'COSTSHEET-OVERRIDE')]))

    def test_fingerprint_reconciles_content(self):
        """The ceremony stamp equals the live fingerprint until the content
        changes — the ranking-side tamper reconciliation input."""
        self.invitation.submit_cost_sheet(cost_lines=self._lines())
        inv = self.invitation.sudo()
        stamp = inv._cost_sheet_fingerprint()
        inv.write({'cost_sheet_hash': stamp})
        self.assertEqual(inv._cost_sheet_fingerprint(), inv.cost_sheet_hash)
        self.tender.sudo().write({'state': 'submission_closed'})
        inv.cost_line_ids[0].with_context(
            beast_cost_line_override_reason='test mutation'
        ).write({'unit_cost': 999.0})
        self.assertNotEqual(inv._cost_sheet_fingerprint(),
                            inv.cost_sheet_hash)
