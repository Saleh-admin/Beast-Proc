# -*- coding: utf-8 -*-
"""R6.1 — RFP parent lines + vendor sub-items: sealed traceable
wording, inherited classification, blank ≠ zero, apples-to-apples
comparison (requester/vendor-lines spec; ruling N1)."""
from odoo import fields
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestRfpParentLines(TransactionCase):

    def setUp(self):
        super().setUp()
        Pool = self.env['beast.spend.pool']
        self.dom = Pool.create({'code': 'R61-DOM', 'name': 'R61 Domain',
                                'level': 'domain'})
        self.other_dom = Pool.create({'code': 'R61-OTHER',
                                      'name': 'R61 Other',
                                      'level': 'domain'})
        self.pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate',
            'line_ids': [
                (0, 0, {'name': 'Deep cleaning crew', 'quantity': 10.0,
                        'price_estimate': 100.0,
                        'spend_pool_id': self.dom.id}),
                (0, 0, {'name': 'Waste removal runs', 'quantity': 5.0,
                        'price_estimate': 50.0,
                        'spend_pool_id': self.dom.id}),
            ]})
        case = self.env['beast.sourcing.case'].create_for_pr(self.pr)
        self.tender = self.env['beast.tender.event'].create({
            'name': 'R61 RFP', 'pr_id': self.pr.id,
            'sourcing_case_id': case.id})
        self.invitations = self.env['beast.vendor.invitation']
        for name in ('R61 Vendor A', 'R61 Vendor B'):
            partner = self.env['res.partner'].create({'name': name})
            vendor = self.env['beast.vendor.profile'].sudo().create(
                {'partner_id': partner.id,
                 'qualification_status': 'qualified'})
            self.invitations |= self.env['beast.vendor.invitation']\
                .create({'tender_id': self.tender.id,
                         'vendor_profile_id': vendor.id})
        # seal the parent lines (release-time act) while draft, then
        # open the window — fixture discipline
        self.tender._generate_rfp_parent_lines()
        self.tender.sudo().write({
            'state': 'released',
            'submission_deadline': fields.Datetime.add(
                fields.Datetime.now(), days=5)})
        self.invitations.sudo().write({'state': 'acknowledged'})
        self.parents = self.tender.rfp_parent_line_ids

    def _classification(self, pool):
        addendum = self.env['beast.operational.addendum'].create({
            'name': 'R61 A-%s' % pool.code, 'code': 'R61-%s' % pool.code})
        return self.env['beast.addendum.classification'].create({
            'addendum_id': addendum.id, 'name': pool.name,
            'spend_pool_id': pool.id})

    def test_parents_seal_from_approved_pr_lines(self):
        self.assertEqual(len(self.parents), 2)
        self.assertEqual(self.parents.mapped('pr_line_id'),
                         self.pr.line_ids)
        crew = self.parents.filtered(
            lambda p: 'Deep cleaning' in p.name)
        self.assertEqual(crew.spend_pool_id, self.dom)
        self.assertEqual(crew.quantity, 10.0)
        # idempotent: a second call never duplicates the sealed set
        self.tender._generate_rfp_parent_lines()
        self.assertEqual(len(self.tender.rfp_parent_line_ids), 2)

    def test_subitem_cannot_reclassify_the_parent(self):
        inv = self.invitations[0]
        wrong = self._classification(self.other_dom)
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.env['beast.cost.line'].with_context(
                beast_costsheet_submit=True).create({
                    'invitation_id': inv.id, 'line_kind': 'direct',
                    'parent_line_id': self.parents[0].id,
                    'classification_id': wrong.id,
                    'name': 'reclassified crew', 'qty_needed': 1.0,
                    'unit_cost': 10.0, 'pricing_status': 'priced'})

    def test_blank_is_not_zero(self):
        inv = self.invitations[0]
        Line = self.env['beast.cost.line'].with_context(
            beast_costsheet_submit=True)
        Line.create({
            'invitation_id': inv.id, 'line_kind': 'direct',
            'parent_line_id': self.parents[0].id,
            'name': 'crew shifts', 'qty_needed': 10.0,
            'duration_days': 3.0, 'unit_cost': 90.0,
            'pricing_status': 'priced'})
        # the second parent has NO explicit answer — submission refuses
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            inv.assert_parents_answered()
        Line.create({
            'invitation_id': inv.id, 'line_kind': 'direct',
            'parent_line_id': self.parents[1].id,
            'name': 'waste runs included in crew price',
            'pricing_status': 'included_elsewhere'})
        inv.assert_parents_answered()   # explicit answers everywhere

    def test_comparison_matrix_is_per_parent(self):
        Line = self.env['beast.cost.line'].with_context(
            beast_costsheet_submit=True)
        inv_a, inv_b = self.invitations
        Line.create({
            'invitation_id': inv_a.id, 'line_kind': 'direct',
            'parent_line_id': self.parents[0].id, 'name': 'crew',
            'qty_needed': 10.0, 'duration_days': 3.0,
            'unit_cost': 90.0, 'pricing_status': 'priced'})
        Line.create({
            'invitation_id': inv_b.id, 'line_kind': 'direct',
            'parent_line_id': self.parents[0].id, 'name': 'crew',
            'qty_needed': 10.0, 'duration_days': 3.0,
            'unit_cost': 80.0, 'pricing_status': 'priced'})
        Line.create({
            'invitation_id': inv_b.id, 'line_kind': 'direct',
            'parent_line_id': self.parents[1].id, 'name': 'excluded',
            'pricing_status': 'excluded'})
        matrix = self.tender.comparison_matrix()
        self.assertEqual(len(matrix), 2)
        row = matrix[0]
        self.assertEqual(row['vendors'][inv_a.id]['total'], 2700.0)
        self.assertEqual(row['vendors'][inv_b.id]['total'], 2400.0)
        row2 = matrix[1]
        self.assertEqual(row2['vendors'][inv_a.id]['status'],
                         'not_answered')
        self.assertEqual(row2['vendors'][inv_b.id]['status'],
                         'excluded')

    def test_vendor_defined_items_route_to_catalogue_governance(self):
        inv = self.invitations[0]
        line = self.env['beast.cost.line'].with_context(
            beast_costsheet_submit=True).create({
                'invitation_id': inv.id, 'line_kind': 'direct',
                'parent_line_id': self.parents[0].id,
                'name': 'Anti-static floor treatment',
                'qty_needed': 1.0, 'unit_cost': 500.0,
                'pricing_status': 'priced', 'vendor_defined': True})
        created = self.tender.action_catalogue_vendor_defined()
        self.assertEqual(len(created), 1)
        self.assertEqual(line.catalogue_request_id, created)
        self.assertIn('Anti-static floor treatment', created.name)
        self.assertIn(self.tender.reference, created.justification)
        # idempotent — a second run creates nothing new
        self.assertFalse(self.tender.action_catalogue_vendor_defined())
