# -*- coding: utf-8 -*-
"""PO Readiness, Issuance & Acknowledgement — flow 9.13 (ZPO01).

CLIENT DECISION D9 — THE defining rule of this module: the PO has **NO
approval cycle**. Every approval is completed at PR level (the PR's DoA
'awarded' stage was the final authority step); confirming the Odoo
purchase order requires ONLY:

* the readiness checklist (this model),
* the signed-contract gate (``beast.contract.index.check_po_gate`` — the
  caller raises CTR-001), and
* membership of the Procurement PO Issuer role (procurement-only
  invariant: only Procurement can transmit/commit).

The legacy per-PO approval requirement (``purchase_approvals_flow``) is
DECOMMISSIONED behind the feature flag ``beast_po.disable_legacy_approval``
(default OFF per D9/R-003) — see ``purchase_order_ext.py`` for the merged
confirm guard and the transition-period shim.

SUB-TRANSACTION NESTED IN THE PR ENGINE WORKFLOW
------------------------------------------------
Like ``beast.award`` / ``beast.contract.index``, the PO control is a
sub-transaction of the governing PR: its own lifecycle (draft → ready →
po_created → issued → acknowledged → closed / cancelled) is a plain
selection managed by the explicit, AUDITED actions of this model (PO-*
events); the workflow ENGINE remains the sole state mutator of the PR
itself.

SPLIT AWARDS → ONE PO PER VENDOR: one control per ``beast.award.line``
(the line carries the vendor and the awarded value the PO must align to).
"""
import json
import logging
import uuid
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.addons.beast_proc_core.models.beast_error_code import BeastProcError

_logger = logging.getLogger(__name__)

CONTROL_STATES = [
    ('draft', 'Draft'),
    ('ready', 'Ready'),
    ('po_created', 'PO Created'),
    ('issued', 'Issued'),
    ('acknowledged', 'Acknowledged'),
    ('closed', 'Closed'),
    ('cancelled', 'Cancelled'),
]

#: Committed spend counts once the PO leaves procurement (decision locked
#: 2026-07-23): a generated-but-unissued PO can still be edited or scrapped,
#: so it commits nothing yet. ONE definition — the contract ceiling and the
#: home dashboard previously disagreed on exactly this boundary.
COMMITTED_STATES = ('issued', 'acknowledged', 'closed')
#: "Open PO" for live KPIs — an actual PO outstanding with a vendor.
OPEN_PO_STATES = ('issued', 'acknowledged')
#: Aging (quarterly straggler report) watches anything not finished —
#: deliberately broader than OPEN_PO_STATES so stuck pre-issue controls
#: surface too.
AGING_OPEN_DOMAIN = [('state', 'not in', ('closed', 'cancelled'))]
#: Aging horizon config key (kept under the historical beast_delivery
#: namespace — it is business-configured there).
PARAM_AGING_DAYS = 'beast_delivery.aging_days'

ITEM_STATES = [
    ('pending', 'Pending'),
    ('pass', 'Pass'),
    ('fail', 'Fail'),
]

#: Readiness checklist (flow 9.13 step 1 blocking validations) — each code
#: is one row; ALL must pass before the PO draft may be generated.
READINESS_CODES = [
    ('AWARD', 'Award approved'),
    ('GATE', 'Signed-contract gate (CTR)'),
    ('BUDGET', 'Budget reservation active'),
    ('VENDOR', 'Active qualified vendor'),
    ('DIMENSIONS', 'Financial dimensions complete'),
    ('PRICE', 'PO amount aligns award'),
    ('DATES', 'Need date valid'),
    ('TAX', 'Vendor tax id present'),
    ('CAPEX', 'Capex asset details complete'),
    ('NO_BLOCKERS', 'No blocking tasks'),
]


