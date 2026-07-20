# -*- coding: utf-8 -*-
"""Catalogue tests (flow 9.1: request → task/audit, approve/reject,
availability rule, role-gated publication, sequence)."""
from datetime import timedelta

from odoo import fields
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError


@tagged('post_install', '-at_install', 'beast_proc')
class TestCatalogueRequest(TransactionCase):

    def setUp(self):
        super().setUp()
        self.requester = self.env['res.users'].create({
            'name': 'Cat Requester', 'login': 'beast_cat_requester', 'email': 'beast_cat_requester@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id,
                                  self.env.ref('beast_proc_core.group_role_requester').id])],
        })
        self.cat_manager = self.env['res.users'].create({
            'name': 'Cat Manager', 'login': 'beast_cat_manager', 'email': 'beast_cat_manager@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_role_category_manager').id])],
        })

    def _make_request(self, **vals):
        base = {
            'name': 'LED Wall Panels',
            'justification': 'Needed for the main-stage screen build.',
            'pr_line_ref': 'PR/26/00042#3',
        }
        base.update(vals)
        return self.env['beast.catalogue.request'].with_user(self.requester).create(base)

    def test_request_creates_task_and_audit(self):
        """New item request creates a Category-Manager task (SLA 16 wh) and
        the CAT-REQUEST audit event (acceptance criterion, flow 9.1)."""
        request = self._make_request()
        self.assertEqual(request.state, 'new')
        task = self.env['beast.task'].search([
            ('model_name', '=', 'beast.catalogue.request'),
            ('res_id', '=', request.id)])
        self.assertEqual(len(task), 1)
        self.assertEqual(task.role_group_id,
                         self.env.ref('beast_proc_core.group_role_category_manager'))
        self.assertEqual(task.sla_hours, 16)
        self.assertTrue(task.deadline)
        audit = self.env['beast.audit.event'].search([
            ('model_name', '=', 'beast.catalogue.request'),
            ('res_id', '=', request.id),
            ('action_code', '=', 'CAT-REQUEST')])
        self.assertTrue(audit)

    def test_request_routes_to_specific_category_manager(self):
        """Batch D2 (gap [965]): when the suggested spend-pool node has an
        owning category manager, the request task is pre-assigned to THAT
        manager (still in the role pool); no owner → whole pool."""
        pool = self.env['beast.spend.pool'].create({
            'code': 'D2-DOM', 'name': 'D2 Domain', 'level': 'domain',
            'category_manager_id': self.cat_manager.id})
        request = self._make_request(suggested_spend_pool_id=pool.id)
        task = self.env['beast.task'].search([
            ('model_name', '=', 'beast.catalogue.request'),
            ('res_id', '=', request.id)])
        self.assertEqual(task.assignee_id, self.cat_manager)
        self.assertEqual(task.role_group_id, self.env.ref(
            'beast_proc_core.group_role_category_manager'))
        # no owning manager → task stays an unassigned pool ticket
        req2 = self._make_request()
        task2 = self.env['beast.task'].search([
            ('model_name', '=', 'beast.catalogue.request'),
            ('res_id', '=', req2.id)])
        self.assertFalse(task2.assignee_id)

    def test_provisional_item_routes_to_specific_category_manager(self):
        """Batch D2: the inline provisional-item classify task is pre-assigned
        to the spend-pool node's category manager when set."""
        pool = self.env['beast.spend.pool'].create({
            'code': 'D2-DOM2', 'name': 'D2 Domain 2', 'level': 'domain',
            'category_manager_id': self.cat_manager.id})
        item = self.env['beast.catalogue.item'].create_provisional(
            name='D2 Widget', spend_pool=pool, origin='d2-test')
        task = self.env['beast.task'].search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id)])
        self.assertEqual(task.assignee_id, self.cat_manager)

    def _fpa_user(self):
        return self.env['res.users'].create({
            'name': 'Cat FPA', 'login': 'beast_cat_fpa',
            'email': 'beast_cat_fpa@beast.test',
            'groups_id': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref(
                    'beast_proc_core.group_role_budget_approver').id])],
        })

    def test_approve_creates_draft_item_and_links_it(self):
        """Procurement validation creates the draft item and hands the
        request to FP&A (financial mapping) — no longer straight to
        approved."""
        request = self._make_request()
        request.with_user(self.cat_manager).action_review()
        self.assertEqual(request.state, 'in_review')
        request.with_user(self.cat_manager).action_approve()
        self.assertEqual(request.state, 'financial_mapping')
        item = request.created_item_id
        self.assertTrue(item)
        self.assertEqual(item.state, 'draft')
        self.assertEqual(item.name, request.name)
        self.assertTrue(item.code.startswith('CAT/'))
        # the FP&A worklist ticket exists
        task = self.env['beast.task'].sudo().search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id),
            ('status', '=', 'open')])
        self.assertEqual(task.role_group_id, self.env.ref(
            'beast_proc_core.group_role_budget_approver'))

    def test_fpa_mapping_publishes_and_completes_cycle(self):
        fpa = self._fpa_user()
        request = self._make_request()
        request.with_user(self.cat_manager).action_review()
        request.with_user(self.cat_manager).action_approve()
        item = request.created_item_id
        # mapping without the GL is refused (FD-001)
        with self.assertRaises(BeastProcError) as ctx:
            request.with_user(fpa).action_complete_mapping()
        self.assertEqual(ctx.exception.beast_code, 'FD-001')
        # FP&A assigns GL + a dimension default, completes the mapping
        gl = self.env['account.account'].search([], limit=1)
        aa = self.env['account.analytic.account'].create(
            {'name': 'CAT-MAP', 'code': 'CATMAP'})
        item.sudo().write({'gl_account_id': gl.id,
                           'analytic_account_ids_level_1': aa.id})
        request.with_user(fpa).action_complete_mapping()
        self.assertEqual(request.state, 'approved')
        self.assertEqual(item.state, 'published')
        # a non-FP&A user cannot complete the mapping
        request2 = self._make_request(name='Second Item')
        request2.with_user(self.cat_manager).action_approve()
        with self.assertRaises(BeastProcError):
            request2.with_user(self.cat_manager).action_complete_mapping()

    def test_budget_exception_path_blocks_until_reviewed(self):
        if 'beast.exception.register' not in self.env:
            self.skipTest('exception register module not installed')
        fpa = self._fpa_user()
        request = self._make_request()
        request.with_user(self.cat_manager).action_approve()
        item = request.created_item_id
        gl = self.env['account.account'].search([], limit=1)
        item.sudo().write({'gl_account_id': gl.id})
        # amount + reason are mandatory for the exception
        with self.assertRaises(BeastProcError):
            request.with_user(fpa).action_request_budget_exception()
        # FP&A fills the exception fields (write ACL granted to the role)
        request.with_user(fpa).write(
            {'exception_amount': 250000.0,
             'exception_reason': 'No budget line covers LED walls this '
                                 'FY.'})
        request.with_user(fpa).action_request_budget_exception()
        self.assertEqual(request.state, 'budget_exception')
        entry = request._exception_entry()
        self.assertTrue(entry)
        self.assertEqual(entry.state, 'open')
        # mapping is blocked while the exception is OPEN
        with self.assertRaises(BeastProcError) as ctx:
            request.with_user(fpa).action_complete_mapping()
        self.assertEqual(ctx.exception.beast_code, 'THR-001')
        # reviewed exception unblocks the publication
        entry.action_mark_reviewed()
        request.with_user(fpa).action_complete_mapping()
        self.assertEqual(request.state, 'approved')
        self.assertEqual(item.state, 'published')

    def test_reject_requires_reason(self):
        request = self._make_request()
        with self.assertRaises(BeastProcError):
            request.with_user(self.cat_manager).action_reject()
        request.with_user(self.cat_manager).action_reject(reason='Duplicate of existing item')
        self.assertEqual(request.state, 'rejected')
        self.assertEqual(request.rejection_reason, 'Duplicate of existing item')


