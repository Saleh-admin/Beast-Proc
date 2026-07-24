# -*- coding: utf-8 -*-
"""R3.2b — the call-off drives the SAME PO lifecycle: readiness passes
through the framework agreement, the draft PO carries CONTRACTED
prices, and issuance authority/budget consumption are unchanged
(MSA spec §4; R3 exit: valid MSA item auto-executes to draft PO)."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCalloffPo(TransactionCase):

    def setUp(self):
        super().setUp()
        Item = self.env['beast.catalogue.item'].sudo()
        self.item = Item.create({'name': 'R32b Crew Shift'})
        partner = self.env['res.partner'].create(
            {'name': 'R32b Vendor', 'vat': '300000000000003'})
        self.vendor = self.env['beast.vendor.profile'].sudo().create(
            {'partner_id': partner.id})
        self.vendor.sudo().write({'qualification_status': 'qualified'})
        today = fields.Date.context_today(self.env['res.users'])
        self.coverage = self.env['beast.framework.coverage'].create({
            'name': 'R32b MSA',
            'vendor_profile_id': self.vendor.id,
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
                'price_estimate': 999.0,
                'catalogue_item_id': self.item.id})]})
        case = self.env['beast.sourcing.case'].create_for_pr(self.pr)
        case.write({'selected_route': 'framework_calloff'})
        self.calloff = case._execute_framework_calloff()
        # a cleared budget reservation (the BUDGET readiness row)
        version = self.env['beast.budget.version'].create(
            {'code': 'R32B', 'name': 'R32b FY'})
        line = self.env['beast.budget.line'].create({
            'version_id': version.id, 'name': 'R32b line',
            'amount': 100000.0})
        self.reservation = self.env['beast.budget.reservation'].sudo()\
            .create({
                'model_name': self.pr._name, 'res_id': self.pr.id,
                'budget_line_id': line.id, 'amount': 1000.0,
                'kind': 'official', 'state': 'cleared'})

    def test_confirm_opens_the_control_and_po_carries_contract_prices(self):
        self.calloff.action_confirm()
        control = self.calloff.po_control_ids
        self.assertEqual(len(control), 1)
        self.assertEqual(control.pr_id, self.pr)
        self.assertEqual(control.vendor_profile_id, self.vendor)
        control.action_run_readiness()
        failing = control.readiness_check_ids.filtered(
            lambda i: i.state != 'pass')
        self.assertFalse(
            failing, 'failing rows: %s' % [(i.code, i.note)
                                           for i in failing])
        self.assertEqual(control.state, 'ready')
        # the GATE row passed through the FRAMEWORK, no signed one-off
        gate = control.readiness_check_ids.filtered(
            lambda i: i.code == 'GATE')
        self.assertIn('framework agreement', gate.note.lower())
        control.action_create_po()
        po = control.purchase_order_id
        self.assertTrue(po)
        self.assertEqual(po.partner_id, self.vendor.partner_id)
        # CONTRACTED price, never the 999 estimate
        self.assertEqual(po.order_line.price_unit, 100.0)
        self.assertEqual(po.order_line.product_qty, 10.0)
        self.assertEqual(po.amount_untaxed, 1000.0)
        self.assertEqual(self.calloff.state, 'po_created')
        self.assertEqual(self.reservation.state, 'consumed')
        # PRICE alignment baseline is the contracted commitment
        self.assertEqual(control._po_alignment_baseline(), 1000.0)

    def test_anchor_is_exactly_one(self):
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.env['beast.po.control'].create({})

    def test_inactive_framework_fails_the_gate(self):
        self.calloff.action_confirm()
        control = self.calloff.po_control_ids
        self.coverage.sudo().write({'state': 'expired'})
        control.action_run_readiness()
        gate = control.readiness_check_ids.filtered(
            lambda i: i.code == 'GATE')
        self.assertEqual(gate.state, 'fail')
        self.assertEqual(control.state, 'draft')
