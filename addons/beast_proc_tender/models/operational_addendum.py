# -*- coding: utf-8 -*-
"""Operational Addendum — the cost-sheet-era RFP definition (Track E1).

The operational addendum is the reusable, versioned RFP definition that
replaces the response-template questionnaire as the thing a tender points at.
It mirrors ``beast.response.template`` discipline (append-only version chain,
Tender-Administrator publish, published content immutable) but its shape is the
MDLBEAST Category-Package Cheat Sheet:

* a set of qualitative **questions** the vendor answers (Point of Origin,
  Shipping & Customs, Insurance, H&S, Sustainability, … — NOT surveys);
* a **spend-classification structure** (each row → a ``beast.spend.pool`` node,
  reusing the master taxonomy) carrying the expected cost line items the vendor
  will price (Manager, Supervisor, Cleaner, Consumables, Bins, …).

The per-bid cost sheet, the operational-cost calculator and the category-package
document set are wired in later Track-E batches; this model is the config spine
they attach to.
"""
from odoo import api, fields, models, _

QUESTION_TYPES = [
    ('text', 'Text'),
    ('number', 'Number'),
    ('date', 'Date'),
    ('boolean', 'Yes / No'),
    ('selection', 'Selection'),
]

#: Questions are qualitative and non-price by design — the priced content lives
#: on the cost sheet, never in the question set (sealed-bid separation).
QUESTION_ENVELOPES = [
    ('technical', 'Technical Envelope'),
    ('administrative', 'Administrative Envelope'),
]

ADDENDUM_STATES = [
    ('draft', 'Draft'),
    ('published', 'Published'),
    ('archived', 'Archived'),
]


