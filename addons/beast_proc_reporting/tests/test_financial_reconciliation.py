# -*- coding: utf-8 -*-
"""R8 — the grand reconciliation: request = allocations = executable =
PO, end-to-end over the full call-off chain (master plan R8 exit)."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestFinancialReconciliation(TransactionCase):

    def setUp(self):
        super().setUp()
        # the merged confirm guard: only Procurement issues POs; the
        # legacy PO approval is decommission-flagged (R-003 shim)
        self.env.user.sudo().write({'groups_id': [(4, self.env.ref(
            'beast_proc_core.group_role_po_issuer').id)]})
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_po.disable_legacy_approval', 'True')
        Item = self.env['beast.catalogue.item'].sudo()
        self.item = Item.create({'name': 'R8 Crew Shift'})
        partner = self.env['res.partner'].create(
            {'name': 'R8 Vendor', 'vat': '300000000000088'})
        vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id,
             'qualification_status': 'qualified'})
        today = fields.Date.context_today(self.env['res.users'])
        self.coverage = self.env['beast.framework.coverage'].create({
            'name': 'R8 MSA', 'vendor_profile_id': vendor.id,
            'date_from': fields.Date.subtract(today, days=5),
            'date_to': fields.Date.add(today, days=60),
            'ceiling_amount': 50000.0,
            'item_line_ids': [(0, 0, {
                'catalogue_item_id': self.item.id,
                'unit_price': 100.0})]})
        self.coverage.action_activate()
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'need_date': fields.Date.add(today, days=14),
            'line_ids': [(0, 0, {
                'name': 'crew shifts', 'quantity': 10.0,
                'price_estimate': 100.0,
                'catalogue_item_id': self.item.id})]})
        version = self.env['beast.budget.version'].create(
            {'code': 'R8FY', 'name': 'R8 FY'})
        self.bline = self.env['beast.budget.line'].create({
            'version_id': version.id, 'name': 'R8 line',
            'amount': 100000.0})

    def test_full_chain_reconciles_and_gates(self):
        # 1. fund the request through the R1 ledger
        allocation = self.env['beast.budget.allocation'].create({
            'request_id': self.pr.id,
            'request_line_id': self.pr.line_ids.id,
            'budget_version_id': self.bline.version_id.id,
            'budget_line_id': self.bline.id, 'amount': 1000.0})
        allocation.action_reserve()
        # the allocation's reserve created THE cleared reservation —
        # it serves the readiness row and the validation engine alike
        result = self.pr.financial_reconciliation()
        self.assertTrue(result['reconciled'], result['differences'])
        self.assertEqual(result['allocated'], 1000.0)

        # 2. source through the call-off, generate + count the PO
        case = self.env['beast.sourcing.case'].create_for_pr(self.pr)
        case.write({'selected_route': 'framework_calloff'})
        calloff = case._execute_framework_calloff()
        calloff.action_confirm()
        control = calloff.po_control_ids
        control.action_run_readiness()
        self.assertEqual(control.state, 'ready')
        control.action_create_po()
        control.action_issue()      # committed = issued, never drafts
        result = self.pr.financial_reconciliation()
        self.assertTrue(result['reconciled'], result['differences'])
        self.assertEqual(result['executable'], 1000.0)
        self.assertEqual(result['po_committed'], 1000.0)
        # the closure-side gate records the clean trail
        self.pr.action_assert_reconciled()
        audit = self.env['beast.audit.event'].search(
            [('model_name', '=', self.pr._name),
             ('res_id', '=', self.pr.id),
             ('action_code', '=', 'PR-FIN-RECONCILED')], limit=1)
        self.assertTrue(audit)

    def test_named_differences_block_the_gate(self):
        # an allocation that does not cover the request total
        allocation = self.env['beast.budget.allocation'].create({
            'request_id': self.pr.id,
            'request_line_id': self.pr.line_ids.id,
            'budget_version_id': self.bline.version_id.id,
            'budget_line_id': self.bline.id, 'amount': 400.0})
        allocation.action_reserve()
        result = self.pr.financial_reconciliation()
        self.assertFalse(result['reconciled'])
        self.assertIn('differ from the request total',
                      result['differences'][0])
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.pr.action_assert_reconciled()
