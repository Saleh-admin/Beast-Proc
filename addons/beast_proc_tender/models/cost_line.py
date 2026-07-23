# -*- coding: utf-8 -*-
"""Cost lines — the single Sheet-2 cost structure (Track E1b).

One line model for the whole cost sheet (MDLBEAST Operational Cost Calculator):

    Overall Cost (SAR) = Qty Needed × Duration in Days × Item Cost per Day/Unit

Lines hang off the per-vendor ``beast.vendor.invitation`` and split by ``line_kind``:

* ``direct``       — the vendor's quoted lines, grouped by SPEND CLASSIFICATION
                     (from the operational addendum) → Total Quoted Cost;
* ``operational``  — procurement's indirect estimate (travel, accommodation, plant,
                     …), grouped by OPS CATEGORY against event-preset rate variables
                     → Total Operational Cost.

Total Quoted + Total Operational = **Anticipated True Cost**, which feeds the C1
Price Competitiveness criterion at ranking time (Track E2). The event-level rate
variables live on ``beast.ops.cost.catalog.line``.
"""
import hashlib
import json

from odoo import api, fields, models, _

#: tender states in which cost lines may still change (setup + bid window);
#: from submission close onward the C1 price basis is immutable.
COSTSHEET_MUTABLE_TENDER_STATES = (
    'draft', 'approved_release', 'released', 'clarification')

LINE_KINDS = [
    ('direct', 'Direct (Quoted)'),
    ('operational', 'Operational (Indirect)'),
]

#: Sheet-2 operational cost groupings.
OPS_CATEGORIES = [
    ('labor', 'Staff & Crew — Labor'),
    ('travel', 'Staff & Crew — Travel'),
    ('accommodation', 'Staff & Crew — Accommodations'),
    ('local_transport', 'Staff & Crew — Local Transport'),
    ('catering', 'Catering'),
    ('onsite', 'Onsite Operations'),
    ('plant', 'Plant / Heavy Equipment'),
    ('other', 'Other Costs'),
]


