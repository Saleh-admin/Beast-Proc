# -*- coding: utf-8 -*-
"""Versioned response templates (flow 9.6 step 1, ZTND02/ZTND03).

The template is the frozen questionnaire vendors answer against. It is
MASTER DATA with a strict version chain:

* ``version`` is read-only — it only ever moves through
  ``action_new_version()``, which copies the field lines onto a new draft
  record (append-only history: the published original is never edited).
* Publishing (Tender Administrator only, audit ``TND-TPL-PUBLISH``) runs
  ``_check_envelope_separation()``: no technical-envelope field may carry a
  price-like token in its name/help (TND-001 — 'no commercial fields in the
  technical envelope', a flow-9.6 blocking control).
* Published templates are content-immutable; corrections require a new
  version (mirrors the released-tender addendum discipline).
* ``survey_id`` optionally wraps a rich ``survey.survey`` questionnaire
  (client decision D7) — BEAST wraps the versioning, the survey supplies
  the rich question UX.
"""
import re

from odoo import api, fields, models, _

#: Flow 9.6 blocking control: price-like tokens are commercial content and
#: may never appear in the technical envelope (sealed-bid separation).
PRICE_TOKEN_RE = re.compile(r'(?i)(price|cost|rate|amount|fee|budget)')

ENVELOPES = [
    ('technical', 'Technical Envelope'),
    ('commercial', 'Commercial Envelope'),
    ('administrative', 'Administrative Envelope'),
]

FIELD_TYPES = [
    ('text', 'Text'),
    ('number', 'Number'),
    ('date', 'Date'),
    ('file', 'File'),
    ('boolean', 'Yes / No'),
    ('selection', 'Selection'),
]

TEMPLATE_STATES = [
    ('draft', 'Draft'),
    ('published', 'Published'),
    ('archived', 'Archived'),
]