@tagged('post_install', '-at_install', 'beast_proc')
class TestCatalogueItem(TransactionCase):

    def setUp(self):
        super().setUp()
        self.plain_user = self.env['res.users'].create({
            'name': 'Plain BEAST User', 'login': 'beast_cat_plain', 'email': 'beast_cat_plain@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_beast_user').id])],
        })
        self.cat_manager = self.env['res.users'].create({
            'name': 'Cat Manager 2', 'login': 'beast_cat_manager2', 'email': 'beast_cat_manager2@beast.test',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('beast_proc_core.group_role_category_manager').id])],
        })

    def test_sequence_code_assigned(self):
        item = self.env['beast.catalogue.item'].create({'name': 'Seq Test Item'})
        self.assertTrue(item.code.startswith('CAT/'))
        self.assertIn('[%s]' % item.code, item.display_name)

    def test_publish_requires_role(self):
        item = self.env['beast.catalogue.item'].create({'name': 'Role Gate Item'})
        with self.assertRaises((AccessError, BeastProcError)):
            item.with_user(self.plain_user).action_publish()
        item.with_user(self.cat_manager).action_publish()
        self.assertEqual(item.state, 'published')
        self.assertEqual(item.version, 1)
        # republish (after archive) bumps the version + audits
        item.with_user(self.cat_manager).action_archive()
        self.assertEqual(item.state, 'archived')
        item.with_user(self.cat_manager).action_publish()
        self.assertEqual(item.version, 2)
        codes = self.env['beast.audit.event'].search([
            ('model_name', '=', 'beast.catalogue.item'),
            ('res_id', '=', item.id)]).mapped('action_code')
        self.assertIn('CAT-PUBLISH', codes)
        self.assertIn('CAT-ARCHIVE', codes)

    def test_is_available_for_window_context_company(self):
        today = fields.Date.context_today(self.env['beast.catalogue.item'])
        company = self.env.company
        other_company = self.env['res.company'].create({'name': 'Other Co (test)'})
        item = self.env['beast.catalogue.item'].create({
            'name': 'Availability Item',
            'context_applicability': 'corporate',
            'visible_from': today - timedelta(days=1),
            'visible_to': today + timedelta(days=1),
        })
        # draft → never available
        self.assertFalse(item.is_available_for(company, 'corporate', today))
        item.action_publish()
        self.assertTrue(item.is_available_for(company, 'corporate', today))
        # context mismatch
        self.assertFalse(item.is_available_for(company, 'event', today))
        # outside the visibility window
        self.assertFalse(item.is_available_for(company, 'corporate',
                                               today + timedelta(days=5)))
        self.assertFalse(item.is_available_for(company, 'corporate',
                                               today - timedelta(days=5)))
        # company restriction: empty = all; set = members only
        item.company_ids = [(6, 0, other_company.ids)]
        self.assertFalse(item.is_available_for(company, 'corporate', today))
        self.assertTrue(item.is_available_for(other_company, 'corporate', today))
        # archived → never available
        item.company_ids = [(5, 0, 0)]
        item.action_archive()
        self.assertFalse(item.is_available_for(company, 'corporate', today))

    def test_sample_seed_items_published_and_usable(self):
        laptop = self.env.ref('beast_proc_catalogue.catalogue_item_sample_laptop')
        cleaning = self.env.ref('beast_proc_catalogue.catalogue_item_sample_cleaning')
        generator = self.env.ref('beast_proc_catalogue.catalogue_item_sample_generator')
        self.assertTrue(laptop.is_available_for(self.env.company, 'corporate'))
        self.assertTrue(laptop.is_available_for(self.env.company, 'event'))
        self.assertTrue(cleaning.is_available_for(self.env.company, 'corporate'))
        self.assertFalse(cleaning.is_available_for(self.env.company, 'event'))
        self.assertTrue(generator.is_available_for(self.env.company, 'event'))
        self.assertFalse(generator.is_available_for(self.env.company, 'corporate'))
