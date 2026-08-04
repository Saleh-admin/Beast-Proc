# -*- coding: utf-8 -*-
"""Purchase Request — flow 9.1 (PR Context, Catalogue & Requirement Capture).

``action_submit`` is the heart of the flow: the ordered blocking validations
(context, org unit, lines, catalogue availability, smart questions, financial
dimensions, cost string), then the immutable submission snapshot (config +
catalogue versions), the PR-SUBMIT audit event, and the hand-off to the
workflow engine — the SOLE state mutator from that point on (directive 6:
this model never writes its own ``state``; a guard enforces it).

After submission the captured content is FROZEN (version preservation);
only a targeted return (state ``returned``) reopens it for correction.
"""
import json
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.osv import expression

# Canonical PR statuses (Ticket §18.2) — stage codes of BEAST.PR plus the
# entry/exit/terminal states the engine syncs.
PR_STATES = [
    ('draft', 'Draft'),
    ('submitted', 'Submitted'),
    ('business_review', 'Business Review'),
    ('budget_check', 'Budget Check'),
    ('doa_approval', 'DoA Approval'),
    ('approved', 'Approved'),
    ('sourcing', 'Sourcing'),
    ('tendering', 'Tendering'),
    ('bidding', 'Bidding'),
    ('evaluation', 'Evaluation'),
    ('awarded', 'Awarded'),
    ('contracted', 'Contracted'),
    ('po_issued', 'PO Issued'),
    ('delivered', 'Delivered'),
    ('closed', 'Closed'),
    ('returned', 'Returned'),
    ('rejected', 'Rejected'),
    ('cancelled', 'Cancelled'),
]

# Content frozen after submission (version preservation). Editable again only
# in state 'returned' (targeted return reopens the flagged content).
#: Sourcing-pack document slots: (binary field, label, beast.document type).
#: All four are MANDATORY at submission for the Event context; the same
#: slots exist — optional — for Corporate requests.
SUBMISSION_DOC_SLOTS = [
    ('scope_of_work_file', 'Scope of Work', 'specification'),
    ('specification_file', 'Specifications / BoQ', 'specification'),
    ('schedule_file', 'Delivery / Event Schedule', 'general'),
    ('cost_estimate_file', 'Cost Estimate / Budget Evidence', 'evidence'),
]

PROTECTED_HEADER_FIELDS = {
    'requester_id', 'company_id', 'context_type', 'org_unit_ref', 'event_ref',
    'department_id', 'event_id',
    'need_date', 'description', 'currency_id', 'line_ids',
} | {'analytic_account_ids_level_%d' % i for i in range(1, 11)} \
  | {slot[0] for slot in SUBMISSION_DOC_SLOTS}
PROTECTED_LINE_FIELDS = {
    'request_id', 'sequence', 'catalogue_item_id', 'pending_catalogue_request_id',
    'name', 'description', 'quantity', 'uom_id', 'price_estimate',
    'gl_account_id', 'survey_user_input_id', 'smart_questions_done',
    'asset_class', 'asset_tag', 'asset_custodian_id', 'asset_location',
    'asset_ready_for_use_date', 'asset_useful_life_months',
} | {'analytic_account_ids_level_%d' % i for i in range(1, 11)}


