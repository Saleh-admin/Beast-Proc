# -*- coding: utf-8 -*-
"""Engagement-survey builder (re-engineering batch 10).

The primary business requirement for the configurable survey builder is the
vendor-facing ENGAGEMENT survey (project-specific questionnaire the vendor
fills once invited to a tender) — NOT the internal committee evaluation.

Storage/rendering/response reuse Odoo's native ``survey.survey`` /
``survey.question`` engine (no duplicate survey engine); this layer adds a
bespoke drag-drop authoring API (``beast_builder_load`` / ``beast_builder_save``)
that Procurement uses without developer involvement, plus engagement flags and
reusable templates.

Builder question kinds map onto native ``survey.question`` types:
    section    -> is_page                 rating   -> simple_choice 1..5
    text       -> char_box                yesno    -> simple_choice Yes/No
    textarea   -> text_box                choice   -> simple_choice
    number     -> numerical_box            multichoice -> multiple_choice
    attachment -> char_box (v14 survey has no native file question)
"""
from odoo import api, fields, models, _

#: builder kind -> native survey.question question_type (section = is_page)
KIND_TO_QT = {
    'text': 'char_box',
    'textarea': 'text_box',
    'number': 'numerical_box',
    'yesno': 'simple_choice',
    'choice': 'simple_choice',
    'multichoice': 'multiple_choice',
    'rating': 'simple_choice',
    'attachment': 'char_box',
}
YESNO = ['Yes', 'No']
RATING = ['1', '2', '3', '4', '5']


class SurveySurvey(models.Model):
    _inherit = 'survey.survey'

    is_engagement = fields.Boolean(
        string='Vendor Engagement Survey',
        help="A vendor-facing, project-specific engagement questionnaire "
             "(built with the drag-drop builder), distinct from internal "
             "committee evaluations.")
    is_engagement_template = fields.Boolean(
        string='Reusable Engagement Template',
        help="A reusable engagement survey that can be copied for a new "
             "sourcing exercise.")

    def _kind_of(self, question):
        if question.is_page:
            return 'section'
        qt = question.question_type
        if qt == 'multiple_choice':
            return 'multichoice'
        if qt == 'simple_choice':
            vals = question.suggested_answer_ids.mapped('value')
            if vals == YESNO:
                return 'yesno'
            if vals == RATING:
                return 'rating'
            return 'choice'
        return {'char_box': 'text', 'text_box': 'textarea',
                'numerical_box': 'number'}.get(qt, 'text')

    def beast_builder_load(self):
        """Return the survey and its questions for the drag-drop builder."""
        self.ensure_one()
        questions = []
        for q in self.question_and_page_ids.sorted(
                key=lambda r: (r.sequence, r.id)):
            questions.append({
                'id': q.id,
                'kind': self._kind_of(q),
                'title': q.title or '',
                'required': bool(q.constr_mandatory),
                'answers': q.suggested_answer_ids.sorted(
                    key=lambda a: (a.sequence, a.id)).mapped('value'),
            })
        return {
            'id': self.id,
            'title': self.title or '',
            'is_engagement': self.is_engagement,
            'is_engagement_template': self.is_engagement_template,
            'min_pass': self.scoring_success_min,
            'questions': questions,
            'kinds': [
                {'kind': 'section', 'label': _('Section')},
                {'kind': 'text', 'label': _('Short text')},
                {'kind': 'textarea', 'label': _('Long text')},
                {'kind': 'yesno', 'label': _('Yes / No')},
                {'kind': 'choice', 'label': _('Multiple choice (one)')},
                {'kind': 'multichoice', 'label': _('Multiple choice (many)')},
                {'kind': 'rating', 'label': _('Rating 1-5')},
                {'kind': 'number', 'label': _('Number')},
                {'kind': 'attachment', 'label': _('Attachment (note)')},
            ],
        }

    def beast_builder_save(self, title, questions, min_pass=None):
        """Reconcile the survey's questions from the builder payload
        (create / update / delete + reorder + answers). Ensures the survey is
        scored (so free-text answers are excluded natively) and records the
        minimum-to-pass on the survey config."""
        self.ensure_one()
        Question = self.env['survey.question'].sudo()
        Answer = self.env['survey.question.answer'].sudo()
        head = {}
        if title and title != self.title:
            head['title'] = title
        # a weighted/engagement survey is scored: native scoring drops
        # free-text (char_box/text_box) automatically
        if self.scoring_type == 'no_scoring':
            head['scoring_type'] = 'scoring_without_answers'
        if min_pass is not None:
            head['scoring_success_min'] = float(min_pass)
        if head:
            self.sudo().write(head)
        keep_ids = []
        for idx, q in enumerate(questions or []):
            kind = q.get('kind') or 'text'
            vals = {
                'survey_id': self.id,
                'title': q.get('title') or _('Untitled'),
                'sequence': idx,
                'is_page': kind == 'section',
                'constr_mandatory': bool(q.get('required')) and
                kind != 'section',
            }
            if kind != 'section':
                vals['question_type'] = KIND_TO_QT.get(kind, 'char_box')
            qid = q.get('id')
            rec = Question.browse(qid) if isinstance(qid, int) and qid > 0 \
                and Question.browse(qid).exists() else False
            if rec:
                rec.write(vals)
            else:
                rec = Question.create(vals)
            keep_ids.append(rec.id)
            # reconcile choice answers
            if kind in ('yesno', 'rating', 'choice', 'multichoice'):
                if kind == 'yesno':
                    answers = YESNO
                elif kind == 'rating':
                    answers = RATING
                else:
                    answers = [a for a in (q.get('answers') or []) if a] \
                        or [_('Option 1')]
                rec.suggested_answer_ids.sudo().unlink()
                for aidx, val in enumerate(answers):
                    Answer.create({'question_id': rec.id, 'value': val,
                                   'sequence': aidx})
            else:
                rec.suggested_answer_ids.sudo().unlink()
        # delete removed questions (pages included)
        (self.question_and_page_ids - Question.browse(keep_ids)).sudo().unlink()
        return self.beast_builder_load()

    def action_open_engagement_builder(self):
        """Open the drag-drop engagement-survey builder for this survey."""
        self.ensure_one()
        self.sudo().write({'is_engagement': True})
        return {
            'type': 'ir.actions.client',
            'tag': 'beast_engagement_survey_builder',
            'name': _('Engagement Survey Builder'),
            'params': {'survey_id': self.id},
            'context': {'builder_survey_id': self.id},
        }

    def action_copy_engagement_template(self):
        """Duplicate a reusable engagement template for a new exercise."""
        self.ensure_one()
        copy = self.sudo().copy({
            'title': _('%s (copy)') % self.title,
            'is_engagement': True, 'is_engagement_template': False})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'survey.survey', 'res_id': copy.id,
            'view_mode': 'form', 'target': 'current',
        }
