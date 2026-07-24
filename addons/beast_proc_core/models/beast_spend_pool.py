# -*- coding: utf-8 -*-
"""Spend Pool — a hierarchical spend CLASSIFICATION and analysis structure.

A Spend Pool groups similar corporate expenditure so Procurement can analyse
buying patterns, consolidate demand, grow framework/catalogue coverage,
negotiate volume, monitor supplier concentration and assign category
ownership. It is a **classification tree**, three organisational levels:

    Level 1 — Spend Domain      (broad corporate grouping)
    Level 2 — Spend Category    (related products/services)
    Level 3 — Spend Subcategory (catalogue grouping / analysis / ownership)

A Spend Pool is deliberately **NOT** the owner of the procurement route,
tender template or committee configuration. It may be used as a *matching
condition* by the routing engine (``beast.sourcing.case``) and the strategy
resolver (``beast.procurement.playbook``), but it never prescribes them. See
``docs/REENGINEERING_FIT_ASSESSMENT.md``.

Catalogue items classify against a single primary lowest-level node
(``beast.catalogue.item.suggested_spend_pool_id``, extended in the catalogue
module). Reporting roll-ups (item count, spend, suppliers, frameworks,
contracts, PR count) are exposed by the modules that own that data, extending
this model additively.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

#: the three classification levels, most-significant first.
POOL_LEVELS = [
    ('domain', 'Level 1 — Spend Domain'),
    ('category', 'Level 2 — Spend Category'),
    ('subcategory', 'Level 3 — Spend Subcategory'),
]
_LEVEL_INDEX = {'domain': 1, 'category': 2, 'subcategory': 3}

#: Evaluation execution modes (L1 spec §8). A resolved mode is a REQUESTED
#: execution shape, never permission to bypass policy — the per-route
#: policy floor below always wins when stricter.
EVALUATION_MODES = [
    ('inherit', 'Inherit'),
    ('full', 'Full policy scoring'),
    ('passfail', 'Pass/fail technical + commercial comparison'),
    ('commercial', 'Commercial comparison only'),
    ('none', 'No separate evaluation process'),
]
#: strictness ordering — higher = stricter
MODE_STRENGTH = {'none': 0, 'commercial': 1, 'passfail': 2, 'full': 3}
#: the mandatory policy floor per sourcing route (L1 spec §8: RFP/Tender
#: must retain full evaluation; RFQ may resolve to pass/fail + commercial;
#: framework/direct routes keep evidence-based controls without a
#: committee scorecard — eligibility, budget, DoA, price/contract
#: validation, award authority and audit are NEVER waived by any mode).
ROUTE_POLICY_FLOOR = {
    'rfp': 'full',
    'tender': 'full',
    'rfq': 'passfail',
    'framework_calloff': 'none',
    'direct_low': 'none',
    'direct_urgent': 'none',
}


class BeastSpendPool(models.Model):
    _name = 'beast.spend.pool'
    _description = 'BEAST PROC Spend Pool (spend classification)'
    _parent_name = 'parent_id'
    _parent_store = True
    _order = 'complete_name'
    _rec_name = 'complete_name'

    code = fields.Char(required=True, index=True, copy=False)
    name = fields.Char(required=True, translate=True)
    complete_name = fields.Char(
        'Full Classification', compute='_compute_complete_name',
        recursive=True, store=True)
    active = fields.Boolean(default=True)
    description = fields.Text()
    company_ids = fields.Many2many(
        'res.company', string='Companies',
        help="Empty = applies to every company.")

    # --- hierarchy ---
    level = fields.Selection(
        POOL_LEVELS, required=True, default='subcategory', index=True,
        help="Domain (L1) → Category (L2) → Subcategory (L3). Catalogue items "
             "classify against a subcategory.")
    parent_id = fields.Many2one(
        'beast.spend.pool', string='Parent', index=True, ondelete='cascade')
    parent_path = fields.Char(index=True, unaccent=False)
    child_ids = fields.One2many('beast.spend.pool', 'parent_id', 'Children')
    child_count = fields.Integer(compute='_compute_child_count')

    # --- requester selectability (R1, classification-first intake) ---
    selectable = fields.Boolean(
        default=True,
        help="Requesters may classify a PR line against this node. Untick "
             "to keep a node as a grouping/reporting level only — the "
             "hierarchical picker hides non-selectable nodes.")

    # --- evaluation mode (R1.8, L1 spec §8): configurable at any node,
    #     resolved most-specific-first, ALWAYS bounded by the route policy
    #     floor. Route execution profiles themselves stay on the existing
    #     procurement PLAYBOOK (spec §10: never a second routing engine).
    evaluation_mode = fields.Selection(
        EVALUATION_MODES, default='inherit', required=True,
        help="Requested evaluation execution shape for requirements "
             "classified here. 'Inherit' walks up the tree; a catalogue "
             "item may override. The resolved value never bypasses the "
             "mandatory per-route policy floor (RFP/Tender keep full "
             "scoring).")

    # --- ownership & taxonomy (L1 spec §2: the top-level Spend Domain is
    #     the procurement-control anchor; ownership fields apply there and
    #     may be refined on descendants) ---
    category_manager_id = fields.Many2one(
        'res.users', string='Category Manager',
        help="Owns sourcing strategy and consolidation for this node.")
    procurement_lead_id = fields.Many2one(
        'res.users', string='Procurement Lead',
        help="Procurement execution lead for this classification "
             "(L1 spec §2 — Ownership).")
    estimation_coordinator_id = fields.Many2one(
        'res.users', string='Operational Estimation Coordinator',
        help="Coordinates internal operational estimation for requirements "
             "classified here (estimation spec §6.6).")
    external_code = fields.Char(
        string='External Taxonomy Code',
        help="Reference code from an external taxonomy (e.g. UNSPSC).")
    unspsc_segment = fields.Char(string='UNSPSC Segment (ref)')

    # --- search keywords / synonyms ---
    keyword_ids = fields.One2many(
        'beast.spend.pool.keyword', 'pool_id', string='Search Keywords')
    keyword_text = fields.Char(
        compute='_compute_keyword_text', store=True,
        help="Flattened keyword index for fuzzy search.")

    # --- reporting roll-ups (own data only; cross-module figures are added by
    #     the owning modules extending this model) ---
    pr_count = fields.Integer(
        string='Purchase Requests', compute='_compute_pr_count')

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'Spend Pool code must be unique.'),
    ]

    # ------------------------------------------------------------------ computes
    @api.depends('name', 'code', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for rec in self:
            if rec.parent_id:
                rec.complete_name = '%s / %s' % (
                    rec.parent_id.complete_name, rec.name or rec.code)
            else:
                rec.complete_name = rec.name or rec.code

    @api.depends('child_ids')
    def _compute_child_count(self):
        for rec in self:
            rec.child_count = len(rec.child_ids)

    @api.depends('keyword_ids.name', 'name', 'code')
    def _compute_keyword_text(self):
        for rec in self:
            parts = [rec.name or '', rec.code or '']
            parts += rec.keyword_ids.mapped('name')
            rec.keyword_text = ' '.join(p for p in parts if p).lower()

    def _compute_pr_count(self):
        """Overridden/complemented by modules that hold the PR model. Base
        implementation counts requests classified against this node (or, for a
        parent, any descendant) when the PR model is present."""
        PR = self.env.get('beast.proc.request')
        for rec in self:
            if not PR:
                rec.pr_count = 0
                continue
            node_ids = rec.descendant_ids().ids
            rec.pr_count = PR.search_count(
                [('spend_pool_id', 'in', node_ids)])

    # ------------------------------------------------------------------ helpers
    def name_get(self):
        result = []
        for rec in self:
            label = rec.complete_name or rec.name or rec.code
            result.append((rec.id, '[%s] %s' % (rec.code, label)
                           if rec.code else label))
        return result

    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100,
                     name_get_uid=None):
        args = list(args or [])
        tokens = [t for t in (name or '').split() if t]
        if tokens and operator in ('ilike', 'like', '=ilike', '=like'):
            domain = []
            for token in tokens:
                domain += ['|', '|', '|',
                           ('name', operator, token),
                           ('code', operator, token),
                           ('complete_name', operator, token),
                           ('keyword_text', operator, token)]
            ids = self._search(domain + args, limit=limit,
                               access_rights_uid=name_get_uid)
            return ids
        return super()._name_search(
            name, args=args, operator=operator, limit=limit,
            name_get_uid=name_get_uid)

    def resolve_evaluation_mode(self, route_code=None, catalogue_item=None):
        """THE evaluation-mode resolution (L1 spec §8), with its snapshot.

        Most specific explicit value wins:
        ``catalogue item → this node → nearest configured ancestor → L1``
        — then the ROUTE POLICY FLOOR bounds the result: a weaker
        requested mode is reported as a CONFLICT (the release gate blocks
        on it); the effective mode is raised to the floor.

        Returns ``{'configured', 'winning_level', 'route_floor',
        'requested', 'effective', 'conflict'}`` — the snapshot the
        transaction freezes (acceptance #15: resolution evidence
        identifies the winning level and the policy floor)."""
        self.ensure_one()
        configured = winning = None
        item_mode = catalogue_item and getattr(
            catalogue_item, 'evaluation_mode', 'inherit') or 'inherit'
        if item_mode != 'inherit':
            configured, winning = item_mode, 'catalogue_item'
        else:
            node = self
            while node:
                if node.evaluation_mode != 'inherit':
                    configured, winning = node.evaluation_mode, node.code
                    break
                node = node.parent_id
        floor = ROUTE_POLICY_FLOOR.get(route_code or '')
        requested = configured or floor or 'full'
        conflict = bool(
            floor is not None
            and MODE_STRENGTH[requested] < MODE_STRENGTH[floor])
        return {
            'configured': configured,
            'winning_level': winning,
            'route_floor': floor,
            'requested': requested,
            'effective': floor if conflict else requested,
            'conflict': conflict,
        }

    def assert_evaluation_mode_allowed(self, route_code=None,
                                       catalogue_item=None):
        """Release-gate helper: a requested mode weaker than the route's
        policy floor BLOCKS (L1 spec §8) — the caller offers the split /
        route-change / authorized-deviation alternatives."""
        self.ensure_one()
        resolution = self.resolve_evaluation_mode(
            route_code=route_code, catalogue_item=catalogue_item)
        if resolution['conflict']:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Configured evaluation mode conflicts with '
                         'mandatory policy controls: "%s" (from %s) is '
                         'weaker than the %s route\'s policy floor '
                         '"%s".') % (resolution['requested'],
                                     resolution['winning_level'],
                                     route_code,
                                     resolution['route_floor']),
                required_action=_('Use the mandatory evaluation, split the '
                                  'affected line into a compatible '
                                  'package, change to a valid '
                                  'evidence-based route, or initiate an '
                                  'expressly authorized policy '
                                  'deviation.'),
                owner=_('Head of Procurement'),
                reference=self.display_name)
        return resolution

    def top_domain(self):
        """The L1 Spend Domain this node belongs to (self when already a
        domain). The L1 domain is the financial and procurement-control
        anchor: the default GL and the hidden fallback product live ONLY
        there (extended additively by the modules owning those concepts);
        descendants inherit (L1 spec §2, master handoff §4.1)."""
        self.ensure_one()
        node = self
        while node.parent_id:
            node = node.parent_id
        return node

    def descendant_ids(self):
        """This node plus every descendant (for roll-ups and playbook
        matching keyed on a parent domain/category)."""
        return self.search([('id', 'child_of', self.ids)]) if self else self

    def ancestor_and_self_ids(self):
        """This node plus every ancestor (a playbook keyed on a parent matches
        a child)."""
        self.ensure_one()
        ids, node = [], self
        while node:
            ids.append(node.id)
            node = node.parent_id
        return ids

    # ------------------------------------------------------------------ guards
    @api.constrains('parent_id')
    def _check_pool_recursion(self):
        if not self._check_recursion():
            raise ValidationError(
                _("A Spend Pool cannot be its own ancestor."))

    @api.constrains('parent_id', 'level')
    def _check_level_consistency(self):
        for rec in self:
            if rec.parent_id:
                pidx = _LEVEL_INDEX[rec.parent_id.level]
                if _LEVEL_INDEX[rec.level] != pidx + 1:
                    raise ValidationError(_(
                        "'%s' is a %s but its parent '%s' is a %s — a node "
                        "must sit exactly one level below its parent "
                        "(Domain → Category → Subcategory).")
                        % (rec.name, dict(POOL_LEVELS)[rec.level],
                           rec.parent_id.name,
                           dict(POOL_LEVELS)[rec.parent_id.level]))
            elif rec.level != 'domain':
                raise ValidationError(_(
                    "'%s' is a %s but has no parent — only a Spend Domain "
                    "(Level 1) may be a root.")
                    % (rec.name, dict(POOL_LEVELS)[rec.level]))

    def action_view_pr(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Purchase Requests — %s') % self.display_name,
            'res_model': 'beast.proc.request',
            'view_mode': 'tree,form',
            'domain': [('spend_pool_id', 'in', self.descendant_ids().ids)],
        }


class BeastSpendPoolKeyword(models.Model):
    _name = 'beast.spend.pool.keyword'
    _description = 'BEAST PROC Spend Pool Search Keyword'
    _order = 'pool_id, id'

    pool_id = fields.Many2one(
        'beast.spend.pool', required=True, ondelete='cascade', index=True)
    name = fields.Char(required=True, string='Keyword / Synonym')
    active = fields.Boolean(default=True)
