# -*- coding: utf-8 -*-
"""Tender / RFQ / RFP event (flow 9.6, ZTND01).

SUB-TRANSACTION NESTED IN THE PR ENGINE WORKFLOW
------------------------------------------------
``beast.tender.event`` is a sub-transaction of the governing purchase
request: its own lifecycle (draft → approved_release → released →
clarification → submission_closed → evaluation → awarded / cancelled —
EXACTLY the Ticket §18.2 tender status set) nests inside the PR's engine
workflow, which sits at the ``tendering`` stage for the whole of it. The
tender's ``state`` is therefore a plain selection managed by the explicit,
audited actions of THIS model (the same sanctioned pattern as
``beast.sourcing.case``); the workflow ENGINE remains the sole state
mutator of the PR itself — Phase 7/8 advance the PR through
``beast_advance()`` when evaluation/award complete.

FREEZE AT RELEASE (flow 9.6 acceptance criteria)
------------------------------------------------
``action_release()`` freezes the exact released content: template version,
criteria and deadlines are hashed into ``content_hash`` (SHA-256 over the
canonical sorted-JSON projection) and recorded in the ``TND-RELEASE`` audit
event. After release, ``write()`` blocks every change to the frozen fields
(TND-001 — 'released content changes require a formal addendum'); the ONLY
sanctioned change path is ``beast.tender.addendum.action_issue()``, which
extends the submission deadline under the ``beast_addendum_change`` context
flag and audits ``TND-ADDENDUM``.

SoD-02 (preparer never opens bids)
----------------------------------
``action_release()`` records ``released_by_id`` (the PREPARER) and writes
the ``TND-RELEASE`` audit event — the action_a the seeded SoD rule keys on
when Phase 7's Bid Opener flow calls
``beast.sod.rule.check_action(record, 'OPEN-...')``.
"""
import hashlib
import json
import logging

from odoo import api, fields, models, _

_logger = logging.getLogger(__name__)

TENDER_STATES = [
    ('draft', 'Draft'),
    ('approved_release', 'Approved for Release'),
    ('released', 'Released'),
    ('clarification', 'Clarification'),
    ('submission_closed', 'Submission Closed'),
    ('evaluation', 'Evaluation'),
    ('awarded', 'Awarded'),
    ('superseded', 'Superseded (re-tendered)'),
    ('cancelled', 'Cancelled'),
]

#: Terminal states that do NOT hold the sourcing case's one-active-tender
#: slot (corrective handoff §7.3: one execution package runs ONE active
#: tender; a rebid supersedes explicitly, preserving lineage).
INACTIVE_TENDER_STATES = ('cancelled', 'superseded')

#: Frozen after release — changes only via a formal addendum (TND-001).
FROZEN_FIELDS = {'template_id', 'submission_deadline', 'clarification_deadline'}

#: States in which the tender content is still editable.
EDITABLE_STATES = ('draft', 'approved_release')

CRITERION_KINDS = [
    ('technical', 'Technical'),
    ('commercial', 'Commercial'),
]

#: Envelope-rigorous methods: both criterion kinds are mandatory (flow 9.6
#: 'weights total 100 where applicable' — RFP/Tender score both dimensions).
RIGOROUS_METHODS = ('rfp', 'tender')


