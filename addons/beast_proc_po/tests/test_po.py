# -*- coding: utf-8 -*-
"""Flow 9.13 — PO Readiness, Issuance & Acknowledgement (ZPO01) + the
flow 9.15 amendment slice.

FIXTURE NOTE (lean, documented). The upstream backdrop reuses the
contract-suite fixture pattern: tender/evaluation records are built
minimally by field-filtered direct creates (the heavy upstream lifecycles
are owned by their own phases' suites), and sanctioned direct state
writes stand in for the heavy lifecycle actions:

* the award is frozen to 'approved' through the model's own internal
  lock context (``beast_award_lock``) — the DoA approval cycle is
  Phase 8's suite;
* the budget reservation is created directly in state 'cleared' — the
  clearance API is Phase 4's suite.

D9 assertions are THE point of this suite: a BEAST PO confirm needs NO
approval — only readiness + the signed-contract gate + the Procurement
issuer role; the legacy ``purchase_approvals_flow`` requirement stays
byte-identical while ``beast_po.disable_legacy_approval`` is OFF and is
neutralized (for BEAST POs ONLY) by the pre-approved shim when ON.
"""
from datetime import timedelta

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

FLAG = 'beast_po.disable_legacy_approval'
TOLERANCE = 'beast_po.amendment_tolerance_pct'