class BeastOpsCostCatalogLine(models.Model):
    _name = 'beast.ops.cost.catalog.line'
    _description = 'BEAST PROC Operational Cost Rate Variable'
    _order = 'ops_category, sequence, id'

    name = fields.Char(string='Item Detail', required=True)
    sequence = fields.Integer(default=10)
    event_id = fields.Many2one(
        'beast.event', string='Festival Event', index=True, ondelete='cascade',
        help="Festival these preset rates belong to. Empty = a policy-wide "
             "default rate (e.g. travel-policy rates).")
    ops_category = fields.Selection(OPS_CATEGORIES, required=True)
    unit_cost = fields.Monetary(
        string='Item Cost per Day / Unit (SAR)', currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.ref('base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    scope_notes = fields.Text()
    active = fields.Boolean(default=True)


class BeastCostLine(models.Model):
    _name = 'beast.cost.line'
    _description = 'BEAST PROC Cost Line'
    _order = 'invitation_id, line_kind, sequence, id'

    @api.model
    def _assert_costsheet_mutable(self, invitations):
        """Model-boundary freeze (hardening, external review 2026-07-23):
        cost lines ARE the C1 price basis, so once the tender leaves the
        bid window they are immutable for EVERYONE with write ACLs — not
        just for the gated vendor submission path. The one escape hatch is
        the governed correction context: config-first authority + a
        mandatory reason + a guardian-flagged audit per invitation."""
        if self.env.context.get('beast_costsheet_submit'):
            return  # the vendor path — _assert_costsheet_open already ran
        frozen = invitations.filtered(
            lambda i: i.tender_id.state
            not in COSTSHEET_MUTABLE_TENDER_STATES)
        if not frozen:
            return
        reason = (self.env.context.get(
            'beast_cost_line_override_reason') or '').strip()
        if reason and frozen[0]._beast_user_in_authority(
                'beast_proc_core.group_role_head_procurement',
                param_key='tender.costsheet_correction'):
            for inv in frozen:
                inv.sudo().beast_audit(
                    'COSTSHEET-OVERRIDE', guardian_flag=True,
                    reason=_('Frozen cost sheet modified under the governed '
                             'correction authority by %s: %s')
                           % (self.env.user.name, reason))
            return
        self.env['beast.error.code'].raise_error(
            'TND-001',
            reason=_('the cost sheet of %s is FROZEN — submissions are '
                     'closed and these lines are the C1 price basis.')
                   % ', '.join(frozen.mapped('display_name')),
            required_action=_('A correction requires the Head of '
                              'Procurement authority with a recorded '
                              'reason (beast_cost_line_override_reason).'),
            owner=_('Head of Procurement'),
            reference=frozen[0].tender_id.reference)

    @api.model_create_multi
    def create(self, vals_list):
        invitations = self.env['beast.vendor.invitation'].browse([
            vals['invitation_id'] for vals in vals_list
            if vals.get('invitation_id')])
        self._assert_costsheet_mutable(invitations.sudo())
        return super().create(vals_list)

    def write(self, vals):
        self._assert_costsheet_mutable(self.sudo().mapped('invitation_id'))
        return super().write(vals)

    def unlink(self):
        self._assert_costsheet_mutable(self.sudo().mapped('invitation_id'))
        return super().unlink()

    invitation_id = fields.Many2one(
        'beast.vendor.invitation', required=True, ondelete='cascade',
        index=True)
    tender_id = fields.Many2one(
        related='invitation_id.tender_id', store=True, index=True)
    sequence = fields.Integer(default=10)
    line_kind = fields.Selection(LINE_KINDS, required=True, default='direct')
    classification_id = fields.Many2one(
        'beast.addendum.classification', string='Spend Classification',
        help="Direct/quoted lines are grouped by the addendum's spend "
             "classification.")
    ops_category = fields.Selection(
        OPS_CATEGORIES, string='Operational Category',
        help="Operational/indirect lines are grouped by cost category.")
    catalogue_item_id = fields.Many2one(
        'beast.catalogue.item', string='Catalogue Item')
    name = fields.Char(string='Item Detail', required=True)
    qty_needed = fields.Float(string='Qty Needed', default=0.0)
    duration_days = fields.Float(
        string='Duration in Days', default=1.0,
        help="Enter 1 if not a per-day item (so the formula stays active).")
    unit_cost = fields.Monetary(
        string='Item Cost per Day / Unit', currency_field='currency_id')
    overall_cost = fields.Monetary(
        compute='_compute_overall_cost', store=True,
        currency_field='currency_id', string='Overall Cost',
        help="Qty × Duration × Unit Cost (the Sheet-2 formula).")
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.ref('base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    costing_notes = fields.Text()
    scope_notes = fields.Text()

    @api.depends('qty_needed', 'duration_days', 'unit_cost')
    def _compute_overall_cost(self):
        for rec in self:
            rec.overall_cost = (rec.qty_needed or 0.0) \
                * (rec.duration_days or 0.0) * (rec.unit_cost or 0.0)

    @api.onchange('catalogue_item_id')
    def _onchange_catalogue_item(self):
        if self.catalogue_item_id and not self.name:
            self.name = self.catalogue_item_id.name

    @api.onchange('ops_category')
    def _onchange_ops_category(self):
        """Pull the event/policy preset unit rate for the chosen ops item."""
        if self.line_kind == 'operational' and self.name and not self.unit_cost:
            event = self.invitation_id.tender_id.pr_id.event_id \
                if self.invitation_id else False
            rate = self.env['beast.ops.cost.catalog.line'].search([
                ('name', '=', self.name),
                ('ops_category', '=', self.ops_category),
                '|', ('event_id', '=', event.id if event else False),
                ('event_id', '=', False)], limit=1)
            if rate:
                self.unit_cost = rate.unit_cost


class BeastVendorInvitationCosts(models.Model):
    _inherit = 'beast.vendor.invitation'

    cost_line_ids = fields.One2many(
        'beast.cost.line', 'invitation_id', string='Cost Sheet')
    cost_currency_id = fields.Many2one(
        'res.currency', string='Cost Currency',
        default=lambda self: self.env.ref('base.SAR', raise_if_not_found=False)
        or self.env.company.currency_id)
    total_quoted_cost = fields.Monetary(
        compute='_compute_cost_totals', store=True,
        currency_field='cost_currency_id',
        help="Sum of the DIRECT/quoted cost lines (the vendor's quote).")
    total_operational_cost = fields.Monetary(
        compute='_compute_cost_totals', store=True,
        currency_field='cost_currency_id',
        help="Sum of the OPERATIONAL/indirect cost lines (procurement's "
             "estimate).")
    anticipated_true_cost = fields.Monetary(
        compute='_compute_cost_totals', store=True,
        currency_field='cost_currency_id',
        help="Total Quoted + Total Operational — feeds the C1 Price "
             "Competitiveness criterion at ranking (Track E2).")
    question_answers_json = fields.Text(
        readonly=True, copy=False,
        help="The vendor's answers to the operational-addendum questions "
             "(JSON keyed by question id), captured on cost-sheet submit.")
    cost_sheet_hash = fields.Char(
        readonly=True, copy=False, string='Cost-Sheet Fingerprint',
        help="SHA-256 of the cost-sheet content, stamped by the commercial "
             "opening ceremony — ranking consumes the ANTICIPATED TRUE COST "
             "only when the live content still matches this fingerprint "
             "(the cost-sheet equivalent of the sealed-envelope hash "
             "reconciliation).")

    def _cost_sheet_fingerprint(self):
        """Canonical SHA-256 over the cost-sheet content (answers + every
        line's pricing facts) — deterministic, order-independent input to
        the ceremony stamp / ranking reconciliation."""
        self.ensure_one()
        payload = json.dumps({
            'answers': self.question_answers_json or '',
            'lines': [{
                'kind': line.line_kind,
                'name': line.name or '',
                'classification': line.classification_id.id or 0,
                'qty': line.qty_needed,
                'duration': line.duration_days,
                'unit': line.unit_cost,
            } for line in self.cost_line_ids.sorted('id')],
        }, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(payload.encode('utf-8')).hexdigest()

    @api.depends('cost_line_ids.overall_cost', 'cost_line_ids.line_kind')
    def _compute_cost_totals(self):
        for rec in self:
            direct = sum(rec.cost_line_ids.filtered(
                lambda l: l.line_kind == 'direct').mapped('overall_cost'))
            operational = sum(rec.cost_line_ids.filtered(
                lambda l: l.line_kind == 'operational').mapped('overall_cost'))
            rec.total_quoted_cost = direct
            rec.total_operational_cost = operational
            rec.anticipated_true_cost = direct + operational

    def _assert_costsheet_open(self):
        """The cost sheet is bid content — it feeds the C1 price criterion —
        so it obeys the bid lifecycle (hardening, external review 2026-07-23):
        an acknowledged, undeclined invitation; the bid window open; the
        submission deadline not passed. Once the window closes the lines are
        immutable — evaluation reads a frozen price basis."""
        self.ensure_one()
        Error = self.env['beast.error.code']
        tender = self.tender_id
        if self.state in ('declined', 'cancelled'):
            Error.raise_error(
                'TND-001',
                reason=_('invitation %s is %s — a declined/cancelled vendor '
                         'has no cost sheet to submit.')
                       % (self.display_name, self.state),
                required_action=_('Contact the tender administrator.'),
                owner=_('Tender Administrator'),
                reference=tender.reference)
        if self.state != 'acknowledged':
            Error.raise_error(
                'TND-001',
                reason=_('the invitation must be ACKNOWLEDGED before bid '
                         'content is submitted (state: %s).') % self.state,
                required_action=_('Acknowledge the invitation first.'),
                owner=_('Vendor'), reference=tender.reference)
        if tender.state not in ('released', 'clarification'):
            Error.raise_error(
                'TND-001',
                reason=_('the bid window of tender %s is not open (state: '
                         '%s) — cost sheets are frozen outside the '
                         'submission window.') % (tender.reference,
                                                  tender.state),
                required_action=_('Bid content is immutable once '
                                  'submissions close.'),
                owner=_('Tender Administrator'),
                reference=tender.reference)
        deadline = tender.submission_deadline
        if deadline and fields.Datetime.now() > deadline:
            Error.raise_error(
                'TND-001',
                reason=_('the submission deadline (%s) has passed — the '
                         'cost sheet is frozen.') % deadline,
                required_action=_('Late changes require a formal addendum '
                                  'reopening the window.'),
                owner=_('Tender Administrator'),
                reference=tender.reference)

    def submit_cost_sheet(self, answers=None, cost_lines=None,
                          portal_identity=None):
        """Vendor submits the cost sheet (Track E3): store the question
        answers and (re)build the DIRECT/quoted cost lines from the payload.

        ``cost_lines`` is a list of dicts with keys ``classification_id``,
        ``name``, ``catalogue_item_id`` (optional), ``qty_needed``,
        ``duration_days``, ``unit_cost``. The operational (indirect) lines are
        procurement's, left untouched here.
        """
        self.ensure_one()
        self._assert_costsheet_open()
        Line = self.env['beast.cost.line'].sudo().with_context(
            beast_costsheet_submit=True)
        if answers is not None:
            self.sudo().write({'question_answers_json': json.dumps(
                answers, sort_keys=True, ensure_ascii=False)})
        if cost_lines is not None:
            self.cost_line_ids.filtered(
                lambda l: l.line_kind == 'direct').sudo().with_context(
                beast_costsheet_submit=True).unlink()
            for cl in cost_lines:
                Line.create({
                    'invitation_id': self.id,
                    'line_kind': 'direct',
                    'classification_id': cl.get('classification_id') or False,
                    'catalogue_item_id': cl.get('catalogue_item_id') or False,
                    'name': cl.get('name') or _('Line item'),
                    'qty_needed': cl.get('qty_needed') or 0.0,
                    'duration_days': cl.get('duration_days') or 1.0,
                    'unit_cost': cl.get('unit_cost') or 0.0,
                })
        self.invalidate_cache(
            ['total_quoted_cost', 'anticipated_true_cost'], self.ids)
        self.sudo().beast_audit(
            'BID-COSTSHEET', portal_identity=portal_identity,
            reason=_('Vendor cost sheet submitted: %s direct line(s), quoted '
                     'total %s %s.') % (len(cost_lines or []),
                                        self.total_quoted_cost,
                                        self.cost_currency_id.name or ''))
        return True
