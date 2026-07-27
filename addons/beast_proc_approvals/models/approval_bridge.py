# -*- coding: utf-8 -*-
"""Enterprise Approvals app bridge (D1/D9, Spec v3 §9).

The Approvals app is UX ONLY. ``beast.approval.matrix`` (core) is the rule
authority; this module:

* maintains one ``approval.category`` per PR-lifecycle approval stage
  (namespaced ``BEAST PR — …``, R-004);
* creates ``approval.request`` records for a workflow stage, resolving the
  approvers from the matrix at request time;
* on approve/refuse, calls BACK into the workflow engine, which re-validates
  SoD and matrix authority before moving the transaction — an approval raised
  outside a BEAST category can never move a BEAST state.
"""
from odoo import api, fields, models, _

BEAST_CATEGORY_PREFIX = 'BEAST PR — '


class ApprovalCategory(models.Model):
    _inherit = 'approval.category'

    beast_stage_code = fields.Char(
        string='BEAST Stage', index=True,
        help="PR-lifecycle stage this category fronts. Set only on BEAST-managed "
             "categories (namespaced, R-004).")


class ApprovalApprover(models.Model):
    _inherit = 'approval.approver'

    # per-approver stage label so the PR Approvals tab can list every
    # approver of every stage (sequential chains included), not just the
    # request-level row. The chain order (sequence) and status ('waiting'
    # /pending/approved/...) come from the legacy purchase_approvals_flow
    # extension; this only surfaces the stage the line decides.
    beast_stage_code = fields.Char(
        related='request_id.beast_stage_code', string='Stage', readonly=True,
        help="PR-lifecycle stage this approver decides (BEAST-fronting "
             "requests).")


