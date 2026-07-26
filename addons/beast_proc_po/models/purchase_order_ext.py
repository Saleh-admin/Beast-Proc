# -*- coding: utf-8 -*-
"""THE MERGED CONFIRM GUARD + amendment tolerance (flows 9.13 / 9.15).

D9 / R-003 — the PO has NO approval cycle. This ADDITIVE inherit merges
the confirm-time controls of a BEAST-originated PO into ONE override:

1. procurement-only invariant (group_role_po_issuer),
2. the signed-contract gate re-check (CTR-001 on failure),
3. control readiness (state >= po_created),
4. the LEGACY-DECOMMISSION feature flag ``beast_po.disable_legacy_approval``.

MRO / OVERRIDE ORDER (verified against the Phase-0 scan, R-003 note):
``purchase.order.button_confirm`` is already overridden by three existing
modules — ``purchase_approvals_flow`` (raises unless approval_request_id;
THE requirement being decommissioned), ``wt_create_contracts_juro``
(creates the Juro contract after confirm) and ``purchase_order_revision``
(revision approval enforcement). This module's manifest depends on
``purchase_approvals_flow`` and ``purchase_order_revision``, so Odoo loads
it AFTER them and THIS override runs LAST (outermost): the BEAST guard and
the shim execute BEFORE the legacy chain, and ``super()`` is called
exactly once — the legacy chain below stays byte-identical.

THE FLAG (default OFF per D9/R-003):

* flag OFF — nothing changes anywhere. A BEAST PO hits the legacy
  purchase_approvals_flow requirement exactly like any other PO
  (transition-period behavior until rollout flips the flag).
* flag ON + BEAST PO — ``_ensure_legacy_shim()`` satisfies the legacy
  ``approval_request_id`` requirement with a pre-approved SHIM request in
  the namespaced category 'BEAST PR — Pre-Approved (Shim)'
  (``beast_stage_code`` False so it can NEVER move a BEAST state —
  ``approval_bridge._beast_callback`` ignores it). The legacy module's
  code is NOT modified; its check simply finds what it requires. The shim
  disappears at cutover when the purchase_approvals_flow linkage is
  retired.
* flag ON + non-BEAST PO — NEVER touched: straight super(), the legacy
  approval flow remains mandatory.

FLOW 9.15 (amendment slice): value changes on a CONFIRMED BEAST PO are
never blocked here — ``purchase_order_revision`` remains the amendment
mechanism (R-003) — but every change is measured against the award-line
baseline: within ``beast_po.amendment_tolerance_pct`` → audited PO-AMEND;
beyond → guardian-flagged audit + buyer task + an auto-opened DRAFT
material ``beast.po.change`` (change-control OWNS the PR re-approval — its
material execution performs the single ``beast_return_to``); failures land
in the exception register (soft dependency on beast_proc_fasttrack:
``'beast.exception.register' in env`` — no hard dep).
"""
import logging

from odoo import api, fields, models, _
from odoo.tools import float_compare

_logger = logging.getLogger(__name__)

