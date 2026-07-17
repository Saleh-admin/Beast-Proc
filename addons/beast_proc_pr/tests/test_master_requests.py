# -*- coding: utf-8 -*-
"""Merge plan Batch 3 (SA.11-15, F.3): master-data request family —
duplicate check, business-owner → FP&A → publish walk, reactivation,
BU creation, role gates."""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestMasterRequests(TransactionCase):

    def setUp(self):
        super().setUp()
        base = [self.env.ref('base.group_user').id,
                self.env.ref('beast_proc_core.group_beast_user').id]
        self.business = self.env['res.users'].create({
            'name': 'MDR Business Owner', 'login': 'mdr_business',
            'email': 'mdr_business@beast.test',
            'groups_id': [(6, 0, base + [self.env.ref(
                'beast_proc_core.group_role_business_approver').id])]})
        self.fpa = self.env['res.users'].create({
            'name': 'MDR FPA', 'login': 'mdr_fpa',
            'email': 'mdr_fpa@beast.test',
            'groups_id': [(6, 0, base + [self.env.ref(
                'beast_proc_core.group_role_budget_approver').id])]})
        self.requester = self.env['res.users'].create({
            'name': 'MDR Requester', 'login': 'mdr_requester',
            'email': 'mdr_requester@beast.test',
            'groups_id': [(6, 0, base)]})
        self.group = self.env['account.analytic.group'].create(
            {'name': 'MDR Test Group'})
        self.dim = self.env.ref('beast_proc_mof.fd_dimension_1')
        self.dim.sudo().write({'analytic_group_ids': [(4, self.group.id)]})

    def _audits(self, record, code):
        return self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', record._name), ('res_id', '=', record.id),
            ('action_code', '=', code)])

    def test_mdr_duplicate_check_then_full_walk(self):
        self.env['account.analytic.account'].create({
            'name': 'Marketing Ops KSA', 'code': 'MKT1',
            'group_id': self.group.id})
        req = self.env['beast.master.request'].with_user(
            self.requester).create({
                'name': 'Marketing Ops',
                'request_type': 'dimension_value',
                'dimension_id': self.dim.id,
                'justification': 'New cost line for the growth team.'})
        # duplicate check blocks, names the similar value
        with self.assertRaises(BeastProcError) as cm:
            req.action_submit()
        self.assertEqual(cm.exception.beast_code, 'MDM-001')
        self.assertIn('Marketing Ops KSA', str(cm.exception))
        # override → submitted, override stamped
        req.duplicate_override = True
        req.action_submit()
        self.assertEqual(req.state, 'business_owner')
        self.assertIn('OVERRIDDEN', req.duplicate_note)
        # role gates: the requester holds no endorsement authority
        with self.assertRaises(BeastProcError):
            req.action_business_approve()
        req.with_user(self.business).action_business_approve()
        self.assertEqual(req.state, 'fpa_review')
        req.with_user(self.fpa).write({'value_group_id': self.group.id})
        req.with_user(self.fpa).action_fpa_approve()
        self.assertEqual(req.state, 'master_data')
        # publish is the ONLY step that touches master data
        req.with_user(self.fpa).action_publish()
        self.assertEqual(req.state, 'published')
        value = self.env['account.analytic.account'].search(
            [('name', '=', 'Marketing Ops'),
             ('group_id', '=', self.group.id)])
        self.assertEqual(len(value), 1)
        self.assertTrue(req.published_value_ref)
        for code in ('MDR-SUBMIT', 'MDR-BUSINESS-OK', 'MDR-FPA-OK',
                     'MDR-PUBLISH'):
            self.assertTrue(self._audits(req, code), 'missing %s' % code)

    def test_mdr_reactivation_and_bu(self):
        archived = self.env['account.analytic.account'].create({
            'name': 'Legacy Season', 'group_id': self.group.id,
            'active': False})
        req = self.env['beast.master.request'].create({
            'name': 'Legacy Season', 'request_type': 'reactivation',
            'existing_value_id': archived.id,
            'justification': 'Season restarts next quarter.'})
        req.action_submit()
        req.with_user(self.business).action_business_approve()
        req.with_user(self.fpa).action_fpa_approve()
        req.with_user(self.fpa).action_publish()
        self.assertTrue(archived.active)
        # BU variant creates the department at publish
        bu = self.env['beast.master.request'].create({
            'name': 'Growth Division X', 'request_type': 'bu',
            'justification': 'New org unit.'})
        bu.action_submit()
        bu.with_user(self.business).action_business_approve()
        bu.with_user(self.fpa).action_fpa_approve()
        bu.with_user(self.fpa).action_publish()
        self.assertTrue(self.env['hr.department'].search(
            [('name', '=', 'Growth Division X')]))

    def test_mdr_rejection_requires_reason(self):
        req = self.env['beast.master.request'].create({
            'name': 'Rejectable', 'request_type': 'bu',
            'justification': 'x'})
        req.action_submit()
        with self.assertRaises(BeastProcError):
            req.with_user(self.business).action_reject()
        req.rejection_reason = 'Belongs under an existing BU.'
        req.with_user(self.business).action_reject()
        self.assertEqual(req.state, 'rejected')
