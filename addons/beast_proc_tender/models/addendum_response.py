# -*- coding: utf-8 -*-
"""R4.3 — typed addendum responses + the release-time schema snapshot.

One response per invitation, answering the tender's FROZEN template
version (published templates are immutable, so referencing the version
IS the snapshot). Vendors edit only through the same bid-lifecycle gate
the cost sheet obeys (acknowledged invitation, open window, deadline
not passed); a submitted response is immutable. At release the SYSTEM
resolves the applicable addendum through the Event Profile × Spend Pool
matrix when none was set — the requester never picks (spec §7/§11).
"""
import base64
import json

from odoo import api, fields, models, _


class BeastTenderEventAddendum(models.Model):
    _inherit = 'beast.tender.event'

    def action_release(self):
        self._ensure_operational_addendum()
        return super().action_release()

    def _ensure_operational_addendum(self):
        """Release-time resolution — the S2 inversion (TOTAL_AGREED §10 /
        P2.1): an EVENT tender always receives the operational addendum;
        spend pools resolve specialized CONTENT and the governed default
        fills every configuration gap. A corporate tender never carries
        one. Release blocks only when even the governed DEFAULT template
        is unpublished (the requirement itself never drops), or when the
        lines resolve several distinct templates (the deduplicated
        multi-form layer does not exist yet — honest limit)."""
        Matrix = self.env['beast.addendum.applicability']
        for rec in self:
            if rec.operational_addendum_id:
                continue
            pr = rec.pr_id
            event = pr.event_id if pr else False
            if not event:
                continue    # corporate: never the event addendum
            templates = self.env['beast.operational.addendum']
            reasons = []
            pools = pr.line_ids.mapped('spend_pool_id')
            for pool in (pools or [False]):
                res = Matrix.resolve(event, pool)
                reasons.append(res['reason'])
                templates |= res['template']
            if len(templates) > 1:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the PR lines resolve to %d DIFFERENT '
                             'addendum templates (%s) — the deduplicated '
                             'multi-form layer does not exist yet.')
                    % (len(templates),
                       ', '.join(templates.mapped('display_name'))),
                    required_action=_('Split the tender by template '
                                      'or align the matrix rows.'),
                    owner=_('Tender Administrator'),
                    reference=rec.reference)
            if not templates:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('this is an EVENT tender — the operational '
                             'addendum is mandatory — and not even the '
                             'governed DEFAULT template is published: '
                             '%s') % '; '.join(reasons),
                    required_action=_('Publish the governed default '
                                      'addendum (config '
                                      'beast_tender.default_addendum_code'
                                      ', shipped OA-STD), then release '
                                      'again.'),
                    owner=_('Tender Administrator'),
                    reference=rec.reference)
            rec.write({'operational_addendum_id': templates.id})
            rec.beast_audit(
                'TND-ADDENDUM-RESOLVE',
                new_value=templates.display_name,
                reason=_('Operational addendum resolved and frozen '
                         'at release: %s') % '; '.join(reasons))


