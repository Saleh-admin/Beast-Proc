# -*- coding: utf-8 -*-
"""R5.2 — the internal estimation workspace (estimation spec §5).

One estimate per submitted addendum response. The derivation engine
proposes lines from CLEAR vendor facts through the driver mappings;
ambiguous facts become specialist decisions (manual lines) or targeted
clarifications — never guessed estimates. Every line carries its
requirement trace, quantity derivation, rate source and responsibility
(spec §4 six-way control). Finalization blocks while any cost-relevant
line has an unresolved clarification or a missing internal rate.
"""
import json

from odoo import api, fields, models, _

from odoo.addons.beast_proc_tender.models.addendum_typed import (
    OWNER_TEAMS,
)

from .estimation_driver import RESPONSIBILITIES  # noqa: F401 — §10.3

SECTION_STATUSES = [
    ('no_cost', 'No cost impact'),
    ('ready', 'Ready to estimate'),
    ('estimated', 'Estimated'),
    ('clarification', 'Clarification required'),
    ('missing_rate', 'Missing internal rate'),
    ('not_applicable', 'Not applicable'),
]

LINE_STATUSES = [
    ('proposed', 'Proposed'),
    ('confirmed', 'Confirmed'),
    ('clarification', 'Clarification required'),
    ('missing_rate', 'Missing internal rate'),
]


