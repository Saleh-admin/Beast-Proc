# -*- coding: utf-8 -*-
"""Flows 9.14 / 9.15 / 9.17 — Delivery, GRN, NCR, invoice visibility,
closure.

FIXTURE NOTE. The PO-control backdrop reuses the contract-suite fixture
pattern: the upstream award chain is built minimally by direct creates
(field-filtered where the models are owned by parallel phases), the
control is then driven to a sanctioned state directly —
``purchase_order_id`` stays False for most tests, so every invoice read
exercises its None-guards. The invoice rule itself is unit-tested with
light stand-in move objects (creating posted account.move rows is
deliberately deferred to Part D integration testing).
"""
from collections import namedtuple

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

FakeMove = namedtuple('FakeMove', 'state payment_state')


@tagged('post_install', '-at_install', 'beast_proc')
class TestDelivery(TransactionCase):

    # ------------------------------------------------------------------
    # Fixture
    # ------------------------------------------------------------------
    def setUp(self):
        super().setUp()
        env = self.env

        partner = env['res.partner'].create({'name': 'DEL Vendor Logistics Co'})
        self.profile = env['beast.vendor.profile'].create(
            {'partner_id': partner.id})
        self.profile.write({'qualification_status': 'qualified'})

        self.pr = env['beast.proc.request'].create({})
        case = env['beast.sourcing.case'].create({'pr_id': self.pr.id})
        self.tender = env['beast.tender.event'].create({
            'name': 'DEL Test Tender', 'sourcing_case_id': case.id})
        self.invitation = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': self.profile.id})
        committee = self._filtered_create('beast.committee', {
            'name': 'DEL Test Committee', 'tender_id': self.tender.id})
        evaluation = self._filtered_create('beast.evaluation', {
            'name': 'DEL Test Evaluation',
            'tender_id': self.tender.id,
            'committee_id': committee.id,
            'qualified_invitation_ids': [(6, 0, self.invitation.ids)],
        })
        self.award = env['beast.award'].create({
            'tender_id': self.tender.id,
            'evaluation_id': evaluation.id,
        })
        self.award_line = env['beast.award.line'].create({
            'award_id': self.award.id,
            'invitation_id': self.invitation.id,
            'allocation_pct': 100.0,
            'amount': 250000.0,
        })
        # minimal PO control, driven to a sanctioned state directly
        # (purchase_order_id deliberately False — None-guards under test)
        self.control = env['beast.po.control'].create({
            'award_id': self.award.id,
            'award_line_id': self.award_line.id,
        })
        self.control.write({'state': 'acknowledged'})

        # role users (roles seeded in core — never named users)
        group_user = env.ref('base.group_user')
        beast_user = env.ref('beast_proc_core.group_beast_user')
        receiver_grp = env.ref('beast_proc_core.group_role_goods_receiver')
        buyer_grp = env.ref('beast_proc_core.group_role_buyer')
        self.receiver = env['res.users'].create({
            'name': 'GRN Receiver', 'login': 'del_receiver', 'email': 'del_receiver@beast.test',
            'groups_id': [(6, 0, [group_user.id, beast_user.id,
                                  receiver_grp.id])]})
        self.certifier = env['res.users'].create({
            'name': 'GRN Certifier', 'login': 'del_certifier', 'email': 'del_certifier@beast.test',
            'groups_id': [(6, 0, [group_user.id, beast_user.id,
                                  receiver_grp.id])]})
        self.buyer = env['res.users'].create({
            'name': 'DEL Buyer', 'login': 'del_buyer', 'email': 'del_buyer@beast.test',
            'groups_id': [(6, 0, [group_user.id, beast_user.id,
                                  buyer_grp.id])]})
        closeout_grp = env.ref(
            'beast_proc_core.group_role_closeout_approver')
        self.closeout = env['res.users'].create({
            'name': 'DEL Closeout', 'login': 'del_closeout',
            'email': 'del_closeout@beast.test',
            'groups_id': [(6, 0, [group_user.id, beast_user.id,
                                  closeout_grp.id])]})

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

    def _receipt(self, lines, user=None, **extra):
        vals = dict({
            'po_control_id': self.control.id,
            'line_ids': [(0, 0, line) for line in lines],
        }, **extra)
        Receipt = self.env['beast.receipt']
        if user:
            Receipt = Receipt.with_user(user)
        return Receipt.create(vals)

    def _evidence_document(self, record, name='Evidence'):
        attachment = self.env['ir.attachment'].create({
            'name': '%s.txt' % name,
            'datas': b'ZG9j',
            'res_model': record._name,
            'res_id': record.id,
        })
        return record.beast_attach_document(attachment, doc_type='evidence')

    # ------------------------------------------------------------------
    # Receipt — quantity and reason controls
    # ------------------------------------------------------------------
    def test_receipt_over_quantity_thr001(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 100.0,
              'qty_received': 120.0, 'qty_accepted': 120.0}],
            user=self.receiver)
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        self.assertIn('quantity exceeds permitted', str(ctx.exception))

    def test_receipt_rejected_without_reason_att001(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 100.0,
              'qty_received': 10.0, 'qty_accepted': 5.0,
              'qty_rejected': 5.0}],
            user=self.receiver)
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')

    def test_receipt_split_must_reconcile(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 100.0,
              'qty_received': 10.0, 'qty_accepted': 5.0,
              'qty_rejected': 2.0, 'rejection_reason': 'damaged'}],
            user=self.receiver)
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')

    def test_receipt_submit_requires_receiver_role(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 10.0,
              'qty_received': 10.0, 'qty_accepted': 10.0}])
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.buyer).action_submit_receipt()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')

    # ------------------------------------------------------------------
    # Receipt — SoD receiver ≠ certifier
    # ------------------------------------------------------------------
    def test_sod_receiver_cannot_certify(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 10.0,
              'qty_received': 10.0, 'qty_accepted': 10.0}],
            user=self.receiver)
        receipt.with_user(self.receiver).action_submit_receipt()
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.receiver).action_certify()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        # a different authorized user certifies fine
        receipt.with_user(self.certifier).action_certify()
        self.assertEqual(receipt.certified_by_id, self.certifier)
        self.assertTrue(self._audits(receipt, 'REC-CERTIFY'))

    # ------------------------------------------------------------------
    # Receipt — capex asset-reference mandate (merge plan 2.5)
    # ------------------------------------------------------------------
    def test_capex_receipt_requires_asset_refs(self):
        asset_gl = self.env['account.account'].create({
            'name': 'Fixed Assets — DEL test', 'code': 'DELFA1',
            'user_type_id': self.env.ref(
                'account.data_account_type_fixed_assets').id})
        self.env['beast.proc.request.line'].create({
            'request_id': self.pr.id, 'name': 'Rack server',
            'quantity': 2.0, 'price_estimate': 30000.0,
            'gl_account_id': asset_gl.id,
            'asset_class': 'IT Equipment',
            'asset_useful_life_months': 48})
        receipt = self._receipt(
            [{'po_line_ref': 'Rack server', 'qty_ordered': 2.0,
              'qty_received': 2.0, 'qty_accepted': 2.0}],
            user=self.receiver)
        receipt.with_user(self.receiver).action_submit_receipt()
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.certifier).action_certify()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('asset reference', str(ctx.exception))
        receipt.line_ids.write({'asset_ref': 'FA-2026-0042'})
        receipt.with_user(self.certifier).action_certify()
        self.assertEqual(receipt.certified_by_id, self.certifier)

    # ------------------------------------------------------------------
    # Receipt — partial then complete (Ticket 80/100 scenario)
    # ------------------------------------------------------------------
    def test_partial_then_complete_flow(self):
        first = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 100.0,
              'qty_received': 80.0, 'qty_accepted': 75.0,
              'qty_rejected': 5.0,
              'rejection_reason': '5 units damaged — photos attached'}],
            user=self.receiver)
        first.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(first.state, 'partial')
        self.assertTrue(self._audits(first, 'REC-SUBMIT'))

        # remaining open = 100 - 75 accepted → 25; receiving 30 blocks
        excess = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 100.0,
              'qty_received': 30.0, 'qty_accepted': 30.0}],
            user=self.receiver)
        with self.assertRaises(BeastProcError) as ctx:
            excess.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')

        second = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 100.0,
              'qty_received': 25.0, 'qty_accepted': 25.0}],
            user=self.receiver)
        second.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(second.state, 'accepted')

    def test_conditional_acceptance(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Line A', 'qty_ordered': 10.0,
              'qty_received': 10.0, 'qty_accepted': 10.0}],
            user=self.receiver, with_reservation=True)
        receipt.with_user(self.receiver).action_submit_receipt()
        self.assertEqual(receipt.state, 'conditional')

    # ------------------------------------------------------------------
    # Service entry — completion certificate (flow 9.14 AC)
    # ------------------------------------------------------------------
    def test_service_entry_generates_certificate(self):
        receipt = self._receipt(
            [{'po_line_ref': 'Stage rigging services', 'qty_ordered': 1.0,
              'qty_received': 1.0, 'qty_accepted': 1.0}],
            user=self.receiver, receipt_type='service')
        receipt.with_user(self.receiver).action_submit_receipt()
        # certify without the note → ATT-001
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.certifier).action_certify()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        receipt.service_completion_note = 'All rigging delivered and struck.'
        receipt.with_user(self.certifier).action_certify()
        coc = self.env['beast.document'].search([
            ('res_model', '=', 'beast.receipt'),
            ('res_id', '=', receipt.id),
            ('doc_type', '=', 'report')])
        self.assertEqual(len(coc), 1)
        self.assertIn('Service Completion Certificate', coc.name)

    # ------------------------------------------------------------------
    # Milestones — plan activation, receipt outcome propagation
    # ------------------------------------------------------------------
    def test_plan_activation_creates_tasks_and_milestone_updates(self):
        plan = self.env['beast.delivery.plan'].create({
            'po_control_id': self.control.id,
            'line_ids': [(0, 0, {
                'name': 'Main stage delivery',
                'kind': 'delivery',
                'due_date': fields.Date.today(),
                'inspection_required': True,
                'critical': True,
            })],
        })
        plan.action_activate()
        self.assertEqual(plan.state, 'active')
        self.assertTrue(self._audits(plan, 'EXEC-PLAN'))
        tasks = self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.delivery.plan'),
            ('res_id', '=', plan.id)])
        self.assertEqual(len(tasks), 1)
        milestone = plan.line_ids

        receipt = self._receipt(
            [{'po_line_ref': 'Main stage', 'qty_ordered': 1.0,
              'qty_received': 1.0, 'qty_accepted': 1.0}],
            user=self.receiver, milestone_id=milestone.id)
        receipt.with_user(self.receiver).action_submit_receipt()
        # inspection required on the milestone → evidence mandatory
        with self.assertRaises(BeastProcError) as ctx:
            receipt.with_user(self.certifier).action_certify()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        receipt.evidence_document_id = self._evidence_document(receipt).id
        receipt.with_user(self.certifier).action_certify()
        self.assertEqual(milestone.state, 'accepted')
        self.assertEqual(plan.state, 'completed')

    def test_critical_milestone_blocks_deliveries_complete(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_delivery.require_closure_scorecard', 'False')
        plan = self.env['beast.delivery.plan'].create({
            'po_control_id': self.control.id,
            'line_ids': [(0, 0, {'name': 'Critical rig', 'critical': True})],
        })
        closure = self.env['beast.procurement.closure'].create({
            'po_control_id': self.control.id})
        self.assertFalse(closure.deliveries_complete)
        closure.action_evaluate()
        self.assertEqual(closure.state, 'blocked')
        self.assertIn('milestones accepted', closure.blocker_note)
        # accepting the milestone unblocks
        plan.line_ids.write({'state': 'accepted'})
        closure.action_evaluate()
        self.assertEqual(closure.state, 'ready')

    # ------------------------------------------------------------------
    # NCR — lifecycle, guardian, evidence, scorecard trigger
    # ------------------------------------------------------------------
    def _ncr(self, severity='minor', **extra):
        return self.env['beast.nonconformance'].create(dict({
            'po_control_id': self.control.id,
            'severity': severity,
            'description': 'Units damaged in transit',
        }, **extra))

    def test_critical_ncr_audits_guardian_flag(self):
        ncr = self._ncr(severity='critical')
        events = self._audits(ncr, 'NCR-OPEN')
        self.assertEqual(len(events), 1)
        self.assertTrue(events.guardian_flag)

    def test_minor_ncr_no_guardian_flag(self):
        ncr = self._ncr(severity='minor')
        self.assertFalse(self._audits(ncr, 'NCR-OPEN').guardian_flag)

    def test_ncr_lifecycle_transitions_audited(self):
        ncr = self._ncr()
        ncr.action_vendor_respond('Replacement units shipped.')
        self.assertEqual(ncr.state, 'vendor_responded')
        ncr.action_start_correction()
        self.assertEqual(ncr.state, 'correction_in_progress')
        ncr.action_ready_reinspection()
        self.assertEqual(ncr.state, 'ready_reinspection')
        ncr.action_accept()
        self.assertEqual(ncr.state, 'accepted')
        for code in ('NCR-OPEN', 'NCR-RESPOND', 'NCR-CORRECTION',
                     'NCR-REINSPECT', 'NCR-ACCEPT'):
            self.assertTrue(self._audits(ncr, code),
                            'missing audit %s' % code)

    def test_ncr_escalate_guardian_flagged(self):
        ncr = self._ncr()
        ncr.action_escalate('Vendor unresponsive for 10 working days')
        self.assertEqual(ncr.state, 'escalated')
        self.assertTrue(self._audits(ncr, 'NCR-ESCALATE').guardian_flag)

    def test_ncr_close_requires_evidence(self):
        ncr = self._ncr()
        ncr.action_vendor_respond('Fixed.')
        ncr.action_start_correction()
        ncr.action_ready_reinspection()
        ncr.action_accept()
        with self.assertRaises(BeastProcError) as ctx:
            ncr.action_close()
        self.assertEqual(ctx.exception.beast_code, 'ATT-001')
        self.assertIn('closure evidence mandatory', str(ctx.exception))
        ncr.closure_evidence_document_id = self._evidence_document(ncr).id
        ncr.action_close()
        self.assertEqual(ncr.state, 'closed')
        self.assertTrue(self._audits(ncr, 'NCR-CLOSE'))

    def test_ncr_close_wrong_state_blocked(self):
        ncr = self._ncr()
        ncr.closure_evidence_document_id = self._evidence_document(ncr).id
        with self.assertRaises(BeastProcError) as ctx:
            ncr.action_close()
        self.assertEqual(ctx.exception.beast_code, 'APR-001')

    def test_serious_ncr_close_spawns_scorecard_and_task(self):
        ncr = self._ncr(severity='major')
        ncr.action_vendor_respond('Rework done.')
        ncr.action_start_correction()
        ncr.action_ready_reinspection()
        ncr.action_accept()
        ncr.closure_evidence_document_id = self._evidence_document(ncr).id
        ncr.action_close()
        scorecard = self.env['beast.vendor.scorecard'].search([
            ('vendor_profile_id', '=', self.profile.id),
            ('trigger', '=', 'serious_ncr')])
        self.assertEqual(len(scorecard), 1)
        self.assertEqual(scorecard.state, 'draft')
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.vendor.scorecard'),
            ('res_id', '=', scorecard.id)])
        self.assertEqual(len(task), 1)
        self.assertEqual(
            task.role_group_id,
            self.env.ref(
                'beast_proc_core.group_role_vendor_performance_owner'))

    # ------------------------------------------------------------------
    # Closure — blockers, pack, reservation release, control close
    # ------------------------------------------------------------------
    def test_open_ncr_blocks_closure_then_unblocks(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_delivery.require_closure_scorecard', 'False')
        ncr = self._ncr()
        closure = self.env['beast.procurement.closure'].create({
            'po_control_id': self.control.id})
        closure.action_evaluate()
        self.assertEqual(closure.state, 'blocked')
        self.assertIn('non-conformance', closure.blocker_note)
        self.assertTrue(self._audits(closure, 'CLOSE-EVALUATE'))
        # closing while blocked → THR-001 'closure blockers open'
        with self.assertRaises(BeastProcError) as ctx:
            closure.action_close()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        self.assertIn('closure blockers open', str(ctx.exception))
        # resolve the NCR → unblocked
        ncr.action_vendor_respond('Fixed.')
        ncr.action_start_correction()
        ncr.action_ready_reinspection()
        ncr.action_accept()
        ncr.closure_evidence_document_id = self._evidence_document(ncr).id
        ncr.action_close()
        closure.action_evaluate()
        self.assertEqual(closure.state, 'ready')

    def test_close_generates_pack_releases_reservation_closes_control(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_delivery.require_closure_scorecard', 'False')
        reservation = self.env['beast.budget.reservation'].create({
            'model_name': self.pr._name,
            'res_id': self.pr.id,
            'amount': 250000.0,
        })
        reservation.write({'state': 'cleared'})
        closure = self.env['beast.procurement.closure'].create({
            'po_control_id': self.control.id})
        closure.action_evaluate()
        self.assertEqual(closure.state, 'ready')
        # merge plan 5.5: the closure is the CLOSEOUT APPROVER's decision
        with self.assertRaises(BeastProcError) as ctx:
            closure.with_user(self.buyer).action_close()
        self.assertIn('CLOSEOUT', str(ctx.exception))
        closure.with_user(self.closeout).action_close()
        self.assertEqual(closure.state, 'closed')
        self.assertFalse(closure.active)        # archived on close
        self.assertTrue(closure.archived_at)
        self.assertTrue(self._audits(closure, 'CLOSE-FINAL'))
        # frozen confidential pack
        pack = self.env['beast.document'].search([
            ('res_model', '=', 'beast.procurement.closure'),
            ('res_id', '=', closure.id),
            ('doc_type', '=', 'report')])
        self.assertEqual(len(pack), 1)
        self.assertTrue(pack.stage_locked)
        self.assertEqual(pack.confidentiality, 'confidential')
        # reservation released, control closed
        self.assertEqual(reservation.state, 'released')
        self.assertEqual(self.control.state, 'closed')

    def test_performance_soft_check_configurable(self):
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_delivery.require_closure_scorecard', 'True')
        closure = self.env['beast.procurement.closure'].create({
            'po_control_id': self.control.id})
        self.assertFalse(closure.performance_done)
        scorecard = self.env['beast.vendor.scorecard'].sudo().create({
            'vendor_profile_id': self.profile.id,
            'trigger': 'po_closure'})
        scorecard.write({'state': 'approved'})
        closure.invalidate_cache()
        self.assertTrue(closure.performance_done)

    # ------------------------------------------------------------------
    # Invoice rule — unit-tested with stand-in moves (Part D carries the
    # posted-account.move integration test; see module docstring)
    # ------------------------------------------------------------------
    def test_invoice_rule_pass(self):
        Closure = self.env['beast.procurement.closure']
        # 'any' passes with or without invoices
        self.assertTrue(Closure._invoice_rule_pass([], 'any'))
        self.assertTrue(Closure._invoice_rule_pass(
            [FakeMove('draft', 'not_paid')], 'any'))
        # default rule: none OR all posted+paid/in_payment
        rule = 'fully_invoiced_or_none'
        self.assertTrue(Closure._invoice_rule_pass([], rule))
        self.assertTrue(Closure._invoice_rule_pass(
            [FakeMove('posted', 'paid'), FakeMove('posted', 'in_payment')],
            rule))
        self.assertFalse(Closure._invoice_rule_pass(
            [FakeMove('posted', 'not_paid')], rule))
        self.assertFalse(Closure._invoice_rule_pass(
            [FakeMove('draft', 'not_paid')], rule))
        # cancelled invoices are resolved — never block
        self.assertTrue(Closure._invoice_rule_pass(
            [FakeMove('cancel', 'not_paid')], rule))
        # paid_only: strictly paid, and invoices must exist
        self.assertFalse(Closure._invoice_rule_pass([], 'paid_only'))
        self.assertFalse(Closure._invoice_rule_pass(
            [FakeMove('posted', 'in_payment')], 'paid_only'))
        self.assertTrue(Closure._invoice_rule_pass(
            [FakeMove('posted', 'paid')], 'paid_only'))

    def test_closure_invoice_ok_no_po_none_guard(self):
        """No purchase order on the control → 'no invoice' → rule passes
        under the default rule (None-guards under test)."""
        self.env['ir.config_parameter'].sudo().set_param(
            'beast_delivery.require_closure_scorecard', 'False')
        closure = self.env['beast.procurement.closure'].create({
            'po_control_id': self.control.id})
        self.assertTrue(closure.invoice_ok)

    # ------------------------------------------------------------------
    # Invoice-status panel (read-only, D3)
    # ------------------------------------------------------------------
    def test_invoice_status_refresh_audited(self):
        self.assertIn('no invoice', self.control.invoice_status_summary)
        self.control.action_refresh_invoice_status()
        self.assertTrue(self.control.last_status_refresh)
        self.assertTrue(self._audits(self.control, 'ODOO-STATUS-READ'))

    # ------------------------------------------------------------------
    # Aging
    # ------------------------------------------------------------------
    def test_aging_view_action(self):
        action = self.env['beast.procurement.closure'].action_open_aging_view()
        self.assertEqual(action['res_model'], 'beast.po.control')
        self.assertIn(('state', 'not in', ('closed', 'cancelled')),
                      action['domain'])