LEGACY_FLAG_PARAM = 'beast_po.disable_legacy_approval'
TOLERANCE_PARAM = 'beast_po.amendment_tolerance_pct'
SHIM_CATEGORY_NAME = 'BEAST PR — Pre-Approved (Shim)'
TRUTHY = ('true', '1', 'yes', 'on')


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    beast_po_control_id = fields.Many2one(
        'beast.po.control', string='BEAST PO Control', readonly=True,
        copy=False, index=True,
        help="Set by beast.po.control.action_create_po — its presence "
             "marks a BEAST-originated PO (D9 merged confirm guard "
             "applies). Revisions are stamped through copy().")

    # ------------------------------------------------------------------
    # Feature flag (R-003 decommission switch — default OFF)
    # ------------------------------------------------------------------
    @api.model
    def _beast_legacy_approval_disabled(self):
        raw = self.env['ir.config_parameter'].sudo().get_param(
            LEGACY_FLAG_PARAM) or ''
        return raw.strip().lower() in TRUTHY

    # ------------------------------------------------------------------
    # The transition-period shim (additive — legacy code untouched)
    # ------------------------------------------------------------------
    @api.model
    def _get_shim_category(self):
        """Create-once namespaced category. ``beast_stage_code`` stays
        False so a shim request can never move a BEAST workflow state
        (approval_bridge callbacks key on beast_instance_id/stage)."""
        Category = self.env['approval.category'].sudo()
        category = Category.search(
            [('name', '=', SHIM_CATEGORY_NAME)], limit=1)
        if not category:
            vals = {'name': SHIM_CATEGORY_NAME}
            if 'approval_minimum' in Category._fields:
                vals['approval_minimum'] = 1
            if 'beast_stage_code' in Category._fields:
                vals['beast_stage_code'] = False
            category = Category.create(vals)
        return category

    def _ensure_legacy_shim(self):
        """Flag ON + BEAST PO + no approval_request_id → satisfy the
        legacy purchase_approvals_flow requirement with a pre-approved
        placeholder request. Audited PO-LEGACY-SHIM."""
        Request = self.env['approval.request'].sudo()
        for order in self:
            if order.approval_request_id:
                continue
            category = self._get_shim_category()
            vals = {
                'name': _('BEAST shim — %s (pre-approved at PR level, D9)')
                        % order.name,
                'category_id': category.id,
                'request_owner_id': self.env.uid,
            }
            if 'purchase_order_id' in Request._fields:
                vals['purchase_order_id'] = order.id
            request = Request.create(vals)
            # Force the terminal status directly (sudo): the shim carries
            # no approvers — nothing may ever route through it. sudo also
            # keeps the legacy write hooks (Juro push reading the PO)
            # independent of the issuer's PO visibility scoping.
            request.sudo().write({'request_status': 'approved'})
            order.approval_request_id = request
            order.message_post(body=_(
                'Legacy PO-approval satisfied by BEAST shim: all approvals '
                'completed at PR level (D9). This shim disappears at '
                'cutover when the purchase_approvals_flow linkage is '
                'retired.'))
            control = order.beast_po_control_id
            control.beast_audit(
                'PO-LEGACY-SHIM', new_value=request.display_name,
                reason=_('Feature flag %s is ON: legacy approval '
                         'requirement on PO %s neutralized by pre-approved '
                         'shim request %s (category "%s"). D9/R-003 '
                         'decommission — legacy code untouched.')
                       % (LEGACY_FLAG_PARAM, order.name,
                          request.display_name, SHIM_CATEGORY_NAME))
        return True

    # ------------------------------------------------------------------
    # THE MERGED CONFIRM GUARD
    # ------------------------------------------------------------------
    def button_confirm(self):
        beast_orders = self.filtered('beast_po_control_id')
        Error = self.env['beast.error.code']
        for order in beast_orders:
            control = order.beast_po_control_id
            # (1) procurement-only invariant — only Procurement
            #     transmits/commits (flow 9.13 step 5)
            if not (self.env.user.has_group(
                        'beast_proc_core.group_role_po_issuer')
                    or self.env.user.has_group(
                        'beast_proc_core.group_beast_admin')):
                Error.raise_error(
                    'APR-001',
                    reason=_('only Procurement issues purchase orders — '
                             'confirming BEAST PO %s requires the '
                             'Procurement PO Issuer role.') % order.name,
                    required_action=_('Route the issuance to the '
                                      'Procurement PO Issuer.'),
                    owner=_('Procurement PO Issuer'),
                    reference=control.reference)
            # (2) the signed-contract gate re-checked AT CONFIRM (the
            #     contract state may have changed since readiness) —
            #     anchor-aware: a framework call-off's signed agreement
            #     IS the coverage (R8)
            ok, reason = control._confirm_contract_gate()
            if not ok:
                Error.raise_error(
                    'CTR-001',
                    reason=reason,
                    required_action=_('Complete the required contract '
                                      'signature/coverage (ZCTR01), then '
                                      'confirm again.'),
                    owner=_('Legal / Contract Manager'),
                    reference=control.reference)
            # (2b) the Budget Validation Engine re-runs immediately before
            #      confirmation — the SAME platform service as the budget
            #      stage and the award (checkpoint 'po'); it also commits
            #      the reservation once the confirm goes through
            if 'beast.budget.validation' in self.env:
                self.env['beast.budget.validation'].assert_valid(
                    control.pr_id, checkpoint='po')
            # (2c) the FINANCIAL SIGNATURE re-validates too (corrective
            #      handoff §3.4): same canonical resolver, 'po' checkpoint
            if 'beast.fd.rule' in self.env:
                self.env['beast.fd.rule'].assert_signature(
                    control.pr_id.line_ids, 'po',
                    company=control.pr_id.company_id,
                    reference=order.name)
            # (3) the control must have generated this PO (>= po_created)
            if control.state not in ('po_created', 'issued',
                                     'acknowledged', 'closed'):
                Error.raise_error(
                    'APR-001',
                    reason=_('BEAST PO %s cannot be confirmed while its '
                             'control %s is "%s" — the readiness checklist '
                             'and PO generation must complete first.')
                           % (order.name, control.reference, control.state),
                    required_action=_('Run readiness and Create PO on the '
                                      'control, then issue.'),
                    reference=control.reference)
            control.beast_audit(
                'PO-CONFIRM-GUARD', new_value='pass',
                reason=_('Merged confirm guard passed for PO %s: issuer '
                         'role OK, contract gate OK (%s), control state '
                         '%s. NO PO approval cycle (D9).')
                       % (order.name, reason, control.state))
        # (4) THE FLAG — BEAST POs only; non-BEAST POs are NEVER touched
        if beast_orders and self._beast_legacy_approval_disabled():
            beast_orders._ensure_legacy_shim()
        # Exactly ONE super() call: the legacy chain
        # (purchase_approvals_flow → juro → revision → base) runs
        # unchanged for every order, BEAST or not.
        res = super(PurchaseOrder, self).button_confirm()
        # commit (consume) the still-cleared reservation once the confirm
        # went through — engine-managed lifecycle (no-op when the control
        # already consumed it at PO creation)
        if 'beast.budget.validation' in self.env:
            for order in beast_orders:
                self.env['beast.budget.validation'].commit_for_po(
                    order.beast_po_control_id.pr_id, po=order)
        return res

    # ------------------------------------------------------------------
    # D8/D9 (R-018): PO-level Juro hooks are neutralized for BEAST POs.
    # ``wt_create_contracts_juro`` creates a Juro contract on every PO
    # confirm and pushes updates on every linked approval-request write —
    # that is the LEGACY per-PO contract model. BEAST-originated POs are
    # contracted at AWARD level (beast_proc_contract + the signature gate
    # BEFORE the PO exists), so the per-PO hooks are skipped for them —
    # additively; non-BEAST POs keep the legacy behavior untouched.
    # ------------------------------------------------------------------
    def create_juro_contract(self):
        beast_orders = self.filtered('beast_po_control_id')
        for order in beast_orders:
            order.message_post(body=_(
                'Per-PO Juro contract creation skipped: this PO is BEAST-'
                'originated — contract governance completed at award level '
                'through the signature gate (beast.contract.index).'))
            order.beast_po_control_id.beast_audit(
                'PO-JURO-SKIP', reason=_('Legacy per-PO Juro creation skipped '
                                         '(D8/D9): contract signed pre-PO.'))
        legacy_orders = self - beast_orders
        if legacy_orders:
            return super(PurchaseOrder, legacy_orders).create_juro_contract()
        return True

    def action_update_juro_contract(self):
        # Legacy pushes fire on approval.request.write (incl. the BEAST
        # shim); a BEAST PO without a per-PO Juro contract has nothing to
        # update — return instead of raising.
        beast_no_juro = self.filtered(
            lambda o: o.beast_po_control_id and not o.juro_contract_id)
        legacy_orders = self - beast_no_juro
        if legacy_orders:
            return super(PurchaseOrder, legacy_orders).action_update_juro_contract()
        return True

    # ------------------------------------------------------------------
    # Flow 9.15 — revision stamping + beyond-tolerance detection
    # ------------------------------------------------------------------
    def copy(self, default=None):
        """``purchase_order_revision`` copies with context ``copy`` to
        build a revision: stamp the BEAST control onto the revision (the
        control keeps governing the PO chain) and audit PO-REVISION."""
        default = dict(default or {})
        is_revision_copy = self._context.get('copy') \
            and self.beast_po_control_id
        if is_revision_copy and 'beast_po_control_id' not in default:
            default['beast_po_control_id'] = self.beast_po_control_id.id
        new_po = super().copy(default)
        if is_revision_copy:
            self.beast_po_control_id.beast_audit(
                'PO-REVISION', new_value=new_po.name,
                reason=_('Revision %s created from PO %s '
                         '(purchase_order_revision mechanism, R-003) — '
                         'the original is preserved immutably; the BEAST '
                         'control governs the revision.')
                       % (new_po.name, self.name))
        return new_po

    def _beast_amendment_snapshot(self):
        """Pre-write totals of the CONFIRMED BEAST orders in self."""
        return {
            order.id: order.amount_total
            for order in self
            if order.beast_po_control_id
            and order.state in ('purchase', 'done')
        }

    @api.model
    def _beast_amendment_postcheck(self, snapshot):
        for order_id, before in snapshot.items():
            order = self.browse(order_id)
            if not order.exists():
                continue
            after = order.amount_total
            rounding = order.currency_id.rounding or 0.01
            if float_compare(before, after,
                             precision_rounding=rounding) != 0:
                order._beast_register_amendment(before, after)
        return True

    def _beast_register_amendment(self, before, after):
        """Tolerance evaluation against the AWARD-LINE baseline. Never
        blocks (purchase_order_revision owns the mechanics); beyond
        tolerance → guardian audit + buyer task + an auto-opened DRAFT
        material change-control record. Change-control (beast.po.change)
        OWNS the PR re-approval (decision 2026-07-23) — detection no longer
        returns the PR itself, so one real-world change can never fire the
        re-approval twice (detector + material execution)."""
        self.ensure_one()
        control = self.beast_po_control_id
        baseline = control.award_line_id.amount \
            or control.award_id.amount_total or before
        raw = self.env['ir.config_parameter'].sudo().get_param(
            TOLERANCE_PARAM, '10')
        try:
            tolerance = float(raw)
        except (TypeError, ValueError):
            _logger.warning('BEAST PROC: invalid %s value %r — falling '
                            'back to 10', TOLERANCE_PARAM, raw)
            tolerance = 10.0
        deviation = abs(after - baseline) / baseline * 100.0 \
            if baseline else 100.0
        detail = _('PO %s amount changed %.2f → %.2f; award baseline %.2f; '
                   'deviation %.2f%% vs tolerance %s%%.') \
            % (self.name, before, after, baseline, deviation, tolerance)
        if deviation <= tolerance:
            control.beast_audit('PO-AMEND', new_value='%.2f' % after,
                                old_value='%.2f' % before, reason=detail)
            return True
        # BEYOND TOLERANCE — do NOT block (flow 9.15: block-free detection
        # here; the higher authority runs at PR level)
        control.beast_audit(
            'PO-AMEND-BEYOND-TOLERANCE', guardian_flag=True,
            new_value='%.2f' % after, old_value='%.2f' % before,
            reason=detail + _(' PR re-approval required (flow 9.15: '
                              'higher authority when the value threshold '
                              'is exceeded).'))
        buyer_group = self.env.ref('beast_proc_core.group_role_buyer',
                                   raise_if_not_found=False)
        Task = self.env['beast.task'].sudo()
        Task.create({
            'name': _('Change control required for amendment — %s (%s)')
                    % (self.name, control.reference),
            'model_name': control.pr_id._name,
            'res_id': control.pr_id.id,
            'role_group_id': buyer_group and buyer_group.id or False,
            'sla_hours': 8,
            'deadline': Task.add_working_hours(fields.Datetime.now(), 8),
            'description': detail + _(' Assess and execute the auto-opened '
                                      'MATERIAL change control — its '
                                      'execution runs the PR re-approval.'),
        })
        # one governed gate: reuse the control's open material change if the
        # buyer already recorded one; otherwise open the draft for them.
        try:
            Change = self.env['beast.po.change'].sudo()
            open_change = Change.search([
                ('control_id', '=', control.id),
                ('classification', '=', 'material'),
                ('state', 'in', ('draft', 'assessed'))], limit=1)
            if open_change:
                open_change.message_post(body=detail)
            else:
                Change.create({
                    'control_id': control.id,
                    'classification': 'material',
                    'description': _('Auto-opened by beyond-tolerance '
                                     'detection: %s') % detail,
                })
        except Exception as exc:  # noqa: BLE001 — detection must never
            # block the amendment write (flow 9.15); the failure is
            # escalated through the register/chatter instead.
            self._beast_log_exception(control, _(
                'PO amendment beyond tolerance: %s (change-control '
                'auto-open failed: %s)') % (detail, exc))
        return True

    def _beast_log_exception(self, control, description):
        """Soft dependency on beast_proc_fasttrack (documented): when the
        exception register model exists it takes the entry; otherwise the
        control chatter carries it (never silent)."""
        if 'beast.exception.register' in self.env:
            self.env['beast.exception.register'].log_exception(
                'threshold_exception', control.pr_id._name,
                control.pr_id.id, description, severity='high')
        else:
            control.message_post(body=description)
            self.env['beast.audit.event'].log(
                control._name, control.id, 'PO-AMEND-ESCALATION',
                reason=description, guardian_flag=True)

    def write(self, vals):
        snapshot = self._beast_amendment_snapshot()
        res = super().write(vals)
        if snapshot:
            self._beast_amendment_postcheck(snapshot)
        return res


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    # S4 lineage (§11.6): vendor, parent, subitem and requirement
    # references travel WITH the PO line — presentation never removes
    # commercial evidence.
    beast_pr_line_id = fields.Many2one(
        'beast.proc.request.line', string='Source PR Line',
        readonly=True, copy=False, ondelete='set null')
    beast_gl_account_id = fields.Many2one(
        'account.account', string='Approved GL (BEAST)',
        readonly=True, copy=False,
        help="The EFFECTIVE GL of the approved financial identity carried "
             "from the PR line (corrective handoff §3.5) — the GL no "
             "longer stops at the PR. Accounting preparation reconciles "
             "against it (beast_mof.bill_gl_mode).")
    beast_rfp_parent_line_id = fields.Many2one(
        'beast.rfp.parent.line', string='Sealed RFP Line',
        readonly=True, copy=False, ondelete='set null')
    beast_cost_line_id = fields.Many2one(
        'beast.cost.line', string='Awarded Sub-item',
        readonly=True, copy=False, ondelete='set null')

    def write(self, vals):
        """Value changes usually arrive at LINE level — snapshot the
        parent orders so the tolerance detection also fires here."""
        orders = self.mapped('order_id')
        snapshot = orders._beast_amendment_snapshot()
        res = super().write(vals)
        if snapshot:
            orders._beast_amendment_postcheck(snapshot)
        return res

    @api.model_create_multi
    def create(self, vals_list):
        orders = self.env['purchase.order'].browse([
            vals['order_id'] for vals in vals_list if vals.get('order_id')])
        snapshot = orders._beast_amendment_snapshot()
        lines = super().create(vals_list)
        if snapshot:
            orders._beast_amendment_postcheck(snapshot)
        return lines

    def _prepare_account_move_line(self, move=False):
        """§3.5 accounting boundary: the bill line must reconcile with the
        APPROVED financial identity carried on the PO line. Mode is
        configuration (``beast_mof.bill_gl_mode``): 'enforce' (default —
        the approved GL becomes the bill line's account, audited: the
        deterministic propagation of the approved identity, never a
        silent remap), 'flag' (guardian-audited deviation, account kept)
        or 'off'. Non-BEAST PO lines (no approved GL) keep today's
        behavior untouched."""
        vals = super()._prepare_account_move_line(move)
        gl = self.beast_gl_account_id
        if not gl:
            return vals
        mode = self.env['ir.config_parameter'].sudo().get_param(
            'beast_mof.bill_gl_mode', 'enforce')
        if mode == 'off' or vals.get('account_id') == gl.id:
            return vals
        Audit = self.env['beast.audit.event'].sudo()
        old_id = vals.get('account_id')
        old = self.env['account.account'].browse(old_id) if old_id else None
        if mode == 'flag':
            Audit.log(
                self.order_id._name, self.order_id.id,
                'FD-BILL-GL-DEVIATION', guardian_flag=True,
                old_value=old and old.code or '-', new_value=gl.code,
                reason=_('Bill line for PO line "%s" books to %s while '
                         'the APPROVED identity is %s — flagged '
                         '(beast_mof.bill_gl_mode=flag).')
                % (self.display_name, old and old.display_name or '-',
                   gl.display_name))
            return vals
        vals['account_id'] = gl.id
        Audit.log(
            self.order_id._name, self.order_id.id, 'FD-BILL-GL-ALIGN',
            old_value=old and old.code or '-', new_value=gl.code,
            reason=_('Bill line for PO line "%s" aligned to the APPROVED '
                     'GL %s (was %s) — the financial identity propagates '
                     'PR → PO → bill (handoff §3.5), audited, never '
                     'silent.')
            % (self.display_name, gl.display_name,
               old and old.display_name or _('(none)')))
        return vals

    def unlink(self):
        orders = self.mapped('order_id')
        snapshot = orders._beast_amendment_snapshot()
        res = super().unlink()
        if snapshot:
            orders._beast_amendment_postcheck(snapshot)
        return res