class ApprovalRequest(models.Model):
    _inherit = 'approval.request'

    beast_instance_id = fields.Many2one(
        'beast.workflow.instance', string='BEAST Workflow Instance', index=True,
        ondelete='set null')
    beast_stage_code = fields.Char(string='BEAST Stage')
    beast_deadlock_escalated = fields.Boolean(
        string='Deadlock Escalated', readonly=True,
        help="The matrix resolved no independent approver (SoD: "
             "requester-only) and the ticket was routed to the configured "
             "escalation pools (beast_approvals.deadlock_escalation_groups)"
             " — guardian-flagged in the audit trail.")
    beast_matrix_row_ids = fields.Many2many(
        'beast.approval.matrix', string='Matrix Rows',
        help="The matrix rows that resolved this request's approvers (rule authority).")
    beast_delegation_ids = fields.One2many(
        'beast.approval.delegation', 'request_id',
        string='Delegations',
        help="Documented per-decision delegations (merge plan 4.6) — the "
             "matrix-authority check honors them.")
    claimed_by_id = fields.Many2one(
        'res.users', string='Claimed By', readonly=True, copy=False,
        help="Role-resolved single-mode tickets can be claimed: the claimer "
             "takes it, the other role members stop seeing it as theirs.")
    can_claim = fields.Boolean(compute='_compute_claim_flags')
    can_unclaim = fields.Boolean(compute='_compute_claim_flags')
    beast_requires_claim = fields.Boolean(
        compute='_compute_claim_flags',
        help="Unassigned role ticket: the decision buttons stay hidden "
             "until a member claims it.")

    @api.depends('approver_ids.status', 'claimed_by_id', 'approver_sequence')
    @api.depends_context('uid')
    def _compute_claim_flags(self):
        for request in self:
            mine = request.approver_ids.filtered(
                lambda a: a.user_id.id == self.env.uid
                and a.status in ('new', 'pending'))
            other_pending = request.approver_ids.filtered(
                lambda a: a.user_id.id != self.env.uid
                and a.status in ('new', 'pending'))
            request.can_claim = bool(
                request.beast_instance_id and mine and other_pending
                and not request.approver_sequence
                and not any(a.required for a in request.approver_ids)
                and request.request_status in ('new', 'pending',
                                               'under_approval'))
            request.can_unclaim = bool(
                request.claimed_by_id
                and (request.claimed_by_id.id == self.env.uid
                     or self.env.user.has_group(
                         'beast_proc_core.group_beast_admin'))
                and request.request_status in ('new', 'pending',
                                               'under_approval'))
            request.beast_requires_claim = request._beast_requires_claim()

    def action_claim(self):
        """Take a role-resolved ticket: the claimer keeps their pending
        line, every other pending role member drops to Waiting (their
        launchpads/PR buttons stop showing it). Only single-mode requests
        can be claimed — sequential/parallel chains need every listed
        approver."""
        for request in self:
            if not request.can_claim:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('this ticket cannot be claimed by you: either '
                             'you hold no open approver line, it is already '
                             'claimed/decided, or it is a sequential/'
                             'parallel chain where every listed approver '
                             'must decide.'),
                    required_action=_('Refresh and check the ticket state; '
                                      'chains cannot be claimed.'),
                    reference=request.display_name)
            others = request.approver_ids.filtered(
                lambda a: a.user_id.id != self.env.uid
                and a.status in ('new', 'pending'))
            others.sudo().write({'status': 'waiting'})
            request.sudo().write({'claimed_by_id': self.env.uid})
            request.message_post(body=_('Ticket claimed by %s — other role '
                                        'members released.')
                                 % self.env.user.name)
            request._beast_sync_approver_activities()
        return True

    def action_unclaim(self):
        for request in self:
            if not request.can_unclaim:
                continue
            waiting = request.approver_ids.filtered(
                lambda a: a.status == 'waiting' and not a.required)
            waiting.sudo().write({'status': 'pending'})
            request.message_post(body=_('Claim released by %s — the ticket '
                                        'is open to the role again.')
                                 % self.env.user.name)
            request.sudo().write({'claimed_by_id': False})
            request._beast_sync_approver_activities()
        return True

    def _beast_requires_claim(self):
        """Unassigned role ticket: single-mode, unclaimed, more than one
        open approver line. The decision buttons stay hidden and the server
        refuses to decide until a member CLAIMS it — only the ASSIGNED
        approver (named user, chain turn-holder, or claimer) ever decides."""
        self.ensure_one()
        open_lines = self.approver_ids.filtered(
            lambda a: a.status in ('new', 'pending'))
        return bool(
            self.beast_instance_id
            and not self.claimed_by_id
            and not self.approver_sequence
            and not any(a.required for a in self.approver_ids)
            and len(open_lines) > 1
            and self.request_status in ('new', 'pending', 'under_approval'))

    # ------------------------------------------------------------------
    # Decision callbacks — the app is UX; the engine re-validates and moves
    # ------------------------------------------------------------------
    @api.model
    def _doa_requester_sod_active(self):
        """Requester-can't-approve SoD is ON by default (V2608 §358); an admin
        disables it by deactivating a beast.sod.rule coded SOD-REQ-APPROVE."""
        rule = self.env['beast.sod.rule'].sudo().with_context(
            active_test=False).search(
            [('code', '=', 'SOD-REQ-APPROVE')], limit=1)
        return (not rule) or rule.active

    def _beast_assert_can_decide(self):
        """The legacy Approvals code silently no-ops when the clicking user
        holds no approver line (it filters for THEIR line and writes
        nothing) — on a BEAST request that reads as 'the button is broken'.
        Fail loudly and say whose decision it is."""
        for request in self:
            if not request.beast_instance_id:
                continue
            # SoD (V2608 §358): the requester can never approve their own PR.
            record = self.env[request.beast_instance_id.model_name].browse(
                request.beast_instance_id.res_id)
            requester = getattr(record, 'requester_id', False)
            if requester and self._doa_requester_sod_active():
                self.env['beast.sod.rule'].assert_different_user(
                    record, requester, 'SOD-REQ-APPROVE',
                    _('Approving your own PR'))
            line = request.approver_ids.filtered(
                lambda a: a.user_id == self.env.user)
            if not line:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('this decision belongs to %s — you hold no '
                             'approver line on request "%s".')
                    % (', '.join(request.approver_ids.mapped('user_id.name'))
                       or _('the matrix-resolved approvers'),
                       request.display_name),
                    required_action=_('Route the decision to the resolved '
                                      'approver(s); the approval matrix '
                                      '(ZAPR01) defines the authority.'),
                    reference=request.display_name)
            if line[:1].status == 'waiting':
                ahead = request.approver_ids.filtered(
                    lambda a: a.status == 'pending').mapped('user_id.name')
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('sequential chain — it is not your turn yet: '
                             '%s must decide first.')
                    % (', '.join(ahead) or _('the preceding approver')),
                    required_action=_('Wait for the preceding decision; '
                                      'you will be notified when the '
                                      'request reaches you.'),
                    reference=request.display_name)
            if request._beast_requires_claim():
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('this is an UNASSIGNED role ticket (%d '
                             'eligible members) — it must be claimed '
                             'before it can be decided.')
                    % len(request.approver_ids.filtered(
                        lambda a: a.status in ('new', 'pending'))),
                    required_action=_('Claim the ticket (on the PR or the '
                                      'approval) — it then belongs to you '
                                      'until released.'),
                    reference=request.display_name)

    def action_approve(self, approver=None):
        if not isinstance(approver, models.BaseModel):
            self._beast_assert_can_decide()
        res = super().action_approve(approver=approver)
        self._beast_sync_approver_activities()
        for request in self:
            request._beast_wake_next_approver()
            request._beast_callback()
        return res

    # ------------------------------------------------------------------
    # One-page flow item 5: the approver's to-do points at the PR
    # ------------------------------------------------------------------
    def _beast_sync_approver_activities(self):
        """Mirror the PENDING approver lines as to-do activities on the
        GOVERNED RECORD (not the fronting request): the notification an
        approver clicks lands on the PR, where the decision buttons are.
        Re-synced on open/claim/release/wake/decision — closed lines lose
        their activity, newly pending lines gain one."""
        todo = self.env.ref('mail.mail_activity_data_todo',
                            raise_if_not_found=False)
        for request in self:
            instance = request.beast_instance_id
            if not (instance and todo):
                continue
            record = self.env[instance.model_name].browse(instance.res_id)
            if not record.exists():
                continue
            summary = _('Decide approval — %s') % (
                request.beast_stage_code or request.name)
            open_request = request.request_status in (
                'new', 'pending', 'under_approval')
            pending_uids = request.approver_ids.filtered(
                lambda a: a.status == 'pending').mapped('user_id').ids \
                if open_request and not request._beast_requires_claim() \
                else []
            if open_request and request._beast_requires_claim():
                # unassigned role ticket: every eligible member is told —
                # the activity asks them to CLAIM, deciding comes after
                pending_uids = request.approver_ids.filtered(
                    lambda a: a.status in ('new', 'pending')
                ).mapped('user_id').ids
            model_id = self.env['ir.model']._get_id(record._name)
            Activity = self.env['mail.activity'].sudo()
            existing = Activity.search([
                ('res_model_id', '=', model_id),
                ('res_id', '=', record.id),
                ('summary', '=', summary),
            ])
            stale = existing.filtered(
                lambda a: a.user_id.id not in pending_uids)
            kept = existing - stale
            stale.unlink()
            for uid in set(pending_uids) - set(kept.mapped('user_id').ids):
                try:
                    with self.env.cr.savepoint():
                        Activity.create({
                            'res_model_id': model_id,
                            'res_id': record.id,
                            'activity_type_id': todo.id,
                            'user_id': uid,
                            'summary': summary,
                            'note': _('Approval request "%s" awaits you — '
                                      'the Approve/Refuse (or Claim) '
                                      'buttons are on this record and on '
                                      'the request.') % request.name,
                        })
                except Exception:  # noqa: BLE001 — a to-do must never
                    # block the transaction (e.g. assignee without
                    # document access); the approver line itself stands
                    continue

    def _beast_wake_next_approver(self):
        """Sequential chains: after an approval that leaves the request
        pending, move the next WAITING approver to pending (with their
        activity). The legacy module's own wake-up only touches its
        department-alternate lines, never plain matrix approvers."""
        self.ensure_one()
        if not (self.beast_instance_id and self.approver_sequence):
            return
        if self.request_status in ('approved', 'refused', 'cancel'):
            return
        nxt = self.approver_ids.sorted(
            key=lambda a: (a.sequence, a.id)).filtered(
            lambda a: a.status == 'waiting')[:1]
        if nxt:
            nxt.sudo().write({'status': 'pending'})
            nxt.sudo()._create_activity()
            self._beast_sync_approver_activities()

    def action_refuse(self, approver=None):
        if not isinstance(approver, models.BaseModel):
            self._beast_assert_can_decide()
        res = super().action_refuse(approver=approver)
        self._beast_sync_approver_activities()
        for request in self:
            request._beast_callback()
        return res

    def _beast_callback(self):
        self.ensure_one()
        if not self.beast_instance_id:
            return  # non-BEAST approvals never move BEAST states
        instance = self.beast_instance_id
        record = self.env[instance.model_name].browse(instance.res_id)
        if self.request_status == 'approved':
            # Re-validate: the app said yes, the rules decide (D1).
            self.env['beast.sod.rule'].check_action(record, 'PR-APPROVE')
            self._assert_matrix_authority()
            self.env['beast.audit.event'].log(
                instance.model_name, instance.res_id, 'APR-APPROVED',
                stage_code=self.beast_stage_code,
                reason=_('Approved via Approvals app request %s') % self.display_name)
            self.env['beast.notification.rule'].sudo().fire(
                'APR-APPROVED', record,
                body=_('Stage "%s" approved.') % (self.beast_stage_code or ''))
            if self._beast_open_doa_band_approval(instance, record):
                return  # the stage completes through the DoA decision
            instance.advance(reason=_('Approval completed: %s') % self.name)
        elif self.request_status == 'refused':
            self.env['beast.audit.event'].log(
                instance.model_name, instance.res_id, 'APR-REFUSED',
                stage_code=self.beast_stage_code,
                reason=_('Refused via Approvals app request %s') % self.display_name)
            # targeted refusal (Ticket 9.2): the wizard passes the stage to
            # return to + the correction instruction; a plain refuse keeps
            # the historical bounce to the first stage
            stages = instance.workflow_id.stage_ids.sorted('sequence')
            target_code = self.env.context.get('beast_return_stage_code')
            target = target_code and instance.workflow_id.get_stage(
                target_code) or stages[:1]
            reason = _('Approval refused: %s') % self.name
            instruction = self.env.context.get('beast_refusal_instruction')
            if instruction:
                reason = _('Approval refused: %s — CORRECTION REQUIRED: '
                           '%s') % (self.name, instruction)
            flagged_ids = self.env.context.get(
                'beast_refusal_flagged_line_ids') or []
            if (record._name == 'beast.proc.request'
                    and 'return_flagged_line_ids' in record._fields):
                record.sudo().write({
                    'return_flagged_line_ids': [(6, 0, flagged_ids)],
                    'return_instruction': instruction or reason,
                })
            self.env['beast.notification.rule'].sudo().fire(
                'APR-REFUSED', record, body=reason)
            instance.return_to(target.code, reason)

    def _beast_open_doa_band_approval(self, instance, record):
        """S3 (TOTAL_AGREED §6.1): DoA is approval-time AUTHORITY, not a
        workflow stage. When the anchor stage's approval completes, the
        value-band DoA authority — matrix rows keyed by the band code —
        resolves (principal + standing delegate) and opens as a FOLLOW-ON
        approval within the SAME stage; the workflow advances through ITS
        decision. Config-first: both codes are parameters; no band rows
        for the amount → plain advance. Returns the follow-on request or
        False."""
        icp = self.env['ir.config_parameter'].sudo()
        band_code = icp.get_param(
            'beast_approvals.doa_band_code', 'doa_approval')
        anchor = icp.get_param(
            'beast_approvals.doa_anchor_stage', 'budget_check')
        if not band_code or self.beast_stage_code != anchor:
            return False
        amount = 0.0
        for field in ('amount_sar', 'amount_total'):
            if field in record._fields and record[field]:
                amount = record[field]
                break
        Matrix = self.env['beast.approval.matrix']
        rows, _mode, _users = Matrix.resolve_effective_chain(
            band_code, amount, record=record)
        if not rows:
            return False    # no value-band authority configured
        live = instance.sudo().approval_request_ids.filtered(
            lambda r: r.beast_stage_code == band_code
            and r.request_status in ('new', 'pending', 'under_approval'))
        if live:
            return live     # idempotent — one live band approval
        return Matrix.create_request_for(
            instance, band_code, amount_sar=amount,
            name=_('DoA Authority — %s') % record.display_name)

    def action_open_refuse_wizard(self):
        """Targeted refusal (Ticket 9.2): correction instruction + return
        stage instead of the generic bounce to the start."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Refuse — return for correction'),
            'res_model': 'beast.approval.refuse.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_request_id': self.id},
        }

    def action_open_beast_record(self):
        """Redirect the approver to the governed transaction (the PR is the
        anchor — the request is UX fronting it)."""
        self.ensure_one()
        instance = self.beast_instance_id
        if not instance:
            return False
        return {
            'type': 'ir.actions.act_window',
            'res_model': instance.model_name,
            'res_id': instance.res_id,
            'view_mode': 'form',
            'target': 'current',
        }

    def _assert_matrix_authority(self):
        """The acting approvers must be resolvable from the matrix rows —
        the app cannot grant authority the matrix does not."""
        self.ensure_one()
        if not self.beast_matrix_row_ids:
            return
        allowed = self.env['res.users']
        for row in self.beast_matrix_row_ids:
            allowed |= row.get_approver_users()
        # a DEADLOCK-escalated request (user ruling 2026-07-27): the
        # configured escalation pools ARE the authority — recomputed
        # live from config, requester still excluded (SoD)
        if self.beast_deadlock_escalated:
            record = self.env[self.beast_instance_id.model_name].browse(
                self.beast_instance_id.res_id)
            allowed |= self.env[
                'beast.approval.matrix']._deadlock_escalation_users(record)
        # documented per-decision delegations transfer the authority
        # (merge plan 4.6) — the delegation record is the evidence
        for delegation in self.beast_delegation_ids:
            if delegation.delegator_id in allowed:
                allowed |= delegation.delegate_id
        acted = self.approver_ids.filtered(
            lambda a: a.status == 'approved').mapped('user_id')
        rogue = acted - allowed
        if rogue:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('User(s) %s approved but are not authorized by the approval '
                         'matrix for stage %s.') % (
                    ', '.join(rogue.mapped('login')), self.beast_stage_code),
                required_action=_('Route the approval to the matrix-resolved approver(s).'),
                reference=self.display_name)


class BeastApprovalMatrixBridge(models.Model):
    _inherit = 'beast.approval.matrix'

    department_id = fields.Many2one(
        'hr.department', string='Department',
        help="Organizational scope (seeded from hr.department.approver at migration).")

    @api.onchange('department_id')
    def _onchange_department(self):
        for rec in self:
            if rec.department_id:
                rec.org_unit_ref = rec.department_id.complete_name or rec.department_id.name

    # ------------------------------------------------------------------
    # Category sync (one namespaced category per approval stage, R-004)
    # ------------------------------------------------------------------
    @api.model
    def sync_approval_categories(self):
        # sudo: categories are BRIDGE PLUMBING generated from the matrix —
        # the transaction actor triggering a stage (a requester advancing a
        # PR) holds no approvals-admin rights, and authority is re-validated
        # at decision time against the matrix, never the category.
        Category = self.env['approval.category'].sudo()
        # sudo the MATRIX read too: the actor triggering a stage (a requester
        # advancing a PR) holds no matrix ACL — reading it is config lookup.
        stages = set(self.sudo().search(
            [('active', '=', True)]).mapped('stage_code'))
        created = Category.browse()
        for stage in sorted(stages):
            existing = Category.search([('beast_stage_code', '=', stage)], limit=1)
            if not existing:
                created |= Category.create({
                    'name': '%s%s' % (BEAST_CATEGORY_PREFIX, stage.replace('_', ' ').title()),
                    'beast_stage_code': stage,
                    'approval_minimum': 1,
                })
        if created:
            self.env['beast.audit.event'].log(
                'approval.category', 0, 'APR-CATEGORY-SYNC',
                reason='Created categories: %s' % ', '.join(created.mapped('name')))
        return created

    # ------------------------------------------------------------------
    # Request creation for a workflow stage
    # ------------------------------------------------------------------
    @api.model
    def _record_dimension(self, record, field_name):
        """A matrix dimension sourced from the governed record (None when
        the record lacks the field or carries no value)."""
        if record is None or field_name not in record._fields:
            return None
        return record[field_name] or None

    @api.model
    def resolve_effective_chain(self, stage_code, amount_sar, record=None,
                                apply_requester_sod=True):
        """THE single matrix resolution (Track C6) — the real approval
        request and the PR form's DoA preview both consume this, so the
        preview can never drift from what request-time resolution does.

        Every matrix dimension is sourced from the governed record itself
        (company, context, org unit, category, risk, department — sourced
        when the record carries the field); approvers resolve AGAINST the
        record (department_head rows) and the requester-SoD exclusion
        (V2608 §358) applies.

        Returns ``(rows, effective_mode, approver_users)`` — rows most
        specific first, strictest-wins mode, ordered/deduped users.
        """
        # sudo: resolving the approval MATRIX is rule-authority config
        # lookup, not user data — a requester may trigger a stage advance
        # (they hold no matrix ACL, and B2 hides the matrix from them).
        rows = self.sudo().resolve(
            stage_code, amount_sar,
            company=self._record_dimension(record, 'company_id'),
            context_applicability=self._record_dimension(
                record, 'context_type'),
            org_unit_ref=self._record_dimension(record, 'org_unit_ref'),
            category=self._record_dimension(record, 'category'),
            risk=self._record_dimension(record, 'risk'),
            department=self._record_dimension(record, 'department_id'))
        modes = set(rows.mapped('mode'))
        if 'sequential' in modes:
            effective_mode = 'sequential'
        elif modes & {'parallel', 'quorum'}:
            effective_mode = 'parallel'
        else:
            effective_mode = 'single'
        # SoD (V2608 §358): the requester never approves their own PR —
        # exclude them from the resolved approver set (the decision guard
        # also denies it, defence in depth).
        requester = record is not None and getattr(
            record, 'requester_id', False)
        # NB: the SoD switch lives on approval.request — the pre-C6 matrix
        # code called it on self and would have crashed the moment the
        # requester actually appeared among the resolved approvers (latent
        # bug surfaced by this consolidation).
        drop_requester = (
            apply_requester_sod and requester
            and self.env['approval.request']._doa_requester_sod_active())
        users = self.env['res.users']
        for row in rows.sorted(key=lambda r: (r.sequence, r.id)):
            # department_head rows resolve against the requesting record
            for user in row.get_approver_users(record=record):
                if drop_requester and user == requester:
                    continue
                users |= user
        return rows, effective_mode, users

    @api.model
    def create_request_for(self, instance, stage_code, amount_sar,
                           name=None):
        """Resolve the matrix and open the fronting Approvals-app request.

        The rows' ``mode`` decides the chain semantics:
        * single      — any ONE resolved approver completes the stage;
        * sequential  — approvers decide IN ORDER (later ones wait), ALL must
                        approve (strictest mode wins across matched rows);
        * parallel    — all approve, any order;
        * quorum      — the Approvals app cannot carry a per-request minimum
                        (category-level only), so it is treated as parallel —
                        the stricter interpretation.
        """
        record = self.env[instance.model_name].browse(instance.res_id)
        rows, effective_mode, users = self.resolve_effective_chain(
            stage_code, amount_sar, record=record)
        if not rows:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('No approval matrix row covers stage %s / %s SAR.') % (
                    stage_code, amount_sar),
                required_action=_('Configure the approval matrix (ZAPR01) for this band.'),
                owner=_('System Administrator'))
        self.sync_approval_categories()
        cat = self.env['approval.category'].search(
            [('beast_stage_code', '=', stage_code)], limit=1)
        required = effective_mode != 'single'
        seen = users
        approvers = [
            (0, 0, {'user_id': user.id, 'sequence': (index + 1) * 10,
                    'required': required})
            for index, user in enumerate(users)]
        escalated = False
        if not approvers:
            # DEADLOCK ESCALATION (user ruling 2026-07-27): the resolved
            # set collapsed to nobody (SoD: the requester was the only
            # authority) — instead of an impossible state, the ticket
            # routes to the configured escalation pools (default: BEAST
            # super admins + Head of Procurement). SoD still holds: the
            # requester is excluded from the escalation pool too; the
            # escalated decision is guardian-flagged.
            users = self._deadlock_escalation_users(record)
            if users:
                escalated = True
                effective_mode = 'single'
                seen = users
                approvers = [
                    (0, 0, {'user_id': user.id,
                            'sequence': (index + 1) * 10,
                            'required': False})
                    for index, user in enumerate(users)]
        if not approvers:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('No eligible approver for stage %s — the only '
                         'matrix-resolved approver is the requester, who '
                         'cannot approve their own PR (SoD) — and the '
                         'deadlock-escalation pools '
                         '(beast_approvals.deadlock_escalation_groups) '
                         'contain no other user either.') % stage_code,
                required_action=_('Configure an independent approver / a '
                                  'standing DoA delegate for this band, '
                                  'or add a second member to the '
                                  'escalation pools.'),
                owner=_('System Administrator'))
        # P0.4.4/5: the approval SHOWS its authority + delegation basis —
        # who acts, for which principal, on what standing arrangement.
        # No delegation → no delegation surface at all.
        delegation_notes = []
        for row in rows:
            delegation_notes.extend(row.delegation_notes(record=record))
        # sudo: opening the fronting request is plumbing too — the acting
        # user (owner, preserved below) need not hold approvals ACLs; the
        # DECISION path re-validates SoD + matrix authority (D1: the app is
        # UX, never the rule source).
        request = self.env['approval.request'].sudo().create({
            'name': name or _('%s — %s') % (cat.name, record.display_name),
            'category_id': cat.id,
            'request_owner_id': self.env.uid,
            'approver_ids': approvers,
            'approver_sequence': effective_mode == 'sequential',
            'beast_instance_id': instance.id,
            'beast_stage_code': stage_code,
            'beast_deadlock_escalated': escalated,
            'beast_matrix_row_ids': [(6, 0, rows.ids)],
            'reason': '\n'.join(delegation_notes) or False,
        })
        request.action_confirm()
        self.env['beast.notification.rule'].sudo().fire(
            'APR-REQUESTED', record,
            body=_('Approval request "%s" opened — your decision is '
                   'needed.') % request.name)
        if len(approvers) == 1:
            # a single resolved approver IS the assignment — stamp it so
            # ownership is visible without a claim step
            request.sudo().write(
                {'claimed_by_id': approvers[0][2]['user_id']})
        # one-page flow: the approvers' to-dos land on the governed record
        request._beast_sync_approver_activities()
        self.env['beast.audit.event'].log(
            instance.model_name, instance.res_id, 'APR-REQUESTED',
            stage_code=stage_code,
            reason=_('Approval request %s opened; approvers: %s') % (
                request.display_name, ', '.join(seen.mapped('login'))))
        if escalated:
            self.env['beast.audit.event'].log(
                instance.model_name, instance.res_id,
                'APR-DEADLOCK-ESCALATED', guardian_flag=True,
                stage_code=stage_code,
                reason=_('DEADLOCK escalation: no independent '
                         'matrix-resolved approver existed for stage %s '
                         '(SoD — the requester was the only authority). '
                         'The ticket routed to the configured escalation '
                         'pools: %s. Review the matrix/DoA configuration '
                         'for this band.')
                % (stage_code, ', '.join(seen.mapped('login'))))
            record.message_post(body=_(
                'Approval DEADLOCK escalated: the matrix resolved no '
                'independent approver for stage %s — the request was '
                'routed to %s (guardian-flagged). Fix the matrix or a '
                'standing delegate for this band.')
                % (stage_code, ', '.join(seen.mapped('name'))))
        return request

    @api.model
    def _deadlock_escalation_users(self, record):
        """User ruling 2026-07-27: when an approval's resolved set
        collapses to nobody (SoD requester-only), it ESCALATES to the
        configured authorities — DEFAULT the BEAST super admins AND the
        Head of Procurement — instead of dead-ending. Config-first:
        ``beast_approvals.deadlock_escalation_groups`` (comma-separated
        group xmlids). SoD holds even here: the requester never enters
        the escalation set."""
        raw = self.env['ir.config_parameter'].sudo().get_param(
            'beast_approvals.deadlock_escalation_groups',
            'beast_proc_core.group_beast_admin,'
            'beast_proc_core.group_role_head_procurement')
        requester = (record is not None
                     and getattr(record, 'requester_id', False))
        users = self.env['res.users']
        for xmlid in [x.strip() for x in raw.split(',') if x.strip()]:
            group = self.env.ref(xmlid, raise_if_not_found=False)
            if group:
                users |= group.users.filtered(
                    lambda u: u.active and u.id != 1
                    and (not requester or u != requester))
        return users