class BeastOperationalAddendum(models.Model):
    _name = 'beast.operational.addendum'
    _description = 'BEAST PROC Operational Addendum'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'name, version desc'

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(
        index=True, copy=False,
        help="Stable code for configuration soft-links (a spend pool / "
             "evaluation template can reference the addendum by this code).")
    version = fields.Integer(
        default=1, readonly=True, copy=False,
        help="Read-only version counter — bumped exclusively by "
             "'New Version', which copies the questions and classification "
             "structure onto a fresh draft (the published original is never "
             "edited).")
    state = fields.Selection(
        ADDENDUM_STATES, default='draft', required=True, tracking=True,
        copy=False)
    rfp_title = fields.Char(
        string='RFP Title / Scope',
        help="The RFP title / scope reference shown on the cheat sheet "
             "(e.g. 'Cleaning').")
    category_description = fields.Text(
        help="Category description incl. basic technical details "
             "(e.g. 'Cleaning for SoundStorm 2025 Site').")
    category_package_code = fields.Char(
        string='Category Package (Dept Code)',
        help="Department / category package code (e.g. 'I.2.4').")
    category_package_id = fields.Many2one(
        'beast.category.package', string='Category Package',
        help="The required-documents set for this RFP (Track E4). Resolvable "
             "by context/department; may also be picked directly.")
    question_ids = fields.One2many(
        'beast.operational.addendum.question', 'addendum_id',
        string='Questions', copy=True)
    classification_ids = fields.One2many(
        'beast.addendum.classification', 'addendum_id',
        string='Spend Classifications', copy=True)
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    notes = fields.Text()
    preview_text = fields.Text(
        compute='_compute_preview_text', string='Preview',
        help="Rendered summary of the vendor-facing cheat sheet "
             "(questions + spend classifications + expected line items).")

    def name_get(self):
        return [(rec.id, '%s (v%s)' % (rec.name, rec.version)) for rec in self]

    @api.model
    def resolve_by_code(self, code):
        """The latest PUBLISHED addendum with this code (config soft-link
        target). Empty recordset when the code is unset/unknown."""
        if not code:
            return self.browse()
        return self.search(
            [('code', '=', code), ('state', '=', 'published')],
            order='version desc, id desc', limit=1)

    @api.model
    def resolve_default(self):
        """The governed DEFAULT event addendum (TOTAL_AGREED §10): the
        content every event request falls back to when no specialized
        configuration resolves. Config-first code
        (``beast_tender.default_addendum_code``), shipped ``OA-STD``."""
        code = self.env['ir.config_parameter'].sudo().get_param(
            'beast_tender.default_addendum_code', 'OA-STD')
        return self.resolve_by_code(code)

    # ------------------------------------------------------------------
    # Immutability of published content
    # ------------------------------------------------------------------
    def write(self, vals):
        content_fields = {
            'name', 'question_ids', 'classification_ids', 'version',
            'rfp_title', 'category_description', 'category_package_code',
            'category_package_id'}
        for rec in self:
            if rec.state != 'draft' and content_fields & set(vals):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Operational addendum "%s" v%s is %s — published '
                             'content is immutable.')
                           % (rec.name, rec.version, rec.state),
                    required_action=_('Create a new version (the questions and '
                                      'classifications are copied onto a fresh '
                                      'draft) and publish it.'),
                    owner=_('Tender Administrator'),
                    reference=rec.display_name)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Lifecycle (Tender Administrator; mirrors the response-template flow)
    # ------------------------------------------------------------------
    def _assert_tender_admin(self, what):
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_tender_admin',
                param_key='operational_addendum.publish'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('%s requires the Tender Administrator role.') % what,
                required_action=_('Route the action to a Tender '
                                  'Administrator.'),
                owner=_('Tender Administrator'))

    def action_publish(self):
        self._assert_tender_admin(_('Publishing an operational addendum'))
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Only draft addenda can be published (current '
                             'state: %s).') % rec.state,
                    required_action=_('Open a draft version.'),
                    reference=rec.display_name)
            if not rec.classification_ids:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Operational addendum "%s" defines no spend '
                             'classifications — a publishable addendum needs '
                             'at least one.') % rec.name,
                    required_action=_('Add the spend classifications (each '
                                      'linked to a spend-pool node) before '
                                      'publishing.'),
                    owner=_('Tender Administrator'),
                    reference=rec.display_name)
            rec.write({'state': 'published'})
            rec.beast_audit(
                'OADD-PUBLISH', new_value='v%s' % rec.version,
                reason=_('Operational addendum "%s" v%s published '
                         '(%s question(s), %s classification(s)).')
                       % (rec.name, rec.version, len(rec.question_ids),
                          len(rec.classification_ids)))
        return True

    def action_archive_addendum(self):
        self._assert_tender_admin(_('Archiving an operational addendum'))
        for rec in self:
            rec.write({'state': 'archived'})
            rec.beast_audit('OADD-ARCHIVE', new_value='v%s' % rec.version)
        return True

    def action_new_version(self):
        """Bump the version: copy the addendum (questions + classifications)
        onto a fresh draft. The source record is never modified."""
        self.ensure_one()
        new = self.copy({
            'name': self.name,
            # code is copy=False (generic duplication must not steal a
            # soft-link), but a NEW VERSION must keep it — versioning by
            # code is how resolve_by_code picks the latest published
            'code': self.code,
            'version': self.version + 1,
            'state': 'draft',
        })
        new.beast_audit(
            'OADD-VERSION', old_value='v%s' % self.version,
            new_value='v%s' % new.version,
            reason=_('New operational-addendum version created from "%s" v%s.')
                   % (self.name, self.version))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Operational Addendum'),
            'res_model': self._name,
            'res_id': new.id,
            'view_mode': 'form',
        }

    def _compute_preview_text(self):
        type_labels = dict(QUESTION_TYPES)
        for rec in self:
            lines = [_('Operational Addendum: %s (v%s) — %s')
                     % (rec.name, rec.version, rec.state)]
            if rec.rfp_title:
                lines.append(_('RFP: %s') % rec.rfp_title)
            if rec.question_ids:
                lines.append('')
                lines.append(_('=== Questions ==='))
                for q in rec.question_ids.sorted('sequence'):
                    flag = _(' (mandatory)') if q.mandatory else ''
                    lines.append('- %s [%s]%s' % (
                        q.name, type_labels.get(q.question_type,
                                                q.question_type), flag))
            for cls in rec.classification_ids.sorted('sequence'):
                lines.append('')
                lines.append('=== %s ===' % (cls.name or (
                    cls.spend_pool_id.display_name or '?')))
                for ln in cls.line_ids.sorted('sequence'):
                    lines.append('- %s' % ln.name)
            rec.preview_text = '\n'.join(lines)


class _AddendumChildMixin(models.AbstractModel):
    """Shared draft-only editability guard for addendum child rows."""
    _name = 'beast.addendum.child.mixin'
    _description = 'BEAST PROC Addendum Child Editability Guard'

    def _addendum_of(self):
        raise NotImplementedError

    def _assert_addendum_editable(self, addenda):
        for addendum in addenda:
            if addendum.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Operational addendum "%s" v%s is %s — its '
                             'content is immutable.')
                           % (addendum.name, addendum.version, addendum.state),
                    required_action=_('Create a new addendum version and edit '
                                      'the draft copy.'),
                    owner=_('Tender Administrator'),
                    reference=addendum.display_name)