class BeastTenderEvent(models.Model):
    _name = 'beast.tender.event'
    _description = 'BEAST PROC Tender Event'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(readonly=True, copy=False, index=True,
                            help="Assigned from the TND/ sequence at creation.")
    name = fields.Char(required=True, tracking=True)
    sourcing_case_id = fields.Many2one(
        'beast.sourcing.case', string='Sourcing Case', required=True,
        ondelete='restrict', index=True,
        help="The approved sourcing case (flow 9.4 exit) this event executes.")
    pr_id = fields.Many2one(
        related='sourcing_case_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    company_id = fields.Many2one(
        related='pr_id.company_id', store=True, readonly=True)
    method = fields.Selection(
        related='sourcing_case_id.selected_route', store=True, readonly=True,
        string='Method',
        help="Confirmed sourcing route — rfq/rfp/tender determine the "
             "envelope rigor (RFP/Tender require both criterion kinds).")
    template_id = fields.Many2one(
        'beast.response.template', string='Response Template', tracking=True,
        help="Published, versioned response template — required before "
             "release; frozen (hashed) at release.")
    operational_addendum_id = fields.Many2one(
        'beast.operational.addendum', string='Operational Addendum',
        tracking=True,
        help="The cost-sheet RFP definition (qualitative questions + the "
             "spend-classification cost structure) this event bids against — "
             "set here at the event level. The Track-E successor to the "
             "response template; the redesigned bidding page renders from it.")
    state = fields.Selection(
        TENDER_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False,
        help="Ticket §18.2 tender status set — managed by this model's "
             "explicit audited actions (sub-transaction; see class docstring).")
    # ---- rebid lineage (handoff §7.3): a legitimate retender SUPERSEDES
    #      the previous tender explicitly — reason + chain preserved
    predecessor_tender_id = fields.Many2one(
        'beast.tender.event', string='Supersedes', readonly=True,
        copy=False, index=True,
        help="The tender this event re-tenders (governed Retender action).")
    superseded_by_id = fields.Many2one(
        'beast.tender.event', string='Superseded By', readonly=True,
        copy=False,
        help="The successor tender spawned by the governed Retender action.")
    supersede_reason = fields.Text(
        copy=False,
        help="Why this tender re-runs — mandatory before Retender "
             "(audited, guardian-flagged).")
    criteria_ids = fields.One2many(
        'beast.tender.criterion', 'tender_id', string='Criteria')
    submission_deadline = fields.Datetime(
        tracking=True,
        help="BEAST server clock. Required at release; extensions only via "
             "a formal addendum.")
    clarification_deadline = fields.Datetime(tracking=True)
    release_datetime = fields.Datetime(readonly=True, copy=False)
    released_by_id = fields.Many2one(
        'res.users', string='Released By (Preparer)', readonly=True,
        copy=False,
        help="The PREPARER — recorded for SoD-02: the preparer never opens "
             "bids (Phase 7 keys on the TND-RELEASE audit event).")
    content_hash = fields.Char(
        readonly=True, copy=False, string='Content Hash (SHA-256)',
        help="SHA-256 of the frozen released content (template version + "
             "criteria + deadlines); recorded in the TND-RELEASE audit event.")
    min_invitations = fields.Integer(
        readonly=True, copy=False, string='Configured Minimum Invitations',
        help="Snapshot of the sourcing case's configured minimum "
             "qualified-vendor count, taken at release approval.")
    min_invitation_exception = fields.Text(
        copy=False, string='Below-Minimum Exception',
        help="Documented exception authorizing a release BELOW the "
             "configured minimum invitations — guardian-flagged at "
             "release (merge plan 4.1).")
    technical_pass_threshold = fields.Float(
        readonly=True, copy=False,
        help="Technical pass threshold FROZEN at release approval "
             "(beast_evaluation.tech_pass_threshold) — part of the "
             "release hash: the goalposts cannot move after release.")
    combined_weights = fields.Char(
        readonly=True, copy=False, string='Combined Weights (T,C)',
        help="Technical,commercial weighting frozen at release approval "
             "(beast_evaluation.combined_weights) — part of the release "
             "hash.")
    invitation_ids = fields.One2many(
        'beast.vendor.invitation', 'tender_id', string='Invitations')
    rfq_health_pct = fields.Integer(
        compute='_compute_rfq_health', string='RFQ Health %',
        help="Overall pre-launch readiness of the sourcing event.")
    rfq_health_html = fields.Html(
        compute='_compute_rfq_health', sanitize=False,
        string='RFQ Health',
        help="Readiness checklist: what is ready and what still blocks the "
             "tender before evaluation.")

    @api.depends('invitation_ids', 'template_id', 'submission_deadline',
                 'criteria_ids', 'criteria_ids.weight', 'criteria_ids.kind',
                 'min_invitations')
    def _compute_rfq_health(self):
        from odoo.tools import html_escape as esc
        for rec in self:
            checks = rec._rfq_health_checks()
            passed = sum(1 for _lbl, ok, _d in checks if ok)
            total = len(checks) or 1
            rec.rfq_health_pct = int(round(100.0 * passed / total))
            rows = []
            for label, ok, detail in checks:
                mark = ('<span style="color:#155724;">&#10004;</span>'
                        if ok else
                        '<span style="color:#856404;">&#9888;</span>')
                rows.append(
                    '<tr><td style="width:24px;">%s</td><td>%s</td>'
                    '<td class="text-muted">%s</td></tr>'
                    % (mark, esc(label), esc(detail or '')))
            tone = ('#28a745' if rec.rfq_health_pct == 100
                    else '#17a2b8' if rec.rfq_health_pct >= 60 else '#dc3545')
            rec.rfq_health_html = (
                '<div style="font-size:20px;font-weight:700;color:%s;">'
                'RFQ Health: %d%%</div>'
                '<table class="table table-sm">%s</table>'
                % (tone, rec.rfq_health_pct,
                   ''.join(rows)))

    def _rfq_health_checks(self):
        """(label, ok, detail) readiness rows — the RFQ Health foundation
        (Priority-1). Extend as governance grows."""
        self.ensure_one()
        checks = []
        checks.append((
            _('Response template attached'), bool(self.template_id),
            self.template_id.display_name if self.template_id
            else _('assign a published response template')))
        tech = self.criteria_ids.filtered(lambda c: c.kind == 'technical')
        comm = self.criteria_ids.filtered(lambda c: c.kind == 'commercial')
        weights_ok = bool(self.criteria_ids) and all(
            self.env['beast.scoring.rules'].weights_total_100(
                sum(g.mapped('weight')))
            for g in (tech, comm) if g)
        checks.append((
            _('Evaluation criteria & weights set'), weights_ok,
            _('%d criteria; weights must total 100 per kind')
            % len(self.criteria_ids)))
        minimum = (self.min_invitations
                   or self.sourcing_case_id.min_vendor_threshold or 0)
        to_release = self._invitations_to_release()
        inv_ok = len(to_release) >= minimum and bool(to_release)
        checks.append((
            _('Minimum vendors invited'), inv_ok,
            _('%d releasable (minimum %d)')
            % (len(to_release), minimum)))
        checks.append((
            _('Submission deadline set'), bool(self.submission_deadline),
            self.submission_deadline and str(self.submission_deadline)
            or _('set the submission deadline')))
        evaluation = self.env['beast.evaluation'].sudo().search(
            [('tender_id', '=', self.id)], limit=1)
        committees = evaluation.committee_ids if evaluation else \
            self.env['beast.committee']
        checks.append((
            _('Evaluation committee constituted'), bool(committees),
            _('%d committee(s)') % len(committees) if committees
            else _('auto-generated when the strategy is approved')))
        docs = self.env['beast.document'].sudo().search_count(
            [('res_model', '=', self._name), ('res_id', '=', self.id)])
        checks.append((
            _('Tender documents attached'), docs > 0,
            _('%d document(s)') % docs))
        return checks
    workspace_html = fields.Html(
        compute='_compute_workspace', sanitize=False, string='Vendor Workspace',
        help="Operational vendor-management dashboard: who is invited, "
             "accepted, onboarding, engaged and outstanding.")

    @api.depends('invitation_ids', 'invitation_ids.state',
                 'invitation_ids.vendor_profile_id.portal_state',
                 'submission_ids', 'submission_ids.invitation_id')
    def _compute_workspace(self):
        from odoo.tools import html_escape as esc
        for rec in self:
            invs = rec.invitation_ids
            invited = len(invs)
            accepted = invs.filtered(lambda i: i.state == 'acknowledged')
            declined = invs.filtered(lambda i: i.state == 'declined')
            awaiting_onboarding = invs.filtered(
                lambda i: i.vendor_profile_id.portal_state != 'approved')
            submitted_inv_ids = set(rec.submission_ids.mapped('invitation_id').ids)
            progress = int(round(100.0 * len(submitted_inv_ids) / invited)) \
                if invited else 0

            def tile(label, value, tone='#0f766e'):
                return (
                    '<div style="display:inline-block;min-width:120px;'
                    'margin:4px 8px 4px 0;padding:8px 12px;border:1px solid '
                    '#e0e0e0;border-radius:6px;">'
                    '<div style="font-size:22px;font-weight:700;color:%s;">%s'
                    '</div><div class="text-muted" style="font-size:12px;">%s'
                    '</div></div>' % (tone, value, esc(label)))

            tiles = ''.join([
                tile(_('Invited'), invited),
                tile(_('Accepted'), len(accepted)),
                tile(_('Declined'), len(declined), '#856404'),
                tile(_('Awaiting onboarding'), len(awaiting_onboarding),
                     '#856404'),
                tile(_('Bids submitted'), len(submitted_inv_ids)),
                tile(_('Progress'), '%d%%' % progress,
                     '#28a745' if progress == 100 else '#17a2b8'),
            ])

            rows = []
            for inv in invs:
                vp = inv.vendor_profile_id
                # portal_state's selection may be a CALLABLE (dynamic
                # selection) — dict() over the function crashes the form
                selection = vp._fields['portal_state'].selection
                if callable(selection):
                    selection = selection(vp)
                onboarding = dict(selection or []).get(
                    vp.portal_state, vp.portal_state or '-') \
                    if vp.portal_state else _('not on portal')
                approved = vp.portal_state == 'approved'
                bid = inv.id in submitted_inv_ids

                def yn(ok):
                    return ('<span style="color:#155724;">&#10004;</span>'
                            if ok else '<span style="color:#999;">&#8212;</span>')
                rows.append(
                    '<tr><td>%s</td><td>%s</td>'
                    '<td style="%s">%s</td><td>%s</td><td>%s</td></tr>'
                    % (esc(vp.partner_id.display_name or vp.display_name),
                       esc(dict(inv._fields['state'].selection).get(
                           inv.state, inv.state)),
                       '' if approved else 'color:#856404;', esc(onboarding),
                       yn(bid),
                       yn(inv.state == 'acknowledged')))
            table = (
                '<table class="table table-sm"><thead><tr>'
                '<th>%s</th><th>%s</th><th>%s</th><th>%s</th>'
                '<th>%s</th></tr></thead><tbody>%s</tbody></table>' % (
                    _('Vendor'), _('Invitation'), _('Onboarding'),
                    _('Bid'), _('Accepted'),
                    ''.join(rows) or
                    '<tr><td colspan="5" class="text-muted">%s</td></tr>'
                    % _('No vendors invited yet.')))
            rec.workspace_html = (
                '<div style="font-size:18px;font-weight:700;color:#0f766e;">'
                '%s</div>%s<hr/>%s' % (
                    _('Tender Workspace — Vendor Management'), tiles, table))

    def action_open_evaluation_workspace(self):
        """Launch the internal Evaluation Workspace FROM the tender once
        vendors have responded — the tender owns vendor management, the
        evaluation owns internal committee scoring."""
        self.ensure_one()
        evaluation = self.env['beast.evaluation'].sudo().search(
            [('tender_id', '=', self.id)], limit=1)
        if not evaluation:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('No evaluation exists for this tender yet — it is '
                         'auto-created when the sourcing strategy is '
                         'approved.'),
                required_action=_('Complete the sourcing strategy first.'),
                reference=self.reference)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Evaluation Workspace — %s') % self.reference,
            'res_model': 'beast.evaluation',
            'res_id': evaluation.id,
            'view_mode': 'form',
            'target': 'current',
        }

    # Track E6: action_distribute_engagement (issuing vendor-fill surveys to
    # bidders) was removed — a vendor's qualitative input is captured via the
    # operational-addendum questions on the cost sheet, not surveys. The
    # committee-survey scoring layer and beast.vendor.engagement were retired
    # with it (Track C1): scoring runs solely on the criteria engine.

    clarification_ids = fields.One2many(
        'beast.tender.clarification', 'tender_id', string='Clarifications')
    addendum_ids = fields.One2many(
        'beast.tender.addendum', 'tender_id', string='Addenda')
    submission_ids = fields.One2many(
        'beast.bid.submission', 'tender_id', string='Submissions')
    cancel_reason = fields.Text(
        copy=False,
        help="Mandatory documented reason before Cancel (Head of "
             "Procurement).")

    # ------------------------------------------------------------------
    # ORM
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.tender.event') or '/'
        return super().create(vals_list)

    @api.constrains('sourcing_case_id', 'state')
    def _check_single_active_tender(self):
        """MODEL-LEVEL idempotency (corrective handoff §7.3, the
        PR/26/00239 correction): one sourcing case / execution package
        carries at most ONE active (non-cancelled, non-superseded)
        tender. Enforced at the ORM layer, so direct RPC/shell/import
        ``create`` can no longer mint duplicates — the workflow guard in
        ``action_complete_strategy`` is a fast path, not the invariant.
        A legitimate rebid uses the governed Retender action, which
        supersedes the previous tender with reason and lineage. (Legacy
        duplicate rows predating this constraint are untouched until
        written — their disposition is a business decision.)"""
        for rec in self:
            if rec.state in INACTIVE_TENDER_STATES:
                continue
            duplicate = self.sudo().search([
                ('sourcing_case_id', '=', rec.sourcing_case_id.id),
                ('state', 'not in', INACTIVE_TENDER_STATES),
                ('id', '!=', rec.id)], limit=1)
            if duplicate:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('sourcing case %s already carries the active '
                             'tender %s (%s) — one execution package runs '
                             'ONE active tender.')
                    % (rec.sourcing_case_id.reference,
                       duplicate.reference, duplicate.state),
                    required_action=_('Use the existing tender, or run the '
                                      'governed Retender action (it '
                                      'supersedes the old tender with '
                                      'reason and lineage) — never a '
                                      'parallel create.'),
                    owner=_('Tender Administrator / Head of Procurement'),
                    reference=rec.sourcing_case_id.reference)

    def action_retender(self, reason=None):
        """The GOVERNED rebid (handoff §7.3): supersede THIS tender —
        mandatory reason, guardian-flagged audit, lineage in both
        directions — and spawn the successor draft on the same sourcing
        case (criteria copied; template/addendum carried)."""
        self._assert_group('beast_proc_core.group_role_head_procurement',
                           _('Re-tendering'), _('Head of Procurement'),
                           param_key='tender_retender')
        Error = self.env['beast.error.code']
        successors = self.browse()
        for rec in self:
            text = (reason or rec.supersede_reason or '').strip()
            if not text:
                Error.raise_error(
                    'TND-001',
                    reason=_('a documented reason is mandatory for every '
                             'retender — the supersession is audited '
                             'evidence.'),
                    required_action=_('State why the tender re-runs.'),
                    owner=_('Head of Procurement'),
                    reference=rec.reference)
            if rec.state in ('awarded',) + INACTIVE_TENDER_STATES:
                Error.raise_error(
                    'TND-001',
                    reason=_('a %s tender cannot be superseded — an award '
                             'is a standing record; cancelled/superseded '
                             'tenders are already closed.') % rec.state,
                    required_action=_('No action needed.'),
                    reference=rec.reference)
            # supersede FIRST so the successor create passes the
            # one-active-tender invariant
            rec.write({'state': 'superseded', 'supersede_reason': text})
            rec.beast_audit('TND-RETENDER', reason=text, guardian_flag=True,
                            old_value=rec.reference)
            # sudo: the spawn is the SANCTIONED system step behind the
            # explicit Head-of-Procurement gate above (the role holds
            # write, not create — mirroring the workflow auto-spawn)
            successor = self.browse(self.sudo().create({
                'name': rec.name,
                'sourcing_case_id': rec.sourcing_case_id.id,
                'operational_addendum_id': rec.operational_addendum_id.id,
                'template_id': rec.template_id.id,
                'predecessor_tender_id': rec.id,
            }).id)
            for criterion in rec.criteria_ids:
                criterion.sudo().copy({'tender_id': successor.id})
            rec.write({'superseded_by_id': successor.id})
            successor.beast_audit(
                'TND-RETENDER', new_value=successor.reference,
                reason=_('Successor of %s (governed retender): %s')
                % (rec.reference, text))
            successors |= successor
        return successors

    def write(self, vals):
        """Freeze guard: after release the tender content is LOCKED — the
        only sanctioned change path is a formal addendum (which extends the
        submission deadline under the ``beast_addendum_change`` flag)."""
        for rec in self:
            if rec.state in EDITABLE_STATES:
                continue
            blocked = FROZEN_FIELDS & set(vals)
            if ('submission_deadline' in blocked
                    and self.env.context.get('beast_addendum_change')):
                blocked = blocked - {'submission_deadline'}
            if blocked:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('released content changes require a formal '
                             'addendum — tender %s is %s and "%s" is frozen.')
                           % (rec.reference, rec.state,
                              ', '.join(sorted(blocked))),
                    required_action=_('Issue a formal addendum (notifying '
                                      'every bidder equally) instead of '
                                      'editing the released content.'),
                    owner=_('Tender Administrator'),
                    reference=rec.reference)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Release freeze hash
    # ------------------------------------------------------------------
    def _compute_release_hash(self):
        """SHA-256 of the canonical (sorted-JSON) projection of the frozen
        released content: template version + criteria + deadlines."""
        self.ensure_one()
        template = self.template_id
        payload = {
            'reference': self.reference,
            'method': self.method or '',
            'template': {
                'name': template.name or '',
                'version': template.version,
                'fields': [{
                    'sequence': f.sequence,
                    'name': f.name,
                    'field_type': f.field_type,
                    'envelope': f.envelope,
                    'mandatory': f.mandatory,
                    'is_locked_value': f.is_locked_value,
                    'locked_value': f.locked_value or '',
                    'selection_options': f.selection_options or '',
                } for f in template.field_ids.sorted(
                    key=lambda f: (f.sequence, f.id))],
            },
            'criteria': [{
                'sequence': c.sequence,
                'name': c.name,
                'kind': c.kind,
                'weight': c.weight,
            } for c in self.criteria_ids.sorted(
                key=lambda c: (c.sequence, c.id))],
            'submission_deadline': str(self.submission_deadline or ''),
            'clarification_deadline': str(self.clarification_deadline or ''),
            'technical_pass_threshold': self.technical_pass_threshold or 0.0,
            'combined_weights': self.combined_weights or '',
        }
        canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(canonical.encode('utf-8')).hexdigest()

    # ------------------------------------------------------------------
    # Release validations (flow 9.6 blocking controls)
    # ------------------------------------------------------------------
    def _invitations_to_release(self):
        """The invitations that will actually go out at release — the
        buyer's pre-bid rejections (E3) are held back and never invited."""
        self.ensure_one()
        return self.invitation_ids.filtered(
            lambda i: i.buyer_prebid_decision != 'rejected')

    def _check_release_ready(self):
        self.ensure_one()
        if not self.template_id:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('no response template is assigned — a published, '
                         'versioned template is required before release.'),
                required_action=_('Assign a published response template '
                                  '(ZTND02).'),
                owner=_('Tender Administrator'), reference=self.reference)
        if self.template_id.state != 'published':
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('the response template "%s" is %s — only published '
                         'templates can be released.')
                       % (self.template_id.display_name,
                          self.template_id.state),
                required_action=_('Publish the template (Tender '
                                  'Administrator) first.'),
                owner=_('Tender Administrator'), reference=self.reference)
        if not self.submission_deadline:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('no submission deadline is set.'),
                required_action=_('Set the submission deadline (BEAST server '
                                  'clock) before release.'),
                owner=_('Tender Administrator'), reference=self.reference)
        if self.submission_deadline <= fields.Datetime.now():
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('the submission deadline %s is not in the future '
                         '(BEAST server clock).') % self.submission_deadline,
                required_action=_('Set a future submission deadline.'),
                owner=_('Tender Administrator'), reference=self.reference)
        to_release = self._invitations_to_release()
        if not to_release:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('no vendor invitation is releasable — at least one '
                         'qualified vendor must be invited and not rejected '
                         'by the buyer pre-bid (configured minimum for this '
                         'case: %s).')
                       % (self.sourcing_case_id.min_vendor_threshold or 0),
                required_action=_('Invite the qualified shortlist (the '
                                  'QUO-001 qualification gate applies to '
                                  'every invitation); un-reject a vendor if '
                                  'all were held back.'),
                owner=_('Tender Administrator'), reference=self.reference)
        self._check_criteria_weights()
        # merge plan 4.1: minimum-invitations gate vs the snapshot taken at
        # release approval (falls back to the case's live config pre-stamp).
        # E3: only the releasable (non pre-bid-rejected) vendors count.
        minimum = self.min_invitations             or self.sourcing_case_id.min_vendor_threshold or 0
        if minimum and len(to_release) < minimum                 and not (self.min_invitation_exception or '').strip():
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('%d vendor(s) are releasable but the configured '
                         'minimum for this case is %d.')
                       % (len(to_release), minimum),
                required_action=_('Invite more qualified vendors, or '
                                  'record a documented exception in '
                                  '"Below-Minimum Exception" — the release '
                                  'is then guardian-flagged.'),
                owner=_('Tender Administrator'), reference=self.reference)
        # merge plan 4.1: the released tender pack is EVIDENCE — at least
        # one controlled document must be attached before release
        if not self.beast_document_count:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('no controlled document is attached — the tender '
                         'pack (scope/instructions) is released evidence.'),
                required_action=_('Attach the tender pack as a controlled '
                                  'document, then release.'),
                owner=_('Tender Administrator'), reference=self.reference)
        return True

    def _check_criteria_weights(self):
        """Weights per kind must total 100 at release (TND-001). RFP/Tender
        require BOTH the technical and the commercial kind."""
        self.ensure_one()
        totals = {}
        for criterion in self.criteria_ids:
            totals[criterion.kind] = totals.get(criterion.kind, 0.0) \
                + (criterion.weight or 0.0)
        kind_labels = dict(CRITERION_KINDS)
        if self.method in RIGOROUS_METHODS:
            missing = [kind_labels[k] for k in ('technical', 'commercial')
                       if k not in totals]
            if missing:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('method "%s" requires both technical and '
                             'commercial evaluation criteria — missing: %s.')
                           % (self.method, ', '.join(missing)),
                    required_action=_('Add the missing criteria (weights '
                                      'totalling 100 per kind) before '
                                      'release.'),
                    owner=_('Tender Administrator'), reference=self.reference)
        if not totals:
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('no evaluation criteria are defined — criteria and '
                         'weights are frozen before release.'),
                required_action=_('Define the evaluation criteria (weights '
                                  'totalling 100 per kind).'),
                owner=_('Tender Administrator'), reference=self.reference)
        for kind, total in totals.items():
            if not self.env['beast.scoring.rules'].weights_total_100(total):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('%s criteria weights total %s — weights must '
                             'total 100 per kind.')
                           % (kind_labels.get(kind, kind), total),
                    required_action=_('Adjust the %s criteria weights to '
                                      'total exactly 100.')
                                    % kind_labels.get(kind, kind),
                    owner=_('Tender Administrator'), reference=self.reference)
        return True

    def _assert_group(self, group_xmlid, what, owner, param_key=None):
        # su is a sanctioned system hook (e.g. the award's _lock_approved
        # calls tender.sudo().action_mark_awarded() after the DoA decision).
        # The authorised group(s) are config-resolved (config-first) —
        # _beast_user_in_authority handles su / admin / the override params.
        if self._beast_user_in_authority(group_xmlid, param_key):
            return
        self.env['beast.error.code'].raise_error(
            'APR-001',
            reason=_('%s requires the %s role.') % (what, owner),
            required_action=_('Route the action to the %s.') % owner,
            owner=owner,
            reference=self.reference if len(self) == 1 else None)

    # ------------------------------------------------------------------
    # Lifecycle actions (explicit, audited — see class docstring)
    # ------------------------------------------------------------------
    def action_approve_release(self):
        self._assert_group('beast_proc_core.group_role_tender_admin',
                           _('Release approval'), _('Tender Administrator'))
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('only draft tenders can be approved for release '
                             '(current state: %s).') % rec.state,
                    required_action=_('Open a draft tender event.'),
                    reference=rec.reference)
            rec._check_release_ready()
            rec.write({
                'state': 'approved_release',
                'min_invitations': rec.sourcing_case_id.min_vendor_threshold,
                'technical_pass_threshold': float(
                    self.env['ir.config_parameter'].sudo().get_param(
                        'beast_evaluation.tech_pass_threshold', '70')),
                'combined_weights':
                    self.env['ir.config_parameter'].sudo().get_param(
                        'beast_evaluation.combined_weights', '60,40'),
            })
            # R7 (P-1/A1): 60/40 is the policy split — releasing under a
            # reconfigured ratio is legitimate config, but it leaves a
            # guardian-visible deviation trace.
            if (rec.combined_weights or '').replace(' ', '') != '60,40':
                rec.beast_audit(
                    'EVA-WEIGHTS-DEVIATION', guardian_flag=True,
                    new_value=rec.combined_weights,
                    reason=_('Release approved with a combined weighting '
                             'of %s instead of the policy 60/40 — the '
                             'config-first escape hatch was used.')
                    % rec.combined_weights)
            rec.beast_audit(
                'TND-APPROVE',
                new_value='approved_release',
                reason=_('Release approved: template %s, %s invitation(s), '
                         'submission deadline %s.')
                       % (rec.template_id.display_name,
                          len(rec.invitation_ids), rec.submission_deadline))
        return True

    def action_release(self):
        """Freeze + release: content hash computed and stored, preparer
        recorded (SoD-02), every invitation notified and made
        portal-visible. TND-RELEASE carries the hash in new_value."""
        self._assert_group('beast_proc_core.group_role_tender_admin',
                           _('Releasing a tender'), _('Tender Administrator'))
        for rec in self:
            if rec.state != 'approved_release':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('release requires prior release approval '
                             '(current state: %s).') % rec.state,
                    required_action=_('Complete the release approval first.'),
                    reference=rec.reference)
            rec._check_release_ready()
            content_hash = rec._compute_release_hash()
            rec.write({
                'state': 'released',
                'content_hash': content_hash,
                'release_datetime': fields.Datetime.now(),
                'released_by_id': self.env.uid,
            })
            to_release = rec._invitations_to_release()
            if rec.min_invitations                     and len(to_release) < rec.min_invitations:
                rec.beast_audit(
                    'TND-MIN-INV-EXCEPTION', guardian_flag=True,
                    reason=_('Released BELOW the configured minimum '
                             'invitations (%d < %d) on a documented '
                             'exception: %s')
                           % (len(to_release), rec.min_invitations,
                              rec.min_invitation_exception))
            # E3: vendors the buyer rejected before bidding are held back —
            # never invited — and the veto is audited on the tender.
            held = rec.invitation_ids.filtered(
                lambda i: i.state == 'draft'
                and i.buyer_prebid_decision == 'rejected')
            if held:
                rec.beast_audit(
                    'VND-PREBID-HELD',
                    new_value=', '.join(
                        held.mapped('vendor_profile_id.partner_id.name')),
                    reason=_('%d vendor(s) rejected by the buyer before '
                             'bidding — held back from the release (not '
                             'invited): %s.')
                           % (len(held), '; '.join(
                               '%s: %s' % (
                                   h.vendor_profile_id.partner_id.name,
                                   h.buyer_prebid_reason or _('no reason'))
                               for h in held)))
            # Equal notification: every RELEASABLE invitation is invited +
            # portal-visible (pre-bid rejections excluded).
            to_release.filtered(
                lambda i: i.state == 'draft')._send_invite()
            # SoD-02 keys on this event: action_a TND-RELEASE by the preparer.
            rec.beast_audit(
                'TND-RELEASE', new_value=content_hash,
                reason=_('Tender released; frozen content hash recorded '
                         '(template %s, %s criteria, deadline %s). Preparer: '
                         '%s — SoD-02: the preparer never opens bids.')
                       % (rec.template_id.display_name,
                          len(rec.criteria_ids), rec.submission_deadline,
                          self.env.user.name))
            pr = rec.sourcing_case_id.pr_id
            if pr:
                self.env['beast.notification.rule'].sudo().fire(
                    'VND-INVITED', pr,
                    body=_('Tender %s released — %d vendor(s) invited.')
                    % (rec.reference, len(to_release)))
        return True

    def action_enter_clarification(self):
        self._assert_group('beast_proc_core.group_role_tender_admin',
                           _('Opening the clarification window'),
                           _('Tender Administrator'))
        for rec in self:
            if rec.state != 'released':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the clarification phase opens on released '
                             'tenders (current state: %s).') % rec.state,
                    required_action=_('Release the tender first.'),
                    reference=rec.reference)
            rec.write({'state': 'clarification'})
            rec.beast_audit('TND-CLARIFY-OPEN')
        return True

    def action_resume_bidding(self):
        self._assert_group('beast_proc_core.group_role_tender_admin',
                           _('Resuming bidding'), _('Tender Administrator'))
        for rec in self:
            if rec.state != 'clarification':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('only the clarification phase can resume to '
                             'released (current state: %s).') % rec.state,
                    required_action=_('No action needed.'),
                    reference=rec.reference)
            rec.write({'state': 'released'})
            rec.beast_audit('TND-CLARIFY-CLOSE')
        return True

    def action_close_submissions(self):
        """Close the submission window: seals every submitted submission,
        flags the late ones (recorded, NEVER sealed/opened — excluded at
        opening per policy). Runs when the deadline passed (cron) or on an
        explicit Tender Administrator decision."""
        now = fields.Datetime.now()
        for rec in self:
            if rec.state not in ('released', 'clarification'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('submissions close on released tenders '
                             '(current state: %s).') % rec.state,
                    required_action=_('No action needed.'),
                    reference=rec.reference)
            deadline_passed = (rec.submission_deadline
                               and now >= rec.submission_deadline)
            if not deadline_passed:
                rec._assert_group(
                    'beast_proc_core.group_role_tender_admin',
                    _('Closing submissions before the deadline'),
                    _('Tender Administrator'))
            to_seal = rec.submission_ids.filtered(
                lambda s: s.state == 'submitted')
            to_seal.action_seal()
            late = rec.submission_ids.filtered(lambda s: s.state == 'late')
            for sub in late:
                sub.beast_audit(
                    'SUB-LATE', new_value=sub.payload_hash,
                    reason=_('Late submission recorded at close — flagged '
                             'per policy, never sealed/opened; excluded at '
                             'opening.'))
            rec.write({'state': 'submission_closed'})
            rec.beast_audit(
                'TND-CLOSE',
                reason=_('Submissions closed (%s sealed, %s late). Deadline '
                         '%s; BEAST clock %s.')
                       % (len(to_seal), len(late),
                          rec.submission_deadline, now))
        return True

    def action_start_evaluation(self):
        """Sanctioned hook Phase 7 (evaluation & committees) calls after the
        bid-opening ceremony; provided here so the Ticket status set is
        fully reachable."""
        self._assert_group('beast_proc_core.group_role_bid_opener',
                           _('Starting evaluation'), _('Bid Opener'))
        for rec in self:
            if rec.state != 'submission_closed':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('evaluation starts after submissions close '
                             '(current state: %s).') % rec.state,
                    required_action=_('Close the submission window first.'),
                    reference=rec.reference)
            rec.write({'state': 'evaluation'})
            rec.beast_audit('TND-EVAL-START')
        return True

    def action_mark_awarded(self):
        """Sanctioned hook Phase 8 (award) calls once the award record is
        final — the tender itself never auto-awards (Ticket §2)."""
        self._assert_group('beast_proc_core.group_role_head_procurement',
                           _('Marking the tender awarded'),
                           _('Head of Procurement'), param_key='tender_award')
        for rec in self:
            if rec.state != 'evaluation':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('award follows evaluation (current state: %s).')
                           % rec.state,
                    required_action=_('Complete the evaluation flow first.'),
                    reference=rec.reference)
            rec.write({'state': 'awarded'})
            rec.beast_audit('TND-AWARD-MARK')
        return True

    def action_cancel(self, reason=None):
        self._assert_group('beast_proc_core.group_role_head_procurement',
                           _('Cancelling a tender'), _('Head of Procurement'),
                           param_key='tender_cancel')
        for rec in self:
            text = (reason or rec.cancel_reason or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('a documented reason is mandatory for every '
                             'tender cancellation.'),
                    required_action=_('Record the cancellation reason on the '
                                      'tender, then cancel.'),
                    owner=_('Head of Procurement'), reference=rec.reference)
            if rec.state in ('awarded', 'cancelled'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('a %s tender cannot be cancelled.') % rec.state,
                    required_action=_('No action needed.'),
                    reference=rec.reference)
            rec.write({'state': 'cancelled', 'cancel_reason': text})
            rec.beast_audit('TND-CANCEL', reason=text, guardian_flag=True)
        return True

    # ------------------------------------------------------------------
    # Cron — deadline close (BEAST server clock)
    # ------------------------------------------------------------------
    @api.model
    def _cron_close_expired_tenders(self):
        """Close released tenders whose submission deadline passed. Each
        record closes inside its own savepoint so one failure never blocks
        the others."""
        now = fields.Datetime.now()
        expired = self.search([
            ('state', 'in', ('released', 'clarification')),
            ('submission_deadline', '!=', False),
            ('submission_deadline', '<=', now),
        ])
        closed = self.browse()
        for rec in expired:
            try:
                with self.env.cr.savepoint():
                    rec.action_close_submissions()
                closed |= rec
            except Exception:
                _logger.exception(
                    'BEAST PROC: automatic close failed for tender %s',
                    rec.reference)
        return closed