class BeastAddendumResponse(models.Model):
    _name = 'beast.addendum.response'
    _description = 'BEAST PROC Addendum Response (typed)'
    _inherit = ['mail.thread']
    _order = 'id desc'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade',
        index=True)
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', required=True, ondelete='cascade',
        index=True)
    addendum_id = fields.Many2one(
        'beast.operational.addendum', required=True, ondelete='restrict',
        help="The FROZEN published template version this response "
             "answers — the release-time schema snapshot.")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
    ], default='draft', required=True, tracking=True, copy=False)
    answer_ids = fields.One2many(
        'beast.addendum.answer', 'response_id', string='Answers')
    section_status_ids = fields.One2many(
        'beast.addendum.section.status', 'response_id',
        string='Section Statuses')
    completion_pct = fields.Float(
        compute='_compute_completion', string='Completion %')

    _sql_constraints = [
        ('one_per_invitation', 'unique (invitation_id)',
         'One typed addendum response per invitation.'),
    ]

    # ------------------------------------------------------------------
    @api.model
    def get_or_create(self, invitation):
        """The portal entry point: the invitation's response, created on
        first open against the tender's frozen template version."""
        existing = self.search(
            [('invitation_id', '=', invitation.id)], limit=1)
        if existing:
            return existing
        tender = invitation.tender_id
        addendum = tender.operational_addendum_id
        if not addendum or addendum.schema_version != 2:
            return self.browse()  # v1/legacy tenders keep the old flow
        return self.create({
            'tender_id': tender.id,
            'invitation_id': invitation.id,
            'addendum_id': addendum.id,
        })

    def prefill_context(self):
        """Read-only context for the Event Essentials + Supplier
        Information sections (spec §3.1/§3.2): event and onboarding data
        are never re-entered, and the bid never updates vendor master
        data."""
        self.ensure_one()
        pr = self.tender_id.pr_id
        event = pr.event_id if pr else self.env['beast.event']
        profile = self.invitation_id.vendor_profile_id
        partner = profile.partner_id
        portal_vendor = getattr(partner, 'vendor_id', False)
        return {
            'event': {
                'name': event.name or '-',
                'venue': getattr(event, 'venue', False) or '-',
                'preprod': '%s → %s' % (event.preprod_date_start or '-',
                                        event.preprod_date_end or '-'),
                'live': '%s → %s' % (event.live_date_start or '-',
                                     event.live_date_end or '-'),
                'loadout': '%s → %s' % (event.loadout_date_start or '-',
                                        event.loadout_date_end or '-'),
                'contact': (event.festival_contact_id.display_name
                            if getattr(event, 'festival_contact_id',
                                       False) else '-'),
                'rfp_title': self.addendum_id.rfp_title or '-',
                'package_code':
                    self.addendum_id.category_package_code or '-',
                'scope': (pr.description if pr else '') or '-',
            },
            'supplier': {
                'name_en': partner.name or '-',
                'name_ar': getattr(portal_vendor, 'vendor_name_arabic',
                                   False) or '-',
                'trading_name': getattr(partner, 'doing_business_as',
                                        False)
                and partner.doing_business_as.display_name or '-',
                'vat': partner.vat or '-',
                'contacts': ', '.join(
                    partner.child_ids.mapped('name')) or partner.email
                or '-',
            },
        }

    def _assert_open(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('addendum response %s is submitted — '
                             'submitted responses are immutable.')
                    % rec.display_name,
                    required_action=_('Contact the tender administrator '
                                      'for a formal addendum reopening '
                                      'the window.'),
                    owner=_('Tender Administrator'),
                    reference=rec.tender_id.reference)
            # the SAME bid-lifecycle gate the cost sheet obeys (F1)
            rec.invitation_id._assert_costsheet_open()

    def _condition_matched(self, question, answers_by_question):
        cond = question.condition_question_id
        if not cond:
            return True
        return (answers_by_question.get(cond.id) or '').strip().lower() \
            == (question.condition_answer or '').strip().lower()

    def _visible_questions(self, answers_by_question=None):
        """The questions currently visible for this response: vendor-
        visible sections not declared N/A; show/show_require questions
        only when their gate answer matches ('require' questions stay
        visible always — the gate drives their REQUIREDNESS)."""
        self.ensure_one()
        answers_by_question = answers_by_question or {
            a.question_id.id: a.value_text for a in self.answer_ids}
        na_sections = self.section_status_ids.filtered(
            'not_applicable').mapped('section_id')
        visible = self.env['beast.addendum.typed.question']
        for section in self.addendum_id.section_ids.filtered(
                'vendor_visible'):
            if section in na_sections:
                continue
            for question in section.question_typed_ids:
                if question.condition_question_id \
                        and question.condition_effect != 'require' \
                        and not self._condition_matched(
                            question, answers_by_question):
                    continue
                visible |= question
        return visible

    def _is_effectively_required(self, question,
                                 answers_by_question=None):
        """The gate drives what is REQUIRED (user ruling 2026-07-25):
        static required stands; a matched show_require/require
        condition adds requiredness."""
        self.ensure_one()
        if question.required:
            return True
        if question.condition_question_id \
                and question.condition_effect in ('show_require',
                                                  'require'):
            answers_by_question = answers_by_question or {
                a.question_id.id: a.value_text for a in self.answer_ids}
            return self._condition_matched(question, answers_by_question)
        return False

    @api.depends('answer_ids.value_text', 'answer_ids.row_ids',
                 'section_status_ids.not_applicable')
    def _compute_completion(self):
        for rec in self:
            answers_map = {a.question_id.id: a.value_text
                           for a in rec.answer_ids}
            required = rec._visible_questions(answers_map).filtered(
                lambda q: rec._is_effectively_required(q, answers_map))
            if not required:
                rec.completion_pct = 100.0
                continue
            answered = 0
            by_q = {a.question_id.id: a for a in rec.answer_ids}
            for question in required:
                answer = by_q.get(question.id)
                if answer and (answer.row_ids
                               or (answer.value_text or '').strip()):
                    answered += 1
            rec.completion_pct = answered / len(required) * 100.0

    # ------------------------------------------------------------------
    # Vendor writes (autosave-friendly upsert) + submission
    # ------------------------------------------------------------------
    def save_answers(self, payload, portal_identity=None):
        """Upsert answers: ``payload`` maps question id → value, where a
        table question's value is a list of row dicts. Callable per
        section (autosave)."""
        self.ensure_one()
        self._assert_open()
        Answer = self.env['beast.addendum.answer'].sudo()
        by_q = {a.question_id.id: a for a in self.sudo().answer_ids}
        for question_id, value in (payload or {}).items():
            question_id = int(question_id)
            question = self.env['beast.addendum.typed.question'].browse(
                question_id)
            if question.addendum_id != self.addendum_id:
                continue  # never answer another template's question
            answer = by_q.get(question_id)
            if not answer:
                answer = Answer.create({
                    'response_id': self.id,
                    'question_id': question_id})
                by_q[question_id] = answer
            if question.answer_type == 'table':
                answer.row_ids.unlink()
                for seq, row in enumerate(value or [], start=1):
                    Answer.env['beast.addendum.answer.row'].create({
                        'answer_id': answer.id, 'sequence': seq * 10,
                        'value_json': json.dumps(row,
                                                 ensure_ascii=False)})
                answer.value_text = False
            else:
                answer.value_text = (
                    value if isinstance(value, str)
                    else json.dumps(value, ensure_ascii=False))
        return True

    def attach_files(self, question, files, portal_identity=None):
        """Attachment-type answers: store the uploaded files as
        ir.attachment rows on the answer (the same bid-lifecycle gate
        applies). ``files`` is a list of ``(filename, bytes)``."""
        self.ensure_one()
        self._assert_open()
        Answer = self.env['beast.addendum.answer'].sudo()
        answer = self.sudo().answer_ids.filtered(
            lambda a: a.question_id == question)
        if not answer:
            answer = Answer.create({'response_id': self.id,
                                    'question_id': question.id})
        Attachment = self.env['ir.attachment'].sudo()
        names = []
        for filename, content in files:
            if not content:
                continue
            Attachment.create({
                'name': filename,
                'res_model': 'beast.addendum.answer',
                'res_id': answer.id,
                'datas': base64.b64encode(content),
            })
            names.append(filename)
        if names:
            existing = (answer.value_text or '').strip()
            answer.value_text = ', '.join(
                filter(None, [existing] + names))
            self.env['beast.audit.event'].log(
                self._name, self.id, 'TND-ADDENDUM-ATTACH',
                new_value=', '.join(names),
                reason=_('%d file(s) attached to "%s" by %s.')
                % (len(names), question.name,
                   portal_identity or self.env.user.login))
        return True

    def attachments_for(self, question):
        """Existing uploads for one attachment question (portal list)."""
        self.ensure_one()
        answer = self.sudo().answer_ids.filtered(
            lambda a: a.question_id == question)
        if not answer:
            return self.env['ir.attachment'].sudo().browse()
        return self.env['ir.attachment'].sudo().search([
            ('res_model', '=', 'beast.addendum.answer'),
            ('res_id', '=', answer.id)])

    def set_section_not_applicable(self, section, not_applicable=True,
                                   portal_identity=None):
        self.ensure_one()
        self._assert_open()
        if not section.allow_not_applicable and not_applicable:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('section "%s" cannot be declared not '
                         'applicable.') % section.name,
                required_action=_('Answer the section.'),
                owner=_('Vendor'),
                reference=self.tender_id.reference)
        Status = self.env['beast.addendum.section.status'].sudo()
        status = self.sudo().section_status_ids.filtered(
            lambda s: s.section_id == section)
        if status:
            status.write({'not_applicable': not_applicable})
        else:
            Status.create({'response_id': self.id,
                           'section_id': section.id,
                           'not_applicable': not_applicable})
        return True

    def action_submit_response(self, portal_identity=None):
        for rec in self:
            rec._assert_open()
            missing = []
            by_q = {a.question_id.id: a for a in rec.answer_ids}
            answers_map = {a.question_id.id: a.value_text
                           for a in rec.answer_ids}
            for question in rec._visible_questions(answers_map).filtered(
                    lambda q: rec._is_effectively_required(
                        q, answers_map)):
                answer = by_q.get(question.id)
                if not answer or not (answer.row_ids
                                      or (answer.value_text
                                          or '').strip()):
                    missing.append('%s / %s' % (
                        question.section_id.name, question.name))
            if missing:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the response is incomplete — %d required '
                             'answer(s) missing: %s')
                    % (len(missing), '; '.join(missing[:8])),
                    required_action=_('Answer every required question '
                                      '(or declare the section not '
                                      'applicable where allowed).'),
                    owner=_('Vendor'),
                    reference=rec.tender_id.reference)
            rec.write({'state': 'submitted'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'TND-ADDENDUM-SUBMIT',
                new_value=portal_identity or self.env.user.login,
                reason=_('Typed addendum response submitted for %s on %s '
                         '(template %s, completion %.0f%%).')
                % (rec.invitation_id.display_name,
                   rec.tender_id.reference,
                   rec.addendum_id.display_name, rec.completion_pct))
        return True


class BeastAddendumSectionStatus(models.Model):
    _name = 'beast.addendum.section.status'
    _description = 'BEAST PROC Addendum Response Section Status'

    response_id = fields.Many2one(
        'beast.addendum.response', required=True, ondelete='cascade',
        index=True)
    section_id = fields.Many2one(
        'beast.addendum.section', required=True, ondelete='restrict')
    not_applicable = fields.Boolean()

    _sql_constraints = [
        ('one_per_section', 'unique (response_id, section_id)',
         'One status row per section.'),
    ]


class BeastAddendumAnswer(models.Model):
    _name = 'beast.addendum.answer'
    _description = 'BEAST PROC Addendum Answer (typed)'

    response_id = fields.Many2one(
        'beast.addendum.response', required=True, ondelete='cascade',
        index=True)
    question_id = fields.Many2one(
        'beast.addendum.typed.question', required=True,
        ondelete='restrict', index=True)
    value_text = fields.Text(
        help="The scalar answer (all types serialize to text; tables "
             "live in row_ids).")
    row_ids = fields.One2many(
        'beast.addendum.answer.row', 'answer_id', string='Rows')

    _sql_constraints = [
        ('one_per_question', 'unique (response_id, question_id)',
         'One answer per question per response.'),
    ]


class BeastAddendumAnswerRow(models.Model):
    _name = 'beast.addendum.answer.row'
    _description = 'BEAST PROC Addendum Answer Table Row'
    _order = 'sequence, id'

    answer_id = fields.Many2one(
        'beast.addendum.answer', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    value_json = fields.Text(
        required=True,
        help="One requirement row: a JSON object keyed by column name.")

    def parsed(self):
        self.ensure_one()
        try:
            return json.loads(self.value_json or '{}')
        except ValueError:
            return {}
