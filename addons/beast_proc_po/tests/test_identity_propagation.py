# -*- coding: utf-8 -*-
"""Financial-identity propagation (corrective handoff §3.5 / §9.2 — B4).

The GL no longer stops at the PR: the PO line carries the APPROVED
effective GL (beast_gl_account_id) alongside the analytic levels, the
consolidation key uses it, and accounting preparation reconciles the
bill line against it (config beast_mof.bill_gl_mode)."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestIdentityPropagation(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.Param = env['ir.config_parameter'].sudo()
        expense = env.ref('account.data_account_type_expenses').id
        self.gl = env['account.account'].create({
            'code': 'PROP62', 'name': 'Propagation GL',
            'user_type_id': expense, 'company_id': env.company.id})
        self.pool = env['beast.spend.pool'].create({
            'code': 'PROP-DOM', 'name': 'Propagation Domain',
            'level': 'domain', 'default_gl_account_id': self.gl.id})
        self.pr = env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [(0, 0, {
                'name': 'propagated line', 'quantity': 1.0,
                'price_estimate': 100.0,
                'spend_pool_id': self.pool.id})]})
        self.pr_line = self.pr.line_ids

    def test_pol_vals_carry_effective_gl_and_key(self):
        """§3.5: the write-through carries the EFFECTIVE GL (the line's
        stored GL is empty — the L1 domain supplies it), and the
        consolidation key includes it so different identities can never
        merge into one PO line."""
        Control = self.env['beast.po.control']
        self.assertFalse(self.pr_line.gl_account_id)
        vals = Control._pol_dims_from_pr_line(self.pr_line, {})
        self.assertEqual(vals.get('beast_gl_account_id'), self.gl.id)
        key = Control._pol_signature_key(self.pool, self.pr_line)
        self.assertEqual(key[1], self.gl.id)

    def _pol(self, mode):
        self.Param.set_param('beast_mof.bill_gl_mode', mode)
        vendor = self.env['res.partner'].create({'name': 'Prop Vendor'})
        product = self.env['product.product'].create(
            {'name': 'Prop Product', 'purchase_method': 'purchase'})
        po = self.env['purchase.order'].create({
            'partner_id': vendor.id,
            'order_line': [(0, 0, {
                'name': 'prop line', 'product_id': product.id,
                'product_qty': 1, 'price_unit': 100,
                'product_uom': product.uom_po_id.id,
                'date_planned': fields.Datetime.now(),
            })],
        })
        pol = po.order_line
        pol.write({'beast_gl_account_id': self.gl.id})
        return pol

    def test_bill_prep_aligns_to_approved_gl(self):
        pol = self._pol('enforce')
        vals = pol._prepare_account_move_line()
        self.assertEqual(vals['account_id'], self.gl.id)
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'purchase.order'),
            ('res_id', '=', pol.order_id.id),
            ('action_code', '=', 'FD-BILL-GL-ALIGN')])
        self.assertTrue(audit)

    def test_bill_prep_flag_mode_keeps_account(self):
        pol = self._pol('flag')
        vals = pol._prepare_account_move_line()
        self.assertNotEqual(vals.get('account_id'), self.gl.id)
        audit = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'purchase.order'),
            ('res_id', '=', pol.order_id.id),
            ('action_code', '=', 'FD-BILL-GL-DEVIATION')])
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)

    def test_bill_prep_off_mode_untouched(self):
        pol = self._pol('off')
        vals = pol._prepare_account_move_line()
        self.assertNotEqual(vals.get('account_id'), self.gl.id)
        self.assertFalse(self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'purchase.order'),
            ('res_id', '=', pol.order_id.id),
            ('action_code', 'in',
             ('FD-BILL-GL-ALIGN', 'FD-BILL-GL-DEVIATION'))]))