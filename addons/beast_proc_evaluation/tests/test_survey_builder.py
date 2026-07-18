# -*- coding: utf-8 -*-
"""Engagement-survey builder (re-engineering batch 10): the bespoke drag-drop
builder authors native survey.survey questions through the server API. Tests
the load/save round-trip, edit/delete/reorder and template copy (the JS is
the authoring surface; storage is Odoo's survey engine)."""
from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install', 'beast_proc')
class TestEngagementBuilder(TransactionCase):

    def _survey(self, title='Vendor Engagement'):
        return self.env['survey.survey'].create({'title': title})

    def test_save_load_roundtrip_all_kinds(self):
        survey = self._survey()
        payload = [
            {'id': False, 'kind': 'section', 'title': 'Company',
             'required': False, 'answers': []},
            {'id': False, 'kind': 'text', 'title': 'Company name',
             'required': True, 'answers': []},
            {'id': False, 'kind': 'textarea', 'title': 'Capability summary',
             'required': False, 'answers': []},
            {'id': False, 'kind': 'yesno', 'title': 'ISO 9001 certified?',
             'required': True, 'answers': []},
            {'id': False, 'kind': 'choice', 'title': 'Region',
             'required': False, 'answers': ['GCC', 'MENA', 'Global']},
            {'id': False, 'kind': 'multichoice', 'title': 'Services',
             'required': False, 'answers': ['Audio', 'Lighting', 'Video']},
            {'id': False, 'kind': 'rating', 'title': 'Self-rated capability',
             'required': False, 'answers': []},
            {'id': False, 'kind': 'number', 'title': 'Years in business',
             'required': False, 'answers': []},
        ]
        result = survey.beast_builder_save('Vendor Engagement v2', payload)
        self.assertEqual(result['title'], 'Vendor Engagement v2')
        self.assertEqual(
            [q['kind'] for q in result['questions']],
            ['section', 'text', 'textarea', 'yesno', 'choice',
             'multichoice', 'rating', 'number'])
        self.assertTrue(result['questions'][3]['required'])
        self.assertEqual(result['questions'][3]['answers'], ['Yes', 'No'])
        self.assertEqual(result['questions'][4]['answers'],
                         ['GCC', 'MENA', 'Global'])
        self.assertEqual(result['questions'][6]['answers'],
                         ['1', '2', '3', '4', '5'])
        # native survey.question records back the builder (pages + questions)
        self.assertEqual(len(survey.question_and_page_ids), 8)
        self.assertEqual(
            len(survey.question_and_page_ids.filtered('is_page')), 1)

    def test_edit_delete_reorder(self):
        survey = self._survey('E')
        r = survey.beast_builder_save('E', [
            {'id': False, 'kind': 'text', 'title': 'A', 'required': False,
             'answers': []},
            {'id': False, 'kind': 'text', 'title': 'B', 'required': False,
             'answers': []},
        ])
        ids = [q['id'] for q in r['questions']]
        # keep only the first, edited to a long-text required question
        r2 = survey.beast_builder_save('E', [
            {'id': ids[0], 'kind': 'textarea', 'title': 'A2',
             'required': True, 'answers': []},
        ])
        self.assertEqual(len(r2['questions']), 1)
        q = r2['questions'][0]
        self.assertEqual(q['id'], ids[0])           # updated, not recreated
        self.assertEqual(q['kind'], 'textarea')
        self.assertEqual(q['title'], 'A2')
        self.assertTrue(q['required'])
        self.assertFalse(
            self.env['survey.question'].browse(ids[1]).exists())  # deleted

    def test_open_builder_marks_engagement_and_returns_action(self):
        survey = self._survey()
        act = survey.action_open_engagement_builder()
        self.assertTrue(survey.is_engagement)
        self.assertEqual(act['tag'], 'beast_engagement_survey_builder')
        self.assertEqual(act['params']['survey_id'], survey.id)

    def test_template_copy(self):
        tmpl = self.env['survey.survey'].create({
            'title': 'Standard Engagement', 'is_engagement': True,
            'is_engagement_template': True})
        tmpl.beast_builder_save('Standard Engagement', [
            {'id': False, 'kind': 'text', 'title': 'Q1', 'required': False,
             'answers': []}])
        act = tmpl.action_copy_engagement_template()
        copy = self.env['survey.survey'].browse(act['res_id'])
        self.assertTrue(copy.is_engagement)
        self.assertFalse(copy.is_engagement_template)
        self.assertEqual(len(copy.question_ids), 1)
