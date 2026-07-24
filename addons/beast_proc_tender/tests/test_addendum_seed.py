# -*- coding: utf-8 -*-
"""R4.2 — the day-one seed: the canonical typed template is published
and the Cleaning applicability package resolves through it
(estimation spec §3/§7)."""
from odoo import fields
from odoo.tests.common import TransactionCase, tagged

CANONICAL_SECTIONS = [
    'event_essentials', 'supplier_info', 'shipping_mdlbeast',
    'shipping_supplier', 'storage', 'crew', 'transport', 'catering',
    'onsite', 'plant', 'insurance', 'hse', 'additional']


@tagged('post_install', '-at_install', 'beast_proc')
class TestAddendumSeed(TransactionCase):

    def setUp(self):
        super().setUp()
        self.addendum = self.env.ref('beast_proc_tender.oa_std_v2')

    def test_seed_is_published_and_canonical(self):
        self.assertEqual(self.addendum.state, 'published')
        self.assertEqual(self.addendum.schema_version, 2)
        codes = self.addendum.section_ids.sorted('sequence').mapped('code')
        self.assertEqual(codes, CANONICAL_SECTIONS)
        # resolvable by code — the applicability freeze path
        resolved = self.env['beast.operational.addendum'].resolve_by_code(
            'OA-STD')
        self.assertEqual(resolved, self.addendum)
        # the section navigator order is the spec's (§2.1)
        crew = self.addendum.section_ids.filtered(
            lambda s: s.code == 'crew')
        self.assertEqual(crew.owner_team, 'travel')
        self.assertTrue(crew.repeatable)
        # the crew table carries the §3.6 row shape
        table = crew.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        names = table.column_ids.mapped('name')
        for expected in ('Job Title or Category', 'Locality',
                         'Crew Quantity', 'Visa Quantity',
                         'Single Hotel Room Quantity'):
            self.assertIn(expected, names)

    def test_gate_questions_condition_their_tables(self):
        shipping = self.addendum.section_ids.filtered(
            lambda s: s.code == 'shipping_mdlbeast')
        gate = shipping.question_typed_ids.sorted('sequence')[0]
        table = shipping.question_typed_ids.filtered(
            lambda q: q.answer_type == 'table')
        self.assertEqual(gate.answer_type, 'yes_no_unsure')
        self.assertTrue(gate.clarify_on_unsure)
        self.assertEqual(table.condition_question_id, gate)
        self.assertEqual(table.condition_answer, 'yes')

    def test_cleaning_package_resolves(self):
        profile = self.env.ref(
            'beast_proc_tender.event_profile_major_festival')
        today = fields.Date.context_today(self.env['res.users'])
        event = self.env['beast.event'].create({
            'name': 'R42 Festival', 'event_profile_id': profile.id,
            'date_start': today, 'date_end': today})
        pool = self.env.ref('beast_proc_core.sp_d07_c3_s1')  # Event cleaning
        res = self.env['beast.addendum.applicability'].resolve(event, pool)
        self.assertTrue(res['required'])
        self.assertEqual(res['template'], self.addendum)
        self.assertIn('OA-STD', res['reason'])
