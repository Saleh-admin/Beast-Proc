# -*- coding: utf-8 -*-
"""Procurement closure — flow 9.17 (ZCLOSE01-shaped, own action xmlid).

Closure is a CHECKLIST-gated control record: deliveries complete, no
open NCR, vendor performance done, Odoo invoice status resolved per the
configured rule, contract obligations complete. Evaluation writes
blocked (with the blocker note) or ready; closing a READY record:

* generates the frozen Procurement Closure Pack (controlled document,
  doc_type report, confidential, stage-locked),
* closes the PO control,
* releases the budget reservation(s) of the governing PR,
* advances the PR to closed when its engine instance sits at the
  delivered stage (defensive),
* audits CLOSE-FINAL.

The invoice rule reads accounting ONLY (D3) — closure never blocks or
unblocks an invoice; it waits for Odoo to resolve it.
"""
from datetime import timedelta

import base64

from odoo import api, fields, models, _

PARAM_INVOICE_RULE = 'beast_delivery.closure_invoice_rule'
PARAM_REQUIRE_SCORECARD = 'beast_delivery.require_closure_scorecard'
PARAM_AGING_DAYS = 'beast_delivery.aging_days'

CHECK_LABELS = {
    'deliveries_complete': 'Deliveries complete (all milestones accepted)',
    'no_open_ncr': 'No open non-conformance',
    'performance_done': 'Vendor performance scorecard approved',
    'invoice_ok': 'Odoo invoice status resolved per closure rule',
    'contract_obligations_done': 'Contract obligations complete',
    'no_open_tasks': 'No open worklist tasks on the file',
    'no_open_changes': 'No pending PO change/amendment',
}


