# -*- coding: utf-8 -*-
"""Flow 9.12 — Contract Coverage, Juro Workflow & Signature Gate (ZCTR01).

FIXTURE NOTE. The award backdrop reuses the award-suite fixture pattern:
tender/evaluation records are built minimally by direct creates (the heavy
upstream lifecycles are owned by their own phases' suites), and the
evaluation-side models are consumed strictly through the §6 interface
contract (field-filtered creates). The Juro side NEVER touches the existing
``wt_juro_contract_webhook`` module: ``juro.contract`` rows are created
directly (as the webhook would) and the ADDITIVE inherits react.
"""
from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestContract(TransactionCase):

    # ------------------------------------------------------------------
    # Fixture — award backdrop (award-suite fixture pattern, reused)
    # ------------------------------------------------------------------
    def setUp(self):
        super().setUp()
        env = self.env
        env['ir.config_parameter'].sudo().set_param(
            'beast_contract.juro_simulation', 'True')

        partner = env['res.partner'].create({'name': 'CTR Vendor Legal Co'})
        self.profile = env['beast.vendor.profile'].create(
            {'partner_id': partner.id})
        self.profile.write({'qualification_status': 'qualified'})

        self.pr = env['beast.proc.request'].create({})
        case = env['beast.sourcing.case'].create({'pr_id': self.pr.id})
        self.tender = env['beast.tender.event'].create({
            'name': 'CTR Test Tender', 'sourcing_case_id': case.id})
        self.invitation = env['beast.vendor.invitation'].create({
            'tender_id': self.tender.id,
            'vendor_profile_id': self.profile.id})
        committee = self._contract_create('beast.committee', {
            'name': 'CTR Test Committee', 'tender_id': self.tender.id})
        self.evaluation = self._contract_create('beast.evaluation', {
            'name': 'CTR Test Evaluation',
            'tender_id': self.tender.id,
            'committee_id': committee.id,
            'qualified_invitation_ids': [(6, 0, self.invitation.ids)],
        })
        self.award = env['beast.award'].create({
            'tender_id': self.tender.id,
            'evaluation_id': self.evaluation.id,
        })
        self.award_line = env['beast.award.line'].create({
            'award_id': self.award.id,
            'invitation_id': self.invitation.id,
            'allocation_pct': 100.0,
            'amount': 6200000.0,     # SAR 6.2m — the Ticket scenario
        })
        self.index = env['beast.contract.index'].create({
            'award_id': self.award.id,
            'vendor_profile_id': self.profile.id,
        })

    def _contract_create(self, model, vals):
        """Create honoring the §6 interface contract: only fields the
        (parallel-built) model actually declares are passed."""
        Model = self.env[model].sudo()
        return Model.create(
            {k: v for k, v in vals.items() if k in Model._fields})

    def _set_valid_coverage_window(self, ceiling=7000000.0):
        today = fields.Date.context_today(self.index)
        self.index.write({
            'date_from': today - timedelta(days=10),
            'date_to': today + timedelta(days=355),
            'ceiling_amount': ceiling,
        })

    def _audits(self, record, action_code):
        return self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', record._name),
            ('res_id', '=', record.id),
            ('action_code', '=', action_code)])

    # ------------------------------------------------------------------
    # Integration event backbone tracks every Juro sync (V-2608 §13.1)
    # ------------------------------------------------------------------
    def test_juro_sync_logs_idempotent_integration_event(self):
        self._set_valid_coverage_window()
        self.index.action_simulate_juro_signature()
        event = self.env['beast.integration.event'].sudo().search([
            ('event_type', '=', 'juro.sync'),
            ('res_id', '=', self.index.id)], limit=1)
        self.assertTrue(event)
        self.assertEqual(event.state, 'sent')
        self.assertEqual(event.direction, 'in')

    def test_unmapped_juro_status_fails_then_retry_heals(self):
        self._set_valid_coverage_window()
        self.index.action_simulate_juro_signature()
        juro = self.index.juro_contract_id
        juro.sudo().write({'status': 'WEIRD_NEW_STATUS'})
        event = self.env['beast.integration.event'].sudo().search([
            ('event_type', '=', 'juro.sync'),
            ('res_id', '=', self.index.id),
            ('state', '=', 'failed')], limit=1)
        self.assertTrue(event)
        self.assertIn('WEIRD_NEW_STATUS', event.last_error)
        # the admin maps the status → the retry heals the event
        self.env['beast.juro.status.map'].sudo().create({
            'juro_status': 'WEIRD_NEW_STATUS', 'beast_state': 'active',
            'is_signed': True})
        event.action_retry()
        self.assertEqual(event.state, 'sent')
        self.assertEqual(self.index.state, 'active')

    # ------------------------------------------------------------------
    # Juro ↔ framework coverage bridge (third-batch item 3)
    # ------------------------------------------------------------------
    def test_signed_framework_agreement_derives_coverage(self):
        Coverage = self.env['beast.framework.coverage'].sudo()
        self._set_valid_coverage_window()
        self.index.write({'agreement_type': 'framework'})
        self.index.action_simulate_juro_signature()
        coverage = Coverage.search(
            [('contract_index_id', '=', self.index.id)])
        self.assertEqual(len(coverage), 1)
        self.assertEqual(coverage.state, 'active')
        self.assertEqual(coverage.vendor_profile_id, self.profile)
        self.assertEqual(coverage.ceiling_amount, 7000000.0)
        self.assertEqual(coverage.date_from, self.index.date_from)
        self.assertEqual(coverage.date_to, self.index.date_to)
        self.assertEqual(self.index.framework_coverage_id, coverage)
        self.assertTrue(self._audits(self.index, 'INT-JURO-COVERAGE'))
        # idempotent: a re-sync refreshes the SAME row
        self.index.write({'ceiling_amount': 8000000.0})
        self.index._sync_from_juro()
        coverage2 = Coverage.search(
            [('contract_index_id', '=', self.index.id)])
        self.assertEqual(coverage, coverage2)
        self.assertEqual(coverage2.ceiling_amount, 8000000.0)

    def test_incomplete_framework_agreement_skips_coverage(self):
        # no dates/ceiling: the sync succeeds, coverage is NOT derived,
        # the gap is explained on the chatter
        self.index.write({'agreement_type': 'framework'})
        self.index.action_simulate_juro_signature()
        self.assertFalse(self.env['beast.framework.coverage'].sudo().search(
            [('contract_index_id', '=', self.index.id)]))
        self.assertEqual(self.index.state, 'signed')

    def test_one_off_contract_never_derives_coverage(self):
        self._set_valid_coverage_window()
        self.index.action_simulate_juro_signature()
        self.assertFalse(self.env['beast.framework.coverage'].sudo().search(
            [('contract_index_id', '=', self.index.id)]))

    # ------------------------------------------------------------------
    # Status map seed
    # ------------------------------------------------------------------
    def test_status_map_seed_rows(self):
        Map = self.env['beast.juro.status.map']
        expected = {
            'SIGNED': ('signed', True),
            'FULLY_SIGNED': ('signed', True),
            'ACTIVE': ('active', True),
            'DRAFT': ('drafting', False),
            'IN_REVIEW': ('negotiation', False),
            'APPROVED': ('internal_approval', False),
            'TERMINATED': ('terminated', False),
            'EXPIRED': ('expired', False),
        }
        for raw, (state, signed) in expected.items():
            row = Map.search([('juro_status', '=', raw)])
            self.assertEqual(len(row), 1, 'missing seed row for %s' % raw)
            self.assertEqual(row.beast_state, state)
            self.assertEqual(row.is_signed, signed)

    # ------------------------------------------------------------------
    # Step 1 — requirement assessment (config-driven triggers)
    # ------------------------------------------------------------------
    def test_assess_amount_over_5m_requires_contract(self):
        self.index.assess_requirement()
        self.assertTrue(self.index.assessment_done)
        self.assertTrue(self.index.requires_formal_contract)
        self.assertIn('exceeds', self.index.trigger_note)
        self.assertTrue(self._audits(self.index, 'CTR-ASSESS'))

    def test_assess_small_no_flags_not_required(self):
        self.award_line.write({'amount': 1000.0})
        self.index.assess_requirement()
        self.assertTrue(self.index.assessment_done)
        self.assertFalse(self.index.requires_formal_contract)

    def test_assess_flag_trigger_requires_contract(self):
        self.award_line.write({'amount': 1000.0})
        self.index.write({'vendor_request': True})
        self.index.assess_requirement()
        self.assertTrue(self.index.requires_formal_contract)
        self.assertIn('vendor requests a contract', self.index.trigger_note)

    def test_assess_duration_trigger_requires_contract(self):
        self.award_line.write({'amount': 1000.0})
        today = fields.Date.context_today(self.index)
        self.index.write({'date_from': today,
                          'date_to': today + timedelta(days=800)})
        self.index.assess_requirement()
        self.assertTrue(self.index.requires_formal_contract)
        self.assertIn('duration', self.index.trigger_note)

    # ------------------------------------------------------------------
    # THE SIGNATURE GATE — check_po_gate(pr) → (ok, reason)
    # ------------------------------------------------------------------
    def test_gate_no_index_fails(self):
        pr2 = self.env['beast.proc.request'].create(
            {})
        ok, reason = self.env['beast.contract.index'].check_po_gate(pr2)
        self.assertFalse(ok)
        self.assertIn('contract assessment missing', reason)

    def test_gate_unassessed_index_fails(self):
        ok, reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertFalse(ok)
        self.assertIn('contract assessment missing', reason)

    def test_gate_not_required_passes(self):
        self.award_line.write({'amount': 1000.0})
        self.index.assess_requirement()
        ok, reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertTrue(ok)
        self.assertIn('no formal contract required', reason)
        self.assertTrue(self._audits(self.index, 'CTR-GATE-PASS'))
        self.assertTrue(self._audits(self.index, 'CTR-GATE-CHECK'))

    def test_gate_required_without_juro_fails(self):
        self.index.assess_requirement()   # 6.2m → required
        ok, reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertFalse(ok)
        self.assertIn('no Juro contract is linked', reason)

    def test_gate_unmapped_status_fails_and_is_audited(self):
        self.index.assess_requirement()
        juro = self.env['juro.contract'].create({
            'name': 'CTR Vendor Legal Co — MSA',
            'contract_id': 'JR-UNMAPPED-1',
            'status': 'SOME_NEW_STATUS'})
        self.index.write({'juro_contract_id': juro.id})
        old_state = self.index.state
        juro.write({'status': 'ANOTHER_NEW_STATUS'})
        # unmapped raw status: state kept + CTR-STATUS-UNMAPPED audited
        self.assertEqual(self.index.state, old_state)
        self.assertTrue(self._audits(self.index, 'CTR-STATUS-UNMAPPED'))
        ok, reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertFalse(ok)
        self.assertIn('not mapped', reason)

    # ------------------------------------------------------------------
    # Merge plan 5.1: operating modes + external signed confirmation
    # ------------------------------------------------------------------
    def _make_legal_user(self):
        return self.env['res.users'].create({
            'name': 'CTR Legal', 'login': 'ctr_legal',
            'email': 'ctr_legal@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_legal_contract_manager'
                ).id])],
        })

    def test_external_mode_gate_needs_confirmation(self):
        """A non-Juro contract passes the PO gate ONLY through the
        evidence-mandated external signed confirmation."""
        legal = self._make_legal_user()
        self.index.write({'operating_mode': 'external'})
        self.index.assess_requirement()   # 6.2m → required
        self._set_valid_coverage_window()
        ok, reason = self.env['beast.contract.index'].check_po_gate(
            self.pr)
        self.assertFalse(ok)
        self.assertIn('external signature', reason)
        # evidence + reference mandated
        with self.assertRaises(BeastProcError):
            self.index.with_user(legal).action_confirm_external_signature()
        self.index.write({'external_signed_ref': 'EXT-MSA-2026-001'})
        with self.assertRaises(BeastProcError):
            self.index.with_user(legal).action_confirm_external_signature()
        self.index.write({'signed_doc_file': b'c2lnbmVkIGNvcHk=',
                          'signed_doc_filename': 'signed_msa.pdf'})
        # legal-only decision
        with self.assertRaises(BeastProcError):
            self.index.action_confirm_external_signature()
        self.index.with_user(legal).action_confirm_external_signature()
        self.assertTrue(self.index.external_signed_confirmed)
        self.assertEqual(self.index.state, 'signed')
        self.assertTrue(self.index.signed_document_id)
        self.assertTrue(self._audits(self.index, 'CTR-EXT-SIGNED'))
        ok, reason = self.env['beast.contract.index'].check_po_gate(
            self.pr)
        self.assertTrue(ok, reason)

    def test_exact_legal_entity_validation(self):
        legal = self._make_legal_user()
        other_company = self.env['res.company'].create(
            {'name': 'CTR Other Entity LLC'})
        self.index.write({
            'operating_mode': 'internal',
            'legal_entity_id': other_company.id,
            'external_signed_ref': 'INT-2026-9',
            'signed_doc_file': b'c2lnbmVkIGNvcHk=',
            'signed_doc_filename': 'signed.pdf'})
        with self.assertRaises(BeastProcError) as ctx:
            self.index.with_user(legal).action_confirm_external_signature()
        self.assertIn('EXACTLY match', str(ctx.exception))
        self.index.write(
            {'legal_entity_id': self.pr.company_id.id})
        self.index.with_user(legal).action_confirm_external_signature()
        self.assertTrue(self.index.external_signed_confirmed)

    def test_juro_mode_refuses_manual_confirmation(self):
        legal = self._make_legal_user()
        self.index.write({'external_signed_ref': 'X',
                          'signed_doc_file': b'YQ==',
                          'signed_doc_filename': 'x.pdf'})
        with self.assertRaises(BeastProcError) as ctx:
            self.index.with_user(legal).action_confirm_external_signature()
        self.assertIn('JURO', str(ctx.exception).upper())

    # ------------------------------------------------------------------
    # Merge plan 5.2: review gate, lifecycle actions, expiry/notice cron
    # ------------------------------------------------------------------
    def test_open_reviews_gate_signature(self):
        legal = self._make_legal_user()
        self.index.write({
            'operating_mode': 'external',
            'external_signed_ref': 'EXT-REV-1',
            'signed_doc_file': b'c2lnbmVk',
            'signed_doc_filename': 's.pdf'})
        review = self.env['beast.contract.work.item'].create({
            'contract_id': self.index.id,
            'name': 'Tax structure review',
            'kind': 'review_tax'})
        with self.assertRaises(BeastProcError) as ctx:
            self.index.with_user(legal).action_confirm_external_signature()
        self.assertIn('review', str(ctx.exception).lower())
        review.action_mark_done()
        self.index.with_user(legal).action_confirm_external_signature()
        self.assertTrue(self.index.external_signed_confirmed)

    def test_lifecycle_cron_expiry_and_notice(self):
        today = fields.Date.context_today(self.index)
        self.index.write({'state': 'active',
                          'date_from': today - timedelta(days=700),
                          'date_to': today - timedelta(days=1)})
        expiring = self.env['beast.contract.index'].create({
            'award_id': self.award.id,
            'vendor_profile_id': self.profile.id,
            'kind': 'renewal', 'parent_contract_id': self.index.id,
            'renewal_notice_days': 90})
        expiring.write({'state': 'active',
                        'date_from': today - timedelta(days=300),
                        'date_to': today + timedelta(days=30)})
        self.env['beast.contract.index']._cron_contract_lifecycle()
        self.assertEqual(self.index.state, 'expired')
        self.assertTrue(self._audits(self.index, 'CTR-EXPIRED'))
        # inside the 90-day notice window → ONE legal worklist task
        self.assertTrue(expiring.notice_reminded)
        self.assertTrue(self._audits(expiring, 'CTR-NOTICE-DUE'))
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', expiring._name),
            ('res_id', '=', expiring.id),
            ('status', '=', 'open')])
        self.assertEqual(len(task), 1)
        # second run does not duplicate
        self.env['beast.contract.index']._cron_contract_lifecycle()
        self.assertEqual(self.env['beast.task'].sudo().search_count([
            ('model_name', '=', expiring._name),
            ('res_id', '=', expiring.id)]), 1)

    def test_notice_renewal_terminate(self):
        legal = self._make_legal_user()
        today = fields.Date.context_today(self.index)
        self.index.write({'state': 'active',
                          'date_from': today - timedelta(days=100),
                          'date_to': today + timedelta(days=100)})
        # notice needs a note
        with self.assertRaises(BeastProcError):
            self.index.with_user(legal).action_record_notice()
        self.index.write({'notice_note': 'Renew for 12 months.'})
        self.index.with_user(legal).action_record_notice()
        self.assertTrue(self.index.notice_given)
        self.assertTrue(self._audits(self.index, 'CTR-NOTICE'))
        # renewal spawns a linked child
        action = self.index.with_user(legal).action_start_renewal()
        renewal = self.env['beast.contract.index'].browse(
            action['res_id'])
        self.assertEqual(renewal.kind, 'renewal')
        self.assertEqual(renewal.parent_contract_id, self.index)
        self.assertTrue(self._audits(self.index, 'CTR-RENEWAL'))
        # termination: legal-only + mandatory reason + guardian flag
        with self.assertRaises(BeastProcError):
            self.index.with_user(legal).action_terminate()
        self.index.write({'termination_reason':
                          'Vendor exited the market.'})
        self.index.with_user(legal).action_terminate()
        self.assertEqual(self.index.state, 'terminated')
        audit = self._audits(self.index, 'CTR-TERMINATE')
        self.assertTrue(audit)
        self.assertTrue(audit.guardian_flag)

    # ------------------------------------------------------------------
    # SIMULATED mode (directive 9)
    # ------------------------------------------------------------------
    def test_simulated_signature_signs_and_gate_passes(self):
        self.index.assess_requirement()
        self._set_valid_coverage_window()
        self.env['beast.contract.work.item'].create({
            'contract_id': self.index.id,
            'name': 'Authorized signatory execution',
            'kind': 'signature'})

        self.index.action_simulate_juro_signature()

        juro = self.index.juro_contract_id
        self.assertTrue(juro, 'simulation must create + link a juro.contract')
        self.assertEqual(juro.status, 'SIGNED')
        self.assertEqual(self.index.state, 'signed')
        self.assertTrue(self._audits(self.index, 'INT-SIMULATED'))
        self.assertTrue(self._audits(self.index, 'CTR-STATUS-SYNC'))
        # newly signed → the signature work item is completed
        item = self.index.work_item_ids
        self.assertEqual(item.state, 'done')

        # coverage: juro name carries the vendor legal name (fuzzy check)
        self.index.validate_coverage()
        self.assertTrue(self.index.coverage_valid)
        ok, reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertTrue(ok)
        self.assertIn('signature gate passes', reason)

    def test_coverage_failures_block_gate_even_when_signed(self):
        self.index.assess_requirement()
        self._set_valid_coverage_window()
        self.index.action_simulate_juro_signature()
        self.assertEqual(self.index.state, 'signed')

        # expired validity window
        today = fields.Date.context_today(self.index)
        self.index.write({'date_from': today - timedelta(days=400),
                          'date_to': today - timedelta(days=5)})
        self.index.validate_coverage()
        self.assertFalse(self.index.coverage_valid)
        self.assertIn('FAIL', self.index.coverage_note)
        ok, reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertFalse(ok)
        self.assertIn('coverage is not valid', reason)

        # ceiling below the award amount
        self._set_valid_coverage_window(ceiling=1000.0)
        self.index.validate_coverage()
        self.assertFalse(self.index.coverage_valid)
        self.assertIn('ceiling', self.index.coverage_note)
        ok, _reason = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertFalse(ok)

    def test_webhook_created_contract_auto_links_by_external_ref(self):
        self.index.assess_requirement()
        self.index.write({'juro_external_ref': 'JR-777'})
        # the existing webhook controller creates the row exactly like this
        juro = self.env['juro.contract'].sudo().create({
            'name': 'CTR Vendor Legal Co — Services Agreement',
            'contract_id': 'JR-777',
            'status': 'SIGNED'})
        self.assertEqual(self.index.juro_contract_id, juro)
        self.assertEqual(self.index.state, 'signed')
        self.assertTrue(self._audits(self.index, 'INT-JURO-LINK'))

    # ------------------------------------------------------------------
    # Amendments — new index rows linked to the parent
    # ------------------------------------------------------------------
    def test_amendment_rows_keep_parent_link(self):
        self.index.assess_requirement()
        self._set_valid_coverage_window()
        self.index.action_simulate_juro_signature()
        action = self.index.action_create_amendment()
        amendment = self.env['beast.contract.index'].browse(
            action['res_id'])
        self.assertEqual(amendment.kind, 'amendment')
        self.assertEqual(amendment.parent_contract_id, self.index)
        self.assertIn(amendment, self.index.amendment_ids)
        self.assertEqual(amendment.award_id, self.award)
        self.assertTrue(self._audits(self.index, 'CTR-AMEND'))

    # ------------------------------------------------------------------
    # Award-side integration: the gate wiring against the award fixture
    # ------------------------------------------------------------------
    def test_gate_wiring_against_award_fixture(self):
        result = self.env['beast.contract.index'].check_po_gate(self.pr)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        ok, reason = result
        self.assertIsInstance(ok, bool)
        self.assertTrue(isinstance(reason, str) and reason)
        # awarded-but-unassessed PR: the gate must FAIL closed
        self.assertFalse(ok)
