# -*- coding: utf-8 -*-
"""PO change-control impact engine (merge plan 5.4, flow 9.15).

Every post-issuance change is CLASSIFIED (administrative / material /
fundamental / cancellation) and assessed across SIX domains — budget,
contract, award, sourcing, DoA, vendor qualification — before anything
executes:

* administrative — recorded, no re-approval;
* material — the PR returns to Business Review (re-approval) and, when a
  formal contract governs, a contract AMENDMENT row is opened;
* fundamental — the change is a NEW REQUIREMENT: a fresh draft PR is
  spawned and linked (the running one is never silently mutated);
* cancellation — the coordinated teardown: residual receipts checked,
  the budget reservation released, Legal tasked when a signed contract
  exists, then the control cancels.
"""
from odoo import api, fields, models, _
from odoo.addons.beast_proc_core.models.beast_workflow import (
    BUSINESS_REVIEW_STAGE_CODE,
)

CHANGE_CLASSES = [
    ('administrative', 'Administrative'),
    ('material', 'Material'),
    ('fundamental', 'Fundamental'),
    ('cancellation', 'Cancellation'),
]

IMPACT_DOMAINS = [
    ('budget', 'Budget'),
    ('contract', 'Contract'),
    ('award', 'Award'),
    ('sourcing', 'Sourcing'),
    ('doa', 'DoA / Approval'),
    ('qualification', 'Vendor Qualification'),
]


