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

from lxml import etree

from odoo import api, fields, models, _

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
    'department_id',
    'need_date', 'description', 'currency_id', 'line_ids',
} | {'analytic_account_ids_level_%d' % i for i in range(1, 11)} \
  | {slot[0] for slot in SUBMISSION_DOC_SLOTS}
PROTECTED_LINE_FIELDS = {
    'request_id', 'sequence', 'catalogue_item_id', 'pending_catalogue_request_id',
    'name', 'description', 'quantity', 'uom_id', 'price_estimate',
    'gl_account_id', 'survey_user_input_id', 'smart_questions_done',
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
             "dimension at submission (the event IS a dimension value; "
             "there is no separate event field).")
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
    # one-page consolidation: the PR is the anchor record — approvals,
    # budget and sub-flows all surface (and act) here
    approval_request_ids = fields.Many2many(
        'approval.request', compute='_compute_approvals',
        string='Approval Requests')
    approval_count = fields.Integer(compute='_compute_approvals')
    my_pending_approval_id = fields.Many2one(
        'approval.request', compute='_compute_approvals',
        string='My Pending Approval',
        help="The open approval request of this PR awaiting the CURRENT "
             "user's decision — approve/refuse without leaving the page.")
    my_claimable_approval_id = fields.Many2one(
        'approval.request', compute='_compute_approvals',
        string='My Claimable Approval',
        help="An UNASSIGNED role ticket of this PR the current user is "
             "eligible for — claim it to become the assigned approver; "
             "decision buttons appear only after the claim.")
    budget_reservation_count = fields.Integer(
        compute='_compute_budget_reservation_count')
    # Budget Validation Engine — last structured verdict (platform service
    # in beast_proc_budget; reused at PR / Award / PO checkpoints)
    budget_validation_status = fields.Selection([
        ('pass', 'Pass'), ('info', 'Info'), ('warning', 'Warning'),
        ('rebudget', 'Rebudget Required'), ('fail', 'Fail')],
        readonly=True, copy=False, string='Budget Validation')
    budget_validation_summary = fields.Text(readonly=True, copy=False)
    budget_validation_json = fields.Text(readonly=True, copy=False)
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
        return vals

    @api.onchange('department_id')
    def _onchange_department_id(self):
        for rec in self:
            if rec.department_id:
                rec.org_unit_ref = (rec.department_id.complete_name
                                    or rec.department_id.name)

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
        self.ensure_one()
        for line in (lines if lines is not None else self.line_ids):
            vals = {f: self[f].id for f in self.LEVEL_FIELDS
                    if self[f] and not line[f]}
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
        if view_type != 'form':
            return res
        dims = {d.level_index: d
                for d in self.env['beast.fd.dimension'].sudo().search([])}
        arch = etree.fromstring(res['arch'])
        for node in arch.xpath(
                "//field[starts-with(@name, 'analytic_account_ids_level_')]"):
            level = int(node.get('name').rsplit('_', 1)[1])
            dim = dims.get(level)
            in_tree = node.getparent() is not None and any(
                a.tag == 'tree' for a in node.iterancestors())
            modifiers = json.loads(node.get('modifiers') or '{}')
            if not (dim and dim.enabled and dim._is_effective()):
                modifiers['column_invisible' if in_tree
                          else 'invisible'] = True
                node.set('optional', 'hide')
            else:
                node.set('string', dim.name)
                domain = dim.value_domain()
                if domain:
                    node.set('domain', str(domain))
                if not in_tree and dim.context_applicability != 'both':
                    modifiers['invisible'] = [
                        ('context_type',
                         '!=' if dim.context_applicability == 'event'
                         else '=', 'event')]
            node.set('modifiers', json.dumps(modifiers))
        res['arch'] = etree.tostring(arch, encoding='unicode')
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
        return super().create(vals_list)

    @api.depends('line_ids.subtotal')
    def _compute_amount_total(self):
        for rec in self:
            rec.amount_total = sum(rec.line_ids.mapped('subtotal'))

    #: stages a user advances from the PR form. Approval stages complete
    #: through the approval decision; 'sourcing' completes through the
    #: sourcing case (route strategy); terminal stages never advance.
    ADVANCEABLE_STAGES = ('submitted', 'tendering', 'evaluation', 'approved')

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
        self.ensure_one()
        request = self.my_pending_approval_id
        if request:
            request.action_refuse()
        return True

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
            if rec.state in ('draft', 'returned'):
                hint = _('Draft — complete the request (department, '
                         'dimensions, lines, documents) and Submit.')
            elif rec.state == 'submitted':
                hint = _('Submitted — intake hand-off: Advance Stage opens '
                         'Business Review.')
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
            elif rec.state in ('tendering', 'evaluation'):
                hint = _('%s — competitive routes run their screens; direct '
                         'routes pass through via Advance Stage.') % (
                    dict(PR_STATES).get(rec.state, rec.state))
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

    def action_open_clear_budget(self):
        """Open the ZFUND01 clearance wizard pre-filled with this PR (the
        wizard's default_get reads the context and the record)."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Clear Budget — %s') % self.reference,
            'res_model': 'beast.budget.clear.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'active_model': self._name, 'active_id': self.id,
                        'default_model_name': self._name,
                        'default_res_id': self.id},
        }

    def action_validate_budget(self):
        """On-demand run of the Budget Validation Engine (checkpoint 'pr').
        The verdict pops up immediately (bucket item 1) — full per-check
        detail stays in the Budget Validation tab."""
        self.ensure_one()
        result = self.env['beast.budget.validation'].validate(
            self, checkpoint='pr')
        problems = [c for c in result['checks']
                    if c['status'] not in ('pass', 'skipped')]
        if problems:
            message = '\n'.join(
                '%s — %s' % (c['name'], c['message']) for c in problems[:5])
            if len(problems) > 5:
                message += _('\n(+%d more — see the Budget Validation tab)'
                             ) % (len(problems) - 5)
        else:
            message = _('All checks passed: %s %.2f validated against the '
                        'located budget.') % (result['currency'],
                                              result['amount'])
        notification_type = {
            'pass': 'success', 'info': 'info', 'warning': 'warning',
            'rebudget': 'danger', 'fail': 'danger'}[result['status']]
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Budget Validation — %s')
                % result['status'].upper(),
                'message': message,
                'type': notification_type,
                'sticky': result['status'] != 'pass',
            },
        }

    def _compute_budget_reservation_count(self):
        # beast_proc_budget is not a dependency — count only when installed
        has_budget = 'beast.budget.reservation' in self.env
        for rec in self:
            rec.budget_reservation_count = has_budget and \
                self.env['beast.budget.reservation'].search_count([
                    ('model_name', '=', rec._name),
                    ('res_id', '=', rec.id)]) or 0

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
        if 'department_id' in vals:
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
        """Wrap uploaded sourcing-pack slots as controlled documents —
        idempotent per slot; a re-upload refreshes the attachment."""
        self.ensure_one()
        Document = self.env['beast.document'].sudo()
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
                continue
            attachment = self.env['ir.attachment'].sudo().create({
                'name': filename, 'datas': content,
                'res_model': self._name, 'res_id': self.id,
            })
            self.beast_attach_document(attachment, name=doc_name,
                                       doc_type=doc_type)
        return True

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
    def action_submit(self):
        self.ensure_one()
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
        for line in self.line_ids:
            lref = '%s / %s' % (ref, line.display_name)
            if not line.catalogue_item_id:
                pending = line.pending_catalogue_request_id
                if pending and pending.state != 'approved':
                    Err.raise_error(
                        'ATT-001',
                        reason=_('Catalogue item request #%s ("%s") is not yet '
                                 'approved.') % (pending.id, pending.name),
                        required_action=_('Wait for the Category Manager to resolve '
                                          'the request (or remove the pending line).'),
                        owner=_('Category Manager'),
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
            if item.smart_question_survey_id and not line.smart_questions_done:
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
        Rule = self.env['beast.fd.rule']
        Dimension = self.env['beast.fd.dimension']
        header_cost = []
        for line in self.line_ids:
            lref = '%s / %s' % (ref, line.display_name)
            resolved = Rule.resolve_line(
                company=self.company_id,
                context_applicability=self.context_type,
                gl_account=line.gl_account_id,
                category=line.catalogue_item_id.category,
                product=None, partner=None)
            # apply configured defaults into empty level fields
            default_vals = {}
            for level, spec in resolved.items():
                field = spec.get('field') or 'analytic_account_ids_level_%d' % level
                if spec.get('default') and field in line._fields and not line[field]:
                    default_vals[field] = spec['default']
            if default_vals:
                line.write(default_vals)
            line.write({
                'dimension_rules_snapshot': json.dumps(resolved, default=str),
            })
            Dimension.check_line_dimensions(line, resolved, reference=lref)
            full, short, complete = Dimension.compose_cost_string(
                line, self.company_id, self.context_type)
            line.write({'cost_string': short})
            if not complete:
                Err.raise_error('COST-001', reference=lref)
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
        self.beast_start_workflow('BEAST.PR')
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
    _inherit = ['analytic.account.mixin']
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
    name = fields.Char(string='Description')
    description = fields.Text(string='Detailed Scope')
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
    survey_user_input_id = fields.Many2one(
        'survey.user_input', string='Smart Question Answers', copy=False)
    smart_questions_done = fields.Boolean(copy=False)
    state = fields.Selection(related='request_id.state', store=True, readonly=True)

    @api.depends('quantity', 'price_estimate')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = (line.quantity or 0.0) * (line.price_estimate or 0.0)

    @api.depends('catalogue_item_id')
    def _compute_needs_cataloguing(self):
        for line in self:
            line.needs_cataloguing = not line.catalogue_item_id

    @api.onchange('catalogue_item_id')
    def _onchange_catalogue_item_id(self):
        for line in self:
            item = line.catalogue_item_id
            if item:
                line.name = item.name
                line.uom_id = item.uom_id
                line.gl_account_id = item.gl_account_id
                line.smart_questions_done = not item.smart_question_survey_id

    # ------------------------------------------------------------------
    # Frozen after submission (version preservation)
    # ------------------------------------------------------------------
    def _check_editable(self):
        for line in self:
            if line.request_id.state not in ('draft', 'returned'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Submitted content is frozen (version preservation).'),
                    required_action=_('Request a targeted return to reopen the '
                                      'content that must change.'),
                    reference=line.request_id.reference)

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines._check_editable()
        return lines

    def write(self, vals):
        if PROTECTED_LINE_FIELDS & set(vals):
            self._check_editable()
        return super().write(vals)

    def unlink(self):
        self._check_editable()
        return super().unlink()
