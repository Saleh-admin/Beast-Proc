# -*- coding: utf-8 -*-
"""R4.1 — the TYPED Operational-Addendum layer (estimation spec §6.1/6.2).

Sections → typed questions → repeatable-table columns, alongside the
existing flat question engine (schema_version 1). Vendors state FACTS in
typed inputs; answers later derive INTERNAL estimate lines (N1 ruling) —
nothing here is priced, so the envelope classes are administrative/
technical only. Published templates stay immutable through the same
guard the flat layer uses; New Version deep-copies the typed tree.
"""
from odoo import api, fields, models, _

ANSWER_TYPES = [
    ('yes_no_unsure', 'Yes / No / Unsure'),
    ('number', 'Number'),
    ('date', 'Date'),
    ('date_range', 'Date Range'),
    ('time', 'Time'),
    ('selection', 'Selection'),
    ('multi_selection', 'Multi-selection'),
    ('location', 'Location'),
    ('text', 'Text'),
    ('attachment', 'Attachment'),
    ('table', 'Repeatable Table'),
]

OWNER_TEAMS = [
    ('logistics', 'Logistics'),
    ('event_ops', 'Event Operations'),
    ('travel', 'Travel'),
    ('transport', 'Transport Operations'),
    ('catering', 'Catering'),
    ('site_ops', 'Site Operations'),
    ('risk_legal', 'Risk / Legal'),
    ('hse', 'HSE'),
    ('procurement', 'Procurement'),
]


class BeastOperationalAddendum(models.Model):
    _inherit = 'beast.operational.addendum'

    schema_version = fields.Integer(
        compute='_compute_schema_version', store=True,
        help="1 = the flat question engine (historic renderer); "
             "2 = the typed section layer. Historic published addenda "
             "and responses stay readable forever (spec §11).")
    section_ids = fields.One2many(
        'beast.addendum.section', 'addendum_id', string='Sections',
        copy=True)

    @api.depends('section_ids')
    def _compute_schema_version(self):
        for rec in self:
            rec.schema_version = 2 if rec.section_ids else 1

    @api.model
    def _publish_seed(self, xmlid):
        """Idempotent publish for seeded templates — <function> data
        calls outside noupdate run on EVERY upgrade, and re-publishing
        a published addendum must stay a no-op."""
        rec = self.env.ref(xmlid, raise_if_not_found=False)
        if rec and rec.state == 'draft':
            rec.action_publish()
        return True

    def write(self, vals):
        # the typed tree is published content too
        if 'section_ids' in vals:
            for rec in self:
                if rec.state != 'draft':
                    self.env['beast.error.code'].raise_error(
                        'TND-001',
                        reason=_('Operational addendum "%s" v%s is %s — '
                                 'published content is immutable.')
                        % (rec.name, rec.version, rec.state),
                        required_action=_('Create a new version and edit '
                                          'the draft copy.'),
                        owner=_('Tender Administrator'),
                        reference=rec.display_name)
        return super().write(vals)


