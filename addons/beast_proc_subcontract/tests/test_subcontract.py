# -*- coding: utf-8 -*-
"""R9.1 — the subcontracting engine: cumulative anti-evasion
thresholds (30/50), authority routing, second-tier prohibition,
declaration completeness, decision immutability, unauthorized-use
breach (Procurement Policy; prompt §2/§5/§6/§9)."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestSubcontracting(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env

        def vendor(name):
            partner = env['res.partner'].create({'name': name})
            profile = env['beast.vendor.profile'].sudo().create(
                {'partner_id': partner.id})
            profile.sudo().write({'qualification_status': 'qualified'})
            return profile

        self.primary = vendor('R9 Primary Co')
        self.sub_a = vendor('R9 Sub A')
        self.sub_b = vendor('R9 Sub B')
        self.sub_c = vendor('R9 Sub C')
        pr = env['beast.proc.request'].create({})
        case = env['beast.sourcing.case'].create({'pr_id': pr.id})
        tender = env['beast.tender.event'].sudo().create({
            'name': 'R9 Tender', 'sourcing_case_id': case.id})
        invitation = env['beast.vendor.invitation'].create({
            'tender_id': tender.id,
            'vendor_profile_id': self.primary.id})
        evaluation = env['beast.evaluation'].sudo().create(
            {'tender_id': tender.id})
        award = env['beast.award'].create({
            'tender_id': tender.id, 'evaluation_id': evaluation.id})
        env['beast.award.line'].create({
            'award_id': award.id, 'invitation_id': invitation.id,
            'allocation_pct': 100.0, 'amount': 100000.0})
        self.contract = env['beast.contract.index'].create({
            'award_id': award.id,
            'vendor_profile_id': self.primary.id,
            'ceiling_amount': 100000.0})   # the percentage denominator
        self.Request = env['beast.subcontract.request']

    def _request(self, sub, value, **extra):
        vals = {
            'contract_index_id': self.contract.id,
            'primary_vendor_id': self.primary.id,
            'subcontractor_id': sub.id,
            'scope_description': 'night-shift cleaning of zone 4',
            'justification': 'no in-house night crew',
            'subcontract_value': value,
            'saudi_registered': True,
            'no_second_tier_declared': True,
            'accountability_acknowledged': True,
        }
        vals.update(extra)
        return self.Request.create(vals)

    def test_cumulative_thresholds_route_the_authority(self):
        """The prompt's worked example: A=20%%, B=18%% → cumulative 38%%
        → Procurement Committee; splitting never evades."""
        req_a = self._request(self.sub_a, 20000.0)
        req_a.action_submit()
        self.assertEqual(req_a.required_authority, 'head_procurement')
        self.assertAlmostEqual(req_a.cumulative_pct, 20.0)
        req_a.action_approve(reason='within HoP band')
        req_b = self._request(self.sub_b, 18000.0)
        req_b.action_submit()
        self.assertAlmostEqual(req_b.cumulative_pct, 38.0)
        self.assertEqual(req_b.required_authority,
                         'procurement_committee')
        req_b.action_approve(reason='committee band')
        # >50%% cumulative: normal approval blocked → executive
        # exception + exception-register entry
        req_c = self._request(self.sub_c, 15000.0)   # 38 + 15 = 53
        before = self.env['beast.exception.register'].search_count([])
        req_c.action_submit()
        self.assertEqual(req_c.required_authority,
                         'executive_exception')
        self.assertGreater(
            self.env['beast.exception.register'].search_count([]),
            before)
        # a revocation returns headroom to the cumulative judgement
        req_b.action_revoke(reason='scope descoped')
        req_d = self._request(self.sub_b, 5000.0)    # 20 + 5 = 25
        req_d.action_submit()
        self.assertEqual(req_d.required_authority, 'head_procurement')

    def test_second_tier_is_prohibited(self):
        req = self._request(self.sub_a, 10000.0)
        req.action_submit()
        req.action_approve()
        # Sub A (an approved subcontractor) now tries to be a PRIMARY
        # on the same contract chain
        tier2 = self.Request.create({
            'contract_index_id': self.contract.id,
            'primary_vendor_id': self.sub_a.id,
            'subcontractor_id': self.sub_b.id,
            'scope_description': 'sub-sub scope',
            'justification': 'capacity',
            'subcontract_value': 1000.0,
            'saudi_registered': True,
            'no_second_tier_declared': True,
            'accountability_acknowledged': True})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            tier2.action_submit()

    def test_declaration_completeness_gates_submission(self):
        # a non-Saudi subcontractor without outreach evidence blocks
        req = self._request(self.sub_a, 1000.0, saudi_registered=False,
                            local_outreach_evidence=False)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            req.action_submit()
        req.write({'local_outreach_evidence':
                   'three Saudi bidders approached, none licensed for '
                   'zone-4 hazmat'})
        req.action_submit()
        self.assertEqual(req.state, 'pending_approval')

    def test_decisions_freeze_content(self):
        req = self._request(self.sub_a, 10000.0)
        req.action_submit()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            req.write({'subcontract_value': 90000.0})

    def test_zero_denominator_refuses(self):
        self.contract.sudo().write({'ceiling_amount': 0.0})
        req = self._request(self.sub_a, 1000.0)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            req.action_submit()

    def test_unauthorized_use_is_a_material_breach(self):
        req = self._request(self.sub_a, 10000.0)
        req.action_submit()
        req.action_approve()
        before = self.env['beast.exception.register'].search_count([])
        req.flag_unauthorized_use(
            'Unknown Crew LLC', 'BU receiver',
            'undeclared crew observed on site during GRN')
        self.assertEqual(req.state, 'breach_review')
        self.assertEqual(req.actual_use_status, 'discrepancy')
        self.assertGreater(
            self.env['beast.exception.register'].search_count([]),
            before)
        audit = self.env['beast.audit.event'].search(
            [('model_name', '=', req._name), ('res_id', '=', req.id),
             ('action_code', '=', 'SUB-UNAUTHORIZED')], limit=1)
        self.assertTrue(audit.guardian_flag)


@tagged('post_install', '-at_install', 'beast_proc')
class TestSubcontractControlPoints(TestSubcontracting):
    """R9.2 — the four control points wired end-to-end."""

    def _open_bid_window(self):
        tender = self.contract.award_id.tender_id
        tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.add(
                fields.Datetime.now(), days=5)})
        invitation = tender.invitation_ids[0]
        invitation.sudo().write({'state': 'acknowledged'})
        return tender, invitation

    def test_declaration_is_bid_content(self):
        tender, invitation = self._open_bid_window()
        decl = self.env['beast.subcontract.declaration'].create({
            'invitation_id': invitation.id,
            'subcontractor_name': 'R9 Sub A',
            'scope_description': 'zone 4 nights',
            'declared_pct': 20.0, 'reason': 'capacity'})
        self.assertEqual(invitation.declared_subcontract_pct, 20.0)
        # the bid seal: past deadline the declaration is immutable
        tender.sudo().write({'state': 'submission_closed'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            decl.write({'declared_pct': 45.0})

    def test_award_gate_blocks_past_limit_declarations(self):
        tender, invitation = self._open_bid_window()
        self.env['beast.subcontract.declaration'].create({
            'invitation_id': invitation.id,
            'subcontractor_name': 'R9 Sub A',
            'scope_description': 'nearly everything',
            'declared_pct': 62.0, 'reason': 'capacity'})
        award = self.contract.award_id
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            award._assert_subcontracting_within_policy()

    def test_po_readiness_row_demands_formal_approval(self):
        tender, invitation = self._open_bid_window()
        self.env['beast.subcontract.declaration'].create({
            'invitation_id': invitation.id,
            'subcontractor_name': 'R9 Sub A',
            'scope_description': 'zone 4 nights',
            'declared_pct': 10.0, 'reason': 'capacity'})
        award = self.contract.award_id
        control = self.env['beast.po.control'].create({
            'award_id': award.id,
            'award_line_id': award.line_ids[0].id})
        row = control._row_subcontracting()
        self.assertFalse(row[2])            # declared but unapproved
        self.assertIn('R9 Sub A', row[3])
        req = self._request(self.sub_a, 10000.0)
        req.action_submit()
        req.action_approve()
        row = control._row_subcontracting()
        self.assertTrue(row[2])             # formally approved
        # a breach review blocks outright
        req.flag_unauthorized_use('Ghost Crew', 'receiver', 'observed')
        row = control._row_subcontracting()
        self.assertFalse(row[2])
        self.assertIn('breach review', row[3])
