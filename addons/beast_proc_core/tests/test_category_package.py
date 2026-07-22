# -*- coding: utf-8 -*-
"""Track E4 — Category Package (configurable required-documents set)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestCategoryPackage(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Pkg = self.env['beast.category.package']
        self.dept = self.env['hr.department'].create({'name': 'Site Ops'})
        # global (any context, any department)
        self.glob = self.Pkg.create({
            'name': 'Global default', 'context_type': 'both',
            'line_ids': [(0, 0, {'doc_type': 'specification',
                                 'name': 'Scope of Work', 'mandatory': True})]})
        # event-context scoped
        self.evt = self.Pkg.create({
            'name': 'Event pack', 'context_type': 'event',
            'line_ids': [(0, 0, {'doc_type': 'certificate',
                                 'name': 'Insurance', 'mandatory': True}),
                         (0, 0, {'doc_type': 'report',
                                 'name': 'H&S plan', 'mandatory': False})]})
        # department + event scoped (most specific)
        self.dept_pkg = self.Pkg.create({
            'name': 'Site Ops event pack', 'context_type': 'event',
            'department_id': self.dept.id,
            'line_ids': [(0, 0, {'doc_type': 'declaration',
                                 'name': 'CoI declaration', 'mandatory': True})]})

    def test_required_doc_type_codes(self):
        self.assertEqual(set(self.evt.required_doc_type_codes()),
                         {'certificate', 'report'})
        self.assertEqual(self.evt.required_doc_type_codes(mandatory_only=True),
                         ['certificate'])

    def test_resolve_closest_match(self):
        # department + context beats context-only beats global
        self.assertEqual(
            self.Pkg.resolve_for(context_type='event', department=self.dept),
            self.dept_pkg)
        # event context, different department → the event-scoped (not dept) wins
        other_dept = self.env['hr.department'].create({'name': 'Marketing'})
        self.assertEqual(
            self.Pkg.resolve_for(context_type='event', department=other_dept),
            self.evt)
        # corporate context → only the global 'both' applies
        self.assertEqual(
            self.Pkg.resolve_for(context_type='corporate', department=self.dept),
            self.glob)

    def test_addendum_can_reference_package(self):
        add = self.env['beast.operational.addendum'].sudo().create({
            'name': 'RFP with docs', 'category_package_id': self.evt.id})
        self.assertEqual(add.category_package_id, self.evt)
