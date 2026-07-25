# -*- coding: utf-8 -*-
"""Approval matrix — the single rule authority for every approval (D9, Spec v3 §9).

All approvals run at PR level (business need, budget, route deviation,
award-per-DoA). The matrix resolves who must approve a given stage from:
entity × context × category × SAR value band × risk × stage.

The Enterprise Approvals app is UX only (``beast_proc_approvals`` fronts the
matrix with approval.category records); the matrix — not the app — is the
rule source, and decisions call back into the workflow engine which
re-validates SoD and authority.

Seeded at migration from the legacy ``hr.department.approver`` table
(department × business case × amount band × sequence × alternates), so the
explicit approver/alternate columns exist to preserve today's authorities
faithfully; role-based resolution takes precedence when configured.
"""
from odoo import api, fields, models, _


class BeastApprovalMatrix(models.Model):
    _name = 'beast.approval.matrix'
    _description = 'BEAST PROC Approval Matrix'
    _order = 'stage_code, sequence, value_to, id'

    name = fields.Char(compute='_compute_name', store=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company,
                                 required=True)
    stage_id = fields.Many2one(
        'beast.workflow.stage', string='Approval Stage',
        domain=[('is_approval', '=', True)],
        help="Pick the workflow approval stage — the technical stage code "
             "syncs automatically.")
    stage_code = fields.Char(
        required=True, index=True,
        help="Technical stage key (auto-filled from the Approval Stage; "
             "still writable for API/migration use). Never a PO stage (D9).")
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    org_unit_ref = fields.Char(string='Org Unit / Department Ref',
                               help="Organizational scope; empty = all. Seeded from "
                                    "hr.department at migration.")
    category = fields.Char(help="Procurement category scope; empty = all.")
    value_from = fields.Monetary(currency_field='currency_id', string='Band From (SAR)')
    value_to = fields.Monetary(currency_field='currency_id', string='Band To (SAR)',
                               help="0 = unbounded.")
    currency_id = fields.Many2one('res.currency',
                                  default=lambda self: self.env.ref('base.SAR'))
    risk = fields.Selection([('low', 'Low'), ('medium', 'Medium'), ('high', 'High')])
    sequence = fields.Integer(default=10, help="Order within a sequential approval chain.")
    mode = fields.Selection([
        ('single', 'Single — any listed approver decides (role pools are '
                   'claimable tickets)'),
        ('sequential', 'Sequential — every approver, in order'),
        ('parallel', 'Parallel — every approver, any order'),
        ('quorum', 'Quorum — enforced as Parallel (all approve)'),
    ], default='single', required=True,
        help="Single + a role = an OPEN ticket every role member sees and "
             "may CLAIM; single + a named user = an assigned approval. "
             "Sequential/parallel chains require every listed approver. "
             "When several rows match one stage, the STRICTEST mode wins "
             "(any sequential row makes the whole request a chain). "
             "NOTE: Quorum is enforced as PARALLEL (all matched approvers "
             "decide) — the underlying Approvals app carries a minimum only "
             "at category level, never per request, so a per-request N-of-M "
             "cannot be honored; quorum_count below is informational only.")
    quorum_count = fields.Integer(
        default=0,
        help="Informational only: the underlying Approvals engine cannot "
             "enforce a per-request quorum, so a Quorum row behaves as "
             "Parallel (every matched approver decides).")
    # Resolution: department-head (config-first DoA), else role, else seeded user
    approver_source = fields.Selection([
        ('auto', 'Role / Named approver (default)'),
        ('department_head', 'Requesting Department Head (+ standing delegate)'),
    ], default='auto', required=True,
        help="How the approver is resolved. 'department_head' (policy §4.2.2) "
             "derives the requesting PR's hr.department manager — escalating "
             "to the parent department when the immediate one has no manager — "
             "and honours any active standing beast.doa.delegate. 'auto' keeps "
             "the role/named-approver resolution.")
    approver_group_id = fields.Many2one(
        'res.groups', string='Approver Role',
        domain=lambda self: [('category_id', '=',
                              self.env.ref('beast_proc_core.module_category_beast_proc').id)])
    approver_user_id = fields.Many2one(
        'res.users', string='Approver (seeded)',
        help="Explicit approver preserved from the legacy DoA table; role-based "
             "resolution takes precedence when a role is set.")
    alt_user_id = fields.Many2one('res.users', string='Alternate Approver')
    alt_date_from = fields.Datetime(string='Alternate From')
    alt_date_to = fields.Datetime(string='Alternate To')
    include_both = fields.Boolean(
        string='Approver + Alternate Both',
        help="Legacy add_self_and_alt behavior: both approve, not either/or.")
    version_id = fields.Many2one('beast.config.version', string='Configuration Version')
    active = fields.Boolean(default=True)
    legacy_ref = fields.Char(readonly=True,
                             help="hr.department.approver id this row was migrated from.")

    _sql_constraints = [
        ('band_valid', 'CHECK (value_to = 0 OR value_to >= value_from)',
         'The upper band must be greater than or equal to the lower band.'),
    ]

    @api.depends('stage_code', 'org_unit_ref', 'value_from', 'value_to')
    def _compute_name(self):
        for rec in self:
            rec.name = '%s / %s / %s–%s' % (
                rec.stage_code or '?', rec.org_unit_ref or 'all',
                int(rec.value_from or 0), int(rec.value_to or 0) or '∞')

    @api.model
    def _sync_stage_code(self, vals):
        if vals.get('stage_id') and not vals.get('stage_code'):
            stage = self.env['beast.workflow.stage'].browse(vals['stage_id'])
            vals['stage_code'] = stage.code
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._sync_stage_code(vals)
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('stage_id'):
            vals = self._sync_stage_code(dict(vals, stage_code=False))
        return super().write(vals)

    @api.onchange('stage_id')
    def _onchange_stage_id(self):
        for rec in self:
            if rec.stage_id:
                rec.stage_code = rec.stage_id.code

    @api.constrains('approver_group_id', 'approver_user_id')
    def _check_role_xor_user(self):
        """A row names EITHER a role OR an approver — never both (the two
        used to merge silently, hiding who actually holds the authority)."""
        for row in self:
            if row.approver_group_id and row.approver_user_id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Matrix row "%s" sets BOTH an approver role '
                             'and a named approver — the authority must be '
                             'one or the other.') % (row.name or row.id),
                    required_action=_('Keep the role (members claim the '
                                      'ticket) OR the named user (assigned '
                                      'directly); clear the other field.'),
                    reference=row.name or str(row.id))

    # ------------------------------------------------------------------
    # Resolution
    # ------------------------------------------------------------------
    @api.model
    def resolve(self, stage_code, amount_sar, company=None,
                context_applicability=None, org_unit_ref=None, category=None,
                risk=None, department=None):
        """Return the matrix rows governing an approval, most specific first.

        Row matching: band contains amount; scopes match or are empty.
        ``department`` (hr.department record/id): a row carrying a
        department applies ONLY when it matches the transaction's
        department; empty = all departments.
        """
        company = company or self.env.company
        domain = [
            ('stage_code', '=', stage_code),
            ('company_id', '=', company.id),
            ('value_from', '<=', amount_sar),
            '|', ('value_to', '=', 0), ('value_to', '>=', amount_sar),
        ]
        rows = self.search(domain)
        if context_applicability:
            rows = rows.filtered(
                lambda r: r.context_applicability in ('both', context_applicability))
        if org_unit_ref:
            rows = rows.filtered(lambda r: not r.org_unit_ref or r.org_unit_ref == org_unit_ref)
        if category:
            rows = rows.filtered(lambda r: not r.category or r.category == category)
        if risk:
            rows = rows.filtered(lambda r: not r.risk or r.risk == risk)
        if department and 'department_id' in self._fields:
            dept_id = department.id if hasattr(department, 'id') else department
            rows = rows.filtered(
                lambda r: not r.department_id or r.department_id.id == dept_id)
        return rows.sorted(key=lambda r: (r.sequence, r.id))

    def _resolve_department_head(self, record):
        """The requesting department's head as a res.users — walking up the
        parent departments until a manager with a login is found (higher
        bands thus escalate to the parent department head). Config-first DoA
        (policy §4.2.2)."""
        users = self.env['res.users']
        dept = getattr(record, 'department_id', False) if record is not None else False
        seen = set()
        while dept and dept.id not in seen:
            seen.add(dept.id)
            user = dept.manager_id.user_id if dept.manager_id else False
            if user:
                users |= user
                break
            dept = dept.parent_id
        return users

    def _find_standing_delegate(self, user, dept):
        """The active, in-window standing DoA delegation for one authority
        holder (department-scoped rows win over global ones)."""
        now = fields.Datetime.now()
        return self.env['beast.doa.delegate'].sudo().search([
            ('delegator_user_id', '=', user.id), ('active', '=', True),
            '|', ('date_from', '=', False), ('date_from', '<=', now),
            '|', ('date_to', '=', False), ('date_to', '>=', now),
            '|', ('department_id', '=', False),
            ('department_id', '=', dept.id if dept else False),
        ], order='department_id desc, id desc', limit=1)

    def _apply_doa_delegate(self, users, record):
        """Substitute an active, in-window standing DoA delegate for a
        resolved department-head user (beast.doa.delegate)."""
        dept = getattr(record, 'department_id', False) if record is not None else False
        out = self.env['res.users']
        for user in users:
            d = self._find_standing_delegate(user, dept)
            out |= (d.delegate_user_id if d and d.delegate_user_id else user)
        return out

    def delegation_notes(self, record=None):
        """Human-readable delegation basis for this row's resolution
        (P0.4.4/5): who acts, for which principal, on what standing
        arrangement and window. EMPTY when no delegation applies — no
        delegation surface is shown then."""
        self.ensure_one()
        notes = []
        if self.approver_source != 'department_head':
            return notes
        dept = getattr(record, 'department_id', False) if record is not None else False
        for user in self._resolve_department_head(record):
            d = self._find_standing_delegate(user, dept)
            if d and d.delegate_user_id:
                window = ''
                if d.date_from or d.date_to:
                    window = _(' (%s → %s)') % (
                        d.date_from or _('open'), d.date_to or _('open'))
                notes.append(_(
                    '%s acts under the STANDING DoA delegation of %s '
                    '— basis: standing delegate record #%d%s.')
                    % (d.delegate_user_id.name, user.name, d.id, window))
        return notes

    def get_approver_users(self, at=None, record=None):
        """Resolve the concrete approver users of one row. For a
        ``department_head`` row the requesting ``record`` (the PR) supplies the
        department; a standing DoA delegate substitutes for the head. Otherwise
        role-first, then the seeded user (alternate windows preserved)."""
        self.ensure_one()
        at = at or fields.Datetime.now()
        users = self.env['res.users']
        if self.approver_source == 'department_head':
            head = self._resolve_department_head(record)
            users |= self._apply_doa_delegate(head, record)
            if not users:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Matrix row %s resolves the Department Head, but '
                             'the requesting department has no manager (nor a '
                             'parent with one) and no standing delegate.')
                           % self.name,
                    required_action=_('Set the department manager '
                                      '(hr.department) or a standing DoA '
                                      'delegate (ZDOA), or name an approver.'),
                    owner=_('System Administrator'), reference=self.name)
            return users
        if self.approver_group_id:
            assignments = self.env['beast.role.assignment'].search([
                ('role_group_id', '=', self.approver_group_id.id)])
            users |= assignments.filtered(lambda a: a.is_effective()).mapped('user_id')
            if not users:
                users |= self.approver_group_id.users
        alt_active = (self.alt_user_id and self.alt_date_from and self.alt_date_to
                      and self.alt_date_from <= at <= self.alt_date_to)
        if self.approver_user_id:
            if alt_active and not self.include_both:
                users |= self.alt_user_id
            elif alt_active and self.include_both:
                users |= self.approver_user_id | self.alt_user_id
            else:
                users |= self.approver_user_id
                if self.include_both and self.alt_user_id:
                    users |= self.alt_user_id
        if not users:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('No approver could be resolved for matrix row %s.') % self.name,
                required_action=_('Assign the approver role to at least one user '
                                  '(ZROL01) or set the seeded approver.'),
                owner=_('System Administrator'),
                reference=self.name)
        return users