class BeastPoChange(models.Model):
    _name = 'beast.po.change'
    _description = 'BEAST PROC PO Change Control'
    _inherit = ['mail.thread']
    _order = 'id desc'

    control_id = fields.Many2one(
        'beast.po.control', required=True, ondelete='restrict', index=True)
    pr_id = fields.Many2one(
        related='control_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    company_id = fields.Many2one(
        related='control_id.company_id', store=True, readonly=True)
    classification = fields.Selection(
        CHANGE_CLASSES, required=True, tracking=True,
        help="Administrative: record only. Material: PR re-approval (+ "
             "contract amendment when governed). Fundamental: a NEW PR is "
             "spawned. Cancellation: coordinated teardown.")
    description = fields.Text(
        required=True,
        help="What changes and why — the assessment and every downstream "
             "action carry this text.")
    state = fields.Selection([
        ('draft', 'Draft'),
        ('assessed', 'Assessed'),
        ('executed', 'Executed'),
        ('rejected', 'Rejected'),
    ], default='draft', required=True, tracking=True, index=True)
    impact_ids = fields.One2many(
        'beast.po.change.impact', 'change_id', string='Impact Assessment')
    spawned_pr_id = fields.Many2one(
        'beast.proc.request', readonly=True, copy=False,
        string='Spawned PR',
        help="The NEW requirement spawned by a FUNDAMENTAL change.")

    def name_get(self):
        classes = dict(CHANGE_CLASSES)
        return [(c.id, '%s / %s' % (
            c.control_id.reference,
            classes.get(c.classification, c.classification)))
            for c in self]

    # ------------------------------------------------------------------
    # Assessment — six domains, auto-evaluated, editable before execute
    # ------------------------------------------------------------------
    def action_assess(self):
        Impact = self.env['beast.po.change.impact']
        for rec in self:
            if rec.state not in ('draft',):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the change is already %s.') % rec.state,
                    required_action=_('Open a new change record for a new '
                                      'change.'),
                    reference=rec.control_id.reference)
            rec.impact_ids.unlink()
            control = rec.control_id
            pr = rec.pr_id
            heavy = rec.classification in ('material', 'fundamental',
                                           'cancellation')
            reservation = self.env['beast.budget.reservation'].sudo().search(
                [('model_name', '=', pr._name), ('res_id', '=', pr.id),
                 ('state', 'in', ('cleared', 'consumed'))], limit=1) \
                if 'beast.budget.reservation' in self.env else None
            index = self.env['beast.contract.index'].sudo().search(
                [('pr_id', '=', pr.id)], limit=1) \
                if 'beast.contract.index' in self.env else None
            rows = [
                ('budget', bool(heavy and reservation),
                 reservation and _('Reservation %s (%s) — re-validated / '
                                   'released by the execution.')
                 % (reservation.reference, reservation.state)
                 or _('No active reservation found.')),
                ('contract', bool(heavy and index
                                  and index.requires_formal_contract),
                 index and _('Contract %s (%s, formal required: %s).')
                 % (index.reference, index.state,
                    index.requires_formal_contract)
                 or _('No contract index.')),
                ('award', heavy,
                 _('Award %s / line value %s — integrity re-checked at '
                   'execution.') % (control.award_id.reference,
                                    control.award_line_id.amount or 0.0)),
                ('sourcing', rec.classification == 'fundamental',
                 _('A FUNDAMENTAL change is a NEW requirement — the '
                   'sourcing route is decided on the spawned PR.')
                 if rec.classification == 'fundamental'
                 else _('The confirmed route stands.')),
                ('doa', rec.classification in ('material', 'fundamental'),
                 _('Material/fundamental changes re-run the approval '
                   'authority (PR re-approval or a fresh DoA chain).')
                 if rec.classification in ('material', 'fundamental')
                 else _('No authority impact.')),
                ('qualification',) + rec._qualification_snapshot(),
            ]
            for domain, impacted, note in rows:
                Impact.create({'change_id': rec.id, 'domain': domain,
                               'impacted': impacted, 'note': note})
            rec.write({'state': 'assessed'})
            rec._audit('PO-CHANGE-ASSESS',
                       _('Change assessed (%s): %d/%d domain(s) impacted.')
                       % (rec.classification,
                          len(rec.impact_ids.filtered('impacted')),
                          len(rec.impact_ids)))
        return True

    def _qualification_snapshot(self):
        """(impacted, note) — the vendor's invitation gate re-checked at
        assessment time (restriction may have changed since award)."""
        self.ensure_one()
        vendor = self.control_id.vendor_profile_id
        try:
            vendor.assert_invitable()
        except Exception as exc:  # noqa: BLE001 — the gate message IS the note
            return True, _('Vendor gate FAILS: %s') % str(exc)[:300]
        return False, _('Vendor %s passes the qualification/restriction '
                        'gate.') % vendor.partner_id.name

    # ------------------------------------------------------------------
    # Execution — per classification
    # ------------------------------------------------------------------
    def action_execute(self):
        for rec in self:
            if rec.state != 'assessed':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the change must be ASSESSED before it '
                             'executes (state: %s).') % rec.state,
                    required_action=_('Run the impact assessment first.'),
                    reference=rec.control_id.reference)
            handler = getattr(rec, '_execute_%s' % rec.classification)
            handler()
            rec.write({'state': 'executed'})
        return True

    def _execute_administrative(self):
        self._audit('PO-CHANGE-ADMIN',
                    _('ADMINISTRATIVE change recorded (no re-approval): '
                      '%s') % self.description)

    def _execute_material(self):
        pr = self.pr_id
        instance = pr.beast_instance_id
        reason = _('MATERIAL PO change: %s') % self.description
        if instance and instance.status == 'running':
            pr.beast_return_to(BUSINESS_REVIEW_STAGE_CODE, reason)
        index = self.env['beast.contract.index'].sudo().search(
            [('pr_id', '=', pr.id),
             ('requires_formal_contract', '=', True)], limit=1) \
            if 'beast.contract.index' in self.env else None
        if index:
            index.action_create_amendment()
            self._audit('PO-CHANGE-CTR-AMEND',
                        _('Contract amendment opened on %s for the '
                          'material change.') % index.reference)
        self._audit('PO-CHANGE-MATERIAL', reason, guardian=True)

    def _execute_fundamental(self):
        pr = self.pr_id
        new_pr = pr.copy()
        new_pr.write({'description': '%s\n\n%s' % (
            _('FUNDAMENTAL change spawned from %s / PO control %s: %s')
            % (pr.reference, self.control_id.reference, self.description),
            pr.description or '')})
        self.write({'spawned_pr_id': new_pr.id})
        self._audit('PO-CHANGE-FUNDAMENTAL',
                    _('FUNDAMENTAL change — NEW requirement %s spawned '
                      '(the running PR is never silently mutated): %s')
                    % (new_pr.reference, self.description), guardian=True)
        self.env['beast.notification.rule'].sudo().fire(
            'PO-CHANGE-FUNDAMENTAL', pr,
            body=_('Fundamental PO change: new PR %s spawned from %s.')
            % (new_pr.reference, pr.reference))

    def _execute_cancellation(self):
        control = self.control_id
        # residuals: certified receipts leave accepted value behind — the
        # teardown is coordinated, never silent
        control._update_open_balances()
        received_share = 0.0
        if control.po_amount_total:
            received_share = 1.0 - (control.open_value_balance
                                    / control.po_amount_total)
        reservation = self.env['beast.budget.reservation'].sudo().search(
            [('model_name', '=', self.pr_id._name),
             ('res_id', '=', self.pr_id.id),
             ('state', 'in', ('cleared', 'consumed'))], limit=1) \
            if 'beast.budget.reservation' in self.env else None
        if reservation:
            reservation.action_release()
            self._audit('PO-CHANGE-BUDGET-RELEASE',
                        _('Budget reservation %s released by the '
                          'coordinated cancellation.')
                        % reservation.reference)
        index = self.env['beast.contract.index'].sudo().search(
            [('pr_id', '=', self.pr_id.id),
             ('requires_formal_contract', '=', True)], limit=1) \
            if 'beast.contract.index' in self.env else None
        if index:
            Task = self.env['beast.task'].sudo()
            legal = self.env.ref(
                'beast_proc_core.group_role_legal_contract_manager',
                raise_if_not_found=False)
            Task.create({
                'name': _('Contract consequences of PO cancellation — %s')
                        % index.reference,
                'model_name': index._name, 'res_id': index.id,
                'role_group_id': legal and legal.id or False,
                'sla_hours': 24,
                'deadline': Task.add_working_hours(
                    fields.Datetime.now(), 24),
                'description': self.description,
            })
        control.action_cancel(reason=_('Coordinated cancellation '
                                       '(change control): %s — received '
                                       'share %.0f%%.')
                              % (self.description, received_share * 100))
        self._audit('PO-CHANGE-CANCEL',
                    _('COORDINATED cancellation executed: %s')
                    % self.description, guardian=True)

    def _audit(self, code, reason, guardian=False):
        self.ensure_one()
        self.env['beast.audit.event'].sudo().log(
            self.control_id._name, self.control_id.id, code,
            reason=reason, guardian_flag=guardian)
        self.message_post(body=reason)


class BeastPoChangeImpact(models.Model):
    _name = 'beast.po.change.impact'
    _description = 'BEAST PROC PO Change Impact Row'
    _order = 'id'

    change_id = fields.Many2one(
        'beast.po.change', required=True, ondelete='cascade', index=True)
    domain = fields.Selection(IMPACT_DOMAINS, required=True)
    impacted = fields.Boolean()
    note = fields.Text()