class BeastResponseTemplate(models.Model):
    _name = 'beast.response.template'
    _description = 'BEAST PROC Response Template'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'name, version desc'

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(
        index=True, copy=False,
        help="Stable code for configuration soft-links (a spend pool / "
             "evaluation template references the template by this code so "
             "the survey propagates automatically).")
    version = fields.Integer(
        default=1, readonly=True, copy=False,
        help="Read-only version counter — bumped exclusively by "
             "'New Version', which copies the field lines onto a fresh "
             "draft (the published original is never edited).")
    state = fields.Selection(
        TEMPLATE_STATES, default='draft', required=True, tracking=True,
        copy=False)
    field_ids = fields.One2many(
        'beast.response.template.field', 'template_id', string='Fields',
        copy=True)
    survey_id = fields.Many2one(
        'survey.survey', string='Questionnaire Survey',
        help="Optional rich questionnaire wrapper (D7): BEAST versions the "
             "template; the survey supplies the rich question UX.")
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    tender_event_ids = fields.One2many(
        'beast.tender.event', 'template_id', string='Tender Events',
        help="Tenders released against this template version (the portal "
             "record rules traverse this link).")
    notes = fields.Text()
    preview_text = fields.Text(
        compute='_compute_preview_text', string='Preview',
        help="Rendered per-envelope summary of the vendor-facing form "
             "(ZTND03 Field & Template Simulator).")

    def name_get(self):
        return [(rec.id, '%s (v%s)' % (rec.name, rec.version)) for rec in self]

    @api.model
    def resolve_by_code(self, code):
        """The latest PUBLISHED template with this code (config soft-link
        target). Empty recordset when the code is unset/unknown."""
        if not code:
            return self.browse()
        return self.search(
            [('code', '=', code), ('state', '=', 'published')],
            order='version desc, id desc', limit=1)

    # ------------------------------------------------------------------
    # Immutability of published content
    # ------------------------------------------------------------------
    def write(self, vals):
        content_fields = {'name', 'field_ids', 'survey_id', 'version'}
        for rec in self:
            if rec.state != 'draft' and content_fields & set(vals):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Template "%s" v%s is %s — published template '
                             'content is immutable.')
                           % (rec.name, rec.version, rec.state),
                    required_action=_('Create a new version (the field lines '
                                      'are copied onto a fresh draft) and '
                                      'publish it.'),
                    owner=_('Tender Administrator'),
                    reference=rec.display_name)
        return super().write(vals)

    # ------------------------------------------------------------------
    # Envelope separation (flow 9.6 blocking control)
    # ------------------------------------------------------------------
    def _check_envelope_separation(self):
        """TND-001 when any technical-envelope field carries a price-like
        token in its name or help text — no commercial fields in the
        technical envelope."""
        for rec in self:
            for field in rec.field_ids.filtered(
                    lambda f: f.envelope == 'technical'):
                haystack = ' '.join(
                    part for part in (field.name, field.help_text) if part)
                match = PRICE_TOKEN_RE.search(haystack)
                if match:
                    self.env['beast.error.code'].raise_error(
                        'TND-001',
                        reason=_('no commercial fields in the technical '
                                 'envelope — field "%s" carries the '
                                 'price-like token "%s".')
                               % (field.name, match.group(0)),
                        required_action=_('Move the field to the commercial '
                                          'envelope or rename it so no '
                                          'pricing content leaks into the '
                                          'technical envelope.'),
                        owner=_('Tender Administrator'),
                        reference=rec.display_name)
        return True

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def _assert_tender_admin(self, what):
        if not (self.env.user.has_group('beast_proc_core.group_role_tender_admin')
                or self.env.user.has_group('beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('%s requires the Tender Administrator role.') % what,
                required_action=_('Route the action to a Tender Administrator.'),
                owner=_('Tender Administrator'))

    def action_publish(self):
        self._assert_tender_admin(_('Publishing a response template'))
        for rec in self:
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Only draft templates can be published '
                             '(current state: %s).') % rec.state,
                    required_action=_('Open a draft version.'),
                    reference=rec.display_name)
            if not rec.field_ids:
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Template "%s" defines no response fields — a '
                             'publishable template needs at least one field.')
                           % rec.name,
                    required_action=_('Add the response fields (with their '
                                      'envelope assignment) before publishing.'),
                    owner=_('Tender Administrator'),
                    reference=rec.display_name)
            rec._check_envelope_separation()
            rec.write({'state': 'published'})
            rec.beast_audit(
                'TND-TPL-PUBLISH', new_value='v%s' % rec.version,
                reason=_('Response template "%s" v%s published (%s fields).')
                       % (rec.name, rec.version, len(rec.field_ids)))
        return True

    def action_archive_template(self):
        self._assert_tender_admin(_('Archiving a response template'))
        for rec in self:
            rec.write({'state': 'archived'})
            rec.beast_audit('TND-TPL-ARCHIVE', new_value='v%s' % rec.version)
        return True

    def action_new_version(self):
        """Bump the version: copy the template (field lines included) onto a
        fresh draft. The source record is never modified — append-only
        version history."""
        self.ensure_one()
        new = self.copy({
            'name': self.name,
            'version': self.version + 1,
            'state': 'draft',
        })
        new.beast_audit(
            'TND-TPL-VERSION', old_value='v%s' % self.version,
            new_value='v%s' % new.version,
            reason=_('New template version created from "%s" v%s.')
                   % (self.name, self.version))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Response Template'),
            'res_model': self._name,
            'res_id': new.id,
            'view_mode': 'form',
        }

    # ------------------------------------------------------------------
    # ZTND03 — Field & Template Simulator (real preview, not a mock)
    # ------------------------------------------------------------------
    def _compute_preview_text(self):
        type_labels = dict(FIELD_TYPES)
        for rec in self:
            lines = [_('Template: %s (v%s) — %s')
                     % (rec.name, rec.version, rec.state)]
            for env_code, env_label in ENVELOPES:
                env_fields = rec.field_ids.filtered(
                    lambda f: f.envelope == env_code).sorted('sequence')
                if not env_fields:
                    continue
                lines.append('')
                lines.append('=== %s ===' % env_label)
                for f in env_fields:
                    flags = []
                    if f.mandatory:
                        flags.append(_('mandatory'))
                    if f.is_locked_value:
                        flags.append(_('locked value: "%s" (buyer-set, '
                                       'vendors cannot change it)')
                                     % (f.locked_value or ''))
                    if f.field_type == 'selection' and f.selection_options:
                        flags.append(_('options: %s')
                                     % ', '.join(f.get_selection_options()))
                    line = '- %s [%s]' % (
                        f.name, type_labels.get(f.field_type, f.field_type))
                    if flags:
                        line += ' (%s)' % '; '.join(flags)
                    lines.append(line)
                    if f.help_text:
                        lines.append('    %s' % f.help_text)
            if rec.survey_id:
                lines.append('')
                lines.append(_('Wrapped questionnaire survey: %s')
                             % rec.survey_id.title)
            rec.preview_text = '\n'.join(lines)

    def action_preview(self):
        """ZTND03: open the rendered per-envelope preview of the vendor-facing
        form (a real projection of the field definitions, not a simulation)."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Template Preview — %s') % self.display_name,
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'view_id': self.env.ref(
                'beast_proc_tender.view_beast_response_template_preview').id,
            'target': 'new',
        }


class BeastResponseTemplateField(models.Model):
    _name = 'beast.response.template.field'
    _description = 'BEAST PROC Response Template Field'
    _order = 'sequence, id'

    template_id = fields.Many2one(
        'beast.response.template', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    field_type = fields.Selection(FIELD_TYPES, default='text', required=True)
    selection_options = fields.Text(
        help="Allowed values for selection fields — one per line (commas "
             "also accepted).")
    envelope = fields.Selection(
        ENVELOPES, required=True,
        help="Sealed-bid envelope this answer belongs to. REQUIRED: every "
             "field is envelope-classified (flow 9.6 step 2).")
    is_locked_value = fields.Boolean(
        string='Locked Buyer Value',
        help="Buyer-set value vendors cannot change; submissions with a "
             "different value are rejected (TND-001).")
    locked_value = fields.Char()
    mandatory = fields.Boolean()
    help_text = fields.Char()

    def get_selection_options(self):
        self.ensure_one()
        raw = (self.selection_options or '').replace(',', '\n')
        return [opt.strip() for opt in raw.split('\n') if opt.strip()]

    # Fields of a non-draft template are immutable (version chain integrity).
    def _assert_template_editable(self, templates):
        for template in templates:
            if template.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('Template "%s" v%s is %s — its fields are '
                             'immutable.')
                           % (template.name, template.version, template.state),
                    required_action=_('Create a new template version and '
                                      'edit the draft copy.'),
                    owner=_('Tender Administrator'),
                    reference=template.display_name)

    @api.model_create_multi
    def create(self, vals_list):
        templates = self.env['beast.response.template'].browse(
            [v['template_id'] for v in vals_list if v.get('template_id')])
        # copy() of a template targets a fresh DRAFT record, so the version
        # bump path passes this guard naturally.
        self._assert_template_editable(templates)
        return super().create(vals_list)

    def write(self, vals):
        self._assert_template_editable(self.mapped('template_id'))
        return super().write(vals)

    def unlink(self):
        self._assert_template_editable(self.mapped('template_id'))
        return super().unlink()
