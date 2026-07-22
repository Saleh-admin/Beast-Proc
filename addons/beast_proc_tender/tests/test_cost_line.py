# -*- coding: utf-8 -*-
"""Track E1b — cost lines (Sheet-2 structure) + per-vendor true-cost totals.

Overall Cost = Qty × Duration × Unit; direct lines → Total Quoted, operational
lines → Total Operational, and Anticipated True Cost = quoted + operational.
"""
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
