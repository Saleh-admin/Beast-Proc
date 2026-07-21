# -*- coding: utf-8 -*-
"""Track E1 — Operational Addendum config model (cost-sheet-era RFP definition).

Covers the append-only version chain, Tender-Administrator publish gate,
publish-requires-a-classification rule, published-content immutability, and the
new-version copy of questions + classifications.
"""
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestOperationalAddendum(TransactionCase):

    def setUp(self):
        super().setUp()
        ref = self.env.ref
        self.tender_admin = self.env['res.users'].create({
            'name': 'OADD Tender Admin', 'login': 'beast_oadd_tadmin',
            'email': 'beast_oadd_tadmin@beast.test',
            'groups_id': [(6, 0, [
                ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id,
                ref('beast_proc_core.group_role_tender_admin').id])],
        })
        self.buyer = self.env['res.users'].create({
            'name': 'OADD Buyer', 'login': 'beast_oadd_buyer',
            'email': 'beast_oadd_buyer@beast.test',
            'groups_id': [(6, 0, [
                ref('base.group_user').id,
                ref('beast_proc_core.group_beast_user').id,
                ref('beast_proc_core.group_role_buyer').id])],
        })
        # top-level 'domain' pool needs no parent (level-consistency guard)
        self.pool = self.env['beast.spend.pool'].sudo().create({
            'code': 'OADD-CLEAN', 'name': 'Cleaning', 'level': 'domain'})

    def _draft_addendum(self):
        add = self.env['beast.operational.addendum'].with_user(
            self.tender_admin).create({
                'name': 'Cleaning RFP', 'code': 'OADD-RFP-CLEAN',
                'rfp_title': 'Cleaning',
                'category_package_code': 'I.2.4'})
        self.env['beast.operational.addendum.question'].with_user(
            self.tender_admin).create({
                'addendum_id': add.id, 'name': 'Supplier Point of Origin',
                'question_type': 'text', 'envelope': 'technical'})
        cls = self.env['beast.addendum.classification'].with_user(
            self.tender_admin).create({
                'addendum_id': add.id, 'name': '01 BOH',
                'spend_pool_id': self.pool.id})
        self.env['beast.addendum.classification.line'].with_user(
            self.tender_admin).create({
                'classification_id': cls.id, 'name': 'Manager'})
        return add

    def test_publish_requires_tender_admin(self):
        add = self._draft_addendum()
        with self.assertRaises(BeastProcError) as err:
            add.with_user(self.buyer).action_publish()
        self.assertIn('APR-001', str(err.exception))

    def test_publish_requires_a_classification(self):
        add = self.env['beast.operational.addendum'].with_user(
            self.tender_admin).create({'name': 'Empty RFP'})
        with self.assertRaises(BeastProcError) as err:
            add.with_user(self.tender_admin).action_publish()
        self.assertIn('TND-001', str(err.exception))

    def test_publish_then_content_immutable(self):
        add = self._draft_addendum()
        add.with_user(self.tender_admin).action_publish()
        self.assertEqual(add.state, 'published')
        # published content is immutable — a new question is refused
        with self.assertRaises(BeastProcError) as err:
            self.env['beast.operational.addendum.question'].with_user(
                self.tender_admin).create({
                    'addendum_id': add.id, 'name': 'Late question',
                    'envelope': 'technical'})
        self.assertIn('TND-001', str(err.exception))
        # and a header field write is refused
        with self.assertRaises(BeastProcError):
            add.with_user(self.tender_admin).write({'rfp_title': 'tamper'})

    def test_new_version_copies_content_onto_fresh_draft(self):
        add = self._draft_addendum()
        add.with_user(self.tender_admin).action_publish()
        action = add.with_user(self.tender_admin).action_new_version()
        new = self.env['beast.operational.addendum'].browse(action['res_id'])
        self.assertEqual(new.version, add.version + 1)
        self.assertEqual(new.state, 'draft')
        self.assertEqual(len(new.question_ids), len(add.question_ids))
        self.assertEqual(len(new.classification_ids), len(add.classification_ids))
        self.assertEqual(
            len(new.classification_ids.line_ids), len(add.classification_ids.line_ids))
        # the draft copy is editable again
        new.with_user(self.tender_admin).write({'rfp_title': 'Cleaning v2'})
        self.assertEqual(new.rfp_title, 'Cleaning v2')