@tagged('post_install', '-at_install', 'beast_proc')
class TestPoControl(TransactionCase):

    # ------------------------------------------------------------------
    # Fixture
    # ------------------------------------------------------------------
    def setUp(self):
        super().setUp()
        env = self.env
        ICP = env['ir.config_parameter'].sudo()
        ICP.set_param(FLAG, 'False')          # D9/R-003 default: OFF
        ICP.set_param(TOLERANCE, '10')

        # Legacy landscape requirement: department (purchase_approvals_flow
        # makes department_id required on every PO).
        self.department = env['hr.department'].create({'name': 'OU-PO-01'})

        # Qualified, unrestricted vendor
        partner = env['res.partner'].create(
            {'name': 'PO Vendor LLC', 'vat': 'SA300012345600003'})
        self.profile = env['beast.vendor.profile'].create(
            {'partner_id': partner.id})
        self.profile.write({'qualification_status': 'qualified'})

        # PR (draft — lines stay editable; no FD snapshot needed here)
        self.pr = env['beast.proc.request'].create({
            'org_unit_ref': 'OU-PO-01',
            'need_date': fields.Date.context_today(env.user),
            'line_ids': [(0, 0, {
                'name': 'Stage rigging service',
                'quantity': 1.0,
                'price_estimate': 100000.0,
            })],
        })
        self.pr_line = self.pr.line_ids

        # Tender / evaluation backdrop (field-filtered creates — §6
        # interface contract, same as the contract suite)
        case = env['beast.sourcing.case'].create({'pr_id': self.pr.id})
        self.tender = env['beast.tender.event'].create({
            'name': 'PO Test Tender', 'sourcing_case_id': case.id})
        self.invitation = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': self.profile.id})
        committee = self._filtered_create('beast.committee', {
            'name': 'PO Test Committee', 'tender_id': self.tender.id})
        self.evaluation = self._filtered_create('beast.evaluation', {
            'name': 'PO Test Evaluation',
            'tender_id': self.tender.id,
            'committee_id': committee.id,
            'qualified_invitation_ids': [(6, 0, self.invitation.ids)],
        })

        # Award + line, then frozen to approved (sanctioned fixture
        # shortcut through the award's own internal lock context)
        self.award = env['beast.award'].create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id,
        })
        self.award_line = env['beast.award.line'].create({
            'award_id': self.award.id,
            'invitation_id': self.invitation.id,
            'allocation_pct': 100.0,
            'amount': 100000.0,
        })
        self.award.with_context(beast_award_lock=True).write(
            {'state': 'approved'})

        # Contract index: assessed, small amount, no flags → NOT required
        # (the gate PASS path)
        self.index = env['beast.contract.index'].create({
            'award_id': self.award.id,
            'vendor_profile_id': self.profile.id,
        })
        self.index.assess_requirement()
        self.assertFalse(self.index.requires_formal_contract)

        # Cleared budget reservation (direct create — Phase 4 owns the
        # clearance API's own suite)
        self.reservation = env['beast.budget.reservation'].create({
            'model_name': self.pr._name,
            'res_id': self.pr.id,
            'amount': 100000.0,
            'kind': 'provisional',
            'state': 'cleared',
        })

        # The PO control under test
        self.control = env['beast.po.control'].create({
            'award_id': self.award.id,
            'award_line_id': self.award_line.id,
        })

        # Role users
        self.issuer = env['res.users'].create({
            'name': 'PO Issuer', 'login': 'po_test_issuer', 'email': 'po_test_issuer@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('purchase.group_purchase_manager').id,
                env.ref('beast_proc_core.group_beast_user').id,
                env.ref('beast_proc_core.group_role_po_issuer').id])],
        })
        self.buyer = env['res.users'].create({
            'name': 'PO Buyer', 'login': 'po_test_buyer', 'email': 'po_test_buyer@beast.test',
            'groups_id': [(6, 0, [
                env.ref('base.group_user').id,
                env.ref('purchase.group_purchase_manager').id,
                env.ref('beast_proc_core.group_beast_user').id,
                env.ref('beast_proc_core.group_role_buyer').id])],
        })

    def _filtered_create(self, model, vals):
        """Create honoring the §6 interface contract: only fields the
        (parallel-built) model actually declares are passed."""
        Model = self.env[model].sudo()
        return Model.create(
            {k: v for k, v in vals.items() if k in Model._fields})

    def _audits(self, record, action_code):
        return self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('action_code', '=', action_code)])

    def _item(self, code):
        return self.control.readiness_check_ids.filtered(
            lambda i: i.code == code)

    def _created_po(self):
        self.control.action_run_readiness()
        self.control.action_create_po()
        return self.control.purchase_order_id

    # ------------------------------------------------------------------
    # Policy §4.3.2 — PO content: VAT-inclusive totals + payment terms
    # ------------------------------------------------------------------
    def test_po_carries_configured_vat_and_payment_terms(self):
        vat = self.env['account.tax'].sudo().create({
            'name': 'VAT 15% (test)', 'amount': 15.0,
            'amount_type': 'percent', 'type_tax_use': 'purchase'})
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_po.vat_tax_ids', str(vat.id))
        term = self.env['account.payment.term'].sudo().create({
            'name': 'Net 30 (test)',
            'line_ids': [(0, 0, {'value': 'balance', 'days': 30})]})
        self.profile.partner_id.sudo().property_supplier_payment_term_id = term
        po = self._created_po()
        # VAT-exclusive vs VAT-inclusive now differ (the §4.3.2 gap closed)
        self.assertAlmostEqual(po.amount_untaxed, 100000.0, places=2)
        self.assertAlmostEqual(po.amount_tax, 15000.0, places=2)
        self.assertAlmostEqual(po.amount_total, 115000.0, places=2)
        self.assertEqual(po.payment_term_id, term)

    def test_po_untaxed_when_no_vat_configured(self):
        # config-first + backward compatible: no VAT config → totals equal
        po = self._created_po()
        self.assertAlmostEqual(po.amount_tax, 0.0, places=2)
        self.assertAlmostEqual(po.amount_total, po.amount_untaxed, places=2)

    # ------------------------------------------------------------------
    # Readiness checklist
    # ------------------------------------------------------------------
    def test_readiness_all_pass_ready(self):
        self.control.action_run_readiness()
        self.assertEqual(self.control.state, 'ready')
        # 10 base rows + the R9.2 SUBCONTRACT row (conscious update —
        # 'No subcontracting declared' passes on this fixture)
        self.assertEqual(len(self.control.readiness_check_ids), 11)
        self.assertTrue(all(i.state == 'pass'
                            for i in self.control.readiness_check_ids))
        self.assertTrue(self._audits(self.control, 'PO-READINESS'))

    def test_readiness_failing_gate(self):
        # flip the contract requirement ON (vendor requests a contract)
        # with no signed Juro contract → the gate must FAIL closed
        self.index.write({'vendor_request': True})
        self.index.assess_requirement()
        self.control.action_run_readiness()
        self.assertEqual(self.control.state, 'draft')
        gate = self._item('GATE')
        self.assertEqual(gate.state, 'fail')
        # the exact check_po_gate reason is stored on the item note
        self.assertIn('blocked until the required contract is signed',
                      gate.note)

    def test_readiness_missing_budget(self):
        self.reservation.action_release()
        self.control.action_run_readiness()
        self.assertEqual(self.control.state, 'draft')
        self.assertEqual(self._item('BUDGET').state, 'fail')
        self.assertEqual(self._item('AWARD').state, 'pass')

    def test_create_po_requires_ready(self):
        with self.assertRaises(BeastProcError):
            self.control.action_create_po()

    # ------------------------------------------------------------------
    # PO creation — dimension write-through, origin, reservation consume
    # ------------------------------------------------------------------
    def test_create_po_dimension_write_through(self):
        l1 = self.env['account.analytic.account'].create({'name': 'AA L1'})
        l9 = self.env['account.analytic.account'].create({'name': 'AA L9'})
        self.pr_line.write({
            'analytic_account_ids_level_1': l1.id,
            'analytic_account_ids_level_9': l9.id,
        })
        po = self._created_po()
        self.assertTrue(po)
        self.assertEqual(self.control.state, 'po_created')
        self.assertEqual(po.origin, self.pr.reference)
        self.assertEqual(po.partner_id, self.profile.partner_id)
        self.assertEqual(po.department_id, self.department)
        line = po.order_line
        self.assertEqual(len(line), 1)
        # Spec §5.5 propagation start: levels copied PR line → PO line
        self.assertEqual(line.analytic_account_ids_level_1, l1)
        self.assertEqual(line.analytic_account_ids_level_9, l9)
        # awarded-amount alignment (factor 1.0 here)
        self.assertAlmostEqual(line.price_unit, 100000.0, places=2)
        # budget reservation consumed at PO creation
        self.assertEqual(self.reservation.state, 'consumed')
        self.assertTrue(self._audits(self.control, 'PO-CREATED'))

    # ------------------------------------------------------------------
    # THE MERGED CONFIRM GUARD (D9)
    # ------------------------------------------------------------------
    def test_confirm_non_issuer_blocked(self):
        po = self._created_po()
        with self.assertRaises(BeastProcError) as caught:
            po.with_user(self.buyer).button_confirm()
        self.assertIn('only Procurement issues purchase orders',
                      str(caught.exception))
        self.assertIn('APR-001', str(caught.exception))

    def test_confirm_flag_off_legacy_error_intact(self):
        """Flag OFF (default): the guard passes but the LEGACY
        purchase_approvals_flow requirement still fires — proof the
        legacy path is byte-identical during the transition period."""
        po = self._created_po()
        with self.assertRaises(UserError) as caught:
            po.with_user(self.issuer).button_confirm()
        self.assertIn('until an approval request has been created',
                      str(caught.exception))
        # the guard itself DID pass (it runs before the legacy chain)
        self.assertTrue(self._audits(self.control, 'PO-CONFIRM-GUARD'))
        # and no shim was created while the flag is OFF
        self.assertFalse(po.approval_request_id)

    def test_confirm_flag_on_shim_and_success(self):
        self.env['ir.config_parameter'].sudo().set_param(FLAG, 'True')
        po = self._created_po()
        po.with_user(self.issuer).button_confirm()
        self.assertEqual(po.state, 'purchase')
        # the shim satisfied the legacy requirement without touching it
        shim = po.approval_request_id
        self.assertTrue(shim)
        self.assertEqual(shim.request_status, 'approved')
        self.assertEqual(shim.category_id.name,
                         'BEAST PR — Pre-Approved (Shim)')
        if 'beast_stage_code' in shim.category_id._fields:
            self.assertFalse(shim.category_id.beast_stage_code)
        self.assertTrue(self._audits(self.control, 'PO-LEGACY-SHIM'))
        self.assertTrue(self._audits(self.control, 'PO-CONFIRM-GUARD'))

    def test_flag_on_does_not_affect_non_beast_po(self):
        """A plain (non-BEAST) PO NEVER gets the shim: with the flag ON
        the legacy approval requirement still fires for it."""
        self.env['ir.config_parameter'].sudo().set_param(FLAG, 'True')
        product = self.env.ref('beast_proc_po.product_beast_po_item')
        plain = self.env['purchase.order'].create({
            'partner_id': self.profile.partner_id.id,
            'department_id': self.department.id,
            'order_line': [(0, 0, {
                'product_id': product.id,
                'name': 'Plain legacy line',
                'product_qty': 1.0,
                'product_uom': product.uom_po_id.id,
                'price_unit': 500.0,
                'date_planned': fields.Datetime.now(),
            })],
        })
        self.assertFalse(plain.beast_po_control_id)
        with self.assertRaises(UserError) as caught:
            plain.with_user(self.issuer).button_confirm()
        self.assertIn('until an approval request has been created',
                      str(caught.exception))
        self.assertFalse(plain.approval_request_id)

    def test_gate_rechecked_at_confirm(self):
        """The contract gate is re-run AT CONFIRM: flipping the index to
        required + unsigned AFTER readiness raises CTR-001."""
        self.env['ir.config_parameter'].sudo().set_param(FLAG, 'True')
        po = self._created_po()          # readiness passed, PO created
        self.index.write({'vendor_request': True})
        self.index.assess_requirement()  # now: required, no signed Juro
        with self.assertRaises(BeastProcError) as caught:
            po.with_user(self.issuer).button_confirm()
        self.assertIn('CTR-001', str(caught.exception))
        self.assertIn('blocked until the required contract is signed',
                      str(caught.exception))

    # ------------------------------------------------------------------
    # Issue + acknowledgement
    # ------------------------------------------------------------------
    def _issued_control(self):
        self.env['ir.config_parameter'].sudo().set_param(FLAG, 'True')
        self._created_po()
        self.control.with_user(self.issuer).action_issue()
        return self.control

    def test_issue_requires_issuer_role(self):
        self.env['ir.config_parameter'].sudo().set_param(FLAG, 'True')
        self._created_po()
        with self.assertRaises(BeastProcError):
            self.control.with_user(self.buyer).action_issue()

    def test_issue_and_acknowledge(self):
        control = self._issued_control()
        self.assertEqual(control.state, 'issued')
        self.assertEqual(control.purchase_order_id.state, 'purchase')
        self.assertTrue(self._audits(control, 'PO-ISSUED'))
        # model-level portal acknowledgement with the portal identity
        control.action_acknowledge(portal_identity='portal.vendor,4242')
        self.assertEqual(control.state, 'acknowledged')
        self.assertEqual(control.acknowledged_by_ref, 'portal.vendor,4242')
        self.assertTrue(control.acknowledged_at)
        ack = self._audits(control, 'PO-ACK')
        self.assertTrue(ack)
        self.assertEqual(ack.portal_identity, 'portal.vendor,4242')
        # idempotent
        control.action_acknowledge(portal_identity='portal.vendor,4242')
        self.assertEqual(len(self._audits(control, 'PO-ACK')), 1)

    def test_ack_decisions_and_completion_gate(self):
        """Merge plan 5.3: accept records the mobilization date; clarify/
        reject keep the PO issued and open a buyer task; the close waits
        for the business-owner completion confirmation."""
        control = self._issued_control()
        # clarify: note mandatory, state stays issued, buyer task opens
        with self.assertRaises(BeastProcError):
            control.action_ack_clarify(note='  ')
        control.action_ack_clarify(
            note='Which site is the delivery point?',
            portal_identity='portal.vendor,77')
        self.assertEqual(control.state, 'issued')
        self.assertEqual(control.ack_decision, 'clarify')
        self.assertTrue(self._audits(control, 'PO-ACK-CLARIFY'))
        self.assertTrue(self.env['beast.task'].sudo().search([
            ('model_name', '=', control._name),
            ('res_id', '=', control.id), ('status', '=', 'open')]))
        # accept: mobilization date recorded, PO acknowledged
        mob = fields.Date.context_today(control) + timedelta(days=14)
        control.action_ack_accept(
            portal_identity='portal.vendor,77', mobilization_date=mob)
        self.assertEqual(control.state, 'acknowledged')
        self.assertEqual(control.ack_decision, 'accept')
        self.assertEqual(control.mobilization_date, mob)
        # close refuses without the business-owner confirmation
        with self.assertRaises(BeastProcError) as ctx:
            control.action_close()
        self.assertIn('completion', str(ctx.exception).lower())
        control.action_confirm_completion()   # test env = admin → allowed
        self.assertTrue(control.completion_confirmed_by_id)
        self.assertTrue(self._audits(control, 'PO-COMPLETION-CONFIRM'))
        control.action_close()
        self.assertEqual(control.state, 'closed')

    def test_ack_reject_opens_buyer_task(self):
        control = self._issued_control()
        control.action_ack_reject(
            note='Prices differ from the agreed quote.',
            portal_identity='portal.vendor,78')
        self.assertEqual(control.state, 'issued')
        self.assertEqual(control.ack_decision, 'reject')
        self.assertTrue(self._audits(control, 'PO-ACK-REJECT'))

    def test_open_balances_persist_from_receipts(self):
        control = self._issued_control()
        if 'beast.receipt' not in self.env:
            return
        receipt = self.env['beast.receipt'].sudo().create({
            'po_control_id': control.id,
            'line_ids': [(0, 0, {
                'po_line_ref': 'Line A', 'qty_ordered': 10.0,
                'qty_received': 4.0, 'qty_accepted': 4.0})],
        })
        receipt.write({'certified_by_id': self.env.uid})
        control._update_open_balances()
        self.assertAlmostEqual(control.open_qty_balance, 6.0)
        self.assertGreater(control.open_value_balance, 0.0)

    # ------------------------------------------------------------------
    # Merge plan 5.4: change-control impact engine
    # ------------------------------------------------------------------
    def _change(self, classification, description='Scope shift on rigging.'):
        return self.env['beast.po.change'].create({
            'control_id': self.control.id,
            'classification': classification,
            'description': description,
        })

    def test_change_assessment_covers_six_domains(self):
        change = self._change('material')
        with self.assertRaises(BeastProcError):
            change.action_execute()   # execute needs a prior assessment
        change.action_assess()
        self.assertEqual(change.state, 'assessed')
        self.assertEqual(len(change.impact_ids), 6)
        self.assertEqual(
            set(change.impact_ids.mapped('domain')),
            {'budget', 'contract', 'award', 'sourcing', 'doa',
             'qualification'})
        self.assertTrue(change.impact_ids.filtered(
            lambda i: i.domain == 'doa').impacted)
        self.assertTrue(self._audits(self.control, 'PO-CHANGE-ASSESS'))

    def test_administrative_change_records_only(self):
        change = self._change('administrative',
                              'Contact person e-mail corrected.')
        change.action_assess()
        change.action_execute()
        self.assertEqual(change.state, 'executed')
        self.assertTrue(self._audits(self.control, 'PO-CHANGE-ADMIN'))
        self.assertEqual(self.pr.state, 'draft')   # nothing moved

    def test_fundamental_change_spawns_new_pr(self):
        change = self._change('fundamental',
                              'Second stage added to the scope.')
        change.action_assess()
        change.action_execute()
        self.assertTrue(change.spawned_pr_id)
        self.assertEqual(change.spawned_pr_id.state, 'draft')
        self.assertNotEqual(change.spawned_pr_id, self.pr)
        self.assertIn('FUNDAMENTAL', change.spawned_pr_id.description)
        audit = self._audits(self.control, 'PO-CHANGE-FUNDAMENTAL')
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)

    def test_cancellation_change_coordinates_teardown(self):
        control = self._issued_control()
        change = self._change('cancellation',
                              'Event cancelled by the business.')
        change.action_assess()
        change.action_execute()
        self.assertEqual(control.state, 'cancelled')
        self.assertEqual(self.reservation.state, 'released')
        self.assertTrue(self._audits(control, 'PO-CHANGE-BUDGET-RELEASE'))
        self.assertTrue(self._audits(control, 'PO-CHANGE-CANCEL'))

    def test_acknowledge_before_issue_blocked(self):
        with self.assertRaises(BeastProcError):
            self.control.action_acknowledge(
                portal_identity='portal.vendor,1')

    # ------------------------------------------------------------------
    # Flow 9.15 — amendment tolerance
    # ------------------------------------------------------------------
    def test_amendment_within_tolerance(self):
        control = self._issued_control()
        po = control.purchase_order_id
        po.order_line.write({'price_unit': 105000.0})   # +5% vs 100k award
        self.assertTrue(self._audits(control, 'PO-AMEND'))
        self.assertFalse(self._audits(control,
                                      'PO-AMEND-BEYOND-TOLERANCE'))

    def test_amendment_beyond_tolerance(self):
        control = self._issued_control()
        po = control.purchase_order_id
        po.order_line.write({'price_unit': 130000.0})   # +30% vs 100k award
        beyond = self._audits(control, 'PO-AMEND-BEYOND-TOLERANCE')
        self.assertTrue(beyond)
        self.assertTrue(beyond.guardian_flag)
        # NOT blocked (purchase_order_revision owns the mechanics)
        self.assertAlmostEqual(po.amount_total, 130000.0, places=2)
        # buyer worklist task pointing at the change-control gate
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', self.pr._name),
            ('res_id', '=', self.pr.id),
            ('name', 'like', 'Change control required for amendment%'),
        ])
        self.assertTrue(task)
        self.assertEqual(task.role_group_id,
                         self.env.ref('beast_proc_core.group_role_buyer'))
        # change-control OWNS the re-approval: detection auto-opens ONE
        # draft material change (repeat edits post on it, never duplicate)
        change = self.env['beast.po.change'].sudo().search([
            ('control_id', '=', control.id),
            ('classification', '=', 'material')])
        self.assertEqual(len(change), 1)
        self.assertEqual(change.state, 'draft')
        po.order_line.write({'price_unit': 140000.0})   # further drift
        change = self.env['beast.po.change'].sudo().search([
            ('control_id', '=', control.id),
            ('classification', '=', 'material')])
        self.assertEqual(len(change), 1)

    def test_revision_copy_stamps_control(self):
        control = self._issued_control()
        po = control.purchase_order_id
        revision = po.with_context(copy=True).copy()
        self.assertEqual(revision.beast_po_control_id, control)
        self.assertEqual(revision.parent_id, po)
        self.assertTrue(self._audits(control, 'PO-REVISION'))


