# -*- coding: utf-8 -*-
"""BEAST vendor-portal pages (PORTAL_CONTRACT §3; flows 9.6/9.7).

Namespace: every route lives under ``/vendor/beast/...`` INSIDE the
existing ``custom_vendor_portal`` UX — this class inherits
``portal.CustomerPortal`` additively and NEVER monkey-patches
``VendorPortal`` (whose ``_login_redirect`` sends logins to ``/vendor``;
these pages are linked from ``/my`` and the invitation pages, never from
login-time redirects).

Auth & enforcement split (PORTAL_CONTRACT §2 note 3):

* All routes are ``auth='user'`` — the standard portal session, no token
  layer. The portal is TRANSPORT: sealing, hashing, versioning, envelope
  separation and the late flag are enforced by the BEAST models on the
  BEAST server clock.
* Reads of the vendor's own invitation/submission rows run sudo-FREE and
  rely on the vendor-scoped record rules (``portal_user_id = user.id``).
* ``sudo()`` appears ONLY (a) to render tender/template content the vendor
  is entitled to see AFTER the ownership assertion (the invitation was
  fetched under the requesting user's record rules), and (b) to execute
  the audited model actions (acknowledge/decline/ask/ack-addendum/submit)
  on behalf of the asserted identity — portal users deliberately hold
  read-only ACLs so no generic write surface exists. Every such write is
  audited with ``portal_identity``.
"""
import base64
import json

from odoo import fields, http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError
from odoo.addons.beast_proc_sourcing.models.sourcing_case import ROUTES

from ..models.response_template import ENVELOPES
from ..models.tender_event import TENDER_STATES
from ..models.vendor_invitation import INVITATION_STATES
from ..models.bid_submission import SUBMISSION_STATES

#: Selection labels for the QWeb pages (safe_eval blocks ``_fields`` there).
PORTAL_LABELS = {
    'method_labels': dict(ROUTES),
    'tender_state_labels': dict(TENDER_STATES),
    'invitation_state_labels': dict(INVITATION_STATES),
    'envelope_labels': dict(ENVELOPES),
    'submission_state_labels': dict(SUBMISSION_STATES),
}


