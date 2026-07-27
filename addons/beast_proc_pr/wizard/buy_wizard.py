# -*- coding: utf-8 -*-
"""Buy Something CHECKOUT (corrective handoff §6 — catalogue-first).

The intake is catalogue-FIRST: "Buy Something" opens the browsable
catalogue (cards, search, spend-pool navigation, Add to Cart, persistent
cart banner). THIS wizard is the checkout over that cart: the mixed cart
(existing catalogue items + "can't find it" free-text requirements,
§6.3) becomes ONE draft ``beast.proc.request``; the shared business
context — justification, event, need date — is captured ONCE, never per
line. Orchestration only: catalogue items supply their classification
server-side, unmatched lines stay first-class (``needs_cataloguing``)
and open their governed item request routed to the category manager with
the requester's REAL justification. The review step still SHOWS what the
playbook recommends; the sourcing engine decides after approval.
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError

ENTRY_CHOICES = [
    ('goods', 'Buy goods'),
    ('service', 'Engage a service'),
    ('event', 'Event-related requirement'),
    ('framework', 'Use an existing contract / framework'),
    ('emergency', 'Emergency requirement'),
]


class BeastBuyWizard(models.TransientModel):
    _name = 'beast.buy.wizard'
    _description = 'Buy Something (checkout over the catalogue cart)'

    step = fields.Selection(
        [('cart', 'Cart'), ('supplier', 'Supplier'), ('review', 'Review')],
        default='cart', required=True)
    entry_choice = fields.Selection(
        ENTRY_CHOICES, default='goods', required=True,
        string='What kind of need?')

    # ---- Cart (loaded from the persistent per-user cart) -----------------
    line_ids = fields.One2many(
        'beast.buy.wizard.line', 'wizard_id', string='Cart',
        help="Existing catalogue items AND free-text requirements coexist "
             "(§6.3). Add a row without an item for a \"can't find it\" "
             "requirement — its spend classification is then mandatory; "
             "a catalogue item is never forced (§6.2).")
    # ---- Shared context — captured ONCE, never per line (§6.3) -----------
    justification = fields.Text(
        string='Business justification',
        help="Why the business needs this request and what happens "
             "without it — stated ONCE for the whole request.")
    need_date = fields.Date(string='Needed by')
    delivery_location = fields.Char()
    event_id = fields.Many2one('beast.event', string='Event')
    currency_id = fields.Many2one(
        'res.currency', default=lambda self: self.env.company.currency_id)

    # ---- Supplier context (informs controls, never bypasses them) -------
    supplier_rec_ids = fields.One2many(
        'beast.buy.wizard.supplier', 'wizard_id',
        string='Recommended suppliers',
        help="ONE OR MORE suppliers you recommend Procurement consider. "
             "Pick an existing vendor, or just give the name and contact "
             "info of an unknown one — a request to ADD the vendor is "
             "routed to the procurement team; nothing here chooses the "
             "supplier or bypasses the sourcing method.")
    supplier_helped_define = fields.Boolean(
        string='A supplier helped define this requirement')
    single_capable = fields.Boolean(
        string='Only one supplier is believed capable')
    recurring_need = fields.Boolean(string='This is a recurring need')
    subcontracting_expected = fields.Boolean(
        string='Subcontracting is expected')

    # ---- Review (computed, read-only) ------------------------------------
    preview_lines = fields.Text(readonly=True)
    preview_playbook = fields.Text(readonly=True)
    preview_coverage = fields.Char(readonly=True)
    preview_notes = fields.Text(readonly=True)
    preview_html = fields.Html(
        readonly=True, sanitize=False,
        help="The rendered review page — one structured summary instead "
             "of raw text blobs (live finding).")

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if 'line_ids' in fields_list and not res.get('line_ids'):
            commands = []
            for cart in self.env['beast.buy.cart.line'].my_cart():
                commands.append((0, 0, {
                    'cart_line_id': cart.id,
                    'catalogue_item_id': cart.catalogue_item_id.id or False,
                    'description': cart.description,
                    'spend_pool_id': cart.spend_pool_id.id or False,
                    'quantity': cart.quantity or 1.0,
                    'uom_id': cart.uom_id.id or False,
                    'price_estimate': cart.price_estimate,
                    'delivery_location': cart.delivery_location,
                    'specification': cart.specification,
                }))
                if cart.need_date and 'need_date' in fields_list \
                        and not res.get('need_date'):
                    res['need_date'] = cart.need_date
            res['line_ids'] = commands
        return res

    def action_browse_catalogue(self):
        """Back to the catalogue-first browse page (cart persists)."""
        return self.env['ir.actions.act_window']._for_xml_id(
            'beast_proc_pr.action_beast_buy_wizard')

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
            'target': 'current',
        }

    def action_back(self):
        self.ensure_one()
        self.step = 'cart' if self.step == 'supplier' else 'supplier'
        return self._reopen()

    def action_next(self):
        self.ensure_one()
        if self.step == 'cart':
            self._validate_cart()
            self.step = 'supplier'
        elif self.step == 'supplier':
            self.supplier_rec_ids._validate()
            self._compute_review_preview()
            self.step = 'review'
        return self._reopen()

    def _validate_cart(self):
        self.ensure_one()
        problems = []
        if not self.line_ids:
            problems.append(_("add at least one item or requirement to "
                              "the cart"))
        for line in self.line_ids:
            if not line.catalogue_item_id:
                # §6.2: a free-text requirement needs its description and
                # its spend classification — a catalogue item is OPTIONAL
                if not (line.description or '').strip():
                    problems.append(_("describe the unmatched "
                                      "requirement on every free-text "
                                      "line"))
                if not line.spend_pool_id:
                    problems.append(_('pick the spend classification on '
                                      'the free-text line "%s"')
                                    % (line.description or _('(empty)')))
        if not (self.justification or '').strip():
            problems.append(_("state the business justification (once "
                              "for the whole request)"))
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
        """An in-memory (never saved) PR carrying the cart, so the
        existing resolvers judge exactly what will be created."""
        self.ensure_one()
        return self.env['beast.proc.request'].new({
            'context_type': ('event' if self.entry_choice == 'event'
                             else 'corporate'),
            'event_id': self.event_id.id,
            'need_date': self.need_date,
            'company_id': self.env.company.id,
            'line_ids': [(0, 0, line._line_vals())
                         for line in self.line_ids],
        })

    def _compute_review_preview(self):
        self.ensure_one()
        rows = []
        for line in self.line_ids:
            pool = line.effective_pool()
            gl = pool and pool.top_domain().effective_gl_account()
            rows.append('%s — %s | %s | %s' % (
                line.description or line.catalogue_item_id.name,
                _('catalogue: %s') % line.catalogue_item_id.code
                if line.catalogue_item_id
                else _('to catalogue (governed request opens)'),
                pool and pool.complete_name
                or _('Unclassified — Procurement classifies it with you'),
                gl and '%s %s' % (gl.code, gl.name)
                or _('Financial coding completed by Finance')))
        self.preview_lines = '\n'.join(rows)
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
        self.preview_html = self._render_review_html()

    def _render_review_html(self):
        """The review step as ONE structured page: context recap, a real
        lines table with badges and totals, what-happens-next and the
        supplier recap — instead of pipe-separated text blobs."""
        self.ensure_one()
        from odoo.tools import html_escape as esc

        def badge(label, bg, fg):
            return ('<span style="display:inline-block;padding:1px 8px;'
                    'border-radius:10px;font-size:11px;font-weight:600;'
                    'background:%s;color:%s;white-space:nowrap;">%s</span>'
                    % (bg, fg, esc(label)))

        def ok(label):
            return badge(label, '#d4edda', '#155724')

        def warn(label):
            return badge(label, '#fff3cd', '#856404')

        def card(title, body):
            return ('<div style="flex:1;min-width:280px;border:1px solid '
                    '#e4e7ec;border-radius:8px;padding:12px 14px;">'
                    '<div style="font-weight:700;margin-bottom:6px;">%s'
                    '</div>%s</div>' % (esc(title), body))

        choice_labels = dict(ENTRY_CHOICES)
        context_rows = [
            (_('Kind of need'),
             esc(choice_labels.get(self.entry_choice, self.entry_choice))),
            (_('Needed by'), esc(str(self.need_date or '—'))),
        ]
        if self.event_id:
            context_rows.append((_('Event'),
                                 esc(self.event_id.display_name)))
        if self.delivery_location:
            context_rows.append((_('Delivery location'),
                                 esc(self.delivery_location)))
        context_html = ''.join(
            '<div style="display:flex;justify-content:space-between;'
            'gap:12px;padding:2px 0;"><span class="text-muted">%s</span>'
            '<span style="text-align:right;">%s</span></div>'
            % (esc(k), v) for k, v in context_rows)
        context_html += (
            '<div style="margin-top:8px;border-left:3px solid #adb5bd;'
            'padding-left:10px;font-style:italic;">%s</div>'
            % esc(self.justification or ''))

        flags = []
        if self.supplier_helped_define:
            flags.append(warn(_('supplier helped define')))
        if self.single_capable:
            flags.append(warn(_('single-source claim')))
        if self.recurring_need:
            flags.append(badge(_('recurring need'), '#e2e3e5', '#41464b'))
        if self.subcontracting_expected:
            flags.append(warn(_('subcontracting expected')))
        supplier_bits = ''
        if self.supplier_rec_ids:
            supplier_bits += '<ul style="margin:0 0 6px 18px;">%s</ul>' % ''.join(
                '<li>%s%s</li>' % (
                    esc(rec.display_label()),
                    '' if rec.vendor_profile_id
                    else ' %s' % warn(_('new — add-vendor routed')))
                for rec in self.supplier_rec_ids)
        if flags:
            supplier_bits += ('<div style="display:flex;gap:6px;'
                              'flex-wrap:wrap;">%s</div>'
                              % ''.join(flags))
        if not supplier_bits:
            supplier_bits = ('<span class="text-muted">%s</span>'
                             % esc(_('None stated — Procurement selects '
                                     'through the standard route.')))

        line_rows, total = '', 0.0
        for index, line in enumerate(self.line_ids, start=1):
            pool = line.effective_pool()
            gl = pool and pool.top_domain().effective_gl_account()
            source = (ok(_('catalogue %s') % line.catalogue_item_id.code)
                      if line.catalogue_item_id
                      else warn(_('to catalogue')))
            total += line.price_estimate or 0.0
            line_rows += (
                '<tr><td class="text-right">%d</td>'
                '<td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td>'
                '<td class="text-right">%g%s</td>'
                '<td class="text-right">%s</td></tr>'
                % (index,
                   esc(line.description
                       or line.catalogue_item_id.name or ''),
                   source,
                   esc(pool and pool.complete_name
                       or _('Unclassified — Procurement classifies it '
                            'with you')),
                   esc(gl and '%s %s' % (gl.code, gl.name)
                       or _('Financial coding completed by Finance')),
                   line.quantity or 0.0,
                   esc(' %s' % line.uom_id.name if line.uom_id else ''),
                   ('%.2f' % line.price_estimate)
                   if line.price_estimate else
                   '<span class="text-muted">—</span>'))
        currency = self.currency_id.symbol or self.currency_id.name or ''
        lines_html = (
            '<table class="table table-sm" style="margin-bottom:6px;">'
            '<thead><tr><th class="text-right">#</th><th>%s</th><th>%s'
            '</th><th>%s</th><th>%s</th><th class="text-right">%s</th>'
            '<th class="text-right">%s</th></tr></thead><tbody>%s'
            '</tbody><tfoot><tr><td colspan="6" class="text-right">'
            '<b>%s</b></td><td class="text-right"><b>%.2f %s</b></td>'
            '</tr></tfoot></table>'
            % (esc(_('What is needed')), esc(_('Source')),
               esc(_('Spend classification')),
               esc(_('Financial coding')), esc(_('Qty')),
               esc(_('Estimate')), line_rows,
               esc(_('Total estimate')), total, esc(currency)))

        next_items = []
        if self.preview_playbook:
            next_items += [p.strip()
                           for p in self.preview_playbook.split(';')
                           if p.strip()]
        if self.preview_coverage:
            next_items.append(self.preview_coverage)
        if self.preview_notes:
            next_items += [n.strip()
                           for n in self.preview_notes.split('\n')
                           if n.strip()]
        next_html = '<ul style="margin:0 0 0 18px;">%s</ul>' % ''.join(
            '<li>%s</li>' % esc(item) for item in next_items)

        return (
            '<div style="display:flex;gap:14px;flex-wrap:wrap;'
            'margin-bottom:14px;">%s%s</div>'
            '<h4>%s</h4>%s'
            '<h4 style="margin-top:10px;">%s</h4>%s'
            % (card(_('Request summary'), context_html),
               card(_('Suppliers you recommended'), supplier_bits),
               esc(_('Your lines')), lines_html,
               esc(_('What happens next')), next_html))

    def _coverage_hint(self):
        self.ensure_one()
        Coverage = self.env.get('beast.framework.coverage')
        if Coverage is None:
            return False
        domain = ['|', ('company_id', '=', False),
                  ('company_id', '=', self.env.company.id)]
        rows = Coverage.search(domain, limit=50)
        categories = {line.catalogue_item_id.category
                      for line in self.line_ids
                      if line.catalogue_item_id
                      and line.catalogue_item_id.category}

        def _covers(row):
            # coverage carries COMMA-SEPARATED category codes
            # (``categories``; empty = all) — never a ``category`` field
            if not row.categories:
                return True
            codes = {c.strip() for c in row.categories.split(',')
                     if c.strip()}
            return bool(codes & categories)
        hits = rows.filtered(_covers)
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
        unmatched = self.line_ids.filtered(
            lambda l: not l.catalogue_item_id)
        if unmatched:
            notes.append(_(
                '%d line(s) are carried as describe-what-I-need and '
                'flagged for cataloguing; a governed item request is '
                'routed to the category manager — your request does NOT '
                'wait for it (policy-configurable).') % len(unmatched))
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
        for rec in self.supplier_rec_ids:
            answers.append(_('recommended supplier: %s%s')
                           % (rec.display_label(),
                              '' if rec.vendor_profile_id
                              else _(' (NEW — add-vendor request routed '
                                     'to Procurement)')))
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
        self._validate_cart()
        vals = {
            'context_type': ('event' if self.entry_choice == 'event'
                             else 'corporate'),
            'need_date': self.need_date,
            'business_justification': self.justification,
            'description': self.justification,
            'line_ids': [(0, 0, line._line_vals())
                         for line in self.line_ids],
        }
        if self.event_id:
            vals['event_id'] = self.event_id.id
        pr = self.env['beast.proc.request'].create(vals)
        # §6.2: every unmatched line opens its governed item request with
        # the requester's REAL justification — no forced item creation,
        # and the PR continues in parallel (policy-configurable gate)
        for line in pr.line_ids.filtered(
                lambda l: not l.catalogue_item_id):
            line.action_request_cataloguing(
                reason=self.justification)
        self.supplier_rec_ids._record_on_request(pr)
        digest = self._supplier_context_digest()
        if digest:
            pr.message_post(body=_(
                'Buy Something — supplier context stated at intake: %s'
            ) % digest)
        # the cart is consumed by the created request
        self.env['beast.buy.cart.line'].my_cart().unlink()
        return {
            'type': 'ir.actions.act_window',
            'name': _('My Request'),
            'res_model': 'beast.proc.request',
            'res_id': pr.id,
            'view_mode': 'form',
            'target': 'current',
        }


class BeastBuyWizardLine(models.TransientModel):
    """One cart row at checkout — a catalogue item OR a first-class
    free-text requirement (§6.2: item optional, spend pool mandatory
    per unmatched line)."""
    _name = 'beast.buy.wizard.line'
    _description = 'Buy Something Checkout Line'
    _order = 'id'

    wizard_id = fields.Many2one(
        'beast.buy.wizard', required=True, ondelete='cascade', index=True)
    cart_line_id = fields.Many2one(
        'beast.buy.cart.line', string='Cart Origin', ondelete='set null')
    catalogue_item_id = fields.Many2one(
        'beast.catalogue.item', string='Catalogue Item',
        domain="[('state', '=', 'published')]",
        help="OPTIONAL (§6.2) — leave empty for a free-text requirement.")
    description = fields.Char(string='What is needed')
    spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Spend Classification',
        domain="[('selectable', '=', True)]",
        help="Mandatory for a free-text line; a catalogue item supplies "
             "its own.")
    quantity = fields.Float(default=1.0)
    uom_id = fields.Many2one('uom.uom', string='UoM')
    price_estimate = fields.Monetary(currency_field='currency_id')
    currency_id = fields.Many2one(related='wizard_id.currency_id')
    delivery_location = fields.Char()
    specification = fields.Text(string='Additional Specification')

    @api.onchange('catalogue_item_id')
    def _onchange_item(self):
        Line = self.env['beast.proc.request.line']
        for rec in self:
            item = rec.catalogue_item_id
            if item:
                rec.description = rec.description or item.name
                rec.uom_id = item.uom_id or rec.uom_id
                rec.spend_pool_id = Line._item_supplied_pool(item)

    def effective_pool(self):
        self.ensure_one()
        if self.catalogue_item_id:
            return self.env['beast.proc.request.line']._item_supplied_pool(
                self.catalogue_item_id) or self.spend_pool_id
        return self.spend_pool_id

    def _line_vals(self):
        self.ensure_one()
        vals = {
            'name': self.description
            or self.catalogue_item_id.name,
            'quantity': self.quantity or 1.0,
            'price_estimate': self.price_estimate,
            'delivery_location':
                self.delivery_location or self.wizard_id.delivery_location,
            'description': self.specification or False,
        }
        if self.uom_id:
            vals['uom_id'] = self.uom_id.id
        if self.catalogue_item_id:
            vals['catalogue_item_id'] = self.catalogue_item_id.id
        if self.spend_pool_id and not self.catalogue_item_id:
            vals['spend_pool_id'] = self.spend_pool_id.id
        return vals


class BeastBuyWizardSupplier(models.TransientModel):
    """ONE recommended supplier at intake — an EXISTING vendor profile,
    or just the name + contact info of an unknown one (a request to ADD
    the vendor is then routed to the procurement team). Informational
    only: recommendations never choose the supplier nor bypass the
    sourcing method."""
    _name = 'beast.buy.wizard.supplier'
    _description = 'Buy Something Recommended Supplier'
    _order = 'id'

    wizard_id = fields.Many2one(
        'beast.buy.wizard', required=True, ondelete='cascade', index=True)
    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Existing Vendor',
        help="Leave empty for a vendor not in the system yet — give the "
             "name and contact info instead.")
    vendor_name = fields.Char(
        string='Vendor / Company',
        help="Required for a NEW vendor (no existing profile picked).")
    contact_name = fields.Char(string='Contact Person')
    email = fields.Char()
    phone = fields.Char()
    note = fields.Char(
        string='Why / info',
        help="Why you recommend them, or anything Procurement should "
             "know.")

    @api.onchange('vendor_profile_id')
    def _onchange_vendor_profile(self):
        for rec in self:
            if rec.vendor_profile_id:
                rec.vendor_name = rec.vendor_profile_id.display_name

    def display_label(self):
        self.ensure_one()
        return (self.vendor_profile_id.display_name
                or self.vendor_name or _('(unnamed)'))

    def _validate(self):
        for rec in self:
            if not rec.vendor_profile_id \
                    and not (rec.vendor_name or '').strip():
                raise UserError(_(
                    'Recommended supplier rows need an existing vendor OR '
                    'at least the vendor/company name.'))

    def _record_on_request(self, pr):
        """Persist the recommendations ON the request (the buyer's hub
        surface, ``beast.pr.vendor.recommendation``) and route an
        ADD-VENDOR task to the procurement team for every supplier that
        has no profile yet — the requester never creates master data."""
        self._validate()
        Recommendation = (
            self.env['beast.pr.vendor.recommendation']
            if 'beast.pr.vendor.recommendation' in self.env else None)
        Task = self.env['beast.task'].sudo()
        buyer_group = self.env.ref(
            'beast_proc_core.group_role_buyer', raise_if_not_found=False)
        for rec in self:
            reason = (rec.note or '').strip() or _(
                'Recommended at intake by %s.') % self.env.user.name
            record = None
            if Recommendation is not None:
                record = Recommendation.create({
                    'request_id': pr.id,
                    'vendor_profile_id': rec.vendor_profile_id.id or False,
                    'vendor_name': rec.display_label(),
                    'reason': reason,
                })
            if rec.vendor_profile_id:
                continue
            # unknown supplier → the ADD-VENDOR request for Procurement
            info = '; '.join(filter(None, (
                rec.contact_name and _('contact: %s') % rec.contact_name,
                rec.email and _('email: %s') % rec.email,
                rec.phone and _('phone: %s') % rec.phone)))
            task = Task.create({
                'name': _('Add recommended vendor "%s" (from %s)')
                % (rec.vendor_name, pr.reference),
                'model_name': (record and record._name) or pr._name,
                'res_id': (record and record.id) or pr.id,
                'role_group_id': buyer_group.id if buyer_group else False,
                'description': _(
                    'The requester recommended a vendor that is not in '
                    'the system yet — review and, if appropriate, invite '
                    'them to onboard (considered only; qualification '
                    'gates unchanged).\nVendor: %s\n%s\nReason: %s\n'
                    'Request: %s')
                % (rec.vendor_name, info or _('(no contact info given)'),
                   reason, pr.reference),
            })
            pr.message_post(body=_(
                'Add-vendor request routed to Procurement for '
                'recommended supplier "%s" (task %s).')
                % (rec.vendor_name, task.display_name))
        return True