class BeastProcRequest(models.Model):
    _name = 'beast.proc.request'
    _description = 'BEAST PROC Purchase Request'
    # analytic.account.mixin: header-level financial dimensions (levels 1-10
    # — 9/10 added by beast_proc_mof on the same mixin). Lines inherit the
    # header values wherever their own level is empty; an explicit line
    # value always wins.
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin',
                'analytic.account.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(readonly=True, copy=False, index=True,
                            help="Assigned from the PR sequence at creation.")
    requester_id = fields.Many2one(
        'res.users', string='Requester', required=True, index=True, tracking=True,
        default=lambda self: self.env.uid,
        help="Read-only after submission (frozen content).")
    company_id = fields.Many2one('res.company', required=True,
                                 default=lambda self: self.env.company)
    context_type = fields.Selection(
        [('corporate', 'Corporate (day-to-day operations)'),
         ('event', 'Event production')],
        string='Business Line',
        tracking=True, default='corporate',
        help="Exactly one business line per request (flow 9.1 step 1, "
             "DEPT-001): Corporate covers day-to-day operational needs; "
             "Event production covers festival/event scopes (mandatory "
             "Event dimension + sourcing pack).")
    department_id = fields.Many2one(
        'hr.department', string='Business Org', tracking=True,
        help="The requesting department. Mandatory at submission for the "
             "Corporate context (DEPT-001).")
    org_unit_ref = fields.Char(
        string='Org Unit Ref',
        help="Technical organizational key (approval-matrix scoping, "
             "reporting). Auto-filled from the Business Org / Event.")
    event_ref = fields.Char(
        string='Event Ref',
        help="Technical event key — auto-filled from the Event financial "
             "dimension at submission (also mirrors the linked Event's key).")
    event_id = fields.Many2one(
        'beast.event', string='Event', tracking=True,
        help="The operational Event this request serves (a first-class "
             "model, distinct from the analytic dimension). Closing the "
             "Event triggers outstanding governance such as the Emergency "
             "Recovery Review.")
    # R1.3 (event/MSA spec §2.2): a CORPORATE request explicitly declares
    # whether it supports an event — Yes makes the Event mandatory, No
    # keeps it empty and disables Event addendum resolution.
    event_related = fields.Selection(
        [('no', 'No — general business requirement'),
         ('yes', 'Yes — this supports an event')],
        string='Connected to an Event?', default='no', tracking=True,
        help="Business-Unit procurement declares its event linkage "
             "explicitly. Event-context requests always carry the Event.")
    business_continuity = fields.Boolean(
        string='Business Continuity',
        help="Flags a business-continuity-critical requirement — a signal "
             "the routing engine weighs when recommending Emergency "
             "Procurement.")
    epa_recommended = fields.Boolean(
        compute='_compute_epa_recommendation', string='EPA Recommended')
    epa_recommendation_basis = fields.Text(
        compute='_compute_epa_recommendation',
        string='Why Emergency Procurement?',
        help="The routing engine's transparent explanation of whether "
             "Emergency Procurement is recommended for this request.")
    # Emergency Request (policy §8.3, redesigned 2026-07-23): EMERGENCY IS A
    # REQUEST, never automatic — the red button on the PR asks for it, an
    # eligibility window (the event's production dates / the corporate lead
    # time) gates it, and the Head of Procurement still approves the EPA.
    emergency_initiated = fields.Boolean(
        string='Emergency Requested', readonly=True, copy=False,
        help="Emergency treatment was REQUESTED on this PR (the red button). "
             "The request opens a draft Emergency Fast Track (EPA) — nothing "
             "is skipped until the Head of Procurement approves it.")
    emergency_reason = fields.Text(
        string='Emergency Reason', copy=False,
        help="Why this is an emergency — mandatory before requesting "
             "(policy §8.3); reviewed at the Emergency Recovery Review.")
    emergency_hop_deadline = fields.Datetime(
        string='HoP Approval Deadline (24h)', readonly=True, copy=False,
        help="Policy §8.3: written Head-of-Procurement approval is due within "
             "24h of raising the emergency.")

    @api.depends('need_date', 'amount_total', 'business_continuity',
                 'event_id', 'event_id.state')
    def _compute_epa_recommendation(self):
        has_ft = 'beast.fasttrack' in self.env
        for rec in self:
            if not has_ft or not rec.id:
                rec.epa_recommended = False
                rec.epa_recommendation_basis = False
                continue
            result = self.env['beast.fasttrack'].recommend_for(rec)
            rec.epa_recommended = result.get('recommended', False)
            rec.epa_recommendation_basis = result.get('basis', False)

    def _emergency_window(self):
        """(window_start, window_end) governing THIS PR's emergency
        eligibility: the linked event's production window (Event Essentials
        + lead days) for event requests; for corporate requests, today
        through the configured lead time (a need-by further out leaves time
        for the normal cycle)."""
        self.ensure_one()
        if self.context_type == 'event' and self.event_id:
            return self.event_id.emergency_window()
        today = fields.Date.context_today(self)
        days = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_fasttrack.epa_lead_days', '7'))
        return today, today + timedelta(days=days)

    def action_request_emergency(self):
        """The red 'Emergency request' button. EMERGENCY IS A REQUEST, not
        automatic: a mandatory reason + the eligibility window gate it, the
        request is guardian-audited, and a DRAFT Emergency Fast Track (EPA)
        opens against the PR — the Head of Procurement approves (or refuses)
        it within the policy's 24h written-approval window."""
        self.ensure_one()
        Error = self.env['beast.error.code']
        # server-side state gate (hardening, external review 2026-07-23:
        # the button's visibility rule is UX, never the control) — once the
        # PR is awarded or terminal there is nothing left to fast-track.
        if self.state in ('awarded', 'contracted', 'po_issued', 'delivered',
                          'closed', 'rejected', 'cancelled'):
            Error.raise_error(
                'THR-001',
                reason=_('a %s PR cannot request emergency treatment — the '
                         'cycle it would compress is already decided.')
                       % self.state,
                required_action=_('Raise a new PR for a new emergency '
                                  'need.'),
                reference=self.reference)
        if self.emergency_initiated:
            Error.raise_error(
                'THR-001',
                reason=_('emergency treatment was already requested on this '
                         'PR.'),
                required_action=_('Follow the open Emergency Fast Track '
                                  'instead.'),
                reference=self.reference)
        reason = (self.emergency_reason or '').strip()
        if not reason:
            Error.raise_error(
                'ATT-001',
                reason=_('an emergency request carries a mandatory reason '
                         '(policy §8.3).'),
                required_action=_('Fill in the Emergency Reason first.'),
                owner=_('Requester'), reference=self.reference)
        if not self.need_date:
            Error.raise_error(
                'THR-001',
                reason=_('an emergency request needs the need-by date — '
                         'eligibility is judged against it.'),
                required_action=_('Set the Need By date first.'),
                owner=_('Requester'), reference=self.reference)
        win_start, win_end = self._emergency_window()
        if not win_start:
            Error.raise_error(
                'THR-001',
                reason=_('event %s carries no dates — the emergency window '
                         'cannot be judged.') % self.event_id.display_name,
                required_action=_('Configure the Event Essentials dates '
                                  '(pre-production / live / load-out) on '
                                  'the event.'),
                owner=_('Event Owner'), reference=self.reference)
        if not (win_start <= self.need_date <= win_end):
            Error.raise_error(
                'THR-001',
                reason=_('the need-by date (%s) falls outside the emergency '
                         'window %s → %s — the normal cycle has time to '
                         'run.') % (self.need_date, win_start, win_end),
                required_action=_('Run the standard procurement cycle, or '
                                  'correct the need-by date if it is '
                                  'wrong.'),
                owner=_('Requester'), reference=self.reference)
        hours = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_fasttrack.emergency_hop_hours', '24'))
        deadline = fields.Datetime.now() + timedelta(hours=hours)
        self.write({'business_continuity': True,
                    'emergency_initiated': True,
                    'emergency_hop_deadline': deadline})
        self.beast_audit(
            'PR-EMERGENCY-INIT', new_value=self.reference,
            reason=_('Emergency treatment requested by %s: %s. Written '
                     'Head-of-Procurement approval due by %s (policy '
                     '§8.3).') % (self.env.user.name, reason, deadline),
            guardian_flag=True)
        # the request and the fast track are ONE mechanism: open the draft
        # EPA against this PR and put the 24h clock on the HoP worklist
        # (soft dependency — pr does not depend on the fasttrack module)
        if 'beast.fasttrack' in self.env:
            self.env['beast.fasttrack'].sudo().create({
                'model_name': self._name,
                'res_id': self.id,
                'requested_by_id': self.env.uid,
                'justification': reason,
            })
            hop = self.env.ref('beast_proc_core.group_role_head_procurement',
                               raise_if_not_found=False)
            self.env['beast.task'].sudo().create({
                'name': _('Emergency request on %s — written HoP decision '
                          'due') % self.reference,
                'model_name': self._name,
                'res_id': self.id,
                'role_group_id': hop and hop.id or False,
                'deadline': deadline,
                'description': _('Requested by %s: %s') % (
                    self.env.user.name, reason),
            })
        return True

    classification_summary = fields.Char(
        compute='_compute_classification_summary',
        string='Classification (lines)',
        help="Line-level classification summary (R1): the single line "
             "classification, or 'Multiple classifications'. Display only — "
             "it never overwrites line-level truth (requester spec §3).")

    @api.depends('line_ids.spend_pool_id', 'spend_pool_id')
    def _compute_classification_summary(self):
        for rec in self:
            pools = rec.line_ids.mapped('spend_pool_id')
            if not pools:
                rec.classification_summary = (
                    rec.spend_pool_id.display_name or False)
            elif len(pools) == 1:
                rec.classification_summary = pools.display_name
            else:
                rec.classification_summary = _(
                    'Multiple classifications (%d)') % len(pools)

    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification', tracking=True,
        help="Spend classification (Domain → Category → Subcategory) for "
             "analysis and consolidation. It is a matching INPUT to routing "
             "and strategy resolution — it does NOT itself set the route or "
             "tender template. Suggested from the catalogue; overridable.")
    suggested_spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Suggested Classification',
        compute='_compute_suggested_spend_pool',
        help="System suggestion taken from the catalogue items on the lines "
             "(the catalogue is the authoritative classification source).")
    # sourcing-pack document slots (see SUBMISSION_DOC_SLOTS)
    scope_of_work_file = fields.Binary(string='Scope of Work', copy=False,
                                       attachment=True)
    scope_of_work_filename = fields.Char(copy=False)
    specification_file = fields.Binary(string='Specifications / BoQ',
                                       copy=False, attachment=True)
    specification_filename = fields.Char(copy=False)
    schedule_file = fields.Binary(string='Delivery / Event Schedule',
                                  copy=False, attachment=True)
    schedule_filename = fields.Char(copy=False)
    cost_estimate_file = fields.Binary(string='Cost Estimate / Budget Evidence',
                                       copy=False, attachment=True)
    cost_estimate_filename = fields.Char(copy=False)
    need_date = fields.Date(help="Required at submission; must not be in the past.")
    description = fields.Text()
    business_justification = fields.Text(
        string='Business Justification',
        help="Why the business needs this request and what happens "
             "without it — stated ONCE for the whole request (handoff "
             "§6.3: never repeated per line).")
    currency_id = fields.Many2one(
        'res.currency', required=True,
        default=lambda self: self.env.company.currency_id)
    amount_total = fields.Monetary(
        compute='_compute_amount_total', store=True, currency_field='currency_id')
    state = fields.Selection(
        PR_STATES, default='draft', required=True, readonly=True, index=True,
        tracking=True, copy=False,
        help="Written exclusively by the workflow engine (directive 6).")
    config_snapshot = fields.Char(
        readonly=True, copy=False,
        help="Published configuration versions frozen at submission.")
    catalogue_snapshot = fields.Char(
        readonly=True, copy=False,
        help="Catalogue item codes + versions frozen at submission.")
    submitted_at = fields.Datetime(readonly=True, copy=False)
    line_ids = fields.One2many('beast.proc.request.line', 'request_id', string='Lines',
                               copy=True)
    sourcing_route = fields.Char(readonly=True, copy=False,
                                 help="Set by the sourcing engine (Phase 5).")
    can_advance = fields.Boolean(
        compute='_compute_can_advance',
        help="The current stage is human-advanced: the engine is running, "
             "the stage is not an approval stage (those complete through "
             "the approval decision) and not owned by a sub-flow (sourcing "
             "completes through the sourcing case's strategy).")
    # contextual next-action (replaces the generic 'Advance Stage'): the
    # meaningful business action for the current state, its readiness and,
    # when blocked, why. Stage changes are consequences of these actions.
    next_action_code = fields.Char(compute='_compute_next_action')
    next_action_label = fields.Char(compute='_compute_next_action')
    next_action_ready = fields.Boolean(compute='_compute_next_action')
    next_action_block_reason = fields.Char(compute='_compute_next_action')
    # one-page consolidation: the PR is the anchor record — approvals,
    # budget and sub-flows all surface (and act) here
    approval_request_ids = fields.Many2many(
        'approval.request', compute='_compute_approvals',
        string='Approval Requests')
    approval_count = fields.Integer(compute='_compute_approvals')
    approver_line_ids = fields.Many2many(
        'approval.approver', compute='_compute_approvals',
        string='Approvers',
        help="Every approver across this PR's approval stages — sequential "
             "chains included — each with its stage, chain position and "
             "current status (pending / waiting / approved / refused).")
    my_pending_approval_id = fields.Many2one(
        'approval.request', compute='_compute_approvals',
        string='My Pending Approval',
        help="The open approval request of this PR awaiting the CURRENT "
             "user's decision — approve/refuse without leaving the page.")
    return_flagged_line_ids = fields.Many2many(
        'beast.proc.request.line', 'beast_pr_return_line_rel',
        'request_id', 'line_id', string='Flagged for Correction',
        copy=False, readonly=True,
        help="Targeted return v2 (Ticket 9.2): ONLY these lines reopen on "
             "a return — unrelated content stays frozen. Empty = the whole "
             "record reopens (historical behavior).")
    return_instruction = fields.Text(
        readonly=True, copy=False, string='Correction Instruction',
        help="What the approver flagged for correction — shown until "
             "resubmission.")
    split_origin_id = fields.Many2one(
        'beast.proc.request', string='Split From', readonly=True,
        copy=False, index=True,
        help="Governed split lineage: the request these lines were carved "
             "out of.")
    split_child_ids = fields.One2many(
        'beast.proc.request', 'split_origin_id', string='Split Into')
    my_claimable_approval_id = fields.Many2one(
        'approval.request', compute='_compute_approvals',
        string='My Claimable Approval',
        help="An UNASSIGNED role ticket of this PR the current user is "
             "eligible for — claim it to become the assigned approver; "
             "decision buttons appear only after the claim.")
    budget_reservation_count = fields.Integer(
        compute='_compute_budget_reservation_count')
    budget_fully_cleared = fields.Boolean(
        compute='_compute_budget_fully_cleared',
        help="EVERY signature line carries an active reservation "
             "(line-less requests: any active whole-record reservation). "
             "Under per-line clearance ONE reserved line must not hide "
             "the Clear Budget entry — the remaining lines still need "
             "it (user-caught on PR/26/00293).")
    # Budget Validation Engine — last structured verdict (platform service
    # in beast_proc_budget; reused at PR / Award / PO checkpoints)
    budget_validation_status = fields.Selection([
        ('pass', 'Pass'), ('info', 'Info'), ('warning', 'Warning'),
        ('rebudget', 'Rebudget Required'), ('fail', 'Fail')],
        readonly=True, copy=False, string='Budget Validation')
    budget_validation_summary = fields.Text(readonly=True, copy=False)
    next_action_hint = fields.Char(
        compute='_compute_next_action_hint',
        help="The one line that answers 'what now, and who?' — always "
             "visible at the top of the request.")
    cost_string = fields.Char(readonly=True, copy=False,
                              help="Header roll-up of the first line's cost string.")

    # ------------------------------------------------------------------
    # Org / event technical-key sync (the m2o records are what users pick;
    # the Char refs remain the downstream keys — matrix scoping, reporting)
    # ------------------------------------------------------------------
    @api.model
    def _sync_org_refs(self, vals, current=None):
        if vals.get('department_id') and not vals.get('org_unit_ref'):
            dept = self.env['hr.department'].browse(vals['department_id'])
            vals['org_unit_ref'] = dept.complete_name or dept.name
        if vals.get('event_id') and not vals.get('event_ref'):
            event = self.env['beast.event'].browse(vals['event_id'])
            if event.event_ref:
                vals['event_ref'] = event.event_ref
        return vals

    @api.onchange('department_id')
    def _onchange_department_id(self):
        for rec in self:
            if rec.department_id:
                rec.org_unit_ref = (rec.department_id.complete_name
                                    or rec.department_id.name)

    @api.onchange('context_type')
    def _onchange_context_type(self):
        """Flipping Corporate ↔ Event clears the now-incompatible keys
        (merge plan 2.4): a Corporate request carries no event identity;
        an Event request is scoped by its event, not a business
        department — stale keys would leak into matrix scoping."""
        for rec in self:
            if rec.context_type == 'corporate':
                rec.event_ref = False
                event_dim = rec._event_dimension()
                if event_dim and event_dim.field_name in rec._fields:
                    rec[event_dim.field_name] = False
            elif rec.context_type == 'event':
                rec.department_id = False
                rec.org_unit_ref = False

    def _event_dimension(self):
        """The financial dimension that IS the event identity: the enabled
        registry row applicable to the Event context only."""
        return self.env['beast.fd.dimension'].get_enabled(
            self.company_id, 'event').filtered(
            lambda d: d.context_applicability == 'event')[:1]

    # ------------------------------------------------------------------
    # Header → line dimension inheritance (levels 1-10). An explicit line
    # value always wins; empty line levels take the header value.
    # ------------------------------------------------------------------
    LEVEL_FIELDS = ['analytic_account_ids_level_%d' % i for i in range(1, 11)]

    def _apply_header_dimensions(self, lines=None):
        """Header → line fill-empty, FILTERED per line by its effective
        GL's schema (corrective handoff §3.4): a header value copies onto
        a line only when that line's GL configuration makes the dimension
        APPLICABLE — the PR/26/00291 failure was every line inheriting the
        header's dims regardless of its own GL."""
        self.ensure_one()
        Rule = (self.env['beast.fd.rule']
                if 'beast.fd.rule' in self.env else None)
        for line in (lines if lines is not None else self.line_ids):
            allowed = None
            if Rule is not None:
                gl = (line.effective_line_gl()
                      if hasattr(line, 'effective_line_gl')
                      else line.gl_account_id)
                schema = Rule.resolve_schema(
                    company=self.company_id, gl_account=gl or None,
                    context_type=self.context_type or None)
                allowed = {spec['field']
                           for spec in schema['dimensions'].values()
                           if spec['applicable']}
            vals = {f: self[f].id for f in self.LEVEL_FIELDS
                    if self[f] and not line[f]
                    and (allowed is None or f in allowed)}
            if vals:
                line.write(vals)

    @api.onchange('analytic_account_ids_level_1', 'analytic_account_ids_level_2',
                  'analytic_account_ids_level_3', 'analytic_account_ids_level_4',
                  'analytic_account_ids_level_5', 'analytic_account_ids_level_6',
                  'analytic_account_ids_level_7', 'analytic_account_ids_level_8',
                  'analytic_account_ids_level_9', 'analytic_account_ids_level_10')
    def _onchange_header_dimensions(self):
        for rec in self:
            for line in rec.line_ids:
                for f in self.LEVEL_FIELDS:
                    if rec[f] and not line[f]:
                        line[f] = rec[f]

    # ------------------------------------------------------------------
    # Dynamic dimension presentation (Ticket §8.2: requesters never see the
    # term "Analytic Account") — every level field is relabeled with the
    # registry's business label, domained to the dimension's value groups,
    # hidden when the dimension is disabled, and shown only in its
    # applicable context when the registry scopes it to one.
    # ------------------------------------------------------------------
    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False,
                        submenu=False):
        res = super().fields_view_get(view_id=view_id, view_type=view_type,
                                      toolbar=toolbar, submenu=submenu)
        if view_type == 'form' and res.get('arch'):
            # the CANONICAL relabeler (former local fork merged into it):
            # business labels, value-group domains, disabled dims hidden,
            # context-scoped dims shown only in their context (parent.*
            # inside the embedded line subview)
            res['arch'] = self.env['beast.fd.dimension']._beast_relabel_arch(
                res['arch'], context_field='context_type')
        return res

    # ------------------------------------------------------------------
    # ORM
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.proc.request') or '/'
            self._sync_org_refs(vals)
        records = super().create(vals_list)
        # sourcing-pack slots supplied at creation land in the Scope Package
        # too (write handles later uploads)
        for rec, vals in zip(records, vals_list):
            touched = [s for s in SUBMISSION_DOC_SLOTS if s[0] in vals]
            if touched:
                rec._register_doc_slots(touched)
        return records

    @api.depends('line_ids.subtotal')
    def _compute_amount_total(self):
        for rec in self:
            rec.amount_total = sum(rec.line_ids.mapped('subtotal'))

    @api.depends('line_ids.catalogue_item_id', 'company_id')
    def _compute_suggested_spend_pool(self):
        """Suggest a spend classification from the catalogue items on the
        lines — the catalogue is the authoritative classification source
        (a pool is no longer chosen by amount). First classified line wins;
        empty when no line carries a classified catalogue item."""
        Pool = self.env['beast.spend.pool']
        for rec in self:
            suggestion = Pool.browse()
            for line in rec.line_ids:
                item = line.catalogue_item_id
                if item and item.suggested_spend_pool_id:
                    suggestion = item.suggested_spend_pool_id
                    break
            rec.suggested_spend_pool_id = suggestion.id or False

    #: stages a user advances from the PR form. Approval stages complete
    #: through the approval decision; 'sourcing' completes through the
    #: sourcing case (route strategy); terminal stages never advance.
    #: ('approved' is auto_advance — a recorded milestone, never a resting
    #: stage — so it does not belong here.)
    ADVANCEABLE_STAGES = ('submitted', 'tendering', 'bidding', 'evaluation')

    @api.depends('state')
    def _compute_can_advance(self):
        Instance = self.env['beast.workflow.instance']
        for rec in self:
            # direct search — the mixin's computed beast_instance_id can be
            # stale within the transaction that just started the workflow
            instance = rec.id and Instance.search(
                [('model_name', '=', rec._name), ('res_id', '=', rec.id)],
                limit=1)
            rec.can_advance = bool(
                instance and instance.status == 'running'
                and instance.current_stage_id
                and not instance.current_stage_id.is_approval
                and instance.current_stage_id.code in self.ADVANCEABLE_STAGES)

    def action_advance_stage(self):
        """Human hand-off to the next stage (e.g. intake: submitted →
        business review). The ENGINE stays the sole state mutator — this
        only asks it to advance; stage gates (budget, protection) still
        decide."""
        for rec in self:
            rec.beast_advance(reason=_('Advanced from the PR form by %s')
                              % self.env.user.name)
        return True

    #: business-labelled hand-offs for the states where the engine still
    #: needs a human step (mirrors ADVANCEABLE_STAGES minus draft/approvals).
    NEXT_ACTION_HANDOFFS = {
        'submitted': ('start_business_review', 'Start Business Review'),
        # 'approved' is auto_advance (straight to sourcing) — no human
        # hand-off exists for it.
        # Tendering locks vendors + sets bid dates → Bidding; the buyer then
        # officially closes bidding → Evaluation (split confirmed 2026-07-19).
        'tendering': ('open_bidding', 'Open Bidding'),
        'bidding': ('close_bidding', 'Close Bidding'),
        'evaluation': ('record_award', 'Record Award'),
    }

    @api.depends('state', 'can_advance')
    @api.depends_context('uid')
    def _compute_next_action(self):
        """The single meaningful business action for the current state, its
        readiness and (when blocked) why. Replaces the generic Advance
        Stage: stage changes are the consequence of the named action."""
        authorized = (
            self.env.user.has_group('beast_proc_core.group_role_buyer')
            or self.env.user.has_group(
                'beast_proc_core.group_role_head_procurement')
            or self.env.user.has_group('beast_proc_core.group_beast_admin'))
        for rec in self:
            code = label = reason = False
            ready = False
            if rec.state in ('draft', 'returned'):
                code, label, ready = 'submit', _('Submit Business Need'), True
            elif rec.state in rec.NEXT_ACTION_HANDOFFS:
                code, label = rec.NEXT_ACTION_HANDOFFS[rec.state]
                if not authorized:
                    reason = _('Only a Buyer / Head of Procurement may take '
                               'this action.')
                elif not rec.can_advance:
                    reason = _('A stage gate is not yet satisfied — complete '
                               'the current stage first.')
                ready = bool(authorized and rec.can_advance)
            elif rec.state in ('business_review', 'budget_check',
                               'doa_approval', 'awarded'):
                code, label = 'awaiting_approval', _('Awaiting Approval')
                reason = _('Waiting on the assigned approver(s).')
            elif rec.state == 'sourcing':
                code, label = 'work_sourcing', _('Work the Sourcing Case')
                reason = _('Use the Sourcing tab: Assess Route → Confirm → '
                           'Complete Strategy.')
            elif rec.state == 'contracted':
                code, label = 'issue_po', _('Generate Purchase Order')
                reason = _('PO readiness and issuance take over (Post-Award).')
            rec.next_action_code = code
            rec.next_action_label = label
            rec.next_action_ready = ready
            rec.next_action_block_reason = False if ready else reason

    def action_do_next(self):
        """Perform the current state's hand-off action. Preconditions are
        validated (the button is hidden when not ready; the engine gates
        raise on any residual failure); the transition happens only on
        success."""
        self.ensure_one()
        if self.next_action_code == 'submit':
            return self.action_submit()
        if self.next_action_code in (
                'start_business_review',
                'open_bidding', 'close_bidding', 'record_award'):
            if not self.next_action_ready:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=self.next_action_block_reason or _(
                        'This action is not available yet.'),
                    required_action=_('Resolve the blocker first.'))
            self.beast_advance(
                reason=_('%s by %s') % (self.next_action_label,
                                        self.env.user.name))
        return True

    # ------------------------------------------------------------------
    # One-page consolidation: approvals surface + decision on the PR
    # ------------------------------------------------------------------
    def _instance(self):
        self.ensure_one()
        return self.id and self.env['beast.workflow.instance'].search(
            [('model_name', '=', self._name), ('res_id', '=', self.id)],
            limit=1)

    @api.depends('state')
    @api.depends_context('uid')
    def _compute_approvals(self):
        for rec in self:
            instance = rec._instance()
            # sudo: the record rules scope request visibility to
            # owner/approvers — on the PR the requests are workflow state
            # (a dedicated read rule opens them to BEAST users; the sudo
            # covers the compute itself)
            requests = (instance and instance.sudo().approval_request_ids
                        or self.env['approval.request'].sudo())
            rec.approval_request_ids = [(6, 0, requests.ids)]
            rec.approval_count = len(requests)
            # flatten every stage's approver lines so the Approvals tab shows
            # ALL approvers (sequential chains included), not just the request
            rec.approver_line_ids = [
                (6, 0, requests.mapped('approver_ids').ids)]
            mine = requests.filtered(
                lambda r: r.request_status in ('new', 'pending',
                                               'under_approval')
                and any(a.user_id.id == self.env.uid
                        and a.status in ('new', 'pending')
                        for a in r.approver_ids))
            # unassigned role tickets must be CLAIMED before deciding —
            # the decision buttons belong to the assigned approver only
            claimable = mine.filtered(
                lambda r: r._beast_requires_claim()) \
                if 'claimed_by_id' in requests._fields \
                else requests.browse()
            rec.my_claimable_approval_id = claimable[:1].id
            rec.my_pending_approval_id = (mine - claimable)[:1].id

    def action_claim_request(self):
        """Claim the unassigned role ticket right here — the claimer
        becomes the assigned approver; other role members stop seeing it."""
        self.ensure_one()
        request = self.my_claimable_approval_id
        if request:
            request.action_claim()
        return True

    def action_approve_request(self):
        """Approve the pending request right here — the decision still runs
        as the acting user through the full bridge (SoD + matrix authority
        re-validation, audit, engine advance)."""
        self.ensure_one()
        request = self.my_pending_approval_id
        if request:
            request.action_approve()
        return True

    def action_refuse_request(self):
        """Targeted refusal (Ticket 9.2): the wizard demands the correction
        instruction and the stage to return to."""
        self.ensure_one()
        request = self.my_pending_approval_id
        if not request:
            return True
        return request.action_open_refuse_wizard()

    def action_view_approvals(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Approvals — %s') % self.reference,
            'res_model': 'approval.request',
            'view_mode': 'tree,form',
            'domain': [('id', 'in', self.approval_request_ids.ids)],
        }

    @api.depends('state')
    @api.depends_context('uid')
    def _compute_next_action_hint(self):
        for rec in self:
            hint = False
            if rec.state == 'returned' and rec.return_instruction:
                hint = _('RETURNED for correction: %s%s Fix and resubmit.') % (
                    rec.return_instruction,
                    rec.return_flagged_line_ids and
                    _(' (flagged: %s).') % ', '.join(
                        rec.return_flagged_line_ids.mapped('display_name'))
                    or ' ')
            elif rec.state in ('draft', 'returned'):
                hint = _('Draft — complete the request (department, '
                         'dimensions, lines, documents) and Submit.')
            elif rec.state == 'submitted':
                hint = _('Submitted — intake hand-off: use "Start Business '
                         'Review" to open Business Review.')
            elif rec.state in ('business_review', 'budget_check',
                               'doa_approval', 'awarded'):
                pending = rec.approval_request_ids.filtered(
                    lambda r: r.request_status in ('new', 'pending',
                                                   'under_approval'))
                names = pending.sudo().mapped('approver_ids').filtered(
                    lambda a: a.status == 'pending').mapped('user_id.name')
                who = ', '.join(names) or _('the matrix-resolved approver')
                if rec.state == 'budget_check':
                    hint = rec._budget_check_hint(who)
                else:
                    hint = _('%s — waiting on: %s.') % (
                        dict(PR_STATES).get(rec.state, rec.state), who)
            elif rec.state == 'approved':
                hint = _('Approved — forwarded to Sourcing automatically.')
            elif rec.state == 'sourcing':
                hint = _('Sourcing — the buyer drives the case: Assess '
                         'Route → Confirm → Complete Strategy.')
            elif rec.state == 'tendering':
                hint = _('Tendering — closing the tender submissions completes '
                         'this stage automatically; direct routes use '
                         '"Complete Tendering".')
            elif rec.state == 'evaluation':
                hint = _('Evaluation — once scoring/ranking is done, use '
                         '"Record Award" to move to Award.')
            elif rec.state == 'contracted':
                hint = _('Contracted — PO readiness and issuance take over '
                         '(ZPO01).')
            rec.next_action_hint = hint

    def _format_pending_users(self, users, group=None):
        """Readable pending-on party: up to four names, then a +N tail;
        the bare group name when membership is empty."""
        names = users.mapped('name')
        if not names:
            return group and group.name or _('the FP&A team')
        if len(names) > 4:
            return _('%s +%d more') % (', '.join(names[:4]), len(names) - 4)
        return ', '.join(names)

    def _budget_check_hint(self, who):
        """Budget Check pending-on, precisely: FP&A clearance needed, the
        external-confirmation approver, or the stage approver — the banner
        always names who the request waits on (soft-guarded: the budget
        module is optional to this one)."""
        self.ensure_one()
        env = self.env
        if 'beast.budget.reservation' not in env:
            return _('Budget Check — waiting on: %s.') % who
        reservations = env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', self._name), ('res_id', '=', self.id)])
        if reservations.filtered(lambda r: r.state in ('cleared',
                                                       'consumed')):
            return _('Budget Check — budget cleared; waiting on approval '
                     'by: %s.') % who
        pending_conf = 'beast.external.budget.confirmation' in env and \
            env['beast.external.budget.confirmation'].sudo().search([
                ('reservation_id', 'in', reservations.ids),
                ('state', '=', 'pending')], limit=1)
        if pending_conf:
            group = pending_conf._approver_group()
            names = self._format_pending_users(
                group and group.users.filtered('active')
                or env['res.users'], group)
            return _('Budget Check — external budget confirmation %s '
                     'recorded; PENDING approval by: %s.') % (
                pending_conf.reference, names)
        group = env.ref('beast_proc_core.group_role_budget_approver',
                        raise_if_not_found=False)
        names = self._format_pending_users(
            group and group.users.filtered('active') or env['res.users'],
            group)
        return _('Budget Check — NO budget cleared. Pending on FP&A (%s) '
                 'to clear the budget (ZFUND01) — the team has been '
                 'notified.') % names

    # ------------------------------------------------------------------
    # One-page flow item 6: live pre-submission checklist (advisory mirror
    # of action_submit's blocking validations — the server stays
    # authoritative; this only kills the error roundtrips)
    # ------------------------------------------------------------------
    submission_checklist_html = fields.Html(
        compute='_compute_submission_checklist', sanitize=False,
        string='Pre-submission Checklist')

    @api.depends('state', 'context_type', 'department_id', 'org_unit_ref',
                 'need_date', 'event_ref',
                 'scope_of_work_file', 'specification_file', 'schedule_file',
                 'cost_estimate_file',
                 'line_ids.quantity', 'line_ids.uom_id', 'line_ids.name',
                 'line_ids.catalogue_item_id',
                 'line_ids.smart_questions_done',
                 'line_ids.pending_catalogue_request_id')
    def _compute_submission_checklist(self):
        for rec in self:
            if rec.state not in ('draft', 'returned'):
                rec.submission_checklist_html = False
                continue
            rec.submission_checklist_html = rec._render_checklist(
                rec._submission_checklist())

    def _submission_checklist(self):
        """[(ok, label, hint)] mirroring action_submit's checks, without
        side effects."""
        self.ensure_one()
        today = fields.Date.context_today(self)
        checks = []

        checks.append((bool(self.context_type),
                       _('Business Line selected'),
                       _('Choose Corporate or Event production.')))
        if self.context_type == 'event':
            event_dim = self._event_dimension()
            event_value = (event_dim and self[event_dim.field_name]) or False
            checks.append((bool(event_value or self.event_ref),
                           _('Event identified'),
                           _('Select the event under Financial '
                             'Dimensions.')))
            missing_docs = [label for field, label, _t in SUBMISSION_DOC_SLOTS
                            if not self[field]]
            checks.append((not missing_docs,
                           _('Sourcing-pack documents (4 slots)'),
                           _('Missing: %s.') % ', '.join(missing_docs)
                           if missing_docs else ''))
        else:
            checks.append((bool(self.department_id or self.org_unit_ref),
                           _('Business Org (department)'),
                           _('Select the requesting department.')))

        checks.append((bool(self.line_ids),
                       _('At least one line'),
                       _('Add what is being requested.')))
        checks.append((bool(self.need_date and self.need_date >= today),
                       _('Need-by date set and not in the past'),
                       _('Set a date of today or later.')))

        bad_lines = self.line_ids.filtered(
            lambda l: l.quantity <= 0 or not l.uom_id
            or (not l.catalogue_item_id and not (l.name or '').strip()))
        checks.append((bool(self.line_ids) and not bad_lines,
                       _('Lines complete (quantity, UoM, description)'),
                       _('Fix: %s.') % ', '.join(
                           bad_lines.mapped('display_name'))
                       if bad_lines else ''))

        # §4.6: free-text lines are first-class by default — the
        # catalogue-only checks apply only when the policy control
        # explicitly blocks free lines (param set to False)
        if self.env['ir.config_parameter'].sudo().get_param(
                'beast_pr.allow_free_lines', 'True') != 'True':
            pending = self.line_ids.filtered(
                lambda l: not l.catalogue_item_id
                and l.pending_catalogue_request_id
                and l.pending_catalogue_request_id.state != 'approved')
            checks.append((not pending,
                           _('No unresolved new-item requests'),
                           _('In the cataloguing cycle (you will be '
                             'notified): %s.') % ', '.join(
                               pending.mapped(
                                   'pending_catalogue_request_id.name'))
                           if pending else ''))
            free = self.line_ids.filtered(
                lambda l: not l.catalogue_item_id
                and not l.pending_catalogue_request_id)
            checks.append((not free,
                           _('Approved catalogue item on every line'),
                           _('Pick a published item or Request Cataloguing '
                             'on: %s.') % ', '.join(
                               free.mapped('display_name'))
                           if free else ''))

        questions = self.line_ids.filtered(
            lambda l: l.catalogue_item_id
            and l.catalogue_item_id.smart_question_survey_id
            and not l.smart_questions_done)
        checks.append((not questions,
                       _('Smart questions answered'),
                       _('Open the question set on: %s.') % ', '.join(
                           questions.mapped('display_name'))
                       if questions else ''))

        if 'beast.fd.rule' in self.env and self.line_ids:
            Rule = self.env['beast.fd.rule']
            missing = set()
            for line in self.line_ids:
                resolved = Rule.resolve_line(
                    company=self.company_id,
                    context_applicability=self.context_type or 'corporate',
                    gl_account=line.effective_line_gl() or None,
                    category=line.catalogue_item_id.category,
                    product=None, partner=None,
                    department=self.department_id or None)
                for level, spec in resolved.items():
                    if not spec.get('mandatory') or spec.get('default'):
                        continue
                    field = spec.get('field') or \
                        'analytic_account_ids_level_%d' % int(level)
                    line_val = field in line._fields and line[field]
                    header_val = field in self._fields and self[field]
                    if not (line_val or header_val):
                        missing.add(spec.get('label') or str(level))
            checks.append((not missing,
                           _('Mandatory financial dimensions'),
                           _('Fill (header or line): %s.') % ', '.join(
                               sorted(missing)) if missing else ''))
        return checks

    # ------------------------------------------------------------------
    # One-page flow item 7: DoA preview — which approval chain the current
    # total triggers, read LIVE from the matrix (expectation management
    # before submission; the request-time resolution stays authoritative)
    # ------------------------------------------------------------------
    doa_preview_html = fields.Html(
        compute='_compute_doa_preview', sanitize=False,
        string='Approval Chain Preview')

    #: states in which the chain panel stays live ON the PR — the
    #: requester follows their approvers from draft to decision
    DOA_PREVIEW_STATES = ('draft', 'returned', 'submitted',
                          'business_review', 'budget_check',
                          'doa_approval')

    @api.depends('amount_total', 'context_type', 'org_unit_ref',
                 'department_id', 'state', 'line_ids.price_estimate',
                 'line_ids.quantity')
    def _compute_doa_preview(self):
        for rec in self:
            if rec.state not in rec.DOA_PREVIEW_STATES:
                rec.doa_preview_html = False
                continue
            rec.doa_preview_html = rec._render_doa_preview()

    def _doa_live_items(self, code, label, by_stage):
        """The SPAWNED stage rendered from its real approval request(s):
        per-approver progress marks instead of the matrix preview."""
        from odoo.tools import html_escape as esc
        requests = by_stage.get(code)
        if not requests:
            return []
        marks = {'approved': '✓', 'refused': '✗', 'pending': '⏳',
                 'new': '⏳'}
        items = []
        for req in requests:
            req = req.sudo()
            parts = ', '.join(
                '%s %s' % (marks.get(a.status, '·'),
                           esc(a.user_id.name or ''))
                for a in req.approver_ids)
            status = dict(req._fields['request_status'].selection).get(
                req.request_status, req.request_status)
            items.append('<li><b>%s</b> — %s: %s</li>'
                         % (esc(label), esc(status),
                            parts or esc(_('(no approver line)'))))
        return items

    def _render_doa_preview(self):
        self.ensure_one()
        workflow = self.env['beast.workflow.definition'].sudo().search(
            [('code', '=', 'BEAST.PR'), ('active', '=', True)], limit=1)
        if not workflow:
            return False
        Matrix = self.env['beast.approval.matrix'].sudo()
        amount = self.amount_total or 0.0
        # live progress once the flow runs: spawned requests per stage
        instance = self._instance()
        by_stage = {}
        if instance:
            for req in instance.sudo().approval_request_ids:
                by_stage.setdefault(req.beast_stage_code, []).append(req)
        upcoming = _('upcoming — ') if by_stage else ''
        items = []
        for stage in workflow.stage_ids.filtered('is_approval').sorted(
                'sequence'):
            live = self._doa_live_items(stage.code, stage.name, by_stage)
            if live:
                items.extend(live)
                items.extend(self._doa_band_preview_items(
                    stage, Matrix, amount, by_stage=by_stage))
                continue
            # THE same resolution the real request uses (Track C6):
            # record-sourced dimensions, record-bound approvers, requester
            # SoD — the preview can no longer drift from request time.
            try:
                rows, effective_mode, users = Matrix.resolve_effective_chain(
                    stage.code, amount, record=self)
            except Exception:  # noqa: BLE001 — preview never blocks drafting
                items.append('<li><b>%s</b> — %s</li>'
                             % (stage.name,
                                _('unresolvable — assign the approver role '
                                  '(ZROL01)')))
                continue
            if not rows:
                items.append(
                    '<li class="text-warning"><b>%s</b> — %s</li>'
                    % (stage.name,
                       _('no matrix row covers this band — configure '
                         'ZAPR01')))
                continue
            mode_label = {
                'sequential': _('sequential'),
                'parallel': _('parallel'),
            }.get(effective_mode, _('single — any listed approver'))
            who = ', '.join(users.mapped('name')) \
                or self._doa_preview_deadlock_label(Matrix)
            items.append('<li><b>%s</b> — %s%s: %s</li>'
                         % (stage.name, upcoming, mode_label, who))
            items.extend(self._doa_band_preview_items(
                stage, Matrix, amount, by_stage=by_stage))
        header = (_('This total (%.2f SAR) triggers:')
                  if self.state in ('draft', 'returned')
                  else _('Approval chain (%.2f SAR) — ✓ approved, '
                         '⏳ pending, · waiting:')) % amount
        return (
            '<div class="o_beast_doa_preview"><b>%s</b>'
            '<ul class="list-unstyled mb-0">%s</ul></div>'
            % (header, ''.join(items)))

    def _doa_preview_deadlock_label(self, Matrix):
        """Preview text for a band whose resolved set is empty (SoD:
        requester-only) — since the real request now ESCALATES (user
        ruling 2026-07-27), the preview says so instead of pretending a
        dead-end."""
        pool = Matrix._deadlock_escalation_users(self)
        if pool:
            return _('no independent approver in the matrix (SoD) — the '
                     'approval will ESCALATE to: %s') % ', '.join(
                pool.mapped('name'))
        return _('no eligible approver — the only matrix-resolved approver '
                 'is you (SoD) and the escalation pools are empty: '
                 'configure an independent approver')

    def _doa_band_preview_items(self, stage, Matrix, amount,
                                by_stage=None):
        """S3: DoA is a follow-on APPROVAL after the anchor stage, not a
        stage — the preview still shows its resolved authority (and any
        standing delegation basis) right after the anchor entry."""
        icp = self.env['ir.config_parameter'].sudo()
        anchor = icp.get_param(
            'beast_approvals.doa_anchor_stage', 'budget_check')
        band_code = icp.get_param(
            'beast_approvals.doa_band_code', 'doa_approval')
        if not band_code or stage.code != anchor:
            return []
        live = self._doa_live_items(
            band_code, _('DoA Authority (follow-on approval)'),
            by_stage or {})
        if live:
            return live
        try:
            rows, effective_mode, users = Matrix.resolve_effective_chain(
                band_code, amount, record=self)
        except Exception:  # noqa: BLE001 — preview never blocks drafting
            return ['<li><b>%s</b> — %s</li>'
                    % (_('DoA Authority'),
                       _('unresolvable — assign the approver role '
                         '(ZROL01)'))]
        if not rows:
            return []
        mode_label = {
            'sequential': _('sequential'),
            'parallel': _('parallel'),
        }.get(effective_mode, _('single — any listed approver'))
        who = ', '.join(users.mapped('name')) \
            or self._doa_preview_deadlock_label(Matrix)
        items = ['<li><b>%s</b> — %s: %s</li>'
                 % (_('DoA Authority (follow-on approval)'),
                    mode_label, who)]
        for row in rows:
            for note in row.delegation_notes(record=self):
                items.append(
                    '<li class="text-muted" style="margin-left:12px;">'
                    '%s</li>' % note)
        return items

    def _render_checklist(self, checks):
        items = []
        for ok, label, hint in checks:
            icon = '&#10003;' if ok else '&#10007;'
            klass = 'text-success' if ok else 'text-danger'
            hint_html = (' <span class="text-muted">— %s</span>' % hint
                         if (hint and not ok) else '')
            items.append(
                '<li class="%s"><b>%s</b> %s%s</li>'
                % (klass, icon, label, hint_html))
        done = sum(1 for ok, _l, _h in checks if ok)
        return (
            '<div class="o_beast_checklist"><b>%s</b>'
            '<ul class="list-unstyled mb-0">%s</ul></div>'
            % (_('Ready to submit: %d / %d checks pass')
               % (done, len(checks)), ''.join(items)))

    @api.onchange('context_type', 'department_id')
    def _onchange_dimension_defaults(self):
        """MoF static values auto-set LIVE: when the request's conditions
        (business line / department) match a STATIC rule, the configured
        analytic account fills the empty header dimension — the requester
        sees it before submission (submit re-applies authoritatively)."""
        if 'beast.fd.rule' not in self.env:
            return
        if self.state and self.state not in ('draft', 'returned'):
            return
        resolved = self.env['beast.fd.rule'].resolve_line(
            company=self.company_id,
            context_applicability=self.context_type or 'corporate',
            department=self.department_id or None)
        for level, spec in resolved.items():
            field = spec.get('field') or \
                'analytic_account_ids_level_%d' % int(level)
            if spec.get('default') and field in self._fields \
                    and not self[field]:
                self[field] = spec['default']

    def action_open_clear_budget(self):
        """Open the ZFUND01 clearance WORKSPACE pre-filled with this PR —
        a SAVED record, full-screen, so the per-line actions execute
        directly (user feedback: the unsaved dialog kept closing /
        raising validation errors on every action)."""
        self.ensure_one()
        return self.env['beast.budget.clear.wizard'].open_for(self)

    def action_validate_budget(self):
        """On-demand run of the Budget Validation Engine (checkpoint 'pr').
        The verdict pops up immediately (bucket item 1) — full per-check
        detail stays in the Budget Validation tab."""
        self.ensure_one()
        result = self.env['beast.budget.validation'].validate(
            self, checkpoint='pr')
        # readable modal (color-coded banner + one row per check) instead
        # of the old text toast; machine detail stays on the tab
        return self.env['beast.budget.verdict.dialog'].open_for(
            result, reference=self.reference)

    def _compute_budget_reservation_count(self):
        # beast_proc_budget is not a dependency — count only when installed
        has_budget = 'beast.budget.reservation' in self.env
        for rec in self:
            rec.budget_reservation_count = has_budget and \
                self.env['beast.budget.reservation'].search_count([
                    ('model_name', '=', rec._name),
                    ('res_id', '=', rec.id)]) or 0

    def _compute_budget_fully_cleared(self):
        has_budget = 'beast.budget.reservation' in self.env
        active_states = ('draft', 'cleared', 'consumed')
        for rec in self:
            if not has_budget or not rec.id:
                rec.budget_fully_cleared = False
                continue
            Reservation = self.env['beast.budget.reservation'].sudo()
            lines = Reservation._line_clearance_lines(rec)
            if not lines:
                rec.budget_fully_cleared = bool(
                    Reservation.search_count([
                        ('model_name', '=', rec._name),
                        ('res_id', '=', rec.id),
                        ('state', 'in', active_states)]))
                continue
            covered = set(Reservation.search([
                ('model_name', '=', rec._name),
                ('res_id', '=', rec.id),
                ('state', 'in', active_states),
                ('line_res_id', 'in', lines.ids)]).mapped('line_res_id'))
            rec.budget_fully_cleared = all(
                line.id in covered for line in lines)

    def action_view_budget_reservations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Budget Reservations — %s') % self.reference,
            'res_model': 'beast.budget.reservation',
            'view_mode': 'tree,form',
            'domain': [('model_name', '=', self._name),
                       ('res_id', '=', self.id)],
            'context': {'default_model_name': self._name,
                        'default_res_id': self.id},
        }

    def write(self, vals):
        if 'department_id' in vals or 'event_id' in vals:
            vals = self._sync_org_refs(dict(vals))
        # State is the engine's alone (directive 6).
        if 'state' in vals and not self.env.context.get('beast_workflow_engine'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('The PR status is controlled by the workflow engine and '
                         'can never be written directly.'),
                required_action=_('Use the workflow actions (submit / approve / '
                                  'return / reject).'))
        # Frozen content after submission (version preservation).
        if PROTECTED_HEADER_FIELDS & set(vals):
            for rec in self:
                if rec.state not in ('draft', 'returned'):
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('Submitted content is frozen (version preservation).'),
                        required_action=_('Request a targeted return to reopen the '
                                          'content that must change.'),
                        reference=rec.reference)
                if rec.state == 'returned' and rec.return_flagged_line_ids \
                        and not self.env.context.get('beast_pr_resubmitting'):
                    # targeted return v2: the return flagged specific
                    # LINES — unrelated header content stays frozen
                    self.env['beast.error.code'].raise_error(
                        'APR-001',
                        reason=_('This targeted return reopened only the '
                                 'flagged line(s): %s. The header stays '
                                 'frozen.') % ', '.join(
                            rec.return_flagged_line_ids.mapped(
                                'display_name')),
                        required_action=_('Correct the flagged lines per '
                                          'the instruction, then resubmit; '
                                          'other changes need a full '
                                          'return.'),
                        reference=rec.reference)
        res = super().write(vals)
        # sourcing-pack uploads register as controlled documents IMMEDIATELY
        # (they tally into the Documents counter from the moment of upload,
        # not only at submission)
        touched = [s for s in SUBMISSION_DOC_SLOTS if s[0] in vals]
        if touched:
            for rec in self:
                rec._register_doc_slots(touched)
        return res

    def _register_doc_slots(self, slots=None):
        """Wrap uploaded sourcing-pack slots as controlled documents INSIDE
        the request's Scope Package — the single source of truth for the
        exercise (req 11). Idempotent per slot; a re-upload refreshes the
        attachment."""
        self.ensure_one()
        Document = self.env['beast.document'].sudo()
        pkg = self.env['beast.scope.package'].sudo().get_or_create_for(self)
        for field_name, label, doc_type in (slots or SUBMISSION_DOC_SLOTS):
            content = self[field_name]
            if not content:
                continue
            doc_name = '%s — %s' % (self.reference, label)
            filename = self[field_name.replace('_file', '_filename')] or label
            existing = Document.search([
                ('res_model', '=', self._name), ('res_id', '=', self.id),
                ('name', '=', doc_name), ('is_current', '=', True)], limit=1)
            if existing and existing.attachment_id:
                existing.attachment_id.sudo().write(
                    {'datas': content, 'name': filename})
                if not existing.scope_package_id:
                    existing.scope_package_id = pkg.id
                continue
            attachment = self.env['ir.attachment'].sudo().create({
                'name': filename, 'datas': content,
                'res_model': self._name, 'res_id': self.id,
            })
            self.beast_attach_document(attachment, name=doc_name,
                                       doc_type=doc_type,
                                       scope_package_id=pkg.id)
        return True

    scope_package_id = fields.Many2one(
        'beast.scope.package', compute='_compute_scope_package',
        string='Scope Package')
    scope_document_count = fields.Integer(compute='_compute_scope_package')

    def _compute_scope_package(self):
        Pkg = self.env['beast.scope.package']
        for rec in self:
            pkg = rec.id and Pkg.sudo().search(
                [('model_name', '=', rec._name), ('res_id', '=', rec.id)],
                limit=1) or Pkg
            rec.scope_package_id = pkg.id
            rec.scope_document_count = pkg.document_count

    def action_open_scope_package(self):
        self.ensure_one()
        pkg = self.env['beast.scope.package'].sudo().get_or_create_for(self)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'beast.scope.package', 'res_id': pkg.id,
            'view_mode': 'form', 'target': 'current',
        }

    @api.model
    def _backfill_scope_packages(self):
        """One-time consolidation (req 11): group every existing request's
        controlled documents into its Scope Package. Idempotent — a request
        that already has a package is skipped; documents keep their files,
        references, versions and ownership."""
        Pkg = self.env['beast.scope.package'].sudo()
        Document = self.env['beast.document'].sudo()
        # requests that own controlled documents not yet in a package
        docs = Document.search([('res_model', '=', self._name),
                                ('scope_package_id', '=', False)])
        pr_ids = set(docs.mapped('res_id'))
        migrated = 0
        for pr in self.browse(list(pr_ids)).exists():
            Pkg.get_or_create_for(pr)  # adopts the record's loose documents
            migrated += 1
        return migrated

    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only draft purchase requests can be deleted.'),
                    required_action=_('Cancel the request instead — the record and '
                                      'its audit trail are preserved.'),
                    reference=rec.reference)
        return super().unlink()

    def copy(self, default=None):
        default = dict(default or {},
                       reference=False, state='draft', config_snapshot=False,
                       catalogue_snapshot=False, submitted_at=False,
                       sourcing_route=False, cost_string=False)
        return super().copy(default)

    # ------------------------------------------------------------------
    # Submission — flow 9.1 blocking validations, in order
    # ------------------------------------------------------------------
    def _assert_event_linkage(self):
        """R1.3 (event/MSA spec §2): event context always carries the
        operational Event; a corporate request declares its linkage — Yes
        makes the Event mandatory, No means NO event (Event addendum
        resolution stays off for general business)."""
        self.ensure_one()
        Err = self.env['beast.error.code']
        ref = self.reference
        if self.context_type == 'event' and not self.event_id:
            Err.raise_error(
                'DEPT-001',
                reason=_('an Event-context request cannot be submitted '
                         'without its operational Event.'),
                required_action=_('Select the Event, then submit.'),
                reference=ref)
        if self.context_type == 'corporate':
            if self.event_related == 'yes' and not self.event_id:
                Err.raise_error(
                    'DEPT-001',
                    reason=_('the request declares it supports an event — '
                             'the Event is mandatory.'),
                    required_action=_('Select the Event (or switch to '
                                      '"general business requirement").'),
                    reference=ref)
            if self.event_related == 'no' and self.event_id:
                Err.raise_error(
                    'DEPT-001',
                    reason=_('a general business requirement carries NO '
                             'Event — the linkage decides Event addendum '
                             'applicability.'),
                    required_action=_('Clear the Event, or declare the '
                                      'request event-related.'),
                    reference=ref)

    def _assert_allocations_balanced(self):
        """R1.5 balancing invariant (handoff §8.2): when a request funds
        through the allocation ledger, the ledger must BALANCE before the
        budget stage completes — Σ(line allocations) = line subtotal and
        Σ(lines) = the request total. Ledger presence triggers ledger
        rules; a legacy request with no allocations keeps the historic
        single-reservation path untouched."""
        Allocation = self.env['beast.budget.allocation']
        Err = self.env['beast.error.code']
        for rec in self:
            active = Allocation.search([
                ('request_id', '=', rec.id),
                ('state', 'in', ('draft', 'reserved', 'consumed'))])
            if not active:
                continue    # legacy funding path
            unlined = active.filtered(
                lambda a: not a.request_line_id
                and a.source != 'migration')
            if unlined:
                Err.raise_error(
                    'BUD-001',
                    reason=_('allocation(s) %s fund no request line — new '
                             'intake allocates per line.')
                           % ', '.join(unlined.mapped('reference')),
                    required_action=_('Assign each allocation to its '
                                      'request line.'),
                    reference=rec.reference)
            # a request funded ONLY by migrated PR-level allocations keeps
            # the legacy shape: no per-line balance exists to check — the
            # request-total reconciliation below still applies
            legacy_only = not active.filtered('request_line_id')
            if not legacy_only:
                for line in rec.line_ids:
                    allocated = Allocation.line_allocated(line)
                    if abs(allocated - line.subtotal) > 0.01:
                        Err.raise_error(
                            'BUD-001',
                            reason=_('line "%s" is unbalanced: allocated '
                                     '%s %.2f vs line subtotal %s %.2f.')
                                   % (line.name or line.id,
                                      rec.currency_id.name, allocated,
                                      rec.currency_id.name, line.subtotal),
                            required_action=_('Adjust the allocations so '
                                              'every line is funded '
                                              'exactly.'),
                            reference=rec.reference)
            total_allocated = Allocation.request_allocated(rec)
            if abs(total_allocated - rec.amount_total) > 0.01:
                Err.raise_error(
                    'BUD-001',
                    reason=_('the ledger allocates %s %.2f but the request '
                             'totals %s %.2f.')
                           % (rec.currency_id.name, total_allocated,
                              rec.currency_id.name, rec.amount_total),
                    required_action=_('Reconcile the allocations to the '
                                      'approved request total.'),
                    reference=rec.reference)

    def action_submit(self):
        self.ensure_one()
        # the submission machinery's own writes (dimension defaults,
        # snapshots, cost strings) are validated system behavior — the
        # flagged-line scope guards target MANUAL edits only
        self = self.with_context(beast_pr_resubmitting=True)
        Err = self.env['beast.error.code']
        today = fields.Date.context_today(self)
        ref = self.reference

        # 1. Exactly one Corporate XOR Event context
        if not self.context_type:
            Err.raise_error(
                'DEPT-001',
                reason=_('No Corporate/Event context is selected. Exactly one '
                         'context is mandatory.'),
                required_action=_('Choose Corporate or Event before submitting.'),
                reference=ref)
        if self.context_type == 'event':
            # the event IS a financial dimension value (registry row scoped
            # to the Event context) — no separate event field
            event_dim = self._event_dimension()
            event_value = (event_dim and self[event_dim.field_name]) or False
            if not (event_value or self.event_ref):
                Err.raise_error(
                    'DEPT-001',
                    reason=_('The Event context requires the %s dimension — '
                             'the event is identified by its value.')
                    % (event_dim.name if event_dim else _('Event')),
                    required_action=_('Select the event under Financial '
                                      'Dimensions, then submit.'),
                    reference=ref)
            if event_value and not self.event_ref:
                account = event_value.sudo()
                self.write({'event_ref': account.code or account.name})

        # 2. Organizational assignment — the requesting department for the
        #    Corporate context (a technical org_unit_ref alone also
        #    satisfies the key, e.g. records created through the API)
        if self.context_type == 'corporate' and not (
                self.department_id or self.org_unit_ref):
            Err.raise_error(
                'DEPT-001',
                reason=_('The request has no Business Org (department), so '
                         'approvals and visibility cannot be resolved.'),
                required_action=_('Select the requesting department and '
                                  'resubmit.'),
                reference=ref)
        if not self.org_unit_ref:
            # event-context requests carry the event as their org key
            self.write({'org_unit_ref': self.event_ref})

        # 2a. Classification-first intake — TOTAL_AGREED non-negotiable
        #     rule 2 (P0.2, supersedes the R1 rollout boundary): every
        #     line classifies and its L1 domain is financially ready.
        #     ON by default; a deployment still mid-migration switches
        #     the param off explicitly.
        if self.env['ir.config_parameter'].sudo().get_param(
                'beast_pr.line_classification_required', 'True') \
                in ('True', 'true', '1'):
            self.line_ids._assert_line_classified()

        # 2a-bis. R1.3 event linkage (event/MSA spec §2, same rollout
        #     boundary): event context always carries the operational
        #     Event; a corporate request declares its linkage.
        if self.env['ir.config_parameter'].sudo().get_param(
                'beast_pr.event_link_required', 'False') \
                in ('True', 'true', '1'):
            self._assert_event_linkage()

        # 2b. BU/Event access control (merge plan 3.2): a NON-EMPTY access
        #     list makes the target controlled — the requester must hold a
        #     grant (beast.access.request); empty list = open (default)
        controlled = None
        if self.context_type == 'corporate' and self.department_id:
            # active_test=False: an archived grantee (e.g. a bot-created
            # record) must not silently vanish from the list
            allowed = self.department_id.sudo().with_context(
                active_test=False).beast_allowed_user_ids
            if allowed and self.requester_id not in allowed:
                controlled = self.department_id.display_name
        elif self.context_type == 'event':
            event_dim = self._event_dimension()
            value = event_dim and self[event_dim.field_name]
            if value:
                allowed = value.sudo().with_context(
                    active_test=False).beast_allowed_user_ids
                if allowed and self.requester_id not in allowed:
                    controlled = value.display_name
        if controlled:
            Err.raise_error(
                'DEPT-001',
                reason=_('"%s" is ACCESS-CONTROLLED and %s holds no '
                         'grant.') % (controlled, self.requester_id.name),
                required_action=_('File an Access Request ("Request '
                                  'Access" on this form) — a Business '
                                  'Approver grants or refuses it; you are '
                                  'notified either way.'),
                owner=_('Business Approver'),
                reference=ref)

        # 3. Lines, quantities, UoM, need date
        if not self.line_ids:
            Err.raise_error(
                'ATT-001',
                reason=_('The request has no lines. At least one catalogue line '
                         'is required.'),
                required_action=_('Add at least one line from the catalogue.'),
                reference=ref)
        if not self.need_date:
            Err.raise_error(
                'ATT-001',
                reason=_('The need-by date is missing.'),
                required_action=_('Set the date the goods/services are needed.'),
                reference=ref)
        if self.need_date < today:
            Err.raise_error(
                'THR-001',
                reason=_('The need-by date (%s) is in the past.') % self.need_date,
                required_action=_('Set a need-by date of today or later.'),
                reference=ref)
        for line in self.line_ids:
            lref = '%s / %s' % (ref, line.display_name)
            if line.quantity <= 0:
                Err.raise_error(
                    'THR-001',
                    reason=_('Line "%s" has a non-positive quantity (%s). Every '
                             'line quantity must be greater than zero.')
                    % (line.display_name, line.quantity),
                    required_action=_('Correct the quantity on the line.'),
                    reference=lref)
            if not line.uom_id:
                Err.raise_error(
                    'ATT-001',
                    reason=_('Line "%s" has no unit of measure.') % line.display_name,
                    required_action=_('Set the unit of measure on the line.'),
                    reference=lref)

        # 3b. Sourcing-pack documents: MANDATORY for the Event context
        #     (scope, specifications, schedule, cost evidence); the same
        #     slots exist for Corporate requests but are optional.
        if self.context_type == 'event':
            for field_name, label, _doc_type in SUBMISSION_DOC_SLOTS:
                if not self[field_name]:
                    Err.raise_error(
                        'ATT-001',
                        reason=_('The %s document is mandatory for an Event '
                                 'request.') % label,
                        required_action=_('Upload the %s under Required '
                                          'Documents, then submit.') % label,
                        reference=ref)

        # 4. Catalogue lines must be published & available with no unresolved
        #    new-item request; NON-catalogue lines are allowed through with a
        #    description — the item is identified and catalogued later
        #    (needs_cataloguing carries them). 5. Mandatory smart questions.
        # §4.6 (TOTAL_AGREED, supersedes the 2026-07-16 catalogue-only
        # default): a free-text line is immediately valid — the PR
        # continues without waiting for catalogue approval UNLESS the
        # policy control explicitly blocks it (param set to False).
        allow_free_lines = self.env['ir.config_parameter'].sudo().get_param(
            'beast_pr.allow_free_lines', 'True') == 'True'
        for line in self.line_ids:
            lref = '%s / %s' % (ref, line.display_name)
            # capex sub-form mandate (merge plan 2.5): an asset-account
            # line without its accounting coordinates cannot be submitted
            if line.is_capex and not (
                    (line.asset_class or '').strip()
                    and line.asset_useful_life_months > 0):
                Err.raise_error(
                    'ATT-001',
                    reason=_('Line "%s" books to an ASSET account (%s) — '
                             'the capex details are incomplete.')
                    % (line.display_name, line.effective_line_gl().code),
                    required_action=_('Open the line and complete the '
                                      'Capex Asset Details: asset class '
                                      'and useful life (months) are '
                                      'mandatory; tag, custodian, location '
                                      'and ready-for-use date complete the '
                                      'asset master hand-off.'),
                    owner=_('Requester'),
                    reference=lref)
            if not line.catalogue_item_id:
                pending = line.pending_catalogue_request_id
                if pending and pending.state != 'approved' \
                        and not allow_free_lines:
                    # catalogue-only policy: the cycle must finish first.
                    # §4.6 default: the PR continues while the linked
                    # request runs its governance in parallel.
                    Err.raise_error(
                        'ATT-001',
                        reason=_('Catalogue item request #%s ("%s") is still '
                                 'in the cataloguing cycle (%s) — you will '
                                 'be notified when the item is available.')
                        % (pending.id, pending.name,
                           dict(pending._fields['state'].selection).get(
                               pending.state, pending.state)),
                        required_action=_('Wait for Procurement validation '
                                          'and the FP&A financial mapping '
                                          '(or remove the pending line).'),
                        owner=_('Category Manager / FP&A'),
                        reference=lref)
                if not allow_free_lines:
                    # catalogue-only policy (user decision 2026-07-16):
                    # requesters pick APPROVED items; anything else goes
                    # through the cataloguing cycle first
                    Err.raise_error(
                        'ATT-001',
                        reason=_('Only APPROVED catalogue items can be '
                                 'requested — line "%s" carries none.')
                        % line.display_name,
                        required_action=_('Pick a published catalogue item, '
                                          'or click "Request Cataloguing" '
                                          'on the line: Procurement '
                                          'validates it, FP&A assigns the '
                                          'financial mapping, and you are '
                                          'notified the moment the item is '
                                          'available.'),
                        owner=_('Requester'),
                        reference=lref)
                if not (line.name or '').strip():
                    Err.raise_error(
                        'ATT-001',
                        reason=_('A line without a catalogue item needs a '
                                 'description of what is being requested.'),
                        required_action=_('Describe the item/service on the '
                                          'line (it will be catalogued once '
                                          'its nature is identified).'),
                        reference=lref)
                continue
            item = line.catalogue_item_id
            if not item.is_available_for(self.company_id, self.context_type, today):
                Err.raise_error(
                    'AA-001',
                    reason=_('Catalogue item %s is not published/visible for '
                             'company "%s" and the %s context on %s.')
                    % (item.display_name, self.company_id.name,
                       self.context_type, today),
                    required_action=_('Pick an available catalogue item, or ask the '
                                      'Category Manager to publish/extend this one.'),
                    owner=_('Category Manager'),
                    reference=lref)
            resolved_survey = item.resolve_smart_survey(
                context_type=self.context_type, company=self.company_id) \
                if hasattr(item, 'resolve_smart_survey') \
                else item.smart_question_survey_id
            if resolved_survey and not line.smart_questions_done:
                Err.raise_error(
                    'ATT-001',
                    reason=_('Mandatory smart questions for item %s are '
                             'unanswered.') % item.display_name,
                    required_action=_('Complete the item\'s question set on the '
                                      'line, then submit again.'),
                    reference=lref)

        # 6. Financial dimensions: header inheritance → resolve → snapshot →
        #    defaults → enforce → cost string (requesters never see raw FD
        #    jargon; the rule set in force is frozen per line — version
        #    preservation). Precedence per level: explicit line value →
        #    header value → configured rule default.
        self._apply_header_dimensions()
        header_cost = []
        for line in self.line_ids:
            lref = '%s / %s' % (ref, line.display_name)
            short, _conflicts = line._resolve_and_apply_dimensions(
                self.context_type, self.department_id,
                reference=lref, block=True)
            header_cost.append(short)

        # 6b. Safety net: any sourcing-pack file not yet wrapped (files are
        #     normally registered the moment they are uploaded)
        self._register_doc_slots()

        # 7. Immutable submission snapshot (version preservation)
        self.write({
            'config_snapshot': self.env['beast.config.version'].snapshot_refs(),
            'catalogue_snapshot': ', '.join(
                '%s v%s' % (l.catalogue_item_id.code, l.catalogue_item_id.version)
                for l in self.line_ids if l.catalogue_item_id),
            'submitted_at': fields.Datetime.now(),
            'cost_string': header_cost[0] if header_cost else False,
        })

        # 8. Audit + hand off to the engine (sole state mutator from here on)
        self.beast_audit(
            'PR-SUBMIT',
            reason=_('PR submitted — snapshot frozen (%s line(s), total %s %s)')
            % (len(self.line_ids), self.amount_total, self.currency_id.name),
            config_version_ref=self.config_snapshot)
        was_returned = self.state == 'returned'
        correction = self.return_instruction
        if self.return_flagged_line_ids or self.return_instruction:
            self.sudo().write({'return_flagged_line_ids': [(5, 0, 0)],
                               'return_instruction': False})
        # immutable content version (v1 = original submission, v2+ =
        # resubmissions) — re-approvers decide on the version DIFF
        self._record_submitted_version(
            _('Resubmission — %s') % correction if correction
            else (_('Resubmission after correction.') if was_returned
                  else _('Initial submission.')))
        self.env['beast.notification.rule'].sudo().fire(
            'PR-SUBMIT', self,
            body=_('Purchase request %s submitted (%d line(s), total '
                   '%s %s).') % (self.reference, len(self.line_ids),
                                 self.amount_total, self.currency_id.name))
        # direct search, NOT the beast_instance_id compute: reading the
        # non-stored compute before start() would cache it EMPTY for the
        # whole transaction (it has no depends to invalidate it)
        instance = self.env['beast.workflow.instance'].search(
            [('model_name', '=', self._name), ('res_id', '=', self.id)],
            order='id desc', limit=1)
        if was_returned and instance and instance.status == 'running' \
                and instance.current_stage_id:
            # resubmission after a targeted return: the SAME instance
            # resumes at the return-target stage — history stays on one
            # timeline, the fronting approval reopens against the
            # corrected content
            instance.resume_after_return(
                note=_('Resubmitted after correction.'))
        else:
            # phase 2D: preconditions (context + department) compute which
            # workflow/path this request takes; default BEAST.PR when no
            # route is configured (opt-in, never breaks the default flow)
            route, workflow_code = self._resolved_workflow_code()
            if route:
                self.route_id = route.id
            self.beast_start_workflow(workflow_code)
        return True

    def action_cancel(self):
        for rec in self:
            if rec.state != 'draft' and not self.env.user.has_group(
                    'beast_proc_core.group_beast_admin'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only draft purchase requests can be cancelled by the '
                             'requester; in-flight requests are cancelled by an '
                             'administrator or rejected through the workflow.'),
                    required_action=_('Ask the current stage owner to reject, or an '
                                      'administrator to cancel.'),
                    reference=rec.reference)
            rec.beast_audit('PR-CANCEL',
                            reason=_('Cancelled by %s') % self.env.user.name)
            if rec.beast_instance_id and rec.beast_instance_id.status == 'running':
                rec.beast_reject(_('Cancelled by %s') % self.env.user.name)
            else:
                # No engine instance exists yet (draft) — nothing to sync from;
                # this is the one sanctioned direct state write path.
                rec.with_context(beast_workflow_engine=True).write(
                    {'state': 'cancelled'})
        return True