class BeastTenderPortal(CustomerPortal):

    # ------------------------------------------------------------------
    # /my home counter (additive, like wt_vendor_soa_request)
    # ------------------------------------------------------------------
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'beast_invitation_count' in counters:
            values['beast_invitation_count'] = \
                request.env['beast.vendor.invitation'].search_count(
                    self._own_invitation_domain())
        return values

    # ------------------------------------------------------------------
    # Identity chain helpers
    # ------------------------------------------------------------------
    def _own_invitation_domain(self):
        """Vendor scope — matches the portal record rule exactly; searches
        with this domain are sudo-free."""
        return [('portal_user_id', '=', request.env.user.id),
                ('state', 'in', ('invited', 'acknowledged', 'declined'))]

    def _own_invitations(self):
        # sudo-FREE: the portal record rule already scopes to the user.
        return request.env['beast.vendor.invitation'].search(
            self._own_invitation_domain(), order='id desc')

    def _own_invitation(self, invitation_id):
        """The user's own invitation or an empty recordset. Fetched sudo-free
        (record rules), returned as sudo AFTER the ownership assertion so
        the templates can traverse tender/template content the vendor is
        entitled to see (justified sudo per PORTAL_CONTRACT §2 note 3)."""
        invitation = request.env['beast.vendor.invitation'].search(
            self._own_invitation_domain() + [('id', '=', int(invitation_id))],
            limit=1)
        return invitation.sudo()

    def _own_invitation_for_tender(self, tender_id):
        invitation = request.env['beast.vendor.invitation'].search(
            self._own_invitation_domain()
            + [('tender_id', '=', int(tender_id))], limit=1)
        return invitation.sudo()

    # ------------------------------------------------------------------
    # Invitations
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/invitations'], type='http', auth='user',
                website=True, sitemap=False)
    def beast_invitations(self, **kw):
        invitations = self._own_invitations().sudo()
        # Required-actions dashboard: computed sudo AFTER the ownership
        # assertion (the search above ran under the vendor's record rule).
        required_actions = [
            {'invitation': inv, 'tender': inv.tender_id, 'items': items}
            for inv in invitations
            for items in [inv.portal_required_actions()] if items]
        return request.render(
            'beast_proc_tender.portal_beast_invitations', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitations': invitations,
                'required_actions': required_actions,
            })

    @http.route(['/vendor/beast/invitations/<int:invitation_id>'],
                type='http', auth='user', website=True, sitemap=False)
    def beast_invitation_detail(self, invitation_id, error=None, **kw):
        invitation = self._own_invitation(invitation_id)
        if not invitation:
            return request.not_found()
        return request.render(
            'beast_proc_tender.portal_beast_invitation_detail', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitation': invitation,
                'tender': invitation.tender_id,
                'now': fields.Datetime.now(),
                'error': error,
            })

    # ------------------------------------------------------------------
    # Cost-sheet bidding page (Track E3): the vendor fills the operational
    # addendum's questions + priced cost lines per spend classification.
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/tender/<int:tender_id>/costsheet'],
                type='http', auth='user', methods=['GET', 'POST'],
                website=True, sitemap=False)
    def beast_tender_costsheet(self, tender_id, **post):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        tender = invitation.tender_id
        addendum = tender.operational_addendum_id
        if addendum and addendum.schema_version == 2:
            # Typed templates are served by the section navigator — this
            # legacy page reads question_ids, which a typed addendum
            # doesn't have, and would render an empty form.
            return request.redirect(
                '/vendor/beast/invitation/%s/addendum' % invitation.id)
        error = saved = None
        if request.httprequest.method == 'POST' and addendum:
            try:
                answers = {str(q.id): post.get('q_%d' % q.id, '')
                           for q in addendum.question_ids}
                cost_lines = []
                for cls in addendum.classification_ids:
                    for ln in cls.line_ids:
                        base = 'l_%d_%d' % (cls.id, ln.id)
                        qty, unit = post.get(base + '_qty'), post.get(base + '_unit')
                        if not (qty or unit):
                            continue
                        cost_lines.append({
                            'classification_id': cls.id, 'name': ln.name,
                            'catalogue_item_id': ln.catalogue_item_id.id
                            if ln.catalogue_item_id else False,
                            'qty_needed': float(qty or 0),
                            'duration_days': float(post.get(base + '_dur') or 1),
                            'unit_cost': float(unit or 0)})
                # sudo: audited model action on the asserted own
                # invitation. SAVEPOINT (TOTAL_AGREED gap #4): the
                # submission rebuilds the direct lines BEFORE the
                # parent-response validation runs — without the
                # savepoint, catching the validation error here would
                # COMMIT the partial rebuild.
                with request.env.cr.savepoint():
                    invitation.submit_cost_sheet(
                        answers=answers, cost_lines=cost_lines)
                saved = True
            except (BeastProcError, ValueError) as exc:
                error = str(exc)
        return request.render(
            'beast_proc_tender.portal_beast_costsheet', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitation': invitation, 'tender': tender,
                'addendum': addendum, 'error': error, 'saved': saved,
            })

    @http.route(['/vendor/beast/invitation/<int:invitation_id>/acknowledge'],
                type='http', auth='user', methods=['POST'], website=True,
                sitemap=False)
    def beast_invitation_acknowledge(self, invitation_id, **post):
        invitation = self._own_invitation(invitation_id)
        if not invitation:
            return request.not_found()
        try:
            # sudo: audited model action on the asserted own invitation —
            # portal ACLs are read-only by design (PORTAL_CONTRACT §2 n.3).
            invitation.action_acknowledge()
        except BeastProcError as exc:
            return self.beast_invitation_detail(
                invitation_id, error=str(exc))
        return request.redirect(
            '/vendor/beast/invitations/%s' % invitation.id)

    @http.route(['/vendor/beast/invitation/<int:invitation_id>/decline'],
                type='http', auth='user', methods=['POST'], website=True,
                sitemap=False)
    def beast_invitation_decline(self, invitation_id, **post):
        invitation = self._own_invitation(invitation_id)
        if not invitation:
            return request.not_found()
        try:
            # sudo: audited model action (mandatory reason enforced by the
            # model) on the asserted own invitation.
            invitation.action_decline(post.get('reason'))
        except BeastProcError as exc:
            return self.beast_invitation_detail(
                invitation_id, error=str(exc))
        return request.redirect(
            '/vendor/beast/invitations/%s' % invitation.id)

    # ------------------------------------------------------------------
    # Clarifications (equal published answers; portal-only questions)
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/tender/<int:tender_id>/clarifications'],
                type='http', auth='user', methods=['GET', 'POST'],
                website=True, sitemap=False)
    def beast_tender_clarifications(self, tender_id, **post):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        tender = invitation.tender_id
        error = None
        if request.httprequest.method == 'POST':
            question = (post.get('question') or '').strip()
            now = fields.Datetime.now()  # BEAST clock — portal is transport
            if not question:
                error = _('Please enter a question.')
            elif tender.state not in ('released', 'clarification'):
                error = _('Clarification questions are only accepted on '
                          'released tenders.')
            elif (tender.clarification_deadline
                    and now > tender.clarification_deadline):
                error = _('The clarification window closed on %s (BEAST '
                          'server clock).') % tender.clarification_deadline
            else:
                # sudo: scoped create on behalf of the asserted own
                # invitation; create() audits TND-QA-ASK with the portal
                # identity. Portal ACLs stay read-only.
                request.env['beast.tender.clarification'].sudo().create({
                    'tender_id': tender.id,
                    'invitation_id': invitation.id,
                    'question': question,
                })
        Clarification = request.env['beast.tender.clarification'].sudo()
        return request.render(
            'beast_proc_tender.portal_beast_clarifications', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitation': invitation,
                'tender': tender,
                # Equal visibility: published rows only, asker withheld
                'published_qa': Clarification.get_portal_visible(tender),
                'own_questions': tender.clarification_ids.filtered(
                    lambda c: c.invitation_id.id == invitation.id),
                'error': error,
            })

    # ------------------------------------------------------------------
    # Addenda (mandatory acknowledgement before submit)
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/tender/<int:tender_id>/addenda'],
                type='http', auth='user', website=True, sitemap=False)
    def beast_tender_addenda(self, tender_id, error=None, **kw):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        tender = invitation.tender_id
        addenda = tender.addendum_ids.filtered(
            lambda a: a.state == 'issued')
        return request.render(
            'beast_proc_tender.portal_beast_addenda', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitation': invitation,
                'tender': tender,
                'addenda': addenda,
                'acked_ids': [a.id for a in addenda
                              if a.is_acknowledged_by(invitation)],
                'error': error,
            })

    @http.route(['/vendor/beast/tender/<int:tender_id>'
                 '/addendum/<int:addendum_id>/acknowledge'],
                type='http', auth='user', methods=['POST'], website=True,
                sitemap=False)
    def beast_addendum_acknowledge(self, tender_id, addendum_id, **post):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        addendum = invitation.tender_id.addendum_ids.filtered(
            lambda a: a.id == int(addendum_id))
        if not addendum:
            return request.not_found()
        try:
            # sudo: audited model action (TND-ADDENDUM-ACK with portal
            # identity) on the asserted own invitation.
            addendum.action_portal_acknowledge(invitation)
        except BeastProcError as exc:
            return self.beast_tender_addenda(tender_id, error=str(exc))
        return request.redirect('/vendor/beast/tender/%s/addenda' % tender_id)

    # ------------------------------------------------------------------
    # NOTE (Track E6): the vendor-facing engagement/survey FILL path was
    # removed from the bid flow. A vendor's qualitative input is now captured
    # via the operational-addendum questions on the cost sheet
    # (/vendor/beast/tender/<id>/costsheet). The committee-survey scoring
    # layer and beast.vendor.engagement were later retired too (Track C1).
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # RFP line pricing (sealed parents -> vendor sub-items) + the
    # vendor's own proposed items (routed to catalogue governance)
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/invitation/<int:invitation_id>/pricing'],
                type='http', auth='user', methods=['GET', 'POST'],
                website=True, sitemap=False)
    def beast_invitation_pricing(self, invitation_id, **post):
        invitation = self._own_invitation(invitation_id)
        if not invitation:
            return request.not_found()
        tender = invitation.tender_id
        parents = tender.rfp_parent_line_ids.sorted('sequence')
        error = saved = None
        if request.httprequest.method == 'POST':
            try:
                # SAVEPOINT: a validation error must never commit a
                # half-priced sheet (TOTAL_AGREED gap #4).
                with request.env.cr.savepoint():
                    invitation._assert_costsheet_open()
                    # sudo + the sanctioned vendor context: audited bid
                    # lifecycle already asserted on the own invitation.
                    Line = request.env['beast.cost.line'].sudo() \
                        .with_context(beast_costsheet_submit=True)
                    for parent in parents:
                        status = post.get('p_%d_status' % parent.id)
                        if not status:
                            continue
                        priced = status == 'priced'
                        vals = {
                            'invitation_id': invitation.id,
                            'line_kind': 'direct',
                            'parent_line_id': parent.id,
                            'name': parent.name,
                            'pricing_status': status,
                            'qty_needed': float(
                                post.get('p_%d_qty' % parent.id)
                                or parent.quantity or 0) if priced else 0.0,
                            'duration_days': float(
                                post.get('p_%d_dur' % parent.id) or 1)
                            if priced else 1.0,
                            'unit_cost': float(
                                post.get('p_%d_unit' % parent.id) or 0)
                            if priced else 0.0,
                        }
                        existing = invitation.cost_line_ids.filtered(
                            lambda l, p=parent: l.parent_line_id == p)[:1]
                        if existing:
                            existing.sudo().with_context(
                                beast_costsheet_submit=True).write(vals)
                        else:
                            Line.create(vals)
                    # The vendor's OWN proposed items (beyond the sealed
                    # lines) — routed to a governed catalogue request
                    # after close; sealed wording never mutates.
                    for idx in range(1, 6):
                        name = (post.get('new_name_%d' % idx) or '').strip()
                        if not name:
                            continue
                        Line.create({
                            'invitation_id': invitation.id,
                            'line_kind': 'direct',
                            'name': name,
                            'vendor_defined': True,
                            'pricing_status': 'priced',
                            'qty_needed': float(
                                post.get('new_qty_%d' % idx) or 1),
                            'duration_days': float(
                                post.get('new_dur_%d' % idx) or 1),
                            'unit_cost': float(
                                post.get('new_unit_%d' % idx) or 0),
                        })
                    saved = True
            except (BeastProcError, ValueError) as exc:
                error = str(exc)
        lines_by_parent = {
            line.parent_line_id.id: line
            for line in invitation.cost_line_ids
            if line.parent_line_id}
        return request.render(
            'beast_proc_tender.portal_beast_pricing', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitation': invitation,
                'tender': tender,
                'parents': parents,
                'lines_by_parent': lines_by_parent,
                'own_items': invitation.cost_line_ids.filtered(
                    'vendor_defined'),
                'error': error, 'saved': saved,
            })

    # ------------------------------------------------------------------
    # Sealed submission (multi-envelope)
    # ------------------------------------------------------------------
    def _tender_envelopes(self, tender):
        """The envelopes of the frozen template, with their fields (locked
        buyer values respected by the form)."""
        envelopes = []
        template = tender.template_id
        for code, label in template.field_ids._fields['envelope'].selection:
            env_fields = template.field_ids.filtered(
                lambda f: f.envelope == code).sorted('sequence')
            if env_fields:
                envelopes.append({
                    'code': code, 'label': label, 'fields': env_fields})
        return envelopes

    @http.route(['/vendor/beast/tender/<int:tender_id>/submit'],
                type='http', auth='user', methods=['GET', 'POST'],
                website=True, sitemap=False)
    def beast_tender_submit(self, tender_id, **post):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        tender = invitation.tender_id
        envelopes = self._tender_envelopes(tender)
        values = {**PORTAL_LABELS,
            'page_name': 'beast_invitations',
            'invitation': invitation,
            'tender': tender,
            'envelopes': envelopes,
            'now': fields.Datetime.now(),
            'error': None,
        }
        if request.httprequest.method != 'POST':
            return request.render(
                'beast_proc_tender.portal_beast_submit', values)

        Submission = request.env['beast.bid.submission']
        receipt_ids = []
        try:
            # All-or-nothing across envelopes (Ticket 9.7 scenario: a failed
            # validation identifies the field and commits NO data).
            with request.env.cr.savepoint():
                for envelope in envelopes:
                    payload = {}
                    for field in envelope['fields']:
                        if field.field_type == 'file':
                            continue
                        # Tampered locked values still reach the model
                        # guard — enforcement lives in BEAST, not the form.
                        payload[field.name] = post.get(
                            'field_%s' % field.id,
                            field.locked_value if field.is_locked_value
                            else '')
                    attachment_vals = None
                    upload = request.httprequest.files.get(
                        'file_%s' % envelope['code'])
                    if upload is not None and upload.filename:
                        attachment_vals = {
                            'name': upload.filename,
                            'datas': base64.b64encode(upload.read()),
                        }
                    # sudo: the audited submit action runs on behalf of the
                    # asserted own invitation; sealing/hash/late enforcement
                    # is entirely model-side (the portal is transport).
                    # Portal ACLs stay read-only.
                    submission = Submission.sudo().create({
                        'invitation_id': invitation.id,
                        'envelope': envelope['code'],
                    })
                    submission.action_vendor_submit(payload, attachment_vals)
                    receipt_ids.append(submission.id)
        except BeastProcError as exc:
            values['error'] = str(exc)
            values.update({k: post.get(k) for k in post
                           if k.startswith('field_')})
            return request.render(
                'beast_proc_tender.portal_beast_submit', values)
        receipts = Submission.sudo().browse(receipt_ids)
        return request.render(
            'beast_proc_tender.portal_beast_receipt', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitation': invitation,
                'tender': tender,
                'submissions': receipts,
            })

    # ------------------------------------------------------------------
    # Own submission receipts (read-only, no unseal)
    # ------------------------------------------------------------------
    @http.route(['/vendor/beast/submissions'], type='http', auth='user',
                website=True, sitemap=False)
    def beast_submissions(self, **kw):
        # sudo-FREE: the portal record rule scopes submissions to the
        # vendor's own invitations.
        submissions = request.env['beast.bid.submission'].search(
            [('invitation_id.portal_user_id', '=', request.env.user.id),
             ('state', '!=', 'draft')], order='id desc')
        return request.render(
            'beast_proc_tender.portal_beast_submissions', {**PORTAL_LABELS,
                'page_name': 'beast_submissions',
                'submissions': submissions.sudo(),
            })