@tagged('post_install', '-at_install', 'beast_proc')
class TestSpendPoolFallbackProduct(TransactionCase):
    """R1.1 — the hidden fallback product lives ONLY on the L1 domain;
    descendants inherit; readiness pairs it with the GL half."""

    def setUp(self):
        super().setUp()
        self.Pool = self.env['beast.spend.pool']
        self.product = self.env['product.product'].create({
            'name': 'R1 Fallback Service', 'type': 'service'})
        self.dom = self.Pool.create({
            'code': 'R1P-DOM', 'name': 'R1P Domain', 'level': 'domain',
            'fallback_product_id': self.product.id})
        self.sub = self.Pool.create({
            'code': 'R1P-CAT', 'name': 'R1P Category', 'level': 'category',
            'parent_id': self.dom.id})

    def test_descendants_inherit_the_fallback_product(self):
        self.assertEqual(self.sub.effective_fallback_product(), self.product)

    def test_fallback_settable_only_on_the_domain(self):
        from odoo.exceptions import ValidationError
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.sub.write({'fallback_product_id': self.product.id})

    def test_financial_control_readiness_pairs_both_anchors(self):
        # product alone is not ready — the GL half lives in catalogue
        # (installed in this test DB, so the getattr resolves the field)
        self.assertFalse(self.sub.financial_control_ready())
        gl = self.env['account.account'].create({
            'code': 'R1PGL1', 'name': 'R1P GL',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id})
        self.dom.write({'default_gl_account_id': gl.id})
        self.assertTrue(self.sub.financial_control_ready())


@tagged('post_install', '-at_install', 'beast_proc')
class TestPoFallbackProductResolution(TestPoControl):
    """R1.7 — a classified PR line's PO line carries its L1 domain's
    hidden fallback product; unclassified lines keep the seeded generic
    item (the documented pre-R1 deviation)."""

    def test_po_line_uses_the_domain_fallback_product(self):
        fallback = self.env['product.product'].create({
            'name': 'R17 Domain Fallback', 'type': 'service'})
        dom = self.env['beast.spend.pool'].create({
            'code': 'R17-DOM', 'name': 'R17 Domain', 'level': 'domain',
            'fallback_product_id': fallback.id})
        sub = self.env['beast.spend.pool'].create({
            'code': 'R17-CAT', 'name': 'R17 Category', 'level': 'category',
            'parent_id': dom.id})
        self.pr_line.write({'spend_pool_id': sub.id})
        po = self._created_po()
        self.assertEqual(po.order_line.product_id, fallback)

    def test_unclassified_line_keeps_the_generic_item(self):
        generic = self.env.ref('beast_proc_po.product_beast_po_item')
        self.assertFalse(self.pr_line.spend_pool_id)
        po = self._created_po()
        self.assertEqual(po.order_line.product_id, generic)
