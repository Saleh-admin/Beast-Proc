# -*- coding: utf-8 -*-
"""The submit→estimate glue: submitting a typed addendum response
auto-creates its internal estimate (one per response) and runs a first
derivation pass. Reuses the Arkaz fixture."""
from odoo.tests.common import tagged

from .test_arkaz_reconciliation import TestArkazReconciliation


@tagged('post_install', '-at_install', 'beast_proc')
class TestEstimateAutocreate(TestArkazReconciliation):

    def _complete_required(self):
        """Fill the fixture response to submittable: N/A every section
        the Arkaz facts don't cover, then answer whatever remains
        effectively required (conditional requiredness can surface new
        questions, hence the settle loop)."""
        response = self.response
        for section in response.addendum_id.section_ids.filtered(
                'vendor_visible'):
            if section.code in ('catering', 'onsite'):
                continue
            if section.allow_not_applicable:
                response.set_section_not_applicable(section, True)
        for _ in range(3):
            answers_map = {a.question_id.id: a.value_text
                           for a in response.answer_ids}
            payload = {}
            for question in response._visible_questions(answers_map):
                if not response._is_effectively_required(question,
                                                         answers_map):
                    continue
                answer = response.answer_ids.filtered(
                    lambda a: a.question_id == question)
                if answer and (answer.row_ids
                               or (answer.value_text or '').strip()):
                    continue
                if question.answer_type == 'yes_no_unsure':
                    payload[question.id] = 'no'
                elif question.answer_type == 'number':
                    payload[question.id] = '1'
                elif question.answer_type == 'date':
                    payload[question.id] = '2026-11-01'
                elif question.answer_type == 'table':
                    payload[question.id] = [
                        {c.name: '1' for c in question.column_ids}]
                else:
                    payload[question.id] = 'n/a'
            if not payload:
                return
            response.save_answers(payload)

    def test_submit_auto_creates_and_derives_estimate(self):
        self.pricelist.action_approve()
        self._complete_required()
        self.response.action_submit_response(
            portal_identity='arkaz@test.example')
        self.assertEqual(self.response.state, 'submitted')
        estimate = self.env['beast.operational.estimate'].search(
            [('response_id', '=', self.response.id)])
        self.assertTrue(estimate, 'submission must auto-create the '
                                  'internal estimate')
        self.assertEqual(estimate.state, 'draft')
        derived = estimate.line_ids.filtered(
            lambda l: l.origin == 'derived')
        self.assertTrue(derived, 'the first derivation pass must run')
        self.assertTrue(estimate.section_ids)
        # the workspace entry point converges on the SAME estimate
        self.assertEqual(
            self.env['beast.operational.estimate'].get_or_create_for(
                self.response), estimate)
