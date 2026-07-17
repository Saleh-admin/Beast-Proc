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
    _inherit = ['analytic.account.mixin']
    _order = 'code'

    code = fields.Char(readonly=True, copy=False, index=True,
                       help="Assigned from the CAT/ sequence at creation.")
    name = fields.Char(required=True)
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
    suggested_spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Suggested Spend Pool',
        help="The procurement spend pool this item typically belongs to. "
             "Pre-fills the request's spend pool so routing, evaluation and "
             "governance resolve automatically from the catalogue.")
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

    def name_get(self):
        return [(rec.id, '[%s] %s' % (rec.code or '?', rec.name)) for rec in self]

    # ------------------------------------------------------------------
    # Lifecycle — explicit, role-gated actions (master data, no engine)
    # ------------------------------------------------------------------
    def _check_publisher_role(self):
        if self.env.su:
            return  # superuser bypass — standard Odoo semantics
        if not (self.env.user.has_group('beast_proc_core.group_role_category_manager')
                or self.env.user.has_group('beast_proc_core.group_beast_admin')):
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
