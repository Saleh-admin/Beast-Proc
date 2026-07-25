# -*- coding: utf-8 -*-
"""R4.1 — the typed section layer: schema versioning, published
immutability across the whole tree, deep-copy on New Version
(estimation spec §6.1/6.2; acceptance #11)."""
from odoo.addons.beast_proc_core.models.beast_error_code import (
    BeastProcError,
)
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestAddendumTyped(TransactionCase):

    def setUp(self):
        super().setUp()
        Pool = self.env['beast.spend.pool']
        dom = Pool.create({'code': 'R41-DOM', 'name': 'R41 Domain',
                           'level': 'domain'})
        self.addendum = self.env['beast.operational.addendum'].create({
            'name': 'R41 Cleaning Addendum', 'code': 'R41-CLN',
            'classification_ids': [(0, 0, {
                'name': 'Cleaning', 'spend_pool_id': dom.id})],
        })
        self.section = self.env['beast.addendum.section'].create({
            'addendum_id': self.addendum.id,
            'code': 'shipping_mdlbeast',
            'name': 'MDLBEAST-Provided Shipping',
            'repeatable': True, 'owner_team': 'logistics'})
        self.gate_q = self.env['beast.addendum.typed.question'].create({
            'section_id': self.section.id, 'sequence': 1,
            'name': 'Does any of this scope require shipment by '
                    'MDLBEAST?',
            'answer_type': 'yes_no_unsure', 'required': True,
            'cost_relevant': True, 'clarify_on_unsure': True})
        self.table_q = self.env['beast.addendum.typed.question'].create({
            'section_id': self.section.id, 'sequence': 2,
            'name': 'Cargo requirements',
            'answer_type': 'table', 'cost_relevant': True,
            'condition_question_id': self.gate_q.id,
            'condition_answer': 'yes',
            'column_ids': [
                (0, 0, {'name': 'Cargo description',
                        'column_type': 'text', 'required': True}),
                (0, 0, {'name': 'Approximate weight (kg)',
                        'column_type': 'number'}),
                (0, 0, {'name': 'Required delivery date onsite',
                        'column_type': 'date'}),
                (0, 0, {'name': 'Hazardous / special handling',
                        'column_type': 'boolean'}),
            ]})

    def test_schema_version_derives_from_sections(self):
        self.assertEqual(self.addendum.schema_version, 2)
        flat = self.env['beast.operational.addendum'].create(
            {'name': 'R41 Flat', 'code': 'R41-FLAT'})
        self.assertEqual(flat.schema_version, 1)

    def test_published_tree_is_immutable(self):
        self.addendum.action_publish()
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.section.write({'name': 'renamed'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.gate_q.write({'required': False})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.table_q.column_ids[0].write({'name': 'tampered'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.env['beast.addendum.section'].create({
                'addendum_id': self.addendum.id,
                'code': 'late', 'name': 'Late Section'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.table_q.column_ids[0].unlink()

    def test_new_version_deep_copies_the_typed_tree(self):
        self.addendum.action_publish()
        action = self.addendum.action_new_version()
        new = self.env['beast.operational.addendum'].browse(
            action['res_id'])
        self.assertEqual(new.version, 2)
        self.assertEqual(new.state, 'draft')
        self.assertEqual(new.schema_version, 2)
        # the CODE travels with the version — resolve_by_code must pick
        # the latest published (user-review find 2026-07-25: code was
        # copy=False, so corrected versions were unreachable); and the
        # copied conditions REMAP onto the new tree instead of pointing
        # at the source version's gates
        self.assertEqual(new.code, self.addendum.code)
        new_gate = new.section_ids.question_typed_ids.filtered(
            lambda q: q.answer_type == 'yes_no_unsure')
        new_table_q = new.section_ids.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        self.assertEqual(new_table_q.condition_question_id, new_gate)
        self.assertNotEqual(new_table_q.condition_question_id,
                            self.gate_q)
        self.assertEqual(len(new.section_ids), 1)
        new_section = new.section_ids
        self.assertEqual(new_section.code, 'shipping_mdlbeast')
        self.assertEqual(len(new_section.question_typed_ids), 2)
        new_table = new_section.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        self.assertEqual(len(new_table.column_ids), 4)
        # the copy is editable; the published original still is not
        new_section.write({'instructions': 'v2 guidance'})
        with self.assertRaises(BeastProcError), self.env.cr.savepoint():
            self.section.write({'instructions': 'tamper'})

    def test_envelope_never_offers_commercial(self):
        """N1: the addendum captures facts — priced content lives only
        in the Commercial envelope elsewhere."""
        field = self.env['beast.addendum.typed.question']._fields[
            'envelope']
        keys = [k for k, _label in field.selection]
        self.assertEqual(set(keys), {'administrative', 'technical'})