class BeastProcurementClosure(models.Model):
    _name = 'beast.procurement.closure'
    _description = 'BEAST PROC Procurement Closure'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    po_control_id = fields.Many2one(
        'beast.po.control', string='PO Control', required=True,
        ondelete='restrict', index=True, tracking=True)
    pr_id = fields.Many2one(
        related='po_control_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    vendor_profile_id = fields.Many2one(
        related='po_control_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('blocked', 'Blocked'),
        ('ready', 'Ready'),
        ('closed', 'Closed'),
    ], default='draft', required=True, index=True, tracking=True, copy=False,
        help="Closure lifecycle — managed exclusively by the audited "
             "CLOSE-* actions of this model.")
    blocker_note = fields.Text(readonly=True, copy=False)
    # --- closure checklist (computed, non-stored — always live) ---
    deliveries_complete = fields.Boolean(
        compute='_compute_checklist',
        help="Every execution-plan milestone of the control is accepted "
             "(a pending CRITICAL milestone always blocks — flow 9.14).")
    no_open_ncr = fields.Boolean(
        compute='_compute_checklist',
        help="No NCR of the control outside the closed state.")
    performance_done = fields.Boolean(
        compute='_compute_checklist',
        help="An APPROVED scorecard exists for the control's vendor with "
             "trigger po_closure or manual. SOFT check — configurable via "
             "ir.config_parameter %s." % PARAM_REQUIRE_SCORECARD)
    invoice_ok = fields.Boolean(
        compute='_compute_checklist',
        help="Read-only Odoo invoice status resolved per the configured "
             "closure rule (%s)." % PARAM_INVOICE_RULE)
    contract_obligations_done = fields.Boolean(
        compute='_compute_checklist',
        help="No open contract work item for the control's award "
             "(defensive read — beast_proc_contract may be absent).")
    no_open_tasks = fields.Boolean(
        compute='_compute_checklist',
        help="No open/overdue worklist task on the PR or the PO control "
             "(merge plan 5.5).")
    no_open_changes = fields.Boolean(
        compute='_compute_checklist',
        help="No draft/assessed PO change-control record on the control "
             "(merge plan 5.5).")
    active = fields.Boolean(
        default=True,
        help="Archived on close (merge plan 5.5) — closed files stay "
             "retrievable through the Archived filter / the list's "
             "active_test context.")
    archived_at = fields.Datetime(readonly=True, copy=False)
    company_id = fields.Many2one(
        related='po_control_id.company_id', store=True, readonly=True)

    _sql_constraints = [
        ('po_control_uniq', 'unique(po_control_id)',
         'One closure record per PO control.'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        # merge plan 6.2 trigger wiring: when the scorecard mandate is ON
        # and no approved po_closure/manual card exists yet, the closure
        # record itself opens the DRAFT scorecard + owner worklist task
        require = self.env['ir.config_parameter'].sudo().get_param(
            PARAM_REQUIRE_SCORECARD, 'True').lower() in ('true', '1', 'yes')
        if require and 'beast.vendor.scorecard' in self.env:
            Scorecard = self.env['beast.vendor.scorecard'].sudo()
            Task = self.env['beast.task'].sudo()
            owner = self.env.ref(
                'beast_proc_core.group_role_vendor_performance_owner',
                raise_if_not_found=False)
            for rec in records:
                vendor = rec.po_control_id.vendor_profile_id
                if not vendor:
                    continue
                if Scorecard.search_count([
                        ('vendor_profile_id', '=', vendor.id),
                        ('trigger', 'in', ('po_closure', 'manual'))]):
                    continue
                scorecard = Scorecard.create({
                    'vendor_profile_id': vendor.id,
                    'trigger': 'po_closure',
                })
                Task.create({
                    'name': _('Score vendor %s (PO closure review)')
                            % vendor.partner_id.name,
                    'model_name': scorecard._name,
                    'res_id': scorecard.id,
                    'role_group_id': owner and owner.id or False,
                    'sla_hours': 40,
                    'deadline': Task.add_working_hours(
                        fields.Datetime.now(), 40),
                })
        return records

    def name_get(self):
        return [(rec.id, _('Closure %s')
                 % (rec.po_control_id.reference or rec.id)) for rec in self]

    # ------------------------------------------------------------------
    # Checklist
    # ------------------------------------------------------------------
    @api.model
    def _invoice_rule_pass(self, moves, rule=None):
        """Evaluate the configured invoice closure rule against the
        linked invoices (READ-ONLY, D3). ``moves`` is any iterable of
        objects exposing ``state`` / ``payment_state`` (recordset in
        production; light stand-ins in unit tests).

        * ``any``                    — always passes (status displayed only)
        * ``fully_invoiced_or_none`` — no live invoice, OR every live
                                       invoice posted and paid/in_payment
        * ``paid_only``              — at least one live invoice and every
                                       one posted and PAID
        """
        rule = rule or self.env['ir.config_parameter'].sudo().get_param(
            PARAM_INVOICE_RULE, 'fully_invoiced_or_none')
        if rule == 'any':
            return True
        live = [m for m in moves if getattr(m, 'state', '') != 'cancel']
        if rule == 'paid_only':
            return bool(live) and all(
                m.state == 'posted' and m.payment_state == 'paid'
                for m in live)
        # default: fully_invoiced_or_none
        return not live or all(
            m.state == 'posted'
            and m.payment_state in ('paid', 'in_payment')
            for m in live)

    def _compute_checklist(self):
        Milestone = self.env['beast.delivery.milestone'].sudo()
        Ncr = self.env['beast.nonconformance'].sudo()
        Scorecard = self.env['beast.vendor.scorecard'].sudo()
        require_scorecard = self.env['ir.config_parameter'].sudo().get_param(
            PARAM_REQUIRE_SCORECARD, 'True').lower() in ('true', '1', 'yes')
        for rec in self:
            control = rec.po_control_id
            # deliveries — all milestone states in accepted (empty = True)
            milestones = Milestone.search(
                [('po_control_id', '=', control.id)])
            rec.deliveries_complete = all(
                m.state == 'accepted' for m in milestones)
            # NCR — precisely: none outside closed
            rec.no_open_ncr = not Ncr.search_count([
                ('po_control_id', '=', control.id),
                ('state', '!=', 'closed')])
            # performance — soft, configurable
            if not require_scorecard or not control.vendor_profile_id:
                rec.performance_done = True
            else:
                rec.performance_done = bool(Scorecard.search_count([
                    ('vendor_profile_id', '=',
                     control.vendor_profile_id.id),
                    ('trigger', 'in', ('po_closure', 'manual')),
                    ('state', '=', 'approved')]))
            # invoices — read-only rule (D3)
            rec.invoice_ok = rec._invoice_rule_pass(
                control._linked_invoices())
            # contract obligations — defensive read
            rec.contract_obligations_done = rec._contract_obligations_done()
            # open worklist tasks on the file (merge plan 5.5)
            Task = self.env['beast.task'].sudo()
            rec.no_open_tasks = not Task.search_count([
                ('status', 'in', ('open', 'in_progress', 'overdue')),
                '|',
                '&', ('model_name', '=', rec.pr_id._name),
                     ('res_id', '=', rec.pr_id.id),
                '&', ('model_name', '=', control._name),
                     ('res_id', '=', control.id)])
            # pending change-control records (merge plan 5.5)
            if 'beast.po.change' in self.env:
                rec.no_open_changes = not self.env[
                    'beast.po.change'].sudo().search_count([
                        ('control_id', '=', control.id),
                        ('state', 'in', ('draft', 'assessed'))])
            else:
                rec.no_open_changes = True

    def _contract_obligations_done(self):
        self.ensure_one()
        if 'beast.contract.work.item' not in self.env:
            return True  # pragma: no cover — contract module absent
        award = getattr(self.po_control_id, 'award_id', False)
        if not award:
            return True
        return not self.env['beast.contract.work.item'].sudo().search_count([
            ('contract_id.award_id', '=', award.id),
            ('state', '=', 'open')])

    # ------------------------------------------------------------------
    # Step 1–3 — evaluate
    # ------------------------------------------------------------------
    def action_evaluate(self):
        """Evaluate every closure prerequisite → blocked (note listing
        the failures) or ready. Audited CLOSE-EVALUATE."""
        # the checklist is a non-stored, search-based compute: force a fresh
        # evaluation — milestone/NCR/scorecard changes made earlier in the
        # same transaction must be seen, not the cached first read.
        self.invalidate_cache(fnames=list(CHECK_LABELS), ids=self.ids)
        for rec in self:
            if rec.state == 'closed':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('The procurement file is already closed.'),
                    required_action=_('Closed files are archived as-is.'),
                    reference=rec.display_name)
            failures = [_(CHECK_LABELS[field])
                        for field in ('deliveries_complete', 'no_open_ncr',
                                      'performance_done', 'invoice_ok',
                                      'contract_obligations_done',
                                      'no_open_tasks', 'no_open_changes')
                        if not rec[field]]
            note = failures and _('Closure blocked by: %s') \
                % '; '.join(failures) or False
            # carry the read-only Odoo blocker detail (never a write, D3)
            if failures and not rec.invoice_ok \
                    and rec.po_control_id.invoice_block_note:
                note += '\n' + rec.po_control_id.invoice_block_note
            rec.write({
                'state': 'blocked' if failures else 'ready',
                'blocker_note': note,
            })
            rec.beast_audit(
                'CLOSE-EVALUATE',
                new_value='blocked' if failures else 'ready',
                reason=note or _('All closure prerequisites pass.'))
        return True

    # ------------------------------------------------------------------
    # Step 5–6 — close
    # ------------------------------------------------------------------
    def action_close(self):
        """Close a READY procurement file: frozen closure pack, PO control
        closed, reservations released, PR advanced (defensive), file
        ARCHIVED. Closeout-approver authority (merge plan 5.5). Audited
        CLOSE-FINAL."""
        for rec in self:
            if rec.state != 'ready':
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('closure blockers open: %s')
                           % (rec.blocker_note
                              or _('run Evaluate to list the open '
                                   'prerequisites (current state: %s)')
                              % rec.state),
                    required_action=_('Resolve every blocker, re-evaluate, '
                                      'then close.'),
                    reference=rec.display_name)
            # merge plan 5.5: THE closure authority
            if not (self.env.user.has_group(
                    'beast_proc_core.group_role_closeout_approver')
                    or self.env.user.has_group(
                        'beast_proc_core.group_beast_admin')):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('closing a procurement file is the CLOSEOUT '
                             'APPROVER role decision.'),
                    required_action=_('Route the closure to a Closeout '
                                      'Approver (ZROL01 grants the '
                                      'role).'),
                    owner=_('Closeout Approver'),
                    reference=rec.display_name)
            rec._generate_closure_pack()
            control = rec.po_control_id
            # downstream teardown runs as ENGINE (sudo): the closeout
            # authority was just verified — the approver needs no write
            # rights on every downstream model
            if control.state in ('issued', 'acknowledged'):
                control.sudo().with_context(
                    beast_closure_close=True).action_close()
            rec.sudo()._release_reservations()
            rec.sudo()._advance_pr_defensive()
            rec.write({'state': 'closed',
                       'archived_at': fields.Datetime.now(),
                       'active': False})
            rec.beast_audit(
                'CLOSE-FINAL', new_value='closed',
                reason=_('Procurement file %s closed: closure pack frozen, '
                         'PO control %s, reservations released, archive '
                         'complete.')
                       % (control.reference, control.state))
        return True

    def _generate_closure_pack(self):
        """The Procurement Closure Pack: complete record summary (PO,
        receipts, NCRs, read-only invoice statuses, scorecards) frozen as
        a stage-locked confidential controlled document."""
        self.ensure_one()
        control = self.po_control_id
        receipts = self.env['beast.receipt'].sudo().search(
            [('po_control_id', '=', control.id)])
        ncrs = self.env['beast.nonconformance'].sudo().search(
            [('po_control_id', '=', control.id)])
        scorecards = self.env['beast.vendor.scorecard'].sudo().search(
            [('vendor_profile_id', '=', control.vendor_profile_id.id)]) \
            if control.vendor_profile_id else \
            self.env['beast.vendor.scorecard'].sudo().browse()
        sections = [
            _('PROCUREMENT CLOSURE PACK'),
            '=' * 40,
            _('PO Control:   %s') % control.reference,
            _('Odoo PO:      %s') % (control.purchase_order_id.name or '-'),
            _('PR:           %s') % (control.pr_id.reference or '-'),
            _('Vendor:       %s') % (
                control.vendor_profile_id.partner_id.display_name or '-'),
            _('Closed at:    %s') % fields.Datetime.now(),
            _('Closed by:    %s') % self.env.user.name,
            '',
            _('RECEIPTS (%d)') % len(receipts),
        ]
        sections += ['  %s — %s (%s)' % (r.reference, r.state,
                                         r.receipt_type)
                     for r in receipts] or ['  -']
        sections += ['', _('NON-CONFORMANCES (%d)') % len(ncrs)]
        sections += ['  %s — %s (%s)' % (n.reference, n.state, n.severity)
                     for n in ncrs] or ['  -']
        sections += ['', _('ODOO INVOICE STATUS (READ-ONLY REFERENCES, D3)'),
                     control.invoice_status_summary or _('  -')]
        sections += ['', _('SCORECARDS (%d)') % len(scorecards)]
        sections += ['  %s — %s (%s)' % (s.display_name, s.state, s.trigger)
                     for s in scorecards] or ['  -']
        body = '\n'.join(sections) + '\n'
        attachment = self.env['ir.attachment'].create({
            'name': 'ClosurePack-%s.txt' % (control.reference or self.id),
            'datas': base64.b64encode(body.encode('utf-8')),
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'text/plain',
        })
        return self.beast_attach_document(
            attachment,
            name=_('Procurement Closure Pack — %s') % control.reference,
            doc_type='report',
            confidentiality='confidential',
            stage_locked=True)

    def _release_reservations(self):
        """Release the PR's cleared/consumed budget reservation(s) —
        flow 9.17 step 6 'release reservations as configured'."""
        self.ensure_one()
        pr = self.po_control_id.pr_id
        if not pr or 'beast.budget.reservation' not in self.env:
            return
        reservations = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', pr._name),
            ('res_id', '=', pr.id),
            ('state', 'in', ('cleared', 'consumed')),
        ])
        if reservations:
            reservations.action_release()

    def _advance_pr_defensive(self):
        """Advance the governing PR to closed IF its engine instance is
        running at the delivered stage — DEFENSIVE: the closure never
        breaks on a PR that took another path (the engine remains the
        sole PR state mutator; this only asks it to advance)."""
        self.ensure_one()
        pr = self.po_control_id.pr_id
        if not pr:
            return
        instance = pr.beast_instance_id
        if instance and instance.status == 'running' \
                and pr.state == 'delivered':
            try:
                pr.beast_advance(
                    reason=_('Procurement closure %s completed.')
                           % self.display_name)
            except Exception:  # noqa: BLE001 — defensive by design
                self.beast_audit(
                    'CLOSE-PR-ADVANCE-SKIP',
                    reason=_('PR %s could not be advanced by the closure '
                             '(left to its own workflow).') % pr.reference)

    # ------------------------------------------------------------------
    # Quarterly open-PO aging (flow 9.17 AC)
    # ------------------------------------------------------------------
    @api.model
    def _aging_cutoff(self):
        days = int(self.env['ir.config_parameter'].sudo().get_param(
            PARAM_AGING_DAYS, '90'))
        return fields.Datetime.now() - timedelta(days=days)

    @api.model
    def action_open_aging_view(self):
        """Window action: PO controls still open past the configured
        aging horizon."""
        cutoff = self._aging_cutoff()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Open PO Aging'),
            'res_model': 'beast.po.control',
            'view_mode': 'tree,form',
            'domain': [('state', 'not in', ('closed', 'cancelled')),
                       ('create_date', '<',
                        fields.Datetime.to_string(cutoff))],
            'context': {'search_default_group_state': 1},
        }

    @api.model
    def _cron_quarterly_aging(self):
        """Quarterly reminder: one buyer-role task listing the aged open
        PO controls (flow 9.17 AC: quarterly open PO aging report)."""
        cutoff = self._aging_cutoff()
        aged = self.env['beast.po.control'].sudo().search([
            ('state', 'not in', ('closed', 'cancelled')),
            ('create_date', '<', fields.Datetime.to_string(cutoff)),
        ])
        if not aged:
            return True
        group = self.env.ref('beast_proc_core.group_role_buyer',
                             raise_if_not_found=False)
        self.env['beast.task'].sudo().create({
            'name': _('Quarterly open-PO aging review (%d aged control(s))')
                    % len(aged),
            'model_name': 'beast.po.control',
            'res_id': aged[0].id,
            'role_group_id': group and group.id or False,
            'description': _('Open PO controls older than the aging '
                             'horizon: %s')
                           % ', '.join(aged.mapped('reference')),
        })
        return True