class BeastAddendumSection(models.Model):
    _name = 'beast.addendum.section'
    _description = 'BEAST PROC Addendum Section (typed layer)'
    _inherit = ['beast.addendum.child.mixin']
    _order = 'sequence, id'

    addendum_id = fields.Many2one(
        'beast.operational.addendum', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    code = fields.Char(
        required=True,
        help="Stable section code (event_essentials, supplier_info, "
             "shipping_mdlbeast, ... additional_information) — the "
             "renderer, applicability and estimation routing key on it.")
    name = fields.Char(required=True)
    instructions = fields.Text(
        help="Vendor-facing guidance shown at the top of the section.")
    repeatable = fields.Boolean(
        help="The section collects one repeatable requirement row per "
             "answer set (e.g. one row per cargo requirement).")
    owner_team = fields.Selection(
        OWNER_TEAMS, default='procurement', required=True,
        help="The estimating team this section routes to after "
             "submission (spec §6.6).")
    allow_not_applicable = fields.Boolean(
        default=True,
        help="Vendors may declare the whole section not applicable.")
    vendor_visible = fields.Boolean(
        default=True,
        help="Unticked = an internal-only section (never rendered to "
             "the vendor).")
    question_typed_ids = fields.One2many(
        'beast.addendum.typed.question', 'section_id',
        string='Typed Questions', copy=True)

    _sql_constraints = [
        ('code_per_addendum_unique', 'unique (addendum_id, code)',
         'Section codes must be unique within an addendum.'),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        addenda = self.env['beast.operational.addendum'].browse(
            [v['addendum_id'] for v in vals_list if v.get('addendum_id')])
        self._assert_addendum_editable(addenda)
        return super().create(vals_list)

    def write(self, vals):
        self._assert_addendum_editable(self.mapped('addendum_id'))
        return super().write(vals)

    def unlink(self):
        self._assert_addendum_editable(self.mapped('addendum_id'))
        return super().unlink()


class BeastAddendumTypedQuestion(models.Model):
    _name = 'beast.addendum.typed.question'
    _description = 'BEAST PROC Addendum Typed Question'
    _inherit = ['beast.addendum.child.mixin']
    _order = 'sequence, id'

    section_id = fields.Many2one(
        'beast.addendum.section', required=True, ondelete='cascade',
        index=True)
    addendum_id = fields.Many2one(
        related='section_id.addendum_id', store=True, readonly=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(string='Prompt', required=True)
    help_text = fields.Char()
    example = fields.Char(
        help="A worked example shown under the input.")
    answer_type = fields.Selection(
        ANSWER_TYPES, default='text', required=True)
    selection_options = fields.Text(
        help="Allowed values for (multi-)selection questions — one per "
             "line.")
    required = fields.Boolean()
    envelope = fields.Selection([
        ('administrative', 'Administrative'),
        ('technical', 'Technical'),
    ], default='technical', required=True,
        help="The addendum captures FACTS — priced content lives only "
             "in the Commercial envelope elsewhere (N1), so only "
             "administrative/technical classes exist here.")
    cost_relevant = fields.Boolean(
        help="The answer feeds quantity derivation in the internal "
             "estimation workspace (R5). Compliance-only answers never "
             "silently create cost (acceptance #8).")
    clarify_on_unsure = fields.Boolean(
        help="'Unsure' answers raise a targeted vendor clarification "
             "instead of a guessed estimate (acceptance #5).")
    condition_question_id = fields.Many2one(
        'beast.addendum.typed.question',
        domain="[('section_id', '=', section_id), ('id', '!=', id)]",
        help="Show this question only when another question in the same "
             "section was answered with the trigger value.")
    condition_answer = fields.Char(
        help="The triggering answer value (e.g. 'yes').")
    column_ids = fields.One2many(
        'beast.addendum.table.column', 'question_id',
        string='Table Columns', copy=True)

    def get_selection_options(self):
        self.ensure_one()
        raw = (self.selection_options or '').replace(',', '\n')
        return [opt.strip() for opt in raw.split('\n') if opt.strip()]

    @api.model_create_multi
    def create(self, vals_list):
        sections = self.env['beast.addendum.section'].browse(
            [v['section_id'] for v in vals_list if v.get('section_id')])
        self._assert_addendum_editable(sections.mapped('addendum_id'))
        return super().create(vals_list)

    def write(self, vals):
        self._assert_addendum_editable(self.mapped('addendum_id'))
        return super().write(vals)

    def unlink(self):
        self._assert_addendum_editable(self.mapped('addendum_id'))
        return super().unlink()


class BeastAddendumTableColumn(models.Model):
    _name = 'beast.addendum.table.column'
    _description = 'BEAST PROC Addendum Table Column'
    _inherit = ['beast.addendum.child.mixin']
    _order = 'sequence, id'

    question_id = fields.Many2one(
        'beast.addendum.typed.question', required=True,
        ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    column_type = fields.Selection([
        ('text', 'Text'),
        ('number', 'Number'),
        ('date', 'Date'),
        ('boolean', 'Yes/No'),
        ('selection', 'Selection'),
    ], default='text', required=True)
    selection_options = fields.Text()
    required = fields.Boolean()

    @api.model_create_multi
    def create(self, vals_list):
        questions = self.env['beast.addendum.typed.question'].browse(
            [v['question_id'] for v in vals_list if v.get('question_id')])
        self._assert_addendum_editable(questions.mapped('addendum_id'))
        return super().create(vals_list)

    def write(self, vals):
        self._assert_addendum_editable(
            self.mapped('question_id.addendum_id'))
        return super().write(vals)

    def unlink(self):
        self._assert_addendum_editable(
            self.mapped('question_id.addendum_id'))
        return super().unlink()
