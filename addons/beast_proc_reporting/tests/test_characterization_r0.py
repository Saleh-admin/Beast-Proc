# -*- coding: utf-8 -*-
"""R0 characterization fixtures (master implementation plan, 2026-07-23).

These tests FREEZE current behaviour that later phases must preserve or
migrate deliberately:

* the single-reservation budget shape (R1 migrates it to the allocation
  ledger — one historic reservation must yield exactly one allocation);
* the header-level PR spend classification (R1 adds line-level
  classification WITHOUT breaking header-only records);
* published operational-addendum immutability + versioning (R4 builds the
  typed layer alongside — never mutating published versions);
* the policy-mandated committee roles (decision N3).

A failure here after a migration batch means historic records broke —
that is a release blocker, not a baseline-drift candidate.
"""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCharacterizationR0(TransactionCase):

    def test_policy_committee_roles_exist(self):
        """N3: the two collective authorities policy requires (emergency
        ratification M2, subcontracting S2/S3) resolve as groups."""
        pc = self.env.ref(
            'beast_proc_core.group_role_procurement_committee')
        epc = self.env.ref(
            'beast_proc_core.group_role_executive_procurement_committee')
        self.assertEqual(pc.name, 'Procurement Committee')
        self.assertEqual(epc.name, 'Executive Procurement Committee')

    def test_single_reservation_shape_frozen(self):
        """Pre-R1 budget shape: ONE reservation references ONE budget line
        with one amount. The R1 allocation-ledger migration consumes
        exactly this shape."""
        Reservation = self.env['beast.budget.reservation']
        # shape assertions — the fields R1's migration reads
        self.assertEqual(
            Reservation._fields['budget_line_id'].type, 'many2one')
        self.assertEqual(
            Reservation._fields['budget_version_id'].type, 'many2one')
        self.assertEqual(Reservation._fields['amount'].type, 'monetary')
        # behavioural freeze with drift-safe unique records
        version = self.env['beast.budget.version'].create({
            'code': 'R0CHAR', 'name': 'R0 Characterization FY'})
        line = self.env['beast.budget.line'].create({
            'version_id': version.id, 'name': 'R0CHAR line'})
        partner = self.env['res.partner'].create({'name': 'R0CHAR target'})
        reservation = Reservation.create({
            'model_name': 'res.partner', 'res_id': partner.id,
            'amount': 12345.0,
            'budget_version_id': version.id,
            'budget_line_id': line.id})
        self.assertEqual(reservation.budget_line_id, line)
        self.assertEqual(reservation.amount, 12345.0)
        self.assertTrue(reservation.reference)

    def test_header_spend_pool_pr_remains_valid(self):
        """Legacy classification shape (reviewed deliberately at R1.2):
        line-level classification EXISTS now, but a header-only PR stays
        valid — its lines carry no pool, the summary falls back to the
        header value, and the submit gate stays OFF by default (the
        handoff §8.2 feature/migration boundary)."""
        pool = self.env.ref('beast_proc_core.spend_pool_high')
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'spend_pool_id': pool.id,
            'line_ids': [(0, 0, {'name': 'legacy line',
                                 'quantity': 1.0})]})
        self.assertEqual(pr.spend_pool_id, pool)
        self.assertIn('spend_pool_id',
                      self.env['beast.proc.request.line']._fields)
        self.assertFalse(pr.line_ids.spend_pool_id)
        self.assertEqual(pr.classification_summary, pool.display_name)
        self.assertEqual(
            self.env['ir.config_parameter'].sudo().get_param(
                'beast_pr.line_classification_required', 'False'),
            'False',
            'the classification gate must stay OFF until the R1 rollout '
            'flips it consciously')

    def test_published_addendum_immutable_and_versioned(self):
        """Pre-R4 addendum contract: publish freezes content; the version
        counter exists; edits raise TND-001. The R4 typed layer must leave
        this exact behaviour intact for historic versions."""
        ref = self.env.ref
        admin = self.env['res.users'].create({
            'name': 'R0 TND Admin', 'login': 'r0_tnd_admin',
            'email': 'r0_tnd_admin@beast.test',
            'groups_id': [(6, 0, [
                ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id,
                ref('beast_proc_core.group_role_tender_admin').id])]})
        pool = ref('beast_proc_core.spend_pool_high')
        addendum = self.env['beast.operational.addendum'].create({
            'name': 'R0 Characterization Addendum',
            'classification_ids': [(0, 0, {
                'name': 'R0 Classification', 'spend_pool_id': pool.id})],
        })
        self.assertEqual(addendum.version, 1)
        self.assertEqual(addendum.state, 'draft')
        addendum.with_user(admin).action_publish()
        self.assertEqual(addendum.state, 'published')
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            addendum.write({'name': 'mutated'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            addendum.with_user(admin).action_publish()  # double publish

    def test_cost_sheet_two_sided_shape_frozen(self):
        """Ruling N1 foundation: cost lines already split vendor DIRECT
        lines from procurement OPERATIONAL (internal-estimate) lines, and
        the ATC sums both. R5 formalizes the internal side; the split and
        the rollup fields must survive."""
        Line = self.env['beast.cost.line']
        kinds = dict(Line._fields['line_kind'].selection)
        self.assertIn('direct', kinds)
        self.assertIn('operational', kinds)
        Invitation = self.env['beast.vendor.invitation']
        for field in ('total_quoted_cost', 'total_operational_cost',
                      'anticipated_true_cost', 'cost_sheet_hash'):
            self.assertIn(field, Invitation._fields)