class BeastAddendumQuestion(models.Model):
    _name = 'beast.operational.addendum.question'
    _description = 'BEAST PROC Operational Addendum Question'
    _inherit = ['beast.addendum.child.mixin']
    _order = 'sequence, id'

    addendum_id = fields.Many2one(
        'beast.operational.addendum', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(string='Question', required=True)
    question_type = fields.Selection(
        QUESTION_TYPES, default='text', required=True)
    selection_options = fields.Text(
        help="Allowed values for selection questions — one per line "
             "(commas also accepted).")
    envelope = fields.Selection(
        QUESTION_ENVELOPES, default='technical', required=True,
        help="Qualitative questions are technical/administrative only — "
             "priced content belongs on the cost sheet.")
    section = fields.Char(
        help="Optional grouping for the question (feeds the section layer).")
    mandatory = fields.Boolean()
    help_text = fields.Char()

    def get_selection_options(self):
        self.ensure_one()
        raw = (self.selection_options or '').replace(',', '\n')
        return [opt.strip() for opt in raw.split('\n') if opt.strip()]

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


class BeastAddendumClassification(models.Model):
    _name = 'beast.addendum.classification'
    _description = 'BEAST PROC Addendum Spend Classification'
    _inherit = ['beast.addendum.child.mixin']
    _order = 'sequence, id'

    addendum_id = fields.Many2one(
        'beast.operational.addendum', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification',
        help="Reuses the master spend-pool taxonomy as the classifier "
             "(category manager + keywords come with it).")
    name = fields.Char(
        required=True,
        help="Display label on the cheat sheet (e.g. '01 BOH', "
             "'02 VIB & Artist Village').")
    code = fields.Char()
    line_ids = fields.One2many(
        'beast.addendum.classification.line', 'classification_id',
        string='Expected Line Items', copy=True)

    @api.onchange('spend_pool_id')
    def _onchange_spend_pool(self):
        if self.spend_pool_id and not self.name:
            self.name = self.spend_pool_id.name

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


class BeastAddendumClassificationLine(models.Model):
    _name = 'beast.addendum.classification.line'
    _description = 'BEAST PROC Addendum Expected Line Item'
    _order = 'sequence, id'

    classification_id = fields.Many2one(
        'beast.addendum.classification', required=True, ondelete='cascade',
        index=True)
    addendum_id = fields.Many2one(
        related='classification_id.addendum_id', store=True, index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(
        required=True,
        help="Expected line item to be priced (e.g. Manager, Supervisor, "
             "Male Cleaner, Consumables, Bins - 240 L).")
    catalogue_item_id = fields.Many2one(
        'beast.catalogue.item', string='Catalogue Item',
        help="Optional link to a standard catalogue item; vendors may also "
             "add vendor-fed items when they bid (Track E3).")
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure')

    def _assert_addendum_editable(self):
        Addendum = self.env['beast.operational.addendum']
        addenda = self.mapped('classification_id.addendum_id')
        for addendum in addenda:
            if addendum.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Operational addendum "%s" v%s is %s — its '
                             'content is immutable.')
                           % (addendum.name, addendum.version, addendum.state),
                    required_action=_('Create a new addendum version and edit '
                                      'the draft copy.'),
                    owner=_('Tender Administrator'),
                    reference=addendum.display_name)
        return Addendum

    @api.model_create_multi
    def create(self, vals_list):
        classifications = self.env['beast.addendum.classification'].browse(
            [v['classification_id'] for v in vals_list
             if v.get('classification_id')])
        for addendum in classifications.mapped('addendum_id'):
            if addendum.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Operational addendum "%s" v%s is %s — its '
                             'content is immutable.')
                           % (addendum.name, addendum.version, addendum.state),
                    required_action=_('Create a new addendum version and edit '
                                      'the draft copy.'),
                    owner=_('Tender Administrator'),
                    reference=addendum.display_name)
        return super().create(vals_list)

    def write(self, vals):
        self._assert_addendum_editable()
        return super().write(vals)

    def unlink(self):
        self._assert_addendum_editable()
        return super().unlink()