class BeastTenderCriterion(models.Model):
    _name = 'beast.tender.criterion'
    _description = 'BEAST PROC Tender Evaluation Criterion'
    _inherit = ['beast.frozen.child.mixin']
    _order = 'sequence, id'
    _frozen_parent_field = 'tender_id'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    kind = fields.Selection(CRITERION_KINDS, required=True,
                            default='technical')
    section = fields.Char(
        help="Optional grouping within a kind (feeds the section-weight "
             "layer of the weighted-score hierarchy / drill-down).")
    weight = fields.Float(
        help="Percentage weight; weights must total 100 per kind at release "
             "(TND-001). Frozen after release.")
    is_price = fields.Boolean(
        string='Price Competitiveness (auto-scored)',
        help="Marks the commercial PRICE criterion (C1). Its score is derived "
             "automatically from the normalized/true cost (lowest = 100), not "
             "manually scored. Other commercial criteria (C2–C5, lead time) "
             "are scored by the commercial committee.")

    # Criteria are part of the frozen released content (flow 9.6 AC).
    def _frozen_parent_assert(self, tenders):
        for tender in tenders:
            if tender.state not in EDITABLE_STATES:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('released content changes require a formal '
                             'addendum — the criteria of tender %s are '
                             'frozen (state: %s).')
                           % (tender.reference, tender.state),
                    required_action=_('Issue a formal addendum through the '
                                      'tender instead of editing frozen '
                                      'criteria.'),
                    owner=_('Tender Administrator'),
                    reference=tender.reference)