class BeastPoControl(models.Model):
    _name = 'beast.po.control'
    _description = 'BEAST PROC PO Readiness & Issuance Control'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(readonly=True, copy=False, index=True,
                            help="Assigned from the POC/ sequence at creation.")
    award_id = fields.Many2one(
        'beast.award', string='Award', ondelete='restrict',
        index=True, tracking=True,
        help="The approved award this PO executes (flow 9.13 entry "
             "criteria: award approved + contract gate passed). R3.2: a "
             "framework call-off control carries calloff_id INSTEAD — "
             "the anchor constraint enforces exactly one.")
    pr_id = fields.Many2one(
        related='award_id.pr_id', store=True, readonly=True,
        string='Purchase Request')
    award_line_id = fields.Many2one(
        'beast.award.line', string='Award Line', ondelete='restrict',
        index=True, domain="[('award_id', '=', award_id)]",
        help="One control per award line: split awards produce one PO per "
             "vendor. The line's amount is the alignment baseline for "
             "amendment tolerance (flow 9.15).")
    vendor_profile_id = fields.Many2one(
        related='award_line_id.vendor_profile_id', store=True, readonly=True,
        string='Vendor')
    purchase_order_id = fields.Many2one(
        'purchase.order', string='Purchase Order', readonly=True, copy=False,
        help="The generated Odoo PO — created by Create PO, never retyped "
             "(references the frozen PR/award/contract).")
    state = fields.Selection(
        CONTROL_STATES, default='draft', required=True, index=True,
        tracking=True, copy=False,
        help="Control-record lifecycle — managed exclusively by the audited "
             "PO-* actions of this model (sub-transaction; see class "
             "docstring). The PR state remains the engine's alone.")
    readiness_check_ids = fields.One2many(
        'beast.po.readiness.item', 'control_id', string='Readiness Checklist')
    currency_id = fields.Many2one(
        related='award_id.currency_id', store=True, readonly=True)
    po_amount_total = fields.Monetary(
        related='purchase_order_id.amount_total', readonly=True,
        currency_field='currency_id', string='PO Amount')

    # --- ack decision + open balances + completion (merge plan 5.3) ---
    ack_decision = fields.Selection([
        ('accept', 'Accepted'),
        ('clarify', 'Clarification Requested'),
        ('reject', 'Rejected'),
    ], readonly=True, copy=False, tracking=True,
        help="The vendor's acknowledgement DECISION (merge plan 5.3) — "
             "clarify/reject keep the PO at Issued and open a buyer "
             "worklist task.")
    ack_note = fields.Text(
        readonly=True, copy=False,
        help="The vendor's clarification question / rejection reason.")
    mobilization_date = fields.Date(
        readonly=True, copy=False, tracking=True,
        help="The vendor's committed mobilization/start date, recorded "
             "at acceptance.")
    open_qty_balance = fields.Float(
        readonly=True, copy=False,
        help="PERSISTED open quantity (ordered - accepted over certified "
             "receipts) — refreshed at every receipt certification.")
    open_value_balance = fields.Monetary(
        readonly=True, copy=False, currency_field='currency_id',
        help="PERSISTED open value: the PO amount minus the accepted "
             "share of certified receipts.")
    completion_confirmed_by_id = fields.Many2one(
        'res.users', readonly=True, copy=False,
        string='Completion Confirmed By',
        help="The BUSINESS OWNER's completion confirmation — required "
             "before the PO control closes (merge plan 5.3).")
    completion_confirmed_at = fields.Datetime(readonly=True, copy=False)

    # --- acknowledgement (flow 9.13 step 6) ---
    ack_token = fields.Char(
        readonly=True, copy=False, index=True,
        default=lambda self: uuid.uuid4().hex,
        help="Portal deep-link token for issuance notifications.")
    acknowledged_at = fields.Datetime(readonly=True, copy=False)
    acknowledged_by_ref = fields.Char(
        readonly=True, copy=False, string='Acknowledged By',
        help="Portal identity of the acknowledging vendor "
             "(PORTAL_CONTRACT §1 attribution).")
    portal_user_id = fields.Many2one(
        'res.users', string='Portal User', compute='_compute_portal_user',
        store=True,
        help="Resolved from the identity chain profile → portal.vendor → "
             "vendor_user_id (falling back to the partner's user). Stored: "
             "the vendor-scoped record rule keys on it.")
    cancel_reason = fields.Text(readonly=True, copy=False)
    company_id = fields.Many2one(
        related='pr_id.company_id', store=True, readonly=True)
    # S4 (TOTAL_AGREED §11.2): the buyer's saved, audited PO presentation
    po_line_presentation = fields.Selection([
        ('detailed', 'Detailed awarded items'),
        ('consolidated', 'Consolidated by spend domain'),
    ], default='detailed', required=True, tracking=True,
        help="How the frozen awarded package renders on the PO: one line "
             "per payable awarded sub-item, or one line per compatible "
             "spend-domain signature (exact sums — presentation never "
             "changes awarded quantities or prices; the detailed "
             "breakdown stays attached as the immutable schedule).")
    presentation_preview_html = fields.Html(
        compute='_compute_presentation_preview', sanitize=False,
        string='PO Line Presentation Preview')
    awarded_schedule_line_ids = fields.Many2many(
        'beast.cost.line', compute='_compute_awarded_schedule',
        string='Awarded Schedule',
        help="The winning vendor's frozen cost-sheet lines — the "
             "immutable awarded breakdown attached to the PO whichever "
             "presentation the buyer chooses.")

    def write(self, vals):
        if 'po_line_presentation' in vals:
            for rec in self:
                if rec.po_line_presentation != vals['po_line_presentation']:
                    rec.beast_audit(
                        'PO-PRESENTATION',
                        old_value=rec.po_line_presentation,
                        new_value=vals['po_line_presentation'],
                        reason=_('PO line presentation set to "%s" by %s '
                                 '(§11.2 — presentation only; awarded '
                                 'quantities and prices never change).')
                        % (vals['po_line_presentation'],
                           self.env.user.name))
        return super().write(vals)

    # ------------------------------------------------------------------
    # Shared spend / aging definitions (Track C3+C4) — the contract
    # ceiling, home dashboard and delivery aging report all consume THESE
    # instead of re-deriving their own state filters.
    # ------------------------------------------------------------------
    def committed_value(self):
        """The one committed-amount reading of a control: the live PO total
        once a PO exists, else the awarded line amount."""
        self.ensure_one()
        return self.po_amount_total or self.award_line_id.amount or 0.0

    @api.model
    def committed_spend(self, extra_domain=None):
        """Total committed spend (COMMITTED_STATES) over an optional extra
        domain — e.g. ``[('pr_id', '=', pr.id)]`` for a contract ceiling."""
        domain = [('state', 'in', COMMITTED_STATES)] + (extra_domain or [])
        return sum(control.committed_value()
                   for control in self.search(domain))

    @api.model
    def aging_cutoff(self):
        """Aging horizon (config ``beast_delivery.aging_days``, default 90):
        controls created before this datetime count as aged."""
        days = int(self.env['ir.config_parameter'].sudo().get_param(
            PARAM_AGING_DAYS, '90'))
        return fields.Datetime.now() - timedelta(days=days)

    # ------------------------------------------------------------------
    # ORM / computes
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('reference'):
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'beast.po.control') or '/'
        return super().create(vals_list)

    @api.depends('vendor_profile_id',
                 'vendor_profile_id.portal_vendor_id',
                 'vendor_profile_id.portal_vendor_id.vendor_user_id',
                 'vendor_profile_id.partner_id.user_ids')
    def _compute_portal_user(self):
        for rec in self:
            profile = rec.vendor_profile_id
            rec.portal_user_id = (
                profile.portal_vendor_id.vendor_user_id
                or profile.partner_id.user_ids[:1])

    def _portal_identity(self):
        """Audit attribution per PORTAL_CONTRACT §1: the portal.vendor
        reference when it exists, else the partner display name."""
        self.ensure_one()
        portal_vendor = self.vendor_profile_id.portal_vendor_id
        if portal_vendor:
            return 'portal.vendor,%s' % portal_vendor.id
        return self.vendor_profile_id.partner_id.display_name or ''

    # ------------------------------------------------------------------
    # Guards
    # ------------------------------------------------------------------
    def _assert_state(self, expected, what):
        for rec in self:
            if rec.state not in expected:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('%s requires state %s (current state: %s).')
                           % (what, ' / '.join(expected), rec.state),
                    required_action=_('Follow the PO lifecycle: run '
                                      'readiness → create PO → issue → '
                                      'acknowledge → close.'),
                    reference=rec.reference)

    def _assert_issuer(self, what):
        """Procurement-only invariant (flow 9.13 step 5): only the
        Procurement PO Issuer role can transmit/commit."""
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_po_issuer',
                param_key='po.issue'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('only Procurement issues purchase orders — %s '
                         'requires the Procurement PO Issuer role.') % what,
                required_action=_('Route the action to the Procurement PO '
                                  'Issuer.'),
                owner=_('Procurement PO Issuer'),
                reference=self.reference if len(self) == 1 else None)

    # ------------------------------------------------------------------
    # Step 1 — readiness checklist (each check one auditable row)
    # ------------------------------------------------------------------
    def _readiness_results(self):
        """Evaluate every readiness check. Returns
        ``[(code, name, ok, note)]`` — pure evaluation, no side effects
        beyond the CTR-GATE-CHECK audit the contract gate itself logs.
        Anchor-specific rows (AWARD/GATE/VENDOR/PRICE/NO_BLOCKERS) come
        from overridable builders so the R3.2 call-off anchor swaps its
        own judgement in without touching the PR-based rows."""
        self.ensure_one()
        pr = self.pr_id
        results = []
        results.append(self._row_anchor_approved())
        results.append(self._row_contract_gate())

        # BUDGET — a CLEARED (or already CONSUMED by a sibling package's
        # PO — rule 5: one reservation per line, several POs per PR)
        # reservation must exist for the PR
        reservation = self.env['beast.budget.reservation'].sudo().search([
            ('model_name', '=', pr._name),
            ('res_id', '=', pr.id),
            ('state', 'in', ('cleared', 'consumed')),
        ], limit=1)
        results.append((
            'BUDGET', dict(READINESS_CODES)['BUDGET'], bool(reservation),
            reservation and _('Reservation %s (%s, %s %.2f).')
            % (reservation.reference, reservation.state,
               reservation.currency_id.name, reservation.amount)
            or _('No cleared budget reservation exists for PR %s.')
            % pr.reference))

        results.append(self._row_vendor())

        # DIMENSIONS — LIVE re-resolution through the canonical schema
        # (corrective handoff §3.4: the snapshot-only check silently
        # passed un-snapshotted lines and never re-resolved). The frozen
        # snapshot stays the historical evidence; readiness re-validates
        # against the CURRENT configuration for every line — signature
        # completeness (effective GL) included.
        missing = []
        if 'beast.fd.rule' in self.env:
            Rule = self.env['beast.fd.rule']
            for line in pr.line_ids:
                gl = (line.effective_line_gl()
                      if hasattr(line, 'effective_line_gl')
                      else line.gl_account_id)
                # no effective GL → the TREE BASELINE schema governs
                # (same semantics as assert_signature; the budget stage
                # is where a missing GL blocks — BUD-001, per line)
                # NO context filter (production canon: resolve_line
                # never context-filters — registry scoping is display-side)
                schema = Rule.resolve_schema(
                    company=pr.company_id, gl_account=gl or None)
                values = (line.effective_level_values()
                          if hasattr(line, 'effective_level_values')
                          else {})
                for spec in Rule.schema_missing(schema, values):
                    missing.append(
                        _('%s: mandatory dimension "%s" is not set')
                        % (line.display_name, spec['label']))
                for conflict in Rule.schema_conflicts(schema, values):
                    label = (conflict['spec'] or {}).get(
                        'label', _('Level %d') % conflict['level'])
                    missing.append(
                        _('%s: "%s" value conflicts with GL %s (%s)')
                        % (line.display_name, label,
                           gl.code if gl else _('(tree)'),
                           conflict['why']))
        else:
            # resolver unavailable — fall back to the snapshot check
            for line in pr.line_ids:
                if not line.dimension_rules_snapshot:
                    continue
                try:
                    resolved = json.loads(line.dimension_rules_snapshot)
                except ValueError:
                    missing.append(_('%s: unreadable dimension snapshot')
                                   % line.display_name)
                    continue
                for level, spec in resolved.items():
                    if not isinstance(spec, dict) \
                            or not spec.get('mandatory'):
                        continue
                    field = spec.get('field') or \
                        'analytic_account_ids_level_%s' % level
                    if field in line._fields and not line[field]:
                        missing.append(
                            _('%s: mandatory dimension "%s" (level %s) is '
                              'no longer set')
                            % (line.display_name,
                               spec.get('label') or field, level))
        results.append((
            'DIMENSIONS', dict(READINESS_CODES)['DIMENSIONS'], not missing,
            missing and '; '.join(missing)
            or _('Every PR line re-validates against the CURRENT '
                 'dimension configuration (effective GL + schema).')))

        results.append(self._row_price_alignment())

        # DATES — the PR need date exists and is not in the past
        today = fields.Date.context_today(self)
        need = getattr(pr, 'need_date', False)
        results.append((
            'DATES', dict(READINESS_CODES)['DATES'],
            bool(need and need >= today),
            need and (_('Need date %s.') % need)
            or _('The PR carries no need date.')))

        # TAX — the vendor carries a tax id
        vendor = self.vendor_profile_id.partner_id
        results.append((
            'TAX', dict(READINESS_CODES)['TAX'],
            bool((vendor.vat or '').strip()),
            (vendor.vat and _('Vendor tax id %s.') % vendor.vat)
            or _('Vendor %s carries no tax id.') % vendor.name))

        # CAPEX — asset-account lines carry their capex sub-form
        capex_missing = []
        for line in pr.line_ids:
            if 'is_capex' in line._fields and line.is_capex \
                    and not ((line.asset_class or '').strip()
                             and line.asset_useful_life_months > 0):
                capex_missing.append(line.display_name)
        results.append((
            'CAPEX', dict(READINESS_CODES)['CAPEX'], not capex_missing,
            capex_missing
            and _('Capex details incomplete on: %s.')
            % ', '.join(capex_missing)
            or _('No capex line, or every capex line is complete.')))

        results.append(self._row_no_blockers())
        return results

    # ---- anchor-specific readiness builders (overridable — R3.2) ------
    def _anchor_task_pairs(self):
        """(model, id) pairs whose open evidence-mandated tasks block
        issuance — the PR plus the anchor transaction(s)."""
        self.ensure_one()
        pr = self.pr_id
        pairs = [(pr._name, pr.id)]
        if self.award_id:
            pairs.append(('beast.award', self.award_id.id))
            committee = self.award_id.evaluation_id.sudo().committee_id
            if committee:
                pairs.append((committee._name, committee.id))
        return pairs

    def _row_anchor_approved(self):
        # AWARD — the award must be DoA-approved (entry criteria)
        award_ok = self.award_id.state == 'approved'
        return ('AWARD', dict(READINESS_CODES)['AWARD'], award_ok,
                _('Award %s is %s.') % (self.award_id.reference,
                                        self.award_id.state))

    def _confirm_contract_gate(self):
        """The signed-contract-before-PO judgement (CTR-001), shared by
        the readiness GATE row and the confirm-time re-check. The
        call-off anchor overrides: the framework agreement IS the
        signed contract."""
        self.ensure_one()
        return self.env['beast.contract.index'].check_po_gate(self.pr_id)

    def _row_contract_gate(self):
        # GATE — signed-contract-before-PO (protected invariant, CTR-001
        # raised by the caller at confirm; here it is a checklist row)
        ok, reason = self._confirm_contract_gate()
        return ('GATE', dict(READINESS_CODES)['GATE'], ok, reason)

    def _row_vendor(self):
        # VENDOR — still qualified AND unrestricted (QUO-001 gate)
        profile = self.award_line_id.vendor_profile_id
        if not profile:
            return ('VENDOR', dict(READINESS_CODES)['VENDOR'], False,
                    _('The control has no award line / vendor.'))
        try:
            profile.assert_invitable(reference=self.reference)
            return ('VENDOR', dict(READINESS_CODES)['VENDOR'], True,
                    _('Vendor %s is qualified and unrestricted.')
                    % profile.partner_id.display_name)
        except BeastProcError as exc:
            return ('VENDOR', dict(READINESS_CODES)['VENDOR'], False,
                    str(exc))

    def _po_alignment_baseline(self):
        """The value the generated PO must align to (award line amount;
        the call-off anchor overrides with the contracted commitment)."""
        self.ensure_one()
        return self.award_line_id.amount or 0.0

    def _row_price_alignment(self):
        # PRICE — the PO amount aligns with the anchor value (tolerance %)
        tolerance = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_po.price_tolerance_pct', '0'))
        awarded = self._po_alignment_baseline()
        po_amount = self.po_amount_total or 0.0
        if not self.purchase_order_id or not awarded:
            return ('PRICE', dict(READINESS_CODES)['PRICE'], True,
                    _('No PO/award value to align yet — checked again at '
                      'confirmation.'))
        drift = abs(po_amount - awarded) / awarded * 100.0
        return ('PRICE', dict(READINESS_CODES)['PRICE'],
                drift <= tolerance + 1e-9,
                _('PO %s vs award %s (drift %.2f%%, tolerance %.2f%%).')
                % (po_amount, awarded, drift, tolerance))

    def _row_no_blockers(self):
        # NO_BLOCKERS — no open blocking (evidence-mandated) task on the
        # PR or the anchor (merge plan 4.6: the conditions tracker gates
        # contract/PO — undischarged committee/DoA conditions block
        # issuance)
        pr = self.pr_id
        domain = [('status', 'in', ('open', 'in_progress', 'overdue')),
                  ('evidence_required', '=', True)]
        pair_domain = []
        for model_name, res_id in self._anchor_task_pairs():
            clause = ['&', ('model_name', '=', model_name),
                      ('res_id', '=', res_id)]
            pair_domain = (['|'] + pair_domain + clause) if pair_domain \
                else clause
        blockers = self.env['beast.task'].sudo().search(
            domain + pair_domain)
        return ('NO_BLOCKERS', dict(READINESS_CODES)['NO_BLOCKERS'],
                not blockers,
                blockers and _('Open blocking task(s): %s.')
                % ', '.join(blockers.mapped('name'))
                or _('No open blocking tasks for PR %s.') % pr.reference)

    def action_run_readiness(self):
        """Run (or re-run) the readiness checklist. All rows pass →
        state ready. Audited PO-READINESS with the pass/fail summary."""
        Item = self.env['beast.po.readiness.item']
        for rec in self:
            rec._assert_state(('draft', 'ready'),
                              _('Running the readiness checklist'))
            rec.readiness_check_ids.unlink()
            results = rec._readiness_results()
            for sequence, (code, name, ok, note) in enumerate(results,
                                                              start=10):
                Item.create({
                    'control_id': rec.id,
                    'code': code,
                    'name': name,
                    'sequence': sequence,
                    'state': 'pass' if ok else 'fail',
                    'note': note or False,
                })
            all_pass = all(ok for _c, _n, ok, _note in results)
            summary = '; '.join('%s=%s' % (code, 'PASS' if ok else 'FAIL')
                                for code, _n, ok, _note in results)
            rec.write({'state': 'ready' if all_pass else 'draft'})
            rec.beast_audit(
                'PO-READINESS',
                new_value='ready' if all_pass else 'not-ready',
                reason=_('Readiness checklist run: %s.') % summary)
        return True

    # ------------------------------------------------------------------
    # Step 2 — generate the Odoo PO draft (no retyping; frozen references)
    # ------------------------------------------------------------------
    def _resolve_department(self):
        """``purchase_approvals_flow`` makes ``department_id`` REQUIRED on
        every purchase order — resolve it from the PR org context
        (hr.department name_search on ``org_unit_ref``), falling back to
        the first department with a chatter note."""
        self.ensure_one()
        Department = self.env['hr.department'].sudo()
        pr = self.pr_id
        if pr.org_unit_ref:
            found = Department.name_search(pr.org_unit_ref, limit=1)
            if found:
                return Department.browse(found[0][0]), False
        fallback = Department.search([], limit=1, order='id')
        return fallback, True

    def _po_service_product(self):
        """DEVIATION NOTE (documented): the assignment asks for product-less
        PO lines, but ``purchase.order.line.product_id`` is REQUIRED in
        Odoo 14 — a seeded generic service item carries the description-only
        lines instead (name/description come from the PR line)."""
        return self.env.ref('beast_proc_po.product_beast_po_item')

    def _resolve_po_taxes(self):
        """The VAT tax(es) to stamp on generated PO lines (policy §4.3.2).

        Config-first: ``beast_po.vat_tax_ids`` holds the comma-separated
        account.tax id(s) of the deployment's VAT tax (the real KSA tax lives
        in the localization, not in code). Empty/unset => no explicit tax
        (the product/company default applies — none in a bare DB). Only
        existing purchase-type taxes are honoured, so a stale id is ignored
        rather than crashing PO generation."""
        raw = self.env['ir.config_parameter'].sudo().get_param(
            'beast_po.vat_tax_ids', '')
        ids = [int(x) for x in raw.replace(' ', '').split(',') if x.strip()]
        if not ids:
            return self.env['account.tax']
        return self.env['account.tax'].sudo().browse(ids).exists().filtered(
            lambda t: t.type_tax_use in ('purchase', 'none'))

    def _wht_reference(self):
        """The withholding tax reference for the PO note (informational).
        WHT is withheld at payment (invoice stage — BEAST is read-only there,
        R-010), so it is NOT netted into the PO's committed value; the PO
        records which WHT applies. Config: ``beast_po.wht_tax_id``."""
        raw = self.env['ir.config_parameter'].sudo().get_param(
            'beast_po.wht_tax_id', '')
        if not (raw or '').strip().isdigit():
            return self.env['account.tax']
        return self.env['account.tax'].sudo().browse(
            int(raw)).exists()

    def _po_vendor_profile(self):
        """The vendor the PO binds — from the anchor (award line; the
        R3.2 call-off anchor overrides with the framework vendor)."""
        self.ensure_one()
        return self.award_line_id.vendor_profile_id

    # ------------------------------------------------------------------
    # S4 — awarded-content PO generation (TOTAL_AGREED §11 / P0.6):
    # competitive PO content comes from the FROZEN AWARDED PACKAGE —
    # the proportional allocation of award value across PR estimates
    # is RETIRED.
    # ------------------------------------------------------------------
    def _awarded_subitems(self):
        """The frozen awarded package: the winning invitation's PAYABLE
        cost-sheet sub-items — explicitly priced, tied to a sealed RFP
        parent or vendor-defined. A SPLIT award line scoped to specific
        sealed parents (§11.6) generates ONLY from sub-items under those
        parents. Included-elsewhere / excluded lines stay evidence on
        the schedule, never charged; blank blocked at submission."""
        self.ensure_one()
        invitation = self.award_line_id.invitation_id
        if not invitation or 'cost_line_ids' not in invitation._fields:
            return self.env['beast.cost.line']
        subitems = invitation.cost_line_ids.filtered(
            lambda l: l.pricing_status == 'priced'
            and (l.parent_line_id or l.vendor_defined))
        scope = getattr(self.award_line_id, 'awarded_parent_line_ids',
                        None)
        if scope:
            subitems = subitems.filtered(
                lambda l: l.parent_line_id in scope)
        return subitems

    @api.model
    def _pol_dims_from_pr_line(self, pr_line, vals):
        """FINANCIAL-IDENTITY WRITE-THROUGH (Spec §5.5 / corrective
        handoff §3.5): copy analytic levels 1..10 AND the EFFECTIVE GL
        from the PR line to the PO line — the existing PO→JE propagation
        carries the levels into the journal entries (R-001, untouched);
        the approved GL reconciles at accounting preparation."""
        POLine = self.env['purchase.order.line']
        if pr_line is None:
            return vals
        for level in range(1, 11):
            field = 'analytic_account_ids_level_%d' % level
            if (field in POLine._fields
                    and field in pr_line._fields and pr_line[field]):
                vals[field] = pr_line[field].id
        if 'beast_gl_account_id' in POLine._fields:
            gl = (pr_line.effective_line_gl()
                  if hasattr(pr_line, 'effective_line_gl')
                  else getattr(pr_line, 'gl_account_id', False))
            if gl:
                vals['beast_gl_account_id'] = gl.id
        return vals

    @api.model
    def _pol_signature_key(self, pool, pr_line):
        """The consolidation-compatibility key (§11.6): L1 spend domain
        + EFFECTIVE GL + effective dimension values — consolidation can
        never cross GL or required-dimension signatures (corrective
        handoff §3.5: a line whose GL is implied by its item/domain
        carries that identity into the key, never a false blank)."""
        domain_id = pool and pool.ancestor_and_self_ids()[-1] or False
        gl = False
        if pr_line is not None:
            if hasattr(pr_line, 'effective_line_gl'):
                gl = pr_line.effective_line_gl().id or False
            elif 'gl_account_id' in pr_line._fields:
                gl = pr_line.gl_account_id.id or False
        dims = tuple(
            (pr_line[f].id if (pr_line is not None
                               and f in pr_line._fields and pr_line[f])
             else False)
            for f in ('analytic_account_ids_level_%d' % level
                      for level in range(1, 11)))
        return (domain_id, gl, dims)

    def _sub_pool(self, sub):
        parent = sub.parent_line_id
        pr_line = parent.pr_line_id if parent else None
        return ((pr_line and pr_line.spend_pool_id)
                or (parent and parent.spend_pool_id)
                or (sub.classification_id
                    and sub.classification_id.spend_pool_id)
                or self.env['beast.spend.pool'])

    def _po_lines_detailed(self, subitems, product, po_taxes,
                           date_planned):
        """§11.2 detailed: one PO line per payable awarded sub-item —
        frozen description, quantity and price; pool fallback product
        (a pending vendor-defined item keeps its catalogue-request
        reference and never delays the PO); full lineage."""
        line_vals = []
        for sub in subitems.sorted(
                key=lambda l: (l.parent_line_id.sequence
                               if l.parent_line_id else 9999, l.id)):
            parent = sub.parent_line_id
            pr_line = parent.pr_line_id if parent else None
            pool = self._sub_pool(sub)
            line_product = (pool and pool.effective_fallback_product()
                            ) or product
            qty = (sub.qty_needed or 0.0) * (sub.duration_days or 0.0)
            if qty <= 0:
                qty = 1.0
            suffix = ''
            if parent:
                suffix = _(' [RFP: %s]') % parent.name
            elif sub.vendor_defined:
                suffix = _(' [vendor-defined%s]') % (
                    sub.catalogue_request_id
                    and _(' — catalogue request %s')
                    % sub.catalogue_request_id.display_name or '')
            vals = {
                'product_id': line_product.id,
                'name': (sub.name or line_product.display_name) + suffix,
                'product_qty': qty,
                'product_uom': (pr_line and pr_line.uom_id.id)
                or line_product.uom_po_id.id,
                'price_unit': (sub.overall_cost or 0.0) / qty,
                'date_planned': date_planned or fields.Datetime.now(),
                'beast_pr_line_id': pr_line and pr_line.id or False,
                'beast_rfp_parent_line_id': parent and parent.id or False,
                'beast_cost_line_id': sub.id,
            }
            if po_taxes:
                vals['taxes_id'] = [(6, 0, po_taxes.ids)]
            self._pol_dims_from_pr_line(pr_line, vals)
            line_vals.append((0, 0, vals))
        return line_vals

    def _po_lines_consolidated(self, subitems, product, po_taxes,
                               date_planned):
        """§11.2 consolidated: one PO line per COMPATIBLE spend-domain
        signature (never across GL / dimension signatures) — the exact
        sum of the included payable sub-items, qty 1, domain heading;
        the detailed breakdown stays the immutable schedule."""
        groups = {}
        for sub in subitems:
            parent = sub.parent_line_id
            pr_line = parent.pr_line_id if parent else None
            pool = self._sub_pool(sub)
            key = self._pol_signature_key(pool or False, pr_line)
            groups.setdefault(key, {
                'pool': pool, 'pr_line': pr_line,
                'subs': self.env['beast.cost.line']})
            groups[key]['subs'] |= sub
        line_vals = []
        for key in sorted(groups, key=lambda k: (k[0] or 0, k[1] or 0)):
            group = groups[key]
            pool, pr_line, subs = (group['pool'], group['pr_line'],
                                   group['subs'])
            domain_pool = pool and self.env['beast.spend.pool'].browse(
                pool.ancestor_and_self_ids()[-1]) or pool
            line_product = (pool and pool.effective_fallback_product()
                            ) or product
            scope = '; '.join(subs.mapped('name'))
            if len(scope) > 300:
                scope = scope[:297] + '...'
            vals = {
                'product_id': line_product.id,
                'name': _('%s — consolidated awarded scope '
                          '(%d item(s)): %s')
                % (domain_pool and domain_pool.display_name
                   or _('Unclassified'), len(subs), scope),
                'product_qty': 1.0,
                'product_uom': line_product.uom_po_id.id,
                'price_unit': sum(subs.mapped('overall_cost')),
                'date_planned': date_planned or fields.Datetime.now(),
                'beast_pr_line_id': pr_line and pr_line.id or False,
            }
            if po_taxes:
                vals['taxes_id'] = [(6, 0, po_taxes.ids)]
            self._pol_dims_from_pr_line(pr_line, vals)
            line_vals.append((0, 0, vals))
        return line_vals

    def _po_lines_from_pr(self, product, po_taxes, date_planned):
        """§11.3 fallback when NO awarded sub-items exist: the sealed
        requirement lines at their frozen content. A single-line package
        prices at the ACTUAL awarded amount; multi-line packages emit
        the frozen estimates UNSCALED (the retired proportional factor
        is never applied) — the PRICE alignment control surfaces any
        award drift honestly."""
        pr = self.pr_id
        award_amount = self.award_line_id.amount or 0.0
        lines = pr.line_ids
        line_vals = []
        for line in lines:
            # R1.7: the line's classification supplies the technical
            # product — its L1 domain's hidden fallback (R1.1);
            # unclassified/legacy lines keep the seeded generic item.
            line_product = (
                line.spend_pool_id
                and line.spend_pool_id.effective_fallback_product()
            ) or product
            qty = line.quantity or 1.0
            price = line.price_estimate or 0.0
            if award_amount and len(lines) == 1:
                price = award_amount / qty
            vals = {
                'product_id': line_product.id,
                'name': line.name or line.description
                        or line_product.display_name,
                'product_qty': line.quantity,
                'product_uom': line.uom_id.id
                or line_product.uom_po_id.id,
                'price_unit': price,
                'date_planned': date_planned or fields.Datetime.now(),
                'beast_pr_line_id': line.id,
            }
            if po_taxes:
                vals['taxes_id'] = [(6, 0, po_taxes.ids)]
            self._pol_dims_from_pr_line(line, vals)
            line_vals.append((0, 0, vals))
        return line_vals

    def _po_order_line_vals(self, product, po_taxes, date_planned):
        """purchase.order.line commands from the FROZEN AWARDED CONTENT
        (S4 / P0.6): the winning vendor's payable sub-items — detailed
        or consolidated per the buyer's saved presentation — never
        proportionally scaled requester estimates."""
        self.ensure_one()
        subitems = self._awarded_subitems()
        if subitems:
            if self.po_line_presentation == 'consolidated':
                return self._po_lines_consolidated(
                    subitems, product, po_taxes, date_planned)
            return self._po_lines_detailed(
                subitems, product, po_taxes, date_planned)
        return self._po_lines_from_pr(product, po_taxes, date_planned)

    def _compute_awarded_schedule(self):
        """The immutable awarded breakdown (§11.2/11.5): every frozen
        cost-sheet line of the winning invitation — payable AND
        evidence-only (included elsewhere / excluded) — attached to the
        control whichever presentation the buyer picks."""
        for rec in self:
            invitation = rec.award_line_id.invitation_id
            rec.awarded_schedule_line_ids = (
                invitation.cost_line_ids
                if invitation and 'cost_line_ids' in invitation._fields
                else False)

    def _compute_presentation_preview(self):
        """§11.4 buyer preview: what each presentation produces — line
        counts, payable value, non-payable evidence — BEFORE Create
        PO."""
        from odoo.tools import html_escape as esc
        for rec in self:
            if not rec.award_line_id:
                rec.presentation_preview_html = False
                continue
            subitems = rec._awarded_subitems()
            invitation = rec.award_line_id.invitation_id
            non_payable = (invitation.cost_line_ids.filtered(
                lambda l: l.pricing_status in ('included_elsewhere',
                                               'excluded'))
                if invitation and 'cost_line_ids' in invitation._fields
                else [])
            currency = rec.currency_id.name or ''
            if subitems:
                payable = sum(subitems.mapped('overall_cost'))
                groups = set()
                for sub in subitems:
                    parent = sub.parent_line_id
                    pr_line = parent.pr_line_id if parent else None
                    groups.add(rec._pol_signature_key(
                        rec._sub_pool(sub) or False, pr_line))
                detailed_n, consolidated_n = len(subitems), len(groups)
                source = _('frozen awarded package')
            else:
                payable = (rec.award_line_id.amount
                           if len(rec.pr_id.line_ids) == 1
                           and rec.award_line_id.amount
                           else sum(rec.pr_id.line_ids.mapped(
                               lambda l: (l.price_estimate or 0.0)
                               * (l.quantity or 1.0))))
                detailed_n = consolidated_n = len(rec.pr_id.line_ids)
                source = _('sealed requirement lines (no vendor '
                           'sub-items)')
            mark_d = '●' if rec.po_line_presentation == 'detailed' else '○'
            mark_c = ('●' if rec.po_line_presentation == 'consolidated'
                      else '○')
            rec.presentation_preview_html = (
                '<div style="padding:8px 10px;background:#f8f9fa;'
                'border:1px solid #e5e7eb;border-radius:4px;">'
                '<b>%s</b><br/>%s %s — %s<br/>%s %s — %s<br/>'
                '<span class="text-muted">%s</span></div>'
                % (esc(_('PO line presentation — payable %s %s from '
                         'the %s') % (currency,
                                      '{:,.2f}'.format(payable), source)),
                   mark_d,
                   esc(_('Detailed awarded items')),
                   esc(_('%d payable line(s) will appear on the PO.')
                       % detailed_n),
                   mark_c,
                   esc(_('Consolidated by spend domain')),
                   esc(_('%d spend-domain line(s); the frozen %d-line '
                         'awarded schedule remains attached.')
                       % (consolidated_n, detailed_n)),
                   esc(_('%d non-payable schedule line(s) retained as '
                         'evidence (included elsewhere / excluded) — '
                         'never charged.') % len(non_payable))))

    def action_create_po(self):
        """Generate the Odoo purchase order from the frozen PR/award
        content — NO approval anything (D9: all approvals completed at PR
        level). Consumes the budget reservation. Audited PO-CREATED."""
        Error = self.env['beast.error.code']
        for rec in self:
            if rec.state != 'ready':
                failing = rec.readiness_check_ids.filtered(
                    lambda i: i.state != 'pass')
                Error.raise_error(
                    'APR-001',
                    reason=_('the PO draft can only be generated from a '
                             'READY control (current state: %s)%s.')
                           % (rec.state,
                              failing and _(' — failing readiness item(s): '
                                            '%s')
                              % ', '.join('%s (%s)' % (i.code,
                                                       i.note or _('failed'))
                                          for i in failing) or ''),
                    required_action=_('Run the readiness checklist and '
                                      'resolve every failing item.'),
                    reference=rec.reference)
            pr = rec.pr_id
            profile = rec._po_vendor_profile()
            department, fell_back = rec._resolve_department()
            if not department:
                Error.raise_error(
                    'DEPT-001',
                    reason=_('no hr.department exists to satisfy the '
                             'legacy department requirement on purchase '
                             'orders (purchase_approvals_flow).'),
                    required_action=_('Create/assign the department for '
                                      'org unit "%s".') % (pr.org_unit_ref
                                                           or '-'),
                    owner=_('System Administrator'),
                    reference=rec.reference)
            currency = pr.currency_id or self.env.ref(
                'base.SAR', raise_if_not_found=False) \
                or self.env.company.currency_id
            product = rec._po_service_product()
            # VAT on the PO (policy §4.3.2 — the PO must show totals inclusive
            # AND exclusive of VAT). Config-first: the real KSA VAT tax lives in
            # the deployment (localization), referenced by config, never
            # hardcoded. Empty config => the product/company default applies
            # (none in a bare test DB, so the totals stay untaxed).
            po_taxes = rec._resolve_po_taxes()
            date_planned = False
            if pr.need_date:
                date_planned = fields.Datetime.to_datetime(pr.need_date)
            line_vals = rec._po_order_line_vals(
                product, po_taxes, date_planned)

            po = self.env['purchase.order'].create({
                'partner_id': profile.partner_id.id,
                'department_id': department.id,
                'currency_id': currency.id,
                'origin': pr.reference,
                'order_line': line_vals,
                'beast_po_control_id': rec.id,
                # policy §4.3.2: PO content must carry payment terms — from the
                # vendor's configured supplier payment term.
                'payment_term_id':
                    profile.partner_id.property_supplier_payment_term_id.id
                    or False,
            })
            wht = rec._wht_reference()
            if wht:
                note = _('Withholding tax applicable at payment settlement: '
                         '%s — withheld at the invoice stage, NOT included in '
                         'the PO committed total.') % wht.name
                po.write({'notes': ('%s\n%s' % (po.notes or '', note)).strip()})
            if fell_back:
                rec.message_post(body=_(
                    'No hr.department matched the PR org unit "%s" — the '
                    'legacy-required department defaulted to "%s". Verify '
                    'before issuing.') % (pr.org_unit_ref or '-',
                                          department.display_name))
            rec.write({'purchase_order_id': po.id, 'state': 'po_created'})
            rec.beast_audit(
                'PO-CREATED', new_value=po.name,
                reason=_('PO %s generated from the frozen awarded content '
                         '(origin %s, vendor %s, %s line(s), presentation '
                         '"%s" chosen by %s, alignment baseline %s). NO PO '
                         'approval cycle — all approvals completed at PR '
                         'level (D9).')
                       % (po.name, pr.reference,
                          profile.partner_id.display_name,
                          len(line_vals), rec.po_line_presentation,
                          self.env.user.name,
                          rec._po_alignment_baseline()))

            # Budget: EVERY cleared reservation is consumed by the PO
            # (rule 5 — one reservation per line)
            reservations = self.env['beast.budget.reservation'].sudo(
            ).search([
                ('model_name', '=', pr._name),
                ('res_id', '=', pr.id),
                ('state', '=', 'cleared'),
            ])
            for reservation in reservations:
                reservation.action_consume()
        return True

    # ------------------------------------------------------------------
    # Step 5 — issue (Procurement only; the merged confirm guard runs)
    # ------------------------------------------------------------------
    def action_issue(self):
        """Confirm the Odoo PO through the MERGED GUARD
        (``purchase_order_ext.button_confirm``) and mark the control
        issued. Procurement PO Issuer only — enforced HERE and again
        inside the guard (defense in depth)."""
        self._assert_issuer(_('Issuing a purchase order'))
        for rec in self:
            rec._assert_state(('po_created',), _('Issuing'))
            if not rec.purchase_order_id:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the control has no generated purchase '
                             'order.'),
                    required_action=_('Create the PO first.'),
                    reference=rec.reference)
            if rec.purchase_order_id.state in ('draft', 'sent'):
                rec.purchase_order_id.button_confirm()
            rec.write({'state': 'issued'})
            self.env['beast.notification.rule'].sudo().fire(
                'PO-ISSUED', rec.pr_id,
                body=_('PO %s issued to the vendor.')
                % (rec.purchase_order_id.name or rec.reference))
            rec.beast_audit(
                'PO-ISSUED', new_value=rec.purchase_order_id.name,
                reason=_('PO %s issued to vendor %s by Procurement (%s). '
                         'The vendor cannot be authorized to start before '
                         'this issuance.')
                       % (rec.purchase_order_id.name,
                          rec.vendor_profile_id.partner_id.display_name,
                          self.env.user.name))
        return True

    # ------------------------------------------------------------------
    # Step 6 — vendor acknowledgement (portal controller entry point)
    # ------------------------------------------------------------------
    def action_acknowledge(self, portal_identity=None):
        for rec in self:
            if rec.state == 'acknowledged':
                continue  # idempotent
            if rec.state != 'issued':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('this purchase order cannot be acknowledged '
                             '(state: %s) — only ISSUED purchase orders '
                             'can be acknowledged.') % rec.state,
                    required_action=_('Wait for Procurement to issue the '
                                      'PO.'),
                    owner=_('Vendor'),
                    reference=rec.reference)
            identity = portal_identity or rec._portal_identity()
            rec.write({
                'state': 'acknowledged',
                'acknowledged_at': fields.Datetime.now(),
                'acknowledged_by_ref': identity,
            })
            self.env['beast.notification.rule'].sudo().fire(
                'PO-ACK', rec.pr_id,
                body=_('Vendor acknowledged PO %s.')
                % (rec.purchase_order_id.name or rec.reference))
            rec.beast_audit(
                'PO-ACK', new_value='acknowledged',
                portal_identity=identity,
                reason=_('Vendor acknowledged receipt of PO %s.')
                       % (rec.purchase_order_id.name or rec.reference))
        return True

    def action_ack_accept(self, portal_identity=None,
                          mobilization_date=None):
        """Merge plan 5.3: the vendor ACCEPTS — records the decision and
        the committed mobilization date, then acknowledges."""
        for rec in self:
            rec.write({'ack_decision': 'accept',
                       'mobilization_date': mobilization_date or False})
        return self.action_acknowledge(portal_identity=portal_identity)

    def _ack_exception(self, decision, note, portal_identity=None):
        self.ensure_one()
        if rec_state := (self.state != 'issued' and self.state):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('the acknowledgement decision applies to ISSUED '
                         'purchase orders (state: %s).') % rec_state,
                required_action=_('Wait for Procurement to issue the '
                                  'PO.'),
                owner=_('Vendor'), reference=self.reference)
        if not (note or '').strip():
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('a %s decision carries a mandatory note.')
                       % decision,
                required_action=_('State the question / rejection '
                                  'reason.'),
                owner=_('Vendor'), reference=self.reference)
        identity = portal_identity or self._portal_identity()
        self.write({'ack_decision': decision, 'ack_note': note})
        buyer = self.env.ref('beast_proc_core.group_role_buyer',
                             raise_if_not_found=False)
        Task = self.env['beast.task'].sudo()
        Task.create({
            'name': _('PO %s: vendor %s — %s')
                    % (self.reference,
                       dict(self._fields['ack_decision'].selection)
                       [decision], (note or '')[:80]),
            'model_name': self._name, 'res_id': self.id,
            'role_group_id': buyer and buyer.id or False,
            'sla_hours': 16,
            'deadline': Task.add_working_hours(fields.Datetime.now(), 16),
            'description': note,
        })
        self.beast_audit(
            'PO-ACK-%s' % decision.upper(), new_value=decision,
            portal_identity=identity,
            reason=_('Vendor %s decision on PO %s: %s')
                   % (decision, self.reference, note))
        self.env['beast.notification.rule'].sudo().fire(
            'PO-ACK-EXCEPTION', self.pr_id,
            body=_('Vendor %s on PO %s: %s')
            % (decision.upper(), self.reference, note))
        return True

    def action_ack_clarify(self, note=None, portal_identity=None):
        for rec in self:
            rec._ack_exception('clarify', note or rec.ack_note,
                               portal_identity=portal_identity)
        return True

    def action_ack_reject(self, note=None, portal_identity=None):
        for rec in self:
            rec._ack_exception('reject', note or rec.ack_note,
                               portal_identity=portal_identity)
        return True

    def _update_open_balances(self):
        """Merge plan 5.3: PERSIST the open qty/value balances from the
        certified receipts — called at every certification."""
        Receipt = self.env['beast.receipt'].sudo() \
            if 'beast.receipt' in self.env else None
        for rec in self:
            if Receipt is None:
                continue
            receipts = Receipt.search([
                ('po_control_id', '=', rec.id),
                ('certified_by_id', '!=', False)])
            lines = receipts.mapped('line_ids')
            ordered = {}
            accepted = {}
            for line in lines:
                key = line.po_line_ref or '?'
                ordered[key] = max(ordered.get(key, 0.0),
                                   line.qty_ordered or 0.0)
                accepted[key] = accepted.get(key, 0.0) \
                    + (line.qty_accepted or 0.0)
            total_ordered = sum(ordered.values())
            total_accepted = sum(accepted.values())
            open_qty = max(0.0, total_ordered - total_accepted)
            share = (total_accepted / total_ordered) \
                if total_ordered else 0.0
            rec.write({
                'open_qty_balance': open_qty,
                'open_value_balance': max(
                    0.0, (rec.po_amount_total or 0.0) * (1.0 - share)),
            })
        return True

    def action_confirm_completion(self):
        """Merge plan 5.3: the BUSINESS OWNER confirms completion —
        required before close."""
        for rec in self:
            requester = rec.pr_id.requester_id
            allowed = (self.env.user == requester
                       or self._beast_user_in_authority(
                           'beast_proc_core.group_role_business_approver',
                           param_key='po.confirm_completion'))
            if not allowed:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the completion confirmation belongs to the '
                             'business owner (requester %s or a Business '
                             'Approver).') % (requester.name or '-'),
                    required_action=_('Route the confirmation to the '
                                      'business owner.'),
                    owner=_('Business Owner'),
                    reference=rec.reference)
            rec.write({'completion_confirmed_by_id': self.env.uid,
                       'completion_confirmed_at': fields.Datetime.now()})
            rec.beast_audit(
                'PO-COMPLETION-CONFIRM',
                reason=_('Business-owner completion confirmed by %s.')
                       % self.env.user.name)
        return True

    # ------------------------------------------------------------------
    # Close / cancel
    # ------------------------------------------------------------------
    def action_close(self):
        for rec in self:
            rec._assert_state(('issued', 'acknowledged'), _('Closing'))
            if not rec.completion_confirmed_by_id                     and not self.env.context.get('beast_closure_close'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('the business owner has not confirmed '
                             'completion — the PO control cannot close.'),
                    required_action=_('The requester / a Business '
                                      'Approver runs "Confirm '
                                      'Completion" first.'),
                    owner=_('Business Owner'),
                    reference=rec.reference)
            rec.write({'state': 'closed'})
            rec.beast_audit(
                'PO-CLOSE', new_value='closed',
                reason=_('PO control %s closed (PO %s).')
                       % (rec.reference,
                          rec.purchase_order_id.name or '-'))
        return True

    def action_cancel(self, reason=None):
        for rec in self:
            text = (reason or rec.cancel_reason or '').strip()
            if not text:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a documented reason is mandatory for every '
                             'PO control cancellation.'),
                    required_action=_('Record the cancellation reason, '
                                      'then cancel.'),
                    reference=rec.reference)
            if rec.state == 'closed':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('a closed PO control cannot be cancelled.'),
                    required_action=_('Closed records are preserved '
                                      'as-is.'),
                    reference=rec.reference)
            old = rec.state
            rec.write({'state': 'cancelled', 'cancel_reason': text})
            rec.beast_audit(
                'PO-CANCEL', old_value=old, new_value='cancelled',
                reason=text)
        return True


class BeastPoReadinessItem(models.Model):
    _name = 'beast.po.readiness.item'
    _description = 'BEAST PROC PO Readiness Checklist Item'
    _order = 'control_id, sequence, id'

    control_id = fields.Many2one(
        'beast.po.control', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    code = fields.Char(required=True,
                       help="Checklist code (AWARD / GATE / BUDGET / VENDOR "
                            "/ DIMENSIONS / NO_BLOCKERS).")
    name = fields.Char(required=True)
    state = fields.Selection(ITEM_STATES, default='pending', required=True)
    note = fields.Text(
        help="Evaluation detail — for GATE this is the exact reason "
             "returned by beast.contract.index.check_po_gate.")
