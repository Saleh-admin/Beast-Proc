# -*- coding: utf-8 -*-
"""R2.4 — Buy Something: the guided intake over the R1 line model
(Command Center design prompt §B, pilot slice).

Orchestration ONLY: the wizard walks a first-time requester through
Need → Supplier context → Review, then creates an ordinary DRAFT
``beast.proc.request`` through the existing machinery (catalogue items
supply their classification server-side, descriptive lines flag
``needs_cataloguing``, the emergency path stays the PR's governed red
button). It never asks the requester to pick RFQ/RFP/tender — the
review step SHOWS what the playbook recommends; the sourcing engine
still decides after approval.
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError

ENTRY_CHOICES = [
    ('goods', 'Buy goods'),
    ('service', 'Engage a service'),
    ('event', 'Event-related requirement'),
    ('framework', 'Use an existing contract / framework'),
    ('emergency', 'Emergency requirement'),
    ('new_item', 'Request a new catalogue item'),
]


class BeastBuyWizard(models.TransientModel):
    _name = 'beast.buy.wizard'
    _description = 'Buy Something (guided intake)'

    step = fields.Selection(
        [('need', 'Need'), ('supplier', 'Supplier'), ('review', 'Review')],
        default='need', required=True)
    entry_choice = fields.Selection(
        ENTRY_CHOICES, default='goods', required=True,
        string='What do you need?')

    # ---- Need -----------------------------------------------------------
    description = fields.Char(
        string='What is needed', help="One line a colleague outside your "
        "team would understand.")
    justification = fields.Text(
        string='Business justification',
        help="Why the business needs it and what happens without it.")
    catalogue_item_id = fields.Many2one(
        'beast.catalogue.item', string='Catalogue Item',
        help="Pick from the catalogue when possible — the item carries "
             "its own classification and financial coding.")
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification',
        domain="[('selectable', '=', True)]",
        help="For describe-what-I-need lines; a catalogue item supplies "
             "its own.")
    quantity = fields.Float(default=1.0)
    uom_id = fields.Many2one('uom.uom', string='UoM')
    price_estimate = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)
    need_date = fields.Date(string='Needed by')
    delivery_location = fields.Char()
    event_id = fields.Many2one('beast.event', string='Event')

    # ---- Supplier context (informs controls, never bypasses them) -------
    existing_supplier_id = fields.Many2one(
        'beast.vendor.profile', string='Known supplier',
        help="A supplier you already have in mind — Procurement still "
             "runs the recommended method.")
    supplier_helped_define = fields.Boolean(
        string='A supplier helped define this requirement')
    single_capable = fields.Boolean(
        string='Only one supplier is believed capable')
    recurring_need = fields.Boolean(string='This is a recurring need')
    subcontracting_expected = fields.Boolean(
        string='Subcontracting is expected')

    # ---- Review (computed, read-only) ------------------------------------
    preview_pool = fields.Char(readonly=True)
    preview_gl = fields.Char(readonly=True)
    preview_playbook = fields.Text(readonly=True)
    preview_coverage = fields.Char(readonly=True)
    preview_notes = fields.Text(readonly=True)

    @api.onchange('catalogue_item_id')
    def _onchange_item(self):
        for wiz in self:
            if wiz.catalogue_item_id:
                Line = self.env['beast.proc.request.line']
                wiz.spend_pool_id = Line._item_supplied_pool(
                    wiz.catalogue_item_id)
                if not wiz.description:
                    wiz.description = wiz.catalogue_item_id.name
                if wiz.catalogue_item_id.uom_id:
                    wiz.uom_id = wiz.catalogue_item_id.uom_id

    # ------------------------------------------------------------------
    # Step transitions
    # ------------------------------------------------------------------
    def _reopen(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def action_back(self):
        self.ensure_one()
        self.step = 'need' if self.step == 'supplier' else 'supplier'
        return self._reopen()

    def action_next(self):
        self.ensure_one()
        if self.step == 'need':
            self._validate_need()
            self.step = 'supplier'
        elif self.step == 'supplier':
            self._compute_review_preview()
            self.step = 'review'
        return self._reopen()

    def _validate_need(self):
        self.ensure_one()
        problems = []
        if not (self.description or '').strip():
            problems.append(_("say WHAT is needed"))
        if self.entry_choice == 'event' and not self.event_id:
            problems.append(_("pick the EVENT this belongs to"))
        if not self.need_date:
            problems.append(_("say WHEN it is needed"))
        if problems:
            raise UserError(_(
                "Before continuing, please %s.") % '; '.join(problems))

    # ------------------------------------------------------------------
    # Review preview — read-only orchestration over existing engines
    # ------------------------------------------------------------------
    def _preview_request(self):
        """An in-memory (never saved) PR carrying the wizard's answers,
        so the existing resolvers judge exactly what will be created."""
        self.ensure_one()
        return self.env['beast.proc.request'].new({
            'context_type': ('event' if self.entry_choice == 'event'
                             else 'corporate'),
            'event_id': self.event_id.id,
            'need_date': self.need_date,
            'company_id': self.env.company.id,
            'line_ids': [(0, 0, self._line_vals())],
        })

    def _line_vals(self):
        self.ensure_one()
        vals = {
            'name': self.description,
            'quantity': self.quantity or 1.0,
            'price_estimate': self.price_estimate,
            'delivery_location': self.delivery_location,
        }
        if self.uom_id:
            vals['uom_id'] = self.uom_id.id
        if self.catalogue_item_id:
            vals['catalogue_item_id'] = self.catalogue_item_id.id
        elif self.spend_pool_id:
            vals['spend_pool_id'] = self.spend_pool_id.id
        return vals

    def _compute_review_preview(self):
        self.ensure_one()
        pool = self.spend_pool_id
        self.preview_pool = (pool.complete_name if pool
                             else _('Unclassified — Procurement will '
                                    'classify it with you'))
        gl = pool and pool.top_domain().effective_gl_account()
        self.preview_gl = (
            '%s %s' % (gl.code, gl.name) if gl
            else _('Financial coding will be completed by Finance'))
        pr = self._preview_request()
        playbook = self.env['beast.procurement.playbook'].resolve_for(pr)
        if playbook:
            parts = [_('Playbook: %s') % playbook.name]
            if getattr(playbook, 'min_vendors', 0):
                parts.append(_('at least %d vendors are invited')
                             % playbook.min_vendors)
            if playbook.committee_required:
                parts.append(_('an evaluation committee applies'))
            docs = playbook.required_doc_type_list()
            if docs:
                parts.append(_('required documents: %s')
                             % ', '.join(docs))
            self.preview_playbook = '; '.join(parts)
        else:
            self.preview_playbook = _(
                'Procurement assigns the sourcing approach after '
                'business approval.')
        self.preview_coverage = self._coverage_hint()
        self.preview_notes = self._notes_hint()

    def _coverage_hint(self):
        self.ensure_one()
        Coverage = self.env.get('beast.framework.coverage')
        if Coverage is None:
            return False
        domain = ['|', ('company_id', '=', False),
                  ('company_id', '=', self.env.company.id)]
        rows = Coverage.search(domain, limit=50)
        category = (self.catalogue_item_id.category
                    if self.catalogue_item_id else False)
        hits = rows.filtered(
            lambda r: not r.category or (category
                                         and r.category == category))
        if hits:
            return _('%d existing framework agreement(s) may already '
                     'cover this — Procurement checks call-off '
                     'eligibility first.') % len(hits)
        if self.entry_choice == 'framework':
            return _('No covering framework was found — the request '
                     'proceeds through the standard sourcing route.')
        return False

    def _notes_hint(self):
        self.ensure_one()
        notes = []
        if self.entry_choice == 'emergency':
            notes.append(_(
                'EMERGENCY: after the draft is created, press the red '
                '"Emergency request" button on it — eligibility is '
                'checked there and the Head of Procurement decides '
                'within the policy deadline.'))
        if self.entry_choice == 'new_item':
            notes.append(_(
                'The line is carried as describe-what-I-need and flagged '
                'for cataloguing; the catalogue team turns it into a '
                'reusable item.'))
        if self.single_capable or self.supplier_helped_define:
            notes.append(_(
                'Your supplier answers are recorded on the request: '
                'single-source claims need Procurement validation, and '
                'supplier involvement in the specification is a '
                'conflict-of-interest control.'))
        if self.subcontracting_expected:
            notes.append(_(
                'Subcontracting expectations are governed — approvals '
                'follow the subcontracting policy engine.'))
        return '\n'.join(notes)

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    def _supplier_context_digest(self):
        self.ensure_one()
        answers = []
        if self.existing_supplier_id:
            answers.append(_('known supplier: %s')
                           % self.existing_supplier_id.display_name)
        if self.supplier_helped_define:
            answers.append(_('a supplier helped define the requirement'))
        if self.single_capable:
            answers.append(_('requester believes only one supplier is '
                             'capable'))
        if self.recurring_need:
            answers.append(_('recurring need'))
        if self.subcontracting_expected:
            answers.append(_('subcontracting expected'))
        return '; '.join(answers)

    def action_create_request(self):
        self.ensure_one()
        self._validate_need()
        vals = {
            'context_type': ('event' if self.entry_choice == 'event'
                             else 'corporate'),
            'need_date': self.need_date,
            'description': self.justification or self.description,
            'line_ids': [(0, 0, self._line_vals())],
        }
        if self.event_id:
            vals['event_id'] = self.event_id.id
        pr = self.env['beast.proc.request'].create(vals)
        digest = self._supplier_context_digest()
        if digest:
            pr.message_post(body=_(
                'Buy Something — supplier context stated at intake: %s'
            ) % digest)
        return {
            'type': 'ir.actions.act_window',
            'name': _('My Request'),
            'res_model': 'beast.proc.request',
            'res_id': pr.id,
            'view_mode': 'form',
            'target': 'current',
        }
