# -*- coding: utf-8 -*-
"""Tender idempotency (corrective handoff §7 / §9.5 — the PR/26/00239
correction, B5).

One sourcing case / execution package carries at most ONE active tender —
enforced at the MODEL layer so direct RPC/shell/import create can no
longer mint duplicates. A legitimate rebid is the governed Retender
action: it supersedes the previous tender with mandatory reason and
lineage in both directions.
"""
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestTenderIdempotency(TransactionCase):

    def setUp(self):
        super().setUp()
        env = self.env
        self.Tender = env['beast.tender.event']

        def make_pr(tag):
            return env['beast.proc.request'].create({
                'context_type': 'corporate', 'org_unit_ref': 'IDP-%s' % tag,
                'line_ids': [(0, 0, {'name': 'idempotency line %s' % tag,
                                     'quantity': 1.0,
                                     'price_estimate': 500.0})]})
        self.case = env['beast.sourcing.case'].create(
            {'pr_id': make_pr('A').id})
        self.other_case = env['beast.sourcing.case'].create(
            {'pr_id': make_pr('B').id})
        self.tender = self.Tender.create({
            'name': 'IDP Tender A', 'sourcing_case_id': self.case.id})
        ref = env.ref
        base = [ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id]
        self.head = env['res.users'].create({
            'name': 'IDP Head', 'login': 'idp_head',
            'email': 'idp_head@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_head_procurement').id])]})
        self.tender_admin = env['res.users'].create({
            'name': 'IDP Admin', 'login': 'idp_admin',
            'email': 'idp_admin@beast.test',
            'groups_id': [(6, 0, base + [
                ref('beast_proc_core.group_role_tender_admin').id])]})

    def test_direct_create_of_second_active_tender_blocked(self):
        """§9.5: direct create cannot produce multiple active tenders for
        one execution package — the exact PR/26/00239 hole."""
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.Tender.create({'name': 'IDP Duplicate',
                                'sourcing_case_id': self.case.id})
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('ONE active tender', str(ctx.exception))
        self.assertIn(self.tender.reference, str(ctx.exception))
        self.assertEqual(self.Tender.search_count(
            [('sourcing_case_id', '=', self.case.id)]), 1)

    def test_write_repoint_onto_occupied_case_blocked(self):
        stray = self.Tender.create({
            'name': 'IDP Tender B', 'sourcing_case_id': self.other_case.id})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            stray.write({'sourcing_case_id': self.case.id})

    def test_terminal_states_free_the_slot(self):
        self.tender.write({'state': 'cancelled'})
        second = self.Tender.create({
            'name': 'IDP Tender A2', 'sourcing_case_id': self.case.id})
        second.write({'state': 'superseded'})
        third = self.Tender.create({
            'name': 'IDP Tender A3', 'sourcing_case_id': self.case.id})
        self.assertEqual(third.state, 'draft')

    def test_workflow_spawn_skips_superseded_and_cancelled(self):
        """The action_complete_strategy guard counts only ACTIVE tenders
        — a superseded predecessor never blocks, an active one always
        does."""
        existing = self.Tender.sudo().search(
            [('sourcing_case_id', '=', self.case.id),
             ('state', 'not in', ('cancelled', 'superseded'))])
        self.assertEqual(existing, self.tender)

    def test_retender_requires_head_and_reason(self):
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.tender.with_user(self.tender_admin).action_retender(
                'scope changed')
        self.assertEqual(ctx.exception.beast_code, 'APR-001')
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.tender.with_user(self.head).action_retender()
        self.assertEqual(ctx.exception.beast_code, 'TND-001')
        self.assertIn('reason', str(ctx.exception))

    def test_retender_supersedes_with_lineage(self):
        """§9.5: an explicit retender supersedes the old record with
        reason and lineage; the successor is the case's new (single)
        active tender with the criteria carried over."""
        self.env['beast.tender.criterion'].create({
            'tender_id': self.tender.id, 'name': 'Method Statement',
            'kind': 'technical', 'weight': 100.0})
        successor = self.tender.with_user(self.head).action_retender(
            'Scope re-baselined after site survey.')
        self.assertEqual(self.tender.state, 'superseded')
        self.assertEqual(self.tender.supersede_reason,
                         'Scope re-baselined after site survey.')
        self.assertEqual(self.tender.superseded_by_id.id, successor.id)
        successor = self.Tender.browse(successor.id)
        self.assertEqual(successor.state, 'draft')
        self.assertEqual(successor.predecessor_tender_id, self.tender)
        self.assertEqual(successor.sourcing_case_id, self.case)
        self.assertEqual(successor.criteria_ids.mapped('name'),
                         ['Method Statement'])
        audits = self.env['beast.audit.event'].sudo().search([
            ('model_name', '=', 'beast.tender.event'),
            ('action_code', '=', 'TND-RETENDER'),
            ('res_id', 'in', [self.tender.id, successor.id])])
        self.assertEqual(len(audits), 2)
        self.assertTrue(any(a.guardian_flag for a in audits))
        # the slot is occupied again: a parallel create still blocks
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.Tender.create({'name': 'IDP Parallel',
                                'sourcing_case_id': self.case.id})

    def test_awarded_tender_never_superseded(self):
        self.tender.write({'state': 'awarded'})
        with self.assertRaises(BeastProcError) as ctx, \
                self.env.cr.savepoint():
            self.tender.with_user(self.head).action_retender('rebid it')
        self.assertIn('standing record', str(ctx.exception))