class BeastTypedAddendumPortal(BeastTenderPortal):
    """R4.4 — the typed Operational-Addendum navigator (spec §2.1):
    guided sections, typed inputs, repeatable requirement rows, Not
    applicable, save-per-section and a completion status. The model
    layer enforces the bid lifecycle; the page is transport."""

    @http.route(['/vendor/beast/invitation/<int:invitation_id>/addendum',
                 '/vendor/beast/invitation/<int:invitation_id>/addendum'
                 '/<string:section_code>'],
                type='http', auth='user', methods=['GET', 'POST'],
                website=True, sitemap=False)
    def beast_typed_addendum(self, invitation_id, section_code=None,
                             **post):
        invitation = self._own_invitation(invitation_id)
        if not invitation:
            return request.not_found()
        Response = request.env['beast.addendum.response'].sudo()
        response = Response.get_or_create(invitation)
        if not response:
            # v1/legacy template — the classic cost-sheet page serves it
            return request.redirect(
                '/vendor/beast/invitations/%s' % invitation.id)
        sections = response.addendum_id.section_ids.filtered(
            'vendor_visible').sorted('sequence')
        current = sections.filtered(
            lambda s: s.code == section_code) or sections[:1]
        error = None
        if request.httprequest.method == 'POST':
            identity = request.env.user.login
            try:
                # SAVEPOINT: a caught validation error must never
                # commit a half-applied action (TOTAL_AGREED gap #4)
                with request.env.cr.savepoint():
                    action = post.get('beast_action') or 'save'
                    if action == 'toggle_na':
                        response.set_section_not_applicable(
                            current, not current.id in response
                            .section_status_ids.filtered('not_applicable')
                            .mapped('section_id').ids,
                            portal_identity=identity)
                    elif action == 'submit':
                        response.save_answers(
                            self._typed_payload(current, post),
                            portal_identity=identity)
                        response.action_submit_response(
                            portal_identity=identity)
                    else:
                        response.save_answers(
                            self._typed_payload(current, post),
                            portal_identity=identity)
                        self._typed_attachments(response, current,
                                                identity)
            except Exception as exc:  # surfaced, never a traceback page
                error = str(exc)
        answers = {a.question_id.id: a for a in response.answer_ids}
        na_ids = response.section_status_ids.filtered(
            'not_applicable').mapped('section_id').ids
        return request.render(
            'beast_proc_tender.portal_beast_typed_addendum', {
                'page_name': 'beast_invitations',
                'invitation': invitation,
                'tender': invitation.tender_id,
                'response': response,
                'sections': sections,
                'current': current,
                'answers': answers,
                'na_ids': na_ids,
                'prefill': response.prefill_context(),
                'error': error,
            })

    def _typed_attachments(self, response, section, identity):
        """Attachment-type questions: store the uploaded files on the
        answer (multipart field ``q_<id>_file``)."""
        for question in section.question_typed_ids.filtered(
                lambda q: q.answer_type == 'attachment'):
            uploads = request.httprequest.files.getlist(
                'q_%d_file' % question.id)
            files = [(upload.filename, upload.read())
                     for upload in uploads if upload and upload.filename]
            if files:
                response.attach_files(question, files,
                                      portal_identity=identity)

    def _typed_payload(self, section, post):
        """POST fields → save_answers payload for ONE section.
        Scalars post as ``q_<id>``; table cells as
        ``q_<id>_r<row>_c<colseq>`` (blank rows drop out)."""
        payload = {}
        for question in section.question_typed_ids:
            key = 'q_%d' % question.id
            if question.answer_type == 'attachment':
                continue  # files flow through _typed_attachments
            if question.answer_type == 'table':
                rows = []
                idx = 0
                while idx < 200:  # hard backstop
                    row = {}
                    found = False
                    for col in question.column_ids:
                        cell = post.get('%s_r%d_c%d'
                                        % (key, idx, col.id))
                        if cell is not None and cell.strip():
                            row[col.name] = cell.strip()
                            found = True
                    if found:
                        rows.append(row)
                    elif not any(
                            k.startswith('%s_r%d_' % (key, idx))
                            for k in post):
                        break
                    idx += 1
                payload[question.id] = rows
            elif question.answer_type == 'multi_selection':
                values = request.httprequest.form.getlist(key)
                if values:
                    payload[question.id] = ', '.join(values)
            elif key in post:
                payload[question.id] = post.get(key)
        return payload
