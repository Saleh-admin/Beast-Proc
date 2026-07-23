# -*- coding: utf-8 -*-
"""R1.1 — L1 financial control: only the top-level Spend Domain owns the
default GL; descendants inherit; setting it lower raises (L1 spec §2)."""
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestSpendPoolFinancialControl(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Pool = self.env['beast.spend.pool']
        self.gl = self.env['account.account'].create({
            'code': 'R1GL01', 'name': 'R1 Domain GL',
            'user_type_id': self.env.ref(
                'account.data_account_type_expenses').id})
        self.dom = self.Pool.create({
            'code': 'R1F-DOM', 'name': 'R1F Domain', 'level': 'domain',
            'default_gl_account_id': self.gl.id})
        self.cat = self.Pool.create({
            'code': 'R1F-CAT', 'name': 'R1F Category', 'level': 'category',
            'parent_id': self.dom.id})
        self.sub = self.Pool.create({
            'code': 'R1F-SUB', 'name': 'R1F Sub', 'level': 'subcategory',
            'parent_id': self.cat.id})

    def test_descendants_inherit_the_domain_gl(self):
        self.assertEqual(self.sub.effective_gl_account(), self.gl)
        self.assertEqual(self.cat.effective_gl_account(), self.gl)
        self.assertEqual(self.dom.effective_gl_account(), self.gl)

    def test_gl_settable_only_on_the_domain(self):
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.cat.write({'default_gl_account_id': self.gl.id})
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.sub.write({'default_gl_account_id': self.gl.id})

    def test_unconfigured_domain_resolves_empty(self):
        bare = self.Pool.create({
            'code': 'R1F-BARE', 'name': 'R1F Bare', 'level': 'domain'})
        child = self.Pool.create({
            'code': 'R1F-BC', 'name': 'R1F Bare Cat', 'level': 'category',
            'parent_id': bare.id})
        # empty, never wrong — the R1.2 consumption gate raises with
        # guidance when a requester line resolves through an unready domain
        self.assertFalse(child.effective_gl_account())
