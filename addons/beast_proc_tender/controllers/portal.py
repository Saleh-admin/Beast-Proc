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
        return request.render(
            'beast_proc_tender.portal_beast_invitations', {**PORTAL_LABELS,
                'page_name': 'beast_invitations',
                'invitations': self._own_invitations().sudo(),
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
                # sudo: audited model action on the asserted own invitation.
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
    # Engagement surveys (vendor-facing, per committee; native survey fill)
    # ------------------------------------------------------------------
    def _tender_engagement_lines(self, tender):
        evaluation = request.env['beast.evaluation'].sudo().search(
            [('tender_id', '=', tender.id)], limit=1)
        return evaluation.committee_ids.mapped('survey_line_ids').filtered(
            lambda s: s.kind in ('vendor', 'engagement') and s.survey_id)

    @http.route(['/vendor/beast/tender/<int:tender_id>/engagement'],
                type='http', auth='user', website=True, sitemap=False)
    def beast_tender_engagement(self, tender_id, error=None, **kw):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        tender = invitation.tender_id
        profile = invitation.vendor_profile_id
        Engagement = request.env['beast.vendor.engagement'].sudo()
        rows = []
        for line in self._tender_engagement_lines(tender):
            eng = Engagement.search([
                ('vendor_profile_id', '=', profile.id),
                ('survey_id', '=', line.survey_id.id),
                ('tender_id', '=', tender.id)], limit=1)
            # refresh the stored score from a completed native response
            if eng and eng.user_input_id \
                    and eng.user_input_id.state == 'done':
                line.sudo().record_result(eng.user_input_id)
            rows.append({
                'line': line, 'survey': line.survey_id,
                'can_fill': line.can_vendor_fill(profile),
                'engagement': eng,
                'state': eng.user_input_id.state
                if (eng and eng.user_input_id) else 'todo',
            })
        return request.render(
            'beast_proc_tender.portal_beast_engagement', {**PORTAL_LABELS,
                'page_name': 'beast_invitations', 'invitation': invitation,
                'tender': tender, 'rows': rows, 'error': error})

    @http.route(['/vendor/beast/tender/<int:tender_id>'
                 '/engagement/<int:line_id>/fill'],
                type='http', auth='user', website=True, sitemap=False)
    def beast_tender_engagement_fill(self, tender_id, line_id, **kw):
        invitation = self._own_invitation_for_tender(tender_id)
        if not invitation:
            return request.not_found()
        profile = invitation.vendor_profile_id
        line = request.env['beast.committee.survey'].sudo().browse(
            int(line_id))
        if not line.exists() \
                or line.committee_id.tender_id.id != invitation.tender_id.id:
            return request.not_found()
        try:
            # gate: only an APPROVED portal vendor may fill
            line.assert_vendor_can_fill(profile)
        except BeastProcError as exc:
            return self.beast_tender_engagement(tender_id, error=str(exc))
        Engagement = request.env['beast.vendor.engagement'].sudo()
        eng = Engagement.search([
            ('vendor_profile_id', '=', profile.id),
            ('survey_id', '=', line.survey_id.id),
            ('tender_id', '=', invitation.tender_id.id)], limit=1)
        ui = eng.user_input_id if eng else False
        if not ui or ui.state == 'done':
            # native survey answer token → deep-link to Odoo's survey flow
            ui = line.survey_id.sudo()._create_answer(
                partner=profile.partner_id)
            Engagement.record_engagement(
                profile, line.survey_id, user_input=ui,
                tender=invitation.tender_id, committee=line.committee_id)
        return request.redirect(ui.sudo().get_start_url())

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
