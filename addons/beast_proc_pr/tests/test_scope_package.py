# -*- coding: utf-8 -*-
"""Scope Package + document consolidation (procurement-automation batch 7,
ticket req 11)."""
import base64

from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestScopePackage(TransactionCase):

    DOC_B64 = base64.b64encode(b'scope package content').decode()

    def setUp(self):
        super().setUp()
        self.laptop = self.env.ref(
            'beast_proc_catalogue.catalogue_item_sample_laptop')

    def _pr_with_doc(self):
        pr = self.env['beast.proc.request'].create({
            'context_type': 'corporate', 'org_unit_ref': 'BU-SP',
            'scope_of_work_file': self.DOC_B64,
            'scope_of_work_filename': 'sow.pdf',
        })
        return pr

    def test_uploaded_slot_lands_in_scope_package(self):
        pr = self._pr_with_doc()
        pkg = pr.scope_package_id
        self.assertTrue(pkg)
        self.assertTrue(pkg.reference.startswith('SP/'))
        self.assertEqual(pkg.model_name, 'beast.proc.request')
        self.assertEqual(pkg.res_id, pr.id)
        # the controlled document created from the slot belongs to the package
        docs = pkg.document_ids
        self.assertTrue(docs)
        self.assertTrue(all(d.scope_package_id == pkg for d in docs))
        self.assertTrue(all(d.owner_id for d in docs))

    def test_one_package_per_record(self):
        pr = self._pr_with_doc()
        Pkg = self.env['beast.scope.package']
        p1 = Pkg.get_or_create_for(pr)
        p2 = Pkg.get_or_create_for(pr)
        self.assertEqual(p1, p2)

    def test_backfill_groups_loose_documents(self):
        # a document that predates the package (scope_package_id empty)
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate', 'org_unit_ref': 'BU-BF'})
        attachment = self.env['ir.attachment'].sudo().create({
            'name': 'legacy.pdf', 'datas': self.DOC_B64,
            'res_model': pr._name, 'res_id': pr.id})
        doc = pr.beast_attach_document(attachment, name='Legacy doc',
                                       doc_type='general')
        doc.sudo().scope_package_id = False
        self.assertFalse(doc.scope_package_id)
        migrated = self.env['beast.proc.request']._backfill_scope_packages()
        self.assertGreaterEqual(migrated, 1)
        doc.invalidate_cache(['scope_package_id'])
        self.assertTrue(doc.scope_package_id)
        self.assertEqual(doc.scope_package_id.res_id, pr.id)
        # idempotent second run doesn't duplicate the package
        Pkg = self.env['beast.scope.package']
        self.assertEqual(Pkg.search_count(
            [('model_name', '=', pr._name), ('res_id', '=', pr.id)]), 1)

    def test_add_scope_document_button(self):
        pr = self.env['beast.proc.request'].create(
            {'context_type': 'corporate', 'org_unit_ref': 'BU-SD'})
        wiz = self.env['beast.scope.document.wizard'].with_context(
            active_id=pr.id).create({
                'pr_id': pr.id, 'name': 'HSE Plan',
                'description': 'Health & safety method statement',
                'doc_type': 'specification'})
        wiz.action_add()
        pkg = pr.scope_package_id
        self.assertTrue(pkg)
        doc = pkg.document_ids.filtered(lambda d: d.name == 'HSE Plan')
        self.assertEqual(len(doc), 1)
        self.assertEqual(doc.doc_type, 'specification')
        self.assertEqual(doc.notes, 'Health & safety method statement')
        self.assertTrue(doc.attachment_id)