class BeastOperationalEstimate(models.Model):
    _name = 'beast.operational.estimate'
    _description = 'BEAST PROC Internal Operational Cost Estimate'
    _inherit = ['mail.thread']
    _order = 'id desc'

    response_id = fields.Many2one(
        'beast.addendum.response', required=True, ondelete='restrict',
        index=True)
    tender_id = fields.Many2one(
        related='response_id.tender_id', store=True, readonly=True)
    invitation_id = fields.Many2one(
        related='response_id.invitation_id', store=True, readonly=True)
    event_id = fields.Many2one(
        'beast.event', compute='_compute_event', store=True)
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.ref(
            'base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('finalized', 'Finalized'),
    ], default='draft', required=True, tracking=True, copy=False)
    section_ids = fields.One2many(
        'beast.estimate.section', 'estimate_id', string='Sections')
    line_ids = fields.One2many(
        'beast.estimate.line', 'estimate_id', string='Estimate Lines')
    total_estimate = fields.Monetary(
        compute='_compute_total', store=True,
        currency_field='currency_id')
    finalized_by_id = fields.Many2one('res.users', readonly=True,
                                      copy=False)
    finalized_at = fields.Datetime(readonly=True, copy=False)

    _sql_constraints = [
        ('one_per_response', 'unique (response_id)',
         'One internal estimate per addendum response.'),
    ]

    @api.depends('response_id.tender_id.pr_id.event_id')
    def _compute_event(self):
        for rec in self:
            rec.event_id = rec.response_id.tender_id.pr_id.event_id

    @api.depends('line_ids.amount', 'line_ids.status')
    def _compute_total(self):
        for rec in self:
            rec.total_estimate = sum(rec.line_ids.filtered(
                lambda l: l.status != 'clarification').mapped('amount'))

    # ------------------------------------------------------------------
    @api.model
    def get_or_create_for(self, response):
        existing = self.search(
            [('response_id', '=', response.id)], limit=1)
        return existing or self.create({'response_id': response.id})

    # ------------------------------------------------------------------
    # Derivation — clear facts propose lines; unsure facts clarify
    # ------------------------------------------------------------------
    def action_derive(self):
        """Run (or re-run) the driver mappings over the response.
        DERIVED lines refresh in place (proposed only — confirmed and
        manual lines are the specialists' and never touched)."""
        Driver = self.env['beast.estimation.driver']
        for rec in self:
            rec._assert_editable()
            rec.line_ids.filtered(
                lambda l: l.origin == 'derived'
                and l.status != 'confirmed').unlink()
            response = rec.response_id
            answers = response.answer_ids
            na_sections = response.section_status_ids.filtered(
                'not_applicable').mapped('section_id.code')
            for answer in answers:
                question = answer.question_id
                section_code = question.section_id.code
                if section_code in na_sections:
                    continue
                if question.answer_type == 'yes_no_unsure' \
                        and question.cost_relevant \
                        and (answer.value_text or '') == 'unsure':
                    rec._add_clarification(answer)
                    continue
                drivers = Driver.search(
                    [('section_code', '=', section_code),
                     ('active', '=', True)])
                for driver in drivers:
                    rec._apply_driver(driver, answer)
            rec._populate_requirement_anchors()
            rec._refresh_sections()
        return True

    def _populate_requirement_anchors(self):
        """§10.2 auto-population: the REQUESTED lines appear on the
        estimate as zero-cost anchors with full source lineage —
        catalogue lines carry the governed specification tag, free-text
        lines read PROVISIONAL. Derived from the tender's SEALED parents
        (the frozen requested scope), so vendor-created RFP sub-items
        never auto-become MDLBEAST operational costs."""
        self.ensure_one()
        self.line_ids.filtered(
            lambda l: l.origin == 'requirement').unlink()
        tender = self.response_id.invitation_id.tender_id
        for parent in tender.rfp_parent_line_ids:
            pr_line = parent.pr_line_id
            if pr_line.catalogue_item_id:
                lineage = _('catalogue item %s — governed '
                            'specification') % (
                    pr_line.catalogue_item_id.display_name)
            else:
                lineage = _('free text — PROVISIONAL requirement '
                            '(catalogue governance may run in '
                            'parallel)')
            self.env['beast.estimate.line'].create({
                'estimate_id': self.id,
                'section_code': 'requested_scope',
                'origin': 'requirement',
                'source_pr_line_id': pr_line.id,
                'requirement': parent.name,
                'qty_trace': _('%s; pool %s; qty %g %s') % (
                    lineage,
                    parent.spend_pool_id.display_name or _('(none)'),
                    parent.quantity or 0.0,
                    parent.uom_id.name or ''),
                'quantity': 0.0, 'rate': 0.0,
                'responsibility': 'not_required',
                'status': 'confirmed',
            })

    def _apply_driver(self, driver, answer):
        self.ensure_one()
        question = answer.question_id
        hint = (driver.question_hint or '').strip().lower()
        if question.answer_type == 'table':
            columns = question.column_ids.mapped('name')
            if not any(hint in c.lower() for c in columns):
                return
            for row_rec in answer.row_ids:
                row = row_rec.parsed()
                count_col = next(
                    (c for c in row if hint in c.lower()), None)
                count = driver._parse_number(
                    row.get(count_col)) if count_col else None
                if not count:
                    continue
                days, day_trace = driver._days_for(row, self.event_id)
                if days is None:
                    self._add_line(driver, answer, count, 1.0,
                                   'clarification',
                                   _('count %g; %s') % (count,
                                                        day_trace),
                                   row_rec, row=row)
                    continue
                self._add_line(driver, answer, count, days, None,
                               _('%g × %s') % (count, day_trace or
                                               _('1 (no day factor)')),
                               row_rec, row=row)
        elif question.answer_type == 'number':
            if hint not in (question.name or '').lower():
                return
            count = driver._parse_number(answer.value_text)
            if not count:
                return
            days, day_trace = driver._days_for(None, self.event_id)
            if days is None:
                self._add_line(driver, answer, count, 1.0,
                               'clarification',
                               _('count %g; %s') % (count, day_trace))
                return
            self._add_line(driver, answer, count, days, None,
                           _('%g × %s') % (count, day_trace
                                           or _('1 (no day factor)')))

    def _add_line(self, driver, answer, count, days, force_status,
                  qty_trace, row_rec=None, row=None):
        self.ensure_one()
        quantity = count * days
        # §10.3 responsibility-aware derivation (P2.2): row column →
        # section gate answer → the driver's configured default. An
        # UNRESOLVED responsibility is a clarification — it blocks
        # finalization, never guesses; supplier-provided/included lines
        # derive at ZERO internal cost (no double counting) but a rate
        # gap on them never blocks.
        responsibility = driver.resolve_responsibility(
            self.response_id, row=row)
        rate, rate_line = self.env['beast.event.pricelist'].rate_for(
            self.event_id, driver.resource_id,
            pricelist=self._frozen_pricelist())
        internal = responsibility in ('mdlbeast', 'subcontracted')
        status = force_status or (
            'clarification' if responsibility == 'unsure'
            else 'missing_rate' if rate is None and internal
            else 'proposed')
        self.env['beast.estimate.line'].create({
            'estimate_id': self.id,
            'section_code': driver.section_code,
            'resource_id': driver.resource_id.id,
            'origin': 'derived',
            'source_answer_id': answer.id,
            'source_row_id': row_rec.id if row_rec else False,
            'requirement': answer.question_id.name,
            'qty_trace': qty_trace + (
                responsibility == 'unsure'
                and _(' — responsibility UNRESOLVED') or ''),
            'quantity': quantity,
            'rate': rate or 0.0,
            'rate_line_id': rate_line.id or False,
            'responsibility': responsibility,
            'status': status,
        })

    def _add_clarification(self, answer):
        self.ensure_one()
        self.env['beast.estimate.line'].create({
            'estimate_id': self.id,
            'section_code': answer.question_id.section_id.code,
            'origin': 'derived',
            'source_answer_id': answer.id,
            'requirement': answer.question_id.name,
            'qty_trace': _("vendor answered 'unsure'"),
            'quantity': 0.0, 'rate': 0.0,
            'responsibility': 'unsure',
            'status': 'clarification',
        })

    def _refresh_sections(self):
        """One card per vendor-visible section (spec §5), plus the
        §10.2 'Requested Scope' card when requirement anchors exist."""
        self.ensure_one()
        Section = self.env['beast.estimate.section']
        self.section_ids.unlink()
        anchors = self.line_ids.filtered(
            lambda l: l.origin == 'requirement')
        if anchors:
            Section.create({
                'estimate_id': self.id,
                'section_code': 'requested_scope',
                'name': _('Requested Scope (PR lines)'),
                'owner_team': 'procurement',
                'status': 'no_cost',
            })
        response = self.response_id
        na_codes = response.section_status_ids.filtered(
            'not_applicable').mapped('section_id.code')
        for section in response.addendum_id.section_ids.filtered(
                'vendor_visible'):
            lines = self.line_ids.filtered(
                lambda l: l.section_code == section.code)
            if section.code in na_codes:
                status = 'not_applicable'
            elif any(l.status == 'clarification' for l in lines):
                status = 'clarification'
            elif any(l.status == 'missing_rate' for l in lines):
                status = 'missing_rate'
            elif lines and all(l.status == 'confirmed' for l in lines):
                status = 'estimated'
            elif lines:
                status = 'ready'
            else:
                status = 'no_cost'
            Section.create({
                'estimate_id': self.id,
                'section_code': section.code,
                'name': section.name,
                'owner_team': section.owner_team,
                'status': status,
            })

    # ------------------------------------------------------------------
    def _assert_editable(self):
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('estimate %s is finalized and frozen.')
                    % rec.display_name,
                    required_action=_('Corrections require the '
                                      'configured correction authority '
                                      'reopening the estimate.'),
                    owner=_('Procurement'),
                    reference=rec.display_name)

    def action_finalize(self):
        """Procurement freezes the complete estimate. Blocks while any
        cost-relevant requirement has an unresolved clarification or a
        missing internal rate (spec §5, acceptance #9)."""
        for rec in self:
            rec._assert_editable()
            # §10.3 / P2.2.3: unresolved responsibility blocks completion
            unresolved = rec.line_ids.filtered(
                lambda l: l.responsibility == 'unsure')
            if unresolved:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('%d line(s) carry UNRESOLVED responsibility '
                             '— who provides decides whether the cost is '
                             'internal at all: %s')
                    % (len(unresolved), '; '.join(
                        (u.requirement or u.resource_id.display_name
                         or '?') for u in unresolved[:8])),
                    required_action=_('Set each line to MDLBEAST-provided'
                                      ', supplier-provided, included, '
                                      'excluded or not applicable, then '
                                      'finalize.'),
                    owner=_('Estimating Teams'),
                    reference=rec.display_name)
            blockers = rec.line_ids.filtered(
                lambda l: l.status in ('clarification', 'missing_rate'))
            if blockers:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the estimate cannot be finalized — %d '
                             'blocker(s): %s')
                    % (len(blockers), '; '.join(
                        '%s (%s)' % (b.requirement or b.resource_id
                                     .display_name,
                                     dict(LINE_STATUSES)[b.status])
                        for b in blockers[:8])),
                    required_action=_('Resolve every clarification and '
                                      'missing rate first.'),
                    owner=_('Procurement'),
                    reference=rec.display_name)
            unconfirmed = rec.line_ids.filtered(
                lambda l: l.status == 'proposed')
            if unconfirmed:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('%d proposed line(s) await specialist '
                             'confirmation.') % len(unconfirmed),
                    required_action=_('Each estimating team confirms '
                                      'its proposed lines, then '
                                      'finalize.'),
                    owner=_('Estimating Teams'),
                    reference=rec.display_name)
            rec.write({'state': 'finalized',
                       'finalized_by_id': self.env.uid,
                       'finalized_at': fields.Datetime.now()})
            supplier_side = rec.line_ids.filtered(
                lambda l: l.responsibility in ('vendor_included',
                                               'vendor_separate'))
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'EST-FINALIZE',
                new_value='%.2f' % rec.total_estimate,
                reason=_('Internal operational estimate finalized: '
                         '%s %.2f over %d line(s) — every line traces '
                         'to its vendor requirement and rate source; '
                         '%d supplier-provided/included line(s) carry '
                         'ZERO internal cost (§10.3 — never '
                         'double-counted against the commercial '
                         'price).')
                % (rec.currency_id.name, rec.total_estimate,
                   len(rec.line_ids), len(supplier_side)))
        return True


