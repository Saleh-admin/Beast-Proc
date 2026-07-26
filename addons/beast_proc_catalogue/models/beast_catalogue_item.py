# -*- coding: utf-8 -*-
"""Catalogue master (flow 9.1, ZCAT01/ZCAT02).

The global catalogue is master data (NOT a workflow-engine transaction):
its draft → published → archived lifecycle moves through explicit,
role-gated actions that write the immutable audit trail (CAT family).

Availability for a PR line is decided by a single helper —
``is_available_for(company, context_type, on_date)`` — the one rule every
screen and the PR submit validation share (published + visibility window +
company + Corporate/Event context).
"""
from odoo import api, fields, models, _

ITEM_TYPES = [
    ('goods', 'Goods'),
    ('service', 'Service'),
    ('rental', 'Rental'),
    ('subscription', 'Subscription'),
    ('other', 'Other'),
]


class BeastCatalogueItem(models.Model):
    _name = 'beast.catalogue.item'
    _description = 'BEAST PROC Catalogue Item'
    # analytic.account.mixin: the item carries its FP&A-assigned financial
    # dimension defaults (levels 1-10) — copied onto PR lines with the GL
    _inherit = ['beast.authority.mixin', 'analytic.account.mixin']
    _order = 'code'

    code = fields.Char(readonly=True, copy=False, index=True,
                       help="Assigned from the CAT/ sequence at creation.")
    name = fields.Char(required=True)
    image_128 = fields.Image(
        string='Image', max_width=256, max_height=256,
        help="Card image for the catalogue-first browsing experience "
             "(corrective handoff §6.1).")
    item_type = fields.Selection(ITEM_TYPES, required=True, default='goods')
    description = fields.Text()
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure')
    category = fields.Char(
        string='Procurement Category',
        help="Procurement category code — drives dimension rules and "
             "approval-matrix category conditions.")
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    company_ids = fields.Many2many('res.company', string='Companies',
                                   help="Empty = available to all companies.")
    visible_from = fields.Date()
    visible_to = fields.Date()
    state = fields.Selection([
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ], default='draft', required=True, index=True, copy=False)
    evaluation_mode = fields.Selection(
        [('inherit', 'Inherit'),
         ('full', 'Full policy scoring'),
         ('passfail', 'Pass/fail technical + commercial comparison'),
         ('commercial', 'Commercial comparison only'),
         ('none', 'No separate evaluation process')],
        default='inherit', required=True,
        help="Item-level evaluation-mode override (R1.8, L1 spec §8): "
             "takes specificity priority over the classification tree, "
             "but ONLY within the mandatory route policy floor — an "
             "RFP/Tender keeps full scoring regardless. 'No separate "
             "evaluation' is normally realized through a valid framework "
             "call-off route.")
    suggested_spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Primary Spend Classification',
        domain="[('level','=','subcategory')]",
        help="The lowest-level (subcategory) spend classification this item "
             "belongs to. It pre-fills the request's spend classification and "
             "is the authoritative primary classification for spend "
             "analysis. Items classify against a subcategory node.")
    item_class = fields.Selection([
        ('standard', 'Standard catalogue item'),
        ('provisional', 'Provisional — auto-created, pending review'),
        ('one_time', 'One-time — one-off, not reused'),
    ], default='standard', required=True, index=True, tracking=True,
        help="A provisional item is auto-created inline when a requester "
             "cannot find a match — usable immediately; the Category "
             "Manager later reclassifies / adds it as standard / marks it "
             "one-time (governance after the fact).")
    provisional_origin = fields.Char(
        readonly=True, copy=False,
        help="Where the provisional item was created from (PR line ref).")
    gl_account_id = fields.Many2one(
        'account.account', string='GL Account',
        help="Source of the derived financial mapping proposal on PR lines "
             "(the requester never sees raw FD jargon).")
    smart_question_survey_id = fields.Many2one(
        'survey.survey', string='Smart Questions',
        help="Optional dynamic question set; when set, answering it is "
             "mandatory before PR submission.")
    version = fields.Integer(default=1, readonly=True, copy=False,
                             help="Bumped on every republication; PRs snapshot "
                                  "'CODE vN' at submission (version preservation).")
    notes = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code'):
                vals['code'] = self.env['ir.sequence'].next_by_code(
                    'beast.catalogue.item') or '/'
        return super().create(vals_list)

    synonym_ids = fields.One2many(
        'beast.catalogue.synonym', 'item_id', string='Synonyms & Keywords',
        help="Alternate names, keywords and search phrases (grow with every "
             "merged new-item request) — the catalogue becomes richer "
             "without duplicates.")
    synonym_text = fields.Char(
        compute='_compute_synonym_text', store=True,
        help="Flattened synonyms/keywords — the searchable index behind "
             "natural catalogue search.")

    @api.depends('synonym_ids.name', 'synonym_ids.active')
    def _compute_synonym_text(self):
        for rec in self:
            rec.synonym_text = ' | '.join(
                rec.synonym_ids.filtered('active').mapped('name'))

    def name_get(self):
        return [(rec.id, '[%s] %s' % (rec.code or '?', rec.name)) for rec in self]

    # ------------------------------------------------------------------
    # Natural catalogue search (reqs 4-5): full-text over name/code/
    # description/synonyms, tokenised keyword matching + similar items.
    # ------------------------------------------------------------------
    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100,
                     name_get_uid=None):
        """Tokenised keyword search across name, code, description and
        synonyms: every whitespace token must match SOMEWHERE. Falls back
        to the standard behaviour for the negative/equality operators."""
        args = list(args or [])
        tokens = [t for t in (name or '').split() if t]
        if tokens and operator in ('ilike', 'like', '=ilike', '=like'):
            domain = []
            for token in tokens:
                domain += ['|', '|', '|',
                           ('name', operator, token),
                           ('code', operator, token),
                           ('description', operator, token),
                           ('synonym_ids.name', operator, token)]
            ids = self._search(domain + args, limit=limit,
                               access_rights_uid=name_get_uid)
            return ids
        return super()._name_search(
            name, args=args, operator=operator, limit=limit,
            name_get_uid=name_get_uid)

    @api.model
    def search_catalogue(self, query, company=None, context_type=None,
                         available_only=True, limit=20):
        """The requester's 'Search Catalogue': ranked matches over
        name/code/synonyms/description. Returns a recordset ordered by
        relevance (name/code hits rank above synonym/description hits)."""
        tokens = [t.lower() for t in (query or '').split() if t]
        if not tokens:
            return self.browse()
        domain = []
        for token in tokens:
            domain += ['|', '|', '|',
                       ('name', 'ilike', token),
                       ('code', 'ilike', token),
                       ('description', 'ilike', token),
                       ('synonym_ids.name', 'ilike', token)]
        candidates = self.search(domain)
        if available_only:
            candidates = candidates.filtered(
                lambda i: i.is_available_for(company, context_type))

        def score(item):
            hay_strong = ('%s %s' % (item.name or '', item.code or '')).lower()
            hay_weak = ('%s %s' % (item.description or '',
                                   item.synonym_text or '')).lower()
            s = 0
            for token in tokens:
                if token in hay_strong:
                    s += 3
                elif token in hay_weak:
                    s += 1
            return s
        return candidates.sorted(key=score, reverse=True)[:limit]

    def find_similar(self, limit=5):
        """Similar catalogue items: same category or overlapping keyword
        tokens — 'similar item recommendations' (req 4)."""
        self.ensure_one()
        my_tokens = set(
            (self.name or '').lower().split()
            + (self.synonym_text or '').lower().split())
        domain = [('id', '!=', self.id), ('state', '=', 'published')]
        pool = self.search(domain)
        if self.category:
            same_cat = pool.filtered(lambda i: i.category == self.category)
        else:
            same_cat = self.browse()

        def overlap(item):
            toks = set((item.name or '').lower().split()
                       + (item.synonym_text or '').lower().split())
            return len(my_tokens & toks)
        others = (pool - same_cat).sorted(key=overlap, reverse=True)
        ranked = same_cat.sorted(key=overlap, reverse=True) + others
        return ranked.filtered(
            lambda i: i.category == self.category or overlap(i))[:limit]

    def add_synonym(self, text, source='manual', request=None):
        """Append a searchable synonym/keyword (idempotent per item)."""
        self.ensure_one()
        text = (text or '').strip()
        if not text:
            return self.env['beast.catalogue.synonym']
        existing = self.synonym_ids.filtered(
            lambda s: (s.name or '').strip().lower() == text.lower())
        if existing:
            return existing
        return self.env['beast.catalogue.synonym'].create({
            'item_id': self.id, 'name': text, 'source': source,
            'source_request_id': request.id if request else False,
        })

    # ------------------------------------------------------------------
    # Inline provisional create (requester never blocked) + CM classify
    # ------------------------------------------------------------------
    @api.model
    def create_provisional(self, name, description=None, category=None,
                           spend_pool=None, company=None, one_time=False,
                           origin=None, uom=None):
        """Auto-create a usable catalogue item inline when a requester
        can't find a match. Published immediately (so it works right now)
        but flagged provisional / one-time for after-the-fact Category
        Manager classification. The submitted wording becomes a searchable
        keyword (keeps the keyword search rich). ``uom`` sets the item's unit
        of measure (so the line and future PRs inherit it)."""
        name = (name or '').strip()
        if not name:
            self.env['beast.error.code'].raise_error(
                'ATT-001',
                reason=_('A new item needs a name.'),
                required_action=_('Type what you are looking for.'))
        item = self.sudo().create({
            'name': name,
            'description': description or False,
            'category': category or False,
            'suggested_spend_pool_id': spend_pool and spend_pool.id or False,
            'company_ids': [(6, 0, company.ids)] if company else False,
            'item_class': 'one_time' if one_time else 'provisional',
            'provisional_origin': origin or False,
            'uom_id': uom.id if uom else False,
            'state': 'published',   # usable immediately
        })
        # the requester's own wording feeds the keyword/synonym search
        item.sudo().add_synonym(name, source='keyword')
        if description:
            item.sudo().add_synonym(description, source='keyword')
        self.env['beast.audit.event'].log(
            item._name, item.id, 'CAT-PROVISIONAL',
            new_value=item.item_class,
            reason=_('Provisional catalogue item auto-created inline%s: %s')
            % (origin and ' (%s)' % origin or '', name))
        # a Category-Manager task to classify it after the fact
        group = self.env.ref('beast_proc_core.group_role_category_manager',
                             raise_if_not_found=False)
        if group:
            # route to the SPECIFIC category manager who owns the spend-pool
            # node when set (gap [965]); else the whole role pool.
            owner = item.suggested_spend_pool_id.category_manager_id
            self.env['beast.task'].sudo().create({
                'name': _('Classify provisional item: %s') % item.display_name,
                'model_name': item._name, 'res_id': item.id,
                'role_group_id': group.id,
                'assignee_id': owner.id if owner else False,
                'description': _('A requester auto-created this item inline. '
                                 'Reclassify (fix category/pool), Add as a '
                                 'standard catalogue item, or mark it '
                                 'One-Time.'),
            })
        return item

    def action_classify_standard(self):
        """Category Manager: ADD / reclassify — the provisional item becomes
        a permanent standard catalogue item (edit its category/pool first to
        reclassify)."""
        self._check_publisher_role()
        for rec in self:
            rec.write({'item_class': 'standard'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-CLASSIFY', new_value='standard',
                reason=_('Provisional item classified as STANDARD (added to '
                         'the catalogue) by %s.') % self.env.user.name)
            rec._close_classify_task()
        return True

    def action_mark_one_time(self):
        """Category Manager: this was a one-off — keep it usable on its
        request but flag it not-reused (excluded from standard browse)."""
        self._check_publisher_role()
        for rec in self:
            rec.write({'item_class': 'one_time'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-CLASSIFY', new_value='one_time',
                reason=_('Item marked ONE-TIME (one-off, not reused) by %s.')
                % self.env.user.name)
            rec._close_classify_task()
        return True

    def _close_classify_task(self):
        self.ensure_one()
        self.env['beast.task'].sudo().search([
            ('model_name', '=', self._name), ('res_id', '=', self.id),
            ('status', 'not in', ('completed', 'cancelled'))]).write(
            {'status': 'completed'})

    # ------------------------------------------------------------------
    # Lifecycle — explicit, role-gated actions (master data, no engine)
    # ------------------------------------------------------------------
    def _check_publisher_role(self):
        if not self._beast_user_in_authority(
                'beast_proc_core.group_role_category_manager',
                param_key='catalogue.publish'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Publishing or archiving catalogue items requires the '
                         'Category Manager role.'),
                required_action=_('Route the item to a Category Manager for '
                                  'publication.'),
                owner=_('Category Manager'))

    def action_publish(self):
        self._check_publisher_role()
        for rec in self:
            republish = rec.state == 'archived' or rec.version > 1 or rec._was_published()
            vals = {'state': 'published'}
            if republish:
                vals['version'] = rec.version + 1
            rec.write(vals)
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-PUBLISH',
                new_value='published v%s' % rec.version,
                reason=_('Catalogue item published') if not republish
                else _('Catalogue item republished — version bumped'))
        return True

    def action_archive(self):
        """Explicit archive action (replaces the base active-field toggle —
        this model's lifecycle is the state field)."""
        self._check_publisher_role()
        for rec in self:
            rec.write({'state': 'archived'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-ARCHIVE', new_value='archived',
                reason=_('Catalogue item archived'))
        return True

    def _was_published(self):
        """A published audit event exists → any later publish is a REpublish."""
        self.ensure_one()
        return bool(self.env['beast.audit.event'].sudo().search_count([
            ('model_name', '=', self._name), ('res_id', '=', self.id),
            ('action_code', '=', 'CAT-PUBLISH')]))

    # ------------------------------------------------------------------
    # Availability — the single rule shared by ZCAT01 and PR submission
    # ------------------------------------------------------------------
    def is_available_for(self, company=None, context_type=None, on_date=None):
        self.ensure_one()
        company = company or self.env.company
        on_date = on_date or fields.Date.context_today(self)
        if self.state != 'published':
            return False
        if self.visible_from and on_date < self.visible_from:
            return False
        if self.visible_to and on_date > self.visible_to:
            return False
        if self.company_ids and company not in self.company_ids:
            return False
        if context_type and self.context_applicability not in ('both', context_type):
            return False
        return True


class BeastCatalogueItemSmartResolve(models.Model):
    _inherit = 'beast.catalogue.item'

    def resolve_smart_survey(self, context_type=None, company=None):
        """The item's OWN question set wins; otherwise the configurable
        smart-question sets resolve by category/context/company
        (merge plan 7.5)."""
        self.ensure_one()
        if self.smart_question_survey_id:
            return self.smart_question_survey_id
        return self.env['beast.smart.question.set'].sudo().resolve(
            category=self.category, context_type=context_type,
            company=company or self.env.company)


class BeastSmartQuestionSet(models.Model):
    """Configurable smart-question resolution (merge plan 7.5): when an
    item carries no question set of its own, the most specific matching
    row (category + context + company beats category-only beats global)
    supplies it."""
    _name = 'beast.smart.question.set'
    _description = 'BEAST PROC Smart Question Set'
    _order = 'id'

    name = fields.Char(required=True)
    survey_id = fields.Many2one('survey.survey', required=True,
                                ondelete='restrict')
    category = fields.Char(
        help="Catalogue category scope; empty = all categories.")
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    company_id = fields.Many2one(
        'res.company', help="Empty = all companies.")
    active = fields.Boolean(default=True)

    @api.model
    def resolve(self, category=None, context_type=None, company=None):
        rows = self.search([])
        if context_type:
            rows = rows.filtered(
                lambda r: r.context_applicability in ('both', context_type))
        if company:
            rows = rows.filtered(
                lambda r: not r.company_id or r.company_id == company)
        rows = rows.filtered(
            lambda r: not r.category or r.category == (category or ''))

        def specificity(row):
            return ((2 if row.category else 0)
                    + (1 if row.company_id else 0)
                    + (1 if row.context_applicability != 'both' else 0))
        rows = rows.sorted(key=specificity, reverse=True)
        return rows[:1].survey_id


class BeastCatalogueSynonym(models.Model):
    _name = 'beast.catalogue.synonym'
    _description = 'BEAST PROC Catalogue Synonym / Keyword'
    _order = 'item_id, id'

    item_id = fields.Many2one(
        'beast.catalogue.item', required=True, ondelete='cascade', index=True)
    name = fields.Char(required=True, string='Synonym / Keyword / Phrase')
    source = fields.Selection([
        ('manual', 'Manual'),
        ('merge', 'Merged request'),
        ('keyword', 'Keyword'),
    ], default='manual', required=True,
        help="Provenance: a merged new-item request retains its submitted "
             "wording here as a searchable synonym (the catalogue grows "
             "without duplicates).")
    source_request_id = fields.Many2one(
        'beast.catalogue.request', string='Source Request', readonly=True,
        help="The merged catalogue request this synonym came from.")
    active = fields.Boolean(default=True)