class BeastDoaDelegate(models.Model):
    """Standing Delegation of Authority — a validity-dated delegation of an
    approver's DoA to another user (policy §4.2.2 "or their delegate under the
    DoA"). Distinct from the per-decision beast.approval.delegate.wizard: this
    is a persistent, optionally department-scoped standing arrangement the
    department-head resolver honours."""
    _name = 'beast.doa.delegate'
    _description = 'BEAST PROC Standing DoA Delegate'
    _order = 'delegator_user_id, id desc'

    delegator_user_id = fields.Many2one(
        'res.users', string='Delegator', required=True, index=True,
        help="The authority holder (e.g. a department head) delegating.")
    delegate_user_id = fields.Many2one(
        'res.users', string='Delegate', required=True,
        help="Who acts with the delegator's DoA while the delegation is active.")
    department_id = fields.Many2one(
        'hr.department', string='Scope Department',
        help="Optional — limit the delegation to a department; empty = all.")
    date_from = fields.Datetime(string='From')
    date_to = fields.Datetime(string='To')
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    @api.constrains('delegator_user_id', 'delegate_user_id')
    def _check_distinct(self):
        for rec in self:
            if rec.delegate_user_id == rec.delegator_user_id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a DoA delegation to oneself changes nothing.'),
                    required_action=_('Pick a different delegate.'))