class BeastEstimateSection(models.Model):
    _name = 'beast.estimate.section'
    _description = 'BEAST PROC Estimate Section Card'
    _order = 'id'

    estimate_id = fields.Many2one(
        'beast.operational.estimate', required=True, ondelete='cascade',
        index=True)
    section_code = fields.Char(required=True)
    name = fields.Char()
    owner_team = fields.Selection(OWNER_TEAMS)
    status = fields.Selection(SECTION_STATUSES, default='no_cost')


class BeastEstimateLine(models.Model):
    _name = 'beast.estimate.line'
    _description = 'BEAST PROC Internal Estimate Line'
    _order = 'section_code, id'

    estimate_id = fields.Many2one(
        'beast.operational.estimate', required=True, ondelete='cascade',
        index=True)
    section_code = fields.Char(required=True, index=True)
    resource_id = fields.Many2one(
        'beast.operational.resource', ondelete='restrict')
    origin = fields.Selection([
        ('derived', 'Derived from vendor facts'),
        ('manual', 'Specialist decision'),
        ('requirement', 'Requested line (PR)'),
    ], default='manual', required=True)
    source_pr_line_id = fields.Many2one(
        'beast.proc.request.line', ondelete='set null', copy=False,
        string='Source PR Line',
        help="§10.2 lineage: the requested line this anchor traces to.")
    source_answer_id = fields.Many2one(
        'beast.addendum.answer', ondelete='set null',
        help="The vendor requirement this line traces to.")
    source_row_id = fields.Many2one(
        'beast.addendum.answer.row', ondelete='set null')
    requirement = fields.Char(
        help="Human trace of the vendor requirement.")
    qty_trace = fields.Char(
        help="How the quantity derives (e.g. '70 × event window 34 "
             "days').")
    quantity = fields.Float(required=True, default=0.0)
    rate = fields.Monetary(
        currency_field='currency_id',
        help="Internal rate SNAPSHOT at derivation/confirmation.")
    rate_line_id = fields.Many2one(
        'beast.event.pricelist.line', ondelete='set null',
        string='Rate Source')
    currency_id = fields.Many2one(
        related='estimate_id.currency_id', store=True, readonly=True)
    amount = fields.Monetary(
        compute='_compute_amount', store=True,
        currency_field='currency_id')
    responsibility = fields.Selection(
        RESPONSIBILITIES, default='mdlbeast', required=True,
        help="Spec §4: one requirement is never charged both "
             "internally and in the vendor price without an explicit "
             "justified exception.")
    status = fields.Selection(
        LINE_STATUSES, default='proposed', required=True, index=True)
    assumption = fields.Text()
    confirmed_by_id = fields.Many2one('res.users', readonly=True,
                                      copy=False)
    confirmed_at = fields.Datetime(readonly=True, copy=False)

    @api.depends('quantity', 'rate', 'responsibility')
    def _compute_amount(self):
        for line in self:
            # only MDLBEAST-provided requirements create internal cost
            # (spec §4/§3.4: included/not-required/compliance = zero)
            if line.responsibility in ('mdlbeast', 'subcontracted'):
                line.amount = (line.quantity or 0.0) * (line.rate
                                                        or 0.0)
            else:
                line.amount = 0.0

    def action_confirm(self):
        for line in self:
            line.estimate_id._assert_editable()
            if line.status == 'missing_rate':
                rate, rate_line = self.env[
                    'beast.event.pricelist'].rate_for(
                    line.estimate_id.event_id, line.resource_id,
                    pricelist=line.estimate_id._frozen_pricelist())
                if rate is None:
                    self.env['beast.error.code'].raise_error(
                        'TND-001',
                        reason=_('no approved internal rate exists for '
                                 '%s — a missing rate blocks, it never '
                                 'prices at zero.')
                        % line.resource_id.display_name,
                        required_action=_('FP&A approves the rate on '
                                          'the Event Operational '
                                          'Pricelist first.'),
                        owner=_('FP&A'),
                        reference=line.estimate_id.display_name)
                line.write({'rate': rate,
                            'rate_line_id': rate_line.id})
            line.write({'status': 'confirmed',
                        'confirmed_by_id': self.env.uid,
                        'confirmed_at': fields.Datetime.now()})
        lines = self.mapped('estimate_id')
        for est in lines:
            est._refresh_sections()
        return True