class BeastProcRequestLine(models.Model):
    _name = 'beast.proc.request.line'
    _description = 'BEAST PROC Purchase Request Line'
    _inherit = ['analytic.account.mixin', 'beast.financial.line.mixin']
    _order = 'request_id, sequence, id'
    _rec_name = 'name'

    request_id = fields.Many2one('beast.proc.request', required=True,
                                 ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    catalogue_item_id = fields.Many2one('beast.catalogue.item', string='Catalogue Item')
    pending_catalogue_request_id = fields.Many2one(
        'beast.catalogue.request', string='Pending Item Request', copy=False,
        help="Linked new-item request when the item does not exist yet. The "
             "line blocks submission until the request is approved and the "
             "created item is selected.")
    # R1.2 (classification-first intake): every line carries ONE spend
    # classification. A catalogue item SUPPLIES it (read-only on the line —
    # reclassification is a governed Procurement action, requester spec §2.1);
    # a descriptive line picks it from the selectable nodes (§2.2). The
    # header spend_pool_id stays as the legacy compatibility/summary value
    # (handoff §8.2 strategy 1-2).
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification', index=True,
        domain="[('selectable', '=', True)]",
        help="The line's spend classification (full path shown). Supplied "
             "by the catalogue item when one is selected; required on "
             "descriptive lines once classification-first intake is "
             "enforced (beast_pr.line_classification_required).")
    name = fields.Char(string='Description')
    description = fields.Text(string='Additional Specification')
    # transaction-specific info the requester supplies per selected item
    # (the catalogue stays authoritative for name/uom/description/financials)
    line_need_date = fields.Date(
        string='Required Date',
        help="Line-specific required date; falls back to the request's "
             "need-by date when empty.")
    delivery_location = fields.Char(
        string='Delivery Location',
        help="Where this line is to be delivered / performed.")
    needs_cataloguing = fields.Boolean(
        compute='_compute_needs_cataloguing', store=True,
        help="The line was submitted without a catalogue item — it is "
             "carried over and catalogued once the nature of the item is "
             "identified.")
    quantity = fields.Float(default=1.0)
    uom_id = fields.Many2one('uom.uom', string='UoM')
    price_estimate = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one(related='request_id.currency_id', store=True,
                                  readonly=True)
    subtotal = fields.Monetary(compute='_compute_subtotal', store=True,
                               currency_field='currency_id')
    gl_account_id = fields.Many2one(
        'account.account', string='GL Account',
        help="Proposed from the catalogue item's financial mapping; feeds the "
             "dimension rule resolution (L2 GL layer).")
    dimension_rules_snapshot = fields.Text(
        readonly=True, copy=False,
        help="Resolved dimension rule set (JSON) frozen at submission.")
    cost_string = fields.Char(readonly=True, copy=False)
    dimension_conflict_note = fields.Text(
        readonly=True, copy=False,
        help="Set when a GL's rules narrow a dimension's allowed set and a "
             "value already on the line falls outside it. The value is NOT "
             "changed — an authorised overrider resolves it (Override "
             "Dimension). Empty = no conflict.")
    dimensions_set_by_fpa = fields.Boolean(
        string='GL/Dimensions set by FP&A', readonly=True, copy=False,
        help="True when FP&A supplied the GL and derived the dimensions during "
             "budget clearance (late GL). These are then reverse-engineered "
             "onto the linked catalogue item's preset so future PRs inherit "
             "them (fill-empty only, audited CAT-GL-BACKFILL).")
    survey_user_input_id = fields.Many2one(
        'survey.user_input', string='Smart Question Answers', copy=False)
    smart_questions_done = fields.Boolean(copy=False)
    state = fields.Selection(related='request_id.state', store=True, readonly=True)

    # ---- capex sub-form (merge plan 2.5, Ticket §2 [461]): a line booking
    #      to an ASSET account carries the asset master coordinates —
    #      class + useful life are mandatory at submission
    is_capex = fields.Boolean(
        compute='_compute_is_capex', string='CAPEX',
        help="The line books to an asset-group GL account — the capex "
             "asset details apply (class + useful life mandatory).")
    asset_class = fields.Char(
        string='Asset Class',
        help="Asset accounting class (e.g. IT Equipment, Vehicles, "
             "Leasehold Improvements).")
    asset_tag = fields.Char(
        string='Asset Tag',
        help="Physical tag / label reference, when already assigned.")
    asset_custodian_id = fields.Many2one(
        'hr.employee', string='Custodian',
        help="The employee responsible for the asset.")
    asset_location = fields.Char(
        string='Asset Location',
        help="Where the asset will live (site / building / room).")
    asset_ready_for_use_date = fields.Date(
        string='Ready for Use',
        help="Expected in-service date — depreciation starts here, not at "
             "receipt.")
    asset_useful_life_months = fields.Integer(
        string='Useful Life (months)',
        help="Depreciation horizon in months.")

    @api.depends('gl_account_id', 'gl_account_id.user_type_id',
                 'catalogue_item_id.gl_account_id', 'spend_pool_id')
    def _compute_is_capex(self):
        for line in self:
            gl = line.effective_line_gl()
            # sudo: the asset/expense classification of the CONFIG-derived
            # GL is configuration metadata, not user data (§8.2 —
            # requesters hold no accounting ACLs, and account.account.type
            # is gated to accounting/purchase groups)
            line.is_capex = bool(
                gl and gl.sudo().user_type_id.internal_group == 'asset')

    catalogue_suggestion = fields.Char(
        compute='_compute_catalogue_suggestion', string='Catalogue Hint',
        help="Similar PUBLISHED catalogue items spotted from the free-text "
             "description — picking one avoids cataloguing debt.")

    @api.depends('name', 'catalogue_item_id')
    def _compute_catalogue_suggestion(self):
        has_catalogue = 'beast.catalogue.item' in self.env
        Item = has_catalogue and self.env['beast.catalogue.item'].sudo()
        for line in self:
            line.catalogue_suggestion = False
            if not has_catalogue or line.catalogue_item_id \
                    or not (line.name or '').strip():
                continue
            tokens = [t for t in line.name.split() if len(t) >= 4][:3]
            if not tokens:
                continue
            matches = Item.search(
                [('state', '=', 'published')]
                + expression.OR([[('name', 'ilike', t)] for t in tokens]),
                limit=3)
            if matches:
                line.catalogue_suggestion = _(
                    'Similar catalogue items exist: %s — pick one instead '
                    'of free text.') % ', '.join(matches.mapped('name'))

    def action_request_cataloguing(self, reason=None):
        """One-page flow item 9: burn down needs-cataloguing debt — a free
        line files its new-item request in one click (the Category Manager
        gets the worklist task via the request's own create hook).
        ``reason``: the requester's REAL justification (handoff §6.2 —
        never an auto-filled placeholder when the caller has it)."""
        for line in self:
            ref = '%s / %s' % (line.request_id.reference, line.display_name)
            if line.catalogue_item_id:
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('The line already carries catalogue item %s.')
                    % line.catalogue_item_id.display_name,
                    required_action=_('Cataloguing requests are for '
                                      'free-text lines only.'),
                    reference=ref)
            pending = line.pending_catalogue_request_id
            if pending and pending.state != 'rejected':
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('Item request "%s" is already %s for this '
                             'line.') % (pending.name, pending.state),
                    required_action=_('Wait for the Category Manager to '
                                      'resolve it.'),
                    reference=ref)
            if not (line.name or '').strip():
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('Describe the item/service on the line first — '
                             'the request needs a name.'),
                    required_action=_('Fill the line description, then '
                                      'request cataloguing.'),
                    reference=ref)
            request = self.env['beast.catalogue.request'].create({
                'name': line.name,
                'description': line.description or line.name,
                'needed_by': line.request_id.need_date,
                'justification': (reason or '').strip()
                or _('Requested from PR line %s') % ref,
                'suggested_spend_pool_id': line.spend_pool_id.id or False,
                'pr_line_ref': '%s,%s' % (line._name, line.id),
            })
            line.pending_catalogue_request_id = request
            line.request_id.message_post(
                body=_('New-item cataloguing requested for line "%s" '
                       '(request: %s).') % (line.name, request.name))
        return True

    @api.depends('quantity', 'price_estimate')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = (line.quantity or 0.0) * (line.price_estimate or 0.0)

    @api.depends('catalogue_item_id')
    def _compute_needs_cataloguing(self):
        for line in self:
            line.needs_cataloguing = not line.catalogue_item_id

    def effective_need_date(self):
        """The line's required date, falling back to the request need-by
        date — used by downstream delivery/scheduling."""
        self.ensure_one()
        return self.line_need_date or self.request_id.need_date

    def action_override_dimension(self):
        """Open the governed financial-dimension override wizard for this
        line (Overrider role; reason + audit enforced by the wizard)."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Override Financial Dimension'),
            'res_model': 'beast.fd.override.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_line_id': self.id},
        }

    def _resolve_and_apply_dimensions(self, context_type, department,
                                      reference=None, block=False,
                                      refresh_defaults=False):
        """Resolve the FD rule engine for this line (L2 = GL Account Defaults)
        and apply the result: fill EMPTY level fields from the resolved
        defaults (explicit values are kept — precedence line > header >
        rule default), freeze ``dimension_rules_snapshot``, recompute
        ``cost_string``, and FLAG conflicts — a non-empty value now outside
        the GL-narrowed domain is recorded in ``dimension_conflict_note`` and
        NEVER silently changed (an Overrider resolves it).

        ``refresh_defaults=True`` (live finding): a level whose CURRENT
        value still equals the PREVIOUS snapshot's rule default is DERIVED
        state, not a user choice — it follows the (changed) GL Account
        Defaults on refresh. Values differing from the old default stay
        untouched (the conflict flag covers domain misfits).

        Shared by PR submission (``block=True`` → enforce mandatory FD-001 and
        cost completeness COST-001, the historical behaviour) and by the
        budgeting-stage late-GL write-back (``block=False`` → flag only). The
        caller assigns the level fields, so post-submit callers must run under
        the ``beast_budget_gl_writeback`` context (see ``_check_editable``).
        Returns ``(short_cost_string, conflicts)``."""
        self.ensure_one()
        pr = self.request_id
        company = pr.company_id
        Rule = self.env['beast.fd.rule']
        Dimension = self.env['beast.fd.dimension']
        AA = self.env['account.analytic.account']
        resolved = Rule.resolve_line(
            company=company,
            context_applicability=context_type,
            # the EFFECTIVE GL (handoff §1.3): a line whose GL is implied
            # by its catalogue item or L1 domain derives dimensions from
            # THAT GL's configuration, not from "no GL"
            gl_account=self.effective_line_gl() or None,
            category=self.catalogue_item_id.category,
            product=None, partner=None,
            department=department or None)
        prior = {}
        if refresh_defaults and self.dimension_rules_snapshot:
            try:
                prior = json.loads(self.dimension_rules_snapshot)
            except ValueError:
                prior = {}
        default_vals = {}
        conflicts, refreshed = [], []
        for level, spec in resolved.items():
            field = spec.get('field') or 'analytic_account_ids_level_%d' % level
            if field not in self._fields:
                continue
            current = self[field]
            if refresh_defaults and current:
                old_spec = prior.get(str(level)) or prior.get(level) or {}
                old_default = old_spec.get('default')
                if old_default and current.id == old_default \
                        and (spec.get('default') or False) != old_default:
                    # derived (still equals the old default) → follow the
                    # changed default; empty when none applies anymore
                    default_vals[field] = spec.get('default') or False
                    refreshed.append('%s: %s → %s' % (
                        spec.get('label') or field, current.display_name,
                        spec.get('default')
                        and AA.browse(spec['default']).display_name
                        or _('(none)')))
                    continue
            if spec.get('default') and not current:
                default_vals[field] = spec['default']
            elif spec.get('applicable') and current and spec.get('domain'):
                # existing value now outside the GL-narrowed domain → flag it
                # (only for dimensions this GL actually activates)
                if AA.search_count(
                        [('id', '=', current.id)] + list(spec['domain'])) == 0:
                    conflicts.append(
                        _('%s: "%s" is outside the set this GL allows.')
                        % (spec.get('label') or field, current.display_name))
        if default_vals:
            self.write(default_vals)
        if refreshed:
            self.env['beast.audit.event'].sudo().log(
                pr._name, pr.id, 'FD-DEFAULT-REFRESH',
                new_value='; '.join(refreshed),
                reason=_('Line "%s": derived dimension value(s) re-applied '
                         'from the changed GL Account Defaults on refresh '
                         '(user-set values never touched): %s')
                % (self.display_name, '; '.join(refreshed)))
        self.write({'dimension_rules_snapshot': json.dumps(resolved,
                                                           default=str)})
        if block:
            Dimension.check_line_dimensions(self, resolved, reference=reference)
        _full, short, complete = Dimension.compose_cost_string(
            self, company, context_type, resolved=resolved)
        self.write({'cost_string': short,
                    'dimension_conflict_note': '\n'.join(conflicts) or False})
        if block and not complete:
            self.env['beast.error.code'].raise_error(
                'COST-001', reference=reference)
        return short, conflicts

    def _backfill_item_from_fpa(self):
        """Reverse-engineer FP&A's late GL/dimension mapping onto the linked
        catalogue item's preset so future PRs inherit it (the "reverse
        engineering" of the FP&A financial mapping). FILL-EMPTY only — never
        overwrite an existing preset value — bump the item version, and audit
        CAT-GL-BACKFILL. sudo: it is an automated master-data update triggered
        by FP&A, who hold no catalogue-item write ACL. No-op without a linked
        item or when the item preset is already complete."""
        self.ensure_one()
        item = self.catalogue_item_id
        if not item:
            return False
        item = item.sudo()
        vals = {}
        if self.gl_account_id and not item.gl_account_id:
            vals['gl_account_id'] = self.gl_account_id.id
        for i in range(1, 11):
            field = 'analytic_account_ids_level_%d' % i
            if field in item._fields and self[field] and not item[field]:
                vals[field] = self[field].id
        if not vals:
            return False
        vals['version'] = item.version + 1
        item.write(vals)
        self.env['beast.audit.event'].sudo().log(
            item._name, item.id, 'CAT-GL-BACKFILL',
            new_value='v%s' % item.version,
            reason=_('FP&A financial mapping reverse-engineered from PR line '
                     '"%s" onto the catalogue item preset (GL/dimensions, '
                     'fill-empty).') % self.display_name)
        return True

    def governed_set_gl(self, gl_account, reason):
        """The governed PER-LINE GL correction (corrective handoff §1.3) —
        THE only manual mapping action; it replaced the retired bulk
        "apply one GL to all lines" write-back. Changes ONLY this line;
        records old value, inherited/resolved value, new value, reason,
        user and timestamp; re-resolves dimensions and the exact budget
        identity immediately (fill-empty + conflict flags — never a
        silent change); reverse-engineers the mapping onto the linked
        catalogue item (fill-empty). Sibling lines are never touched.
        The role/stage gate is ``_check_editable``'s
        ``beast_budget_gl_writeback`` context (Budget Approver at the
        budgeting stage). Returns the conflict list."""
        self.ensure_one()
        Err = self.env['beast.error.code']
        if not (reason or '').strip():
            Err.raise_error(
                'THR-001',
                reason=_('Correcting a line\'s GL requires a documented '
                         'reason (governed override).'),
                required_action=_('State why the GL changes.'),
                reference=self.request_id.reference)
        old = self.gl_account_id
        inherited = self.effective_line_gl()
        line = self.with_context(beast_budget_gl_writeback=True)
        line.write({'gl_account_id': gl_account.id if gl_account else False})
        _short, conflicts = line._resolve_and_apply_dimensions(
            getattr(self.request_id, 'context_type', False) or 'corporate',
            self.request_id.department_id)
        line.write({'dimensions_set_by_fpa': True})
        line._backfill_item_from_fpa()
        self.request_id.beast_audit(
            'PR-GL-BUDGET-SET',
            old_value=(old.display_name if old else _('(none)')),
            new_value=(gl_account.display_name if gl_account
                       else _('(none)')),
            reason=_('Governed line-GL correction on "%s" by %s — reason: '
                     '%s. Inherited/resolved value was %s. Dimensions '
                     're-derived from the GL Account Defaults; the exact '
                     'budget identity re-resolves on the next check.%s')
            % (self.display_name, self.env.user.name, reason,
               inherited.display_name if inherited else _('(none)'),
               (_(' Conflicts flagged: %s') % '; '.join(conflicts))
               if conflicts else ''))
        return conflicts

    # ------------------------------------------------------------------
    # R1.2 — line classification (classification-first intake)
    # ------------------------------------------------------------------
    @api.model
    def _backfill_line_classification(self):
        """R1.6 (decision D3): populate line classifications for existing
        records using DETERMINISTIC evidence only — the catalogue item's
        classification. Lines with no item are NOT guessed (not even from
        the header pool): they stay unclassified and form the review
        queue. Returns (backfilled, review_queue)."""
        unclassified = self.search([('spend_pool_id', '=', False)])
        backfilled = self.browse()
        for line in unclassified:
            pool = self._item_supplied_pool(line.catalogue_item_id)
            if pool:
                line.write({'spend_pool_id': pool.id})
                backfilled |= line
        review = (unclassified - backfilled).filtered(
            lambda l: not l.spend_pool_id)
        return backfilled, review

    @api.model
    def _item_supplied_pool(self, item):
        """The classification a catalogue item supplies to its line."""
        return item and item.suggested_spend_pool_id or False

    def _sync_pool_from_item(self, vals):
        """Server-side (not just onchange): a line carrying a catalogue
        item takes the ITEM's classification — reclassifying a catalogued
        line is a governed Procurement action, never a silent edit
        (requester spec §2.1/§4)."""
        if not vals.get('catalogue_item_id'):
            return vals
        item = self.env['beast.catalogue.item'].browse(
            vals['catalogue_item_id'])
        pool = self._item_supplied_pool(item)
        if pool:
            vals = dict(vals, spend_pool_id=pool.id)
        return vals

    # effective_line_gl() / effective_gl_source() / effective_level_values()
    # come from beast.financial.line.mixin — the canonical server-side GL
    # resolution (spec §4.1/§8.3, corrective handoff §1.3): explicit line
    # GL, else the catalogue item's mapping, else the classification's L1
    # domain default.

    def _assert_line_classified(self):
        """The R1 consumption gate, enforced at submission when
        classification-first intake is switched on
        (``beast_pr.line_classification_required`` — the handoff §8.2
        feature/migration boundary): every line carries a classification
        and its L1 domain is financially ready."""
        Err = self.env['beast.error.code']
        for line in self:
            if not line.spend_pool_id:
                Err.raise_error(
                    'DEPT-001',
                    reason=_('line "%s" carries no spend classification — '
                             'every requirement line classifies against '
                             'the spend tree.') % (line.name or line.id),
                    required_action=_('Pick the classification (or a '
                                      'catalogue item, which supplies '
                                      'it).'),
                    reference=line.request_id.reference)
            top = line.spend_pool_id.top_domain()
            missing = []
            if not getattr(top, 'default_gl_account_id', False):
                missing.append(_('default GL'))
            if not getattr(top, 'fallback_product_id', True):
                missing.append(_('fallback product'))
            if missing:
                Err.raise_error(
                    'FD-001',
                    reason=_('spend domain "%s" is not financially ready — '
                             'it is missing its %s, so line "%s" cannot '
                             'resolve its accounting.')
                           % (top.display_name, _(' and ').join(missing),
                              line.name or line.id),
                    required_action=_('Configure the domain\'s Financial '
                                      'Control (default GL + fallback '
                                      'product), then submit.'),
                    owner=_('Finance (Dimension Owner)'),
                    reference=line.request_id.reference)

    @api.onchange('catalogue_item_id')
    def _onchange_catalogue_item_id(self):
        for line in self:
            item = line.catalogue_item_id
            if item:
                line.name = item.name
                line.uom_id = item.uom_id
                line.gl_account_id = item.gl_account_id
                line.spend_pool_id = self._item_supplied_pool(item)
                line.smart_questions_done = not item.smart_question_survey_id
                # FP&A's financial mapping travels with the item: dimension
                # defaults fill empty line levels (explicit values win)
                for i in range(1, 11):
                    field = 'analytic_account_ids_level_%d' % i
                    if field in item._fields and item[field] \
                            and not line[field]:
                        line[field] = item[field]

    def _apply_catalogue_presets(self):
        """Apply the catalogue item's financial mapping (GL + dimension levels)
        and then derive the remaining dimensions from the GL Account Defaults —
        the SAME result the form onchanges produce, but callable for lines
        created programmatically (e.g. the Browse Catalogue picker), where
        onchanges do not fire. Fill-empty (explicit values win); draft/returned
        only. This is why dimensions auto-populate without any manual step."""
        Rule = self.env['beast.fd.rule'] if 'beast.fd.rule' in self.env \
            else None
        for line in self:
            if line.state and line.state not in ('draft', 'returned'):
                continue
            item = line.catalogue_item_id
            vals = {}
            if item:
                if item.gl_account_id and not line.gl_account_id:
                    vals['gl_account_id'] = item.gl_account_id.id
                if item.uom_id and not line.uom_id:
                    vals['uom_id'] = item.uom_id.id
                for i in range(1, 11):
                    field = 'analytic_account_ids_level_%d' % i
                    if field in item._fields and item[field] \
                            and not line[field]:
                        vals[field] = item[field].id
            if vals:
                line.write(vals)
            # derive remaining dimensions from the GL Account Defaults
            if Rule and line.gl_account_id:
                resolved = Rule.resolve_line(
                    company=line.request_id.company_id or self.env.company,
                    context_applicability=(line.request_id.context_type
                                           or 'corporate'),
                    gl_account=line.gl_account_id,
                    category=item.category if item else None,
                    department=line.request_id.department_id or None)
                dvals = {}
                for level, spec in resolved.items():
                    field = spec.get('field') or \
                        'analytic_account_ids_level_%d' % int(level)
                    if spec.get('default') and field in line._fields \
                            and not line[field]:
                        dvals[field] = spec['default']
                if dvals:
                    line.write(dvals)
        return True

    @api.onchange('gl_account_id')
    def _onchange_line_gl_defaults(self):
        """When a GL lands on the line (typically the catalogue item's
        financial mapping, but also a manual pick), the GL Account Defaults
        (L2) fill EMPTY dimension levels LIVE — so the rules apply on the PR
        directly, not only at submission. Preview only: direct assignment,
        no snapshot / cost-string / audit (submit re-applies authoritatively
        via ``_resolve_and_apply_dimensions``)."""
        if 'beast.fd.rule' not in self.env:
            return
        if self.state and self.state not in ('draft', 'returned'):
            return
        resolved = self.env['beast.fd.rule'].resolve_line(
            company=self.request_id.company_id or self.env.company,
            context_applicability=self.request_id.context_type or 'corporate',
            gl_account=self.gl_account_id,
            category=self.catalogue_item_id.category,
            department=self.request_id.department_id or None)
        for level, spec in resolved.items():
            field = spec.get('field') or \
                'analytic_account_ids_level_%d' % int(level)
            if spec.get('default') and field in self._fields \
                    and not self[field]:
                self[field] = spec['default']

    # ------------------------------------------------------------------
    # Frozen after submission (version preservation)
    # ------------------------------------------------------------------
    def _check_editable(self):
        for line in self:
            # the ENGINE's own re-resolution writes (snapshot / cost
            # string / derived defaults) triggered by a sanctioned
            # signature change — the originating write already passed
            # this guard and is audited
            if self.env.context.get('beast_sig_revalidate'):
                continue
            # Governed late-GL correction: FP&A completes/corrects the GL
            # through the clearance workspace (the requester rarely knows
            # it), which re-derives dimensions. Narrowly unfreeze the
            # GL + dimension writes for the Budget Approver in any ACTIVE
            # post-draft state (the workspace's reach — terminal states
            # stay frozen), driven by an explicit context flag; every
            # such write is audited (PR-GL-BUDGET-SET / PR-DIM-CORRECT).
            if self.env.context.get('beast_budget_gl_writeback') \
                    and line.request_id.state not in (
                        'closed', 'rejected', 'cancelled') \
                    and line.request_id._beast_user_in_authority(
                        'beast_proc_core.group_role_budget_approver',
                        param_key='budget.gl_writeback'):
                continue
            # Governed DIMENSION OVERRIDE (handoff §2.3/§4: THE sanctioned
            # manual mapping action): the override wizard already enforced
            # the Overrider role + route policy + mandatory reason +
            # guardian audit (beast.override.log.record) — its write
            # carries this flag and re-resolves immediately.
            if self.env.context.get('beast_fd_override') \
                    and line.request_id._beast_user_in_authority(
                        'beast_proc_core.group_role_overrider',
                        param_key='fd.dimension_override'):
                continue
            if line.request_id.state not in ('draft', 'returned'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Submitted content is frozen (version preservation).'),
                    required_action=_('Request a targeted return to reopen the '
                                      'content that must change.'),
                    reference=line.request_id.reference)
            flagged = line.request_id.return_flagged_line_ids
            if (line.request_id.state == 'returned' and flagged
                    and line not in flagged
                    and not self.env.context.get('beast_pr_resubmitting')):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('This targeted return reopened only line(s) '
                             '%s — "%s" stays frozen.')
                    % (', '.join(flagged.mapped('display_name')),
                       line.display_name),
                    required_action=_('Correct the flagged lines per the '
                                      'instruction, then resubmit.'),
                    reference=line.request_id.reference)

    @api.model_create_multi
    def create(self, vals_list):
        # R1.2: the catalogue item supplies the classification server-side
        vals_list = [self._sync_pool_from_item(vals) for vals in vals_list]
        lines = super().create(vals_list)
        lines._check_editable()
        return lines

    #: the financial-signature fields whose post-submission correction
    #: is a GOVERNED act (TOTAL_AGREED §7.3): old/new/user/reason audited
    _SIGNATURE_FIELDS = ('gl_account_id',) + tuple(
        'analytic_account_ids_level_%d' % level
        for level in range(1, 11))

    def _audit_dimension_corrections(self, vals):
        """§7.3: every changed signature value on a POST-SUBMISSION line
        records old value, new value, user, timestamp and reason
        (context beast_dim_correction_reason, else the sanctioned
        path). The chips and the exact-budget identity re-resolve
        automatically (non-stored computes) — the previous budget check
        is invalidated by construction."""
        touched = [f for f in self._SIGNATURE_FIELDS
                   if f in vals and f in self._fields]
        if not touched:
            return
        reason = (self.env.context.get('beast_dim_correction_reason')
                  or self.env.context.get('beast_budget_gl_writeback')
                  and 'FP&A late-GL write-back (budget clearance)'
                  or 'sanctioned correction path')
        Audit = self.env['beast.audit.event'].sudo()
        for line in self:
            request = line.request_id
            if not request.id or request.state in ('draft', 'returned'):
                continue
            for field in touched:
                old = line[field]
                new = vals[field] and self.env[
                    self._fields[field].comodel_name].browse(
                    vals[field]) or False
                if (old.id if old else False) == (
                        new.id if new else False):
                    continue
                Audit.log(
                    request._name, request.id, 'PR-DIM-CORRECT',
                    old_value=old.display_name if old else '(none)',
                    new_value=new.display_name if new else '(none)',
                    reason='Line "%s": %s corrected by %s — %s. The '
                           'budget identity re-resolves against the '
                           'new signature.' % (
                               line.display_name,
                               self._fields[field].string or field,
                               self.env.user.name, reason))

    def write(self, vals):
        if PROTECTED_LINE_FIELDS & set(vals):
            self._check_editable()
        if vals.get('catalogue_item_id'):
            vals = self._sync_pool_from_item(vals)
        self._audit_dimension_corrections(vals)
        res = super().write(vals)
        self._revalidate_signature_change(vals)
        return res

    def _revalidate_signature_change(self, vals):
        """Corrective handoff §3.4/B4: a POST-SUBMISSION signature
        mutation is no longer audit-only — the line RE-RESOLVES
        immediately (snapshot + cost string + conflict flags refresh)
        and a still-active budget clearance is guardian-flagged as
        invalidated-by-change so it re-checks, never silently stale."""
        if self.env.context.get('beast_sig_revalidate'):
            return   # the re-resolution's own fill-empty writes
        touched = [f for f in self._SIGNATURE_FIELDS
                   if f in vals and f in self._fields]
        if not touched:
            return
        Audit = self.env['beast.audit.event'].sudo()
        Reservation = (self.env['beast.budget.reservation'].sudo()
                       if 'beast.budget.reservation' in self.env else None)
        for line in self:
            request = line.request_id
            if not request.id or request.state in ('draft', 'returned'):
                continue
            # immediate re-resolution against the (possibly new) GL
            line.with_context(beast_budget_gl_writeback=True,
                              beast_sig_revalidate=True)\
                ._resolve_and_apply_dimensions(
                    request.context_type or 'corporate',
                    request.department_id)
            if Reservation is None:
                continue
            stale = Reservation.search([
                ('model_name', '=', request._name),
                ('res_id', '=', request.id),
                ('line_res_id', '=', line.id),
                ('state', 'in', ('draft', 'cleared'))])
            if stale:
                Audit.log(
                    request._name, request.id, 'BUD-SIGNATURE-CHANGED',
                    guardian_flag=True,
                    new_value=', '.join(stale.mapped('reference')),
                    reason=_('Line "%s": the financial signature changed '
                             'AFTER clearance — reservation(s) %s no '
                             'longer match the approved identity and '
                             'must be re-checked (release + re-clear or '
                             'governed correction).')
                    % (line.display_name,
                       ', '.join(stale.mapped('reference'))))

    def unlink(self):
        self._check_editable()
        return super().unlink()
