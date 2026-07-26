# -*- coding: utf-8 -*-
"""Financial-dimension registry (Spec v3 §5, D4).

A governance layer OVER the existing analytic substrate — it never replaces
the type mechanism of `multilevel_analytic_accounting`, it maps onto it:

* one registry row per level (1–10); the row's analytic group / group type
  defines the dimension's value set;
* 3 rows enabled at seed (mirroring today's live levels 1–3); enabling a
  4th–10th is pure configuration — the columns pre-exist (mixin), disabled
  dimensions are invisible and never mandatory anywhere;
* business labels — requesters never see the term "Analytic Account"
  (Ticket §8.2);
* cost-string composition order; the JE always carries the individual level
  values, never the concatenated string (D10/A4);
* maker-checker through the core configuration engine (`version_id`).
"""
import json

from lxml import etree

from odoo import api, fields, models, _

from .analytic_mixin_ext import BEAST_LEVEL_RANGE


class BeastFdDimension(models.Model):
    _name = 'beast.fd.dimension'
    _description = 'BEAST PROC Financial Dimension'
    _order = 'sequence, level_index'

    sequence = fields.Integer(default=10)
    name = fields.Char(
        string='Business Label', required=True,
        help="Label shown to requesters (never 'Analytic Account').")
    code = fields.Char(
        string='Stable Code', index=True, copy=False,
        help="The dimension's STABLE identity (corrective handoff §5.2): "
             "configuration and cross-GL mapping key by MEANING "
             "(COST_CENTRE, DEPARTMENT, EVENT, ...) — the business label "
             "stays freely renamable and the level stays storage. "
             "Auto-derived (DIM_<level>) when not set explicitly.")
    level_index = fields.Integer(
        required=True,
        help="The mixin level (1..10) this dimension governs. Levels 1–8 are the "
             "existing live fields; 9–10 were added by BEAST.")
    field_name = fields.Char(compute='_compute_field_name', store=True)
    group_type_id = fields.Many2one(
        'account.analytic.group.type', string='Group Type',
        help="Maps onto the existing type mechanism: groups of this type hold the "
             "dimension's values.")
    analytic_group_ids = fields.Many2many(
        'account.analytic.group', string='Value Groups',
        help="Explicit analytic groups whose accounts are this dimension's values "
             "(finer than, and additional to, the group type).")
    enabled = fields.Boolean(
        default=False,
        help="Disabled dimensions are hidden and never mandatory anywhere.")
    mandatory_default = fields.Boolean(
        default=False, help="Baseline mandate; refined by the rule layers (§5.3).")
    cost_string_include = fields.Boolean(default=False)
    cost_string_seq = fields.Integer(default=10)
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    company_ids = fields.Many2many('res.company', string='Companies',
                                   help="Empty = all companies.")
    effective_from = fields.Date()
    effective_to = fields.Date()
    version_id = fields.Many2one('beast.config.version', string='Configuration Version')
    source_mode = fields.Selection([
        ('odoo', 'Odoo Analytic (native)'),
        ('fd_master', 'FD Master (external list)'),
        ('crosswalk', 'Crosswalk (mapped codes)'),
    ], default='odoo', required=True,
        help="Merge plan 7.5: where this dimension's values COME FROM. "
             "'odoo' = native analytic accounts; 'fd_master' = an external "
             "master list mirrored into analytic accounts; 'crosswalk' = "
             "external codes mapped through the crosswalk engine.")
    crosswalk_ids = fields.One2many(
        'beast.fd.crosswalk', 'dimension_id', string='Crosswalk')
    notes = fields.Text()

    def resolve_crosswalk(self, external_code):
        """Merge plan 7.5 crosswalk engine: external code -> internal
        analytic account. Unknown codes raise FD guidance instead of
        silently dropping the value."""
        self.ensure_one()
        code = (external_code or '').strip()
        row = self.crosswalk_ids.filtered(
            lambda c: c.external_code == code and c.active)[:1]
        if not row:
            self.env['beast.error.code'].raise_error(
                'COST-001',
                reason=_('external code "%s" has no crosswalk row on '
                         'dimension %s.') % (code, self.name),
                required_action=_('Add the crosswalk mapping (or use '
                                  'Request Config Fix) before retrying '
                                  'the integration.'),
                owner=_('FP&A / Administrator'),
                reference=self.name)
        return row.analytic_account_id

    def action_request_config_fix(self):
        """Merge plan 7.5: anyone hitting a wrong/missing dimension
        configuration files a FIX REQUEST — a worklist task for the
        admins, audited FD-CONFIG-FIX."""
        admin = self.env.ref('beast_proc_core.group_beast_admin',
                             raise_if_not_found=False)
        Task = self.env['beast.task'].sudo()
        for rec in self:
            Task.create({
                'name': _('Config fix requested — dimension %s (L%d)')
                        % (rec.name, rec.level_index),
                'model_name': rec._name, 'res_id': rec.id,
                'role_group_id': admin and admin.id or False,
                'sla_hours': 16,
                'deadline': Task.add_working_hours(
                    fields.Datetime.now(), 16),
                'description': _('Requested by %s — review the '
                                 'dimension/rule configuration.')
                               % self.env.user.name,
            })
            self.env['beast.audit.event'].sudo().log(
                rec._name, rec.id, 'FD-CONFIG-FIX',
                reason=_('Configuration fix requested by %s on dimension '
                         '%s.') % (self.env.user.name, rec.name))
        return True

    _sql_constraints = [
        ('level_uniq', 'unique(level_index)', 'One registry row per level.'),
        ('code_uniq', 'unique(code)', 'Stable dimension codes must be unique.'),
        ('level_range', 'CHECK (level_index >= 1 AND level_index <= 10)',
         'Level must be between 1 and 10.'),
    ]

    # ------------------------------------------------------------------
    # Stable identity (handoff §5.2): meaning-keyed, never level-keyed
    # ------------------------------------------------------------------
    # matches the seeded registry labels; DIM_<n> only for a row created
    # outside the seed without an explicit code
    _DEFAULT_LEVEL_CODES = {
        1: 'COST_CENTRE', 2: 'DEPARTMENT', 3: 'EVENT_PROJECT',
        4: 'CATEGORY', 5: 'LOCATION', 6: 'FUNDING_SOURCE',
        7: 'STRATEGIC_INITIATIVE', 8: 'INTERCOMPANY', 9: 'EVENT',
        10: 'SUB_EVENT'}

    @api.model
    def _default_code_for_level(self, level):
        return self._DEFAULT_LEVEL_CODES.get(level, 'DIM_%d' % level)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code') and vals.get('level_index'):
                vals['code'] = self._default_code_for_level(
                    vals['level_index'])
        return super().create(vals_list)

    def init(self):
        # stable-code backfill for UPGRADED databases whose registry rows
        # predate the field (runs before the unique constraint is applied)
        self._cr.execute(
            "SELECT id, level_index FROM beast_fd_dimension "
            "WHERE code IS NULL OR code = ''")
        for row_id, level in self._cr.fetchall():
            self._cr.execute(
                "UPDATE beast_fd_dimension SET code = %s WHERE id = %s",
                (self._default_code_for_level(level), row_id))

    @api.model
    def by_code(self, code):
        """The registry row for a stable code (empty when unknown)."""
        return self.search([('code', '=', code)], limit=1)

    @api.model
    def level_for_code(self, token):
        """Level index for a stable code OR a numeric token — the single
        place configuration references (key levels, funding-source
        dimension, ...) translate identity to storage. None when unknown."""
        token = (token or '').strip()
        if token.isdigit():
            return int(token)
        return self.by_code(token).level_index or None

    @api.constrains('enabled', 'group_type_id', 'analytic_group_ids')
    def _check_group_link(self):
        """The tree invariant: every ENABLED dimension MUST be linked to an
        analytic account group (a group type or explicit value groups) — its
        value set. A dimension with no group has an unconstrained domain, which
        the GL-first model forbids."""
        for rec in self:
            if rec.enabled and not (rec.group_type_id or rec.analytic_group_ids):
                self.env['beast.error.code'].raise_error(
                    'FD-001',
                    reason=_('dimension "%s" is enabled but not linked to an '
                             'analytic account group — every dimension must '
                             'define its value set.') % rec.name,
                    required_action=_('Set the Group Type or the Value Groups '
                                      'on the dimension, or disable it.'),
                    owner=_('Finance (Dimension Owner)'),
                    reference=rec.name)

    @api.depends('level_index')
    def _compute_field_name(self):
        for rec in self:
            rec.field_name = 'analytic_account_ids_level_%d' % rec.level_index

    @api.model
    def _beast_backfill_group_link(self):
        """Idempotent post-seed backfill: link any ENABLED dimension that has no
        analytic-group link to the BEAST default group type, so the tree
        invariant (_check_group_link) holds on UPGRADED databases where the
        seeded rows predate the mandatory link (noupdate rows are not rewritten
        by the seed). Fresh installs get the link inline on the seed records."""
        gt = self.env.ref('beast_proc_mof.aag_type_beast',
                          raise_if_not_found=False)
        if not gt:
            return False
        orphans = self.sudo().search([
            ('enabled', '=', True),
            ('group_type_id', '=', False),
            ('analytic_group_ids', '=', False)])
        if orphans:
            orphans.write({'group_type_id': gt.id})
        return True

    def _is_effective(self, on_date=None):
        self.ensure_one()
        on_date = on_date or fields.Date.context_today(self)
        return ((not self.effective_from or self.effective_from <= on_date)
                and (not self.effective_to or on_date <= self.effective_to))

    @api.model
    def get_enabled(self, company=None, context_applicability=None, on_date=None):
        """The active dimension set for a company/context — the single source
        every screen, validation and report uses."""
        company = company or self.env.company
        dims = self.search([('enabled', '=', True)])
        dims = dims.filtered(lambda d: d._is_effective(on_date))
        dims = dims.filtered(lambda d: not d.company_ids or company in d.company_ids)
        if context_applicability:
            dims = dims.filtered(
                lambda d: d.context_applicability in ('both', context_applicability))
        return dims

    def value_domain(self):
        """Selection domain for this dimension's values. Locked analytic
        accounts are excluded through the existing wt_analytic_lock behavior
        (R-005) — callers pass context {'hide_locked_analytic': True}."""
        self.ensure_one()
        domain = []
        if self.analytic_group_ids:
            domain = [('group_id', 'in', self.analytic_group_ids.ids)]
        elif self.group_type_id:
            domain = [('group_id.analytical_group_type_id', '=', self.group_type_id.id)]
        return domain

    @api.model
    def _beast_relabel_arch(self, arch_string, context_field=None):
        """Rewrite EVERY ``analytic_account_ids_level_N`` field node in a view
        arch: set its label to the dimension's business name and its value
        domain to the dimension's analytic group (its own AA values); hide the
        node for a disabled/ineffective dimension. THE canonical relabeler,
        shared by every surface that shows dimension fields (the former PR and
        apply-common forks are merged here).

        ``context_field``: name of the record's context selector (e.g.
        ``context_type``) — when given, a context-scoped dimension (registry
        ``context_applicability`` != 'both') is shown only in its applicable
        context; inside an embedded subview the selector is reached through
        ``parent.<context_field>``.

        Returns the rewritten arch string; a no-op if there are no level fields.
        """
        if 'analytic_account_ids_level_' not in (arch_string or ''):
            return arch_string
        dims = {d.level_index: d for d in self.sudo().search([])}
        arch = etree.fromstring(arch_string)
        for node in arch.xpath(
                "//field[starts-with(@name, 'analytic_account_ids_level_')]"):
            try:
                level = int(node.get('name').rsplit('_', 1)[1])
            except (ValueError, TypeError, AttributeError):
                continue
            dim = dims.get(level)
            in_tree = any(a.tag == 'tree' for a in node.iterancestors())
            modifiers = json.loads(node.get('modifiers') or '{}')
            if not (dim and dim.enabled and dim._is_effective()):
                modifiers['column_invisible' if in_tree else 'invisible'] = True
                node.set('optional', 'hide')
            else:
                node.set('string', dim.name)
                domain = dim.value_domain()
                if domain:
                    node.set('domain', str(domain))
                if context_field and not in_tree \
                        and dim.context_applicability != 'both':
                    in_subview = any(a.tag == 'field'
                                     for a in node.iterancestors())
                    modifiers['invisible'] = [
                        ('parent.%s' % context_field if in_subview
                         else context_field,
                         '!=' if dim.context_applicability == 'event'
                         else '=', 'event')]
            node.set('modifiers', json.dumps(modifiers))
        return etree.tostring(arch, encoding='unicode')

    # ------------------------------------------------------------------
    # Cost string (D10/A4: display & reporting only)
    # ------------------------------------------------------------------
    @api.model
    def compose_cost_string(self, record, company=None, context_applicability=None,
                            separator='-', resolved=None):
        """Compose the cost string from a record carrying the level fields.

        Returns (full, short, complete): full uses code+name, short codes only;
        complete is False when an included dimension has no value.

        GL-first: when ``resolved`` (the resolve_line output) is given, only the
        dimensions the GL makes APPLICABLE are composed — an included-but-not-
        applicable dimension must not appear or mark the string incomplete.
        """
        dims = self.get_enabled(company).filtered(
            'cost_string_include').sorted(key=lambda d: (d.cost_string_seq, d.level_index))
        if resolved is not None:
            applicable = {int(lvl) for lvl, spec in resolved.items()
                          if spec.get('applicable')}
            dims = dims.filtered(lambda d: d.level_index in applicable)
        full_parts, short_parts, complete = [], [], True
        for dim in dims:
            account = record[dim.field_name] if dim.field_name in record._fields else False
            if account:
                # sudo: composing the display string must not require the
                # requester to hold analytic-accounting read ACLs (§8.2 —
                # requesters never interact with raw analytic records).
                account = account.sudo()
                code = account.code or account.name
                short_parts.append(code)
                full_parts.append('%s:%s' % (dim.name, code))
            else:
                short_parts.append('??')
                full_parts.append('%s:??' % dim.name)
                complete = False
        return separator.join(full_parts), separator.join(short_parts), complete

    # ------------------------------------------------------------------
    # PR-level mandatory enforcement (D4 — the ONLY enforcement point)
    # ------------------------------------------------------------------
    @api.model
    def check_line_dimensions(self, line_record, resolved_rules, reference=None):
        """Blocking validation used at PR submission ONLY (client note 1).
        PO and bill lines inherit values without BEAST re-enforcement, and
        non-PO bills keep today's behavior — never call this for them.

        :param resolved_rules: {level_index: {'mandatory': bool, 'visible': bool, ...}}
                               — the SNAPSHOTTED rule resolution for the line.
        """
        for level, rule in sorted(resolved_rules.items()):
            if not rule.get('mandatory'):
                continue
            field = 'analytic_account_ids_level_%d' % int(level)
            if field in line_record._fields and not line_record[field]:
                self.env['beast.error.code'].raise_error(
                    'FD-001',
                    dimension=rule.get('label', _('Level %s') % level),
                    reference=reference or line_record.display_name)
        return True


class BeastFdCrosswalk(models.Model):
    """External-code -> analytic-account mapping (merge plan 7.5): the
    crosswalk engine integrations resolve through when a dimension's
    source is an external coding scheme."""
    _name = 'beast.fd.crosswalk'
    _description = 'BEAST PROC FD Crosswalk Row'
    _order = 'dimension_id, external_code'

    dimension_id = fields.Many2one(
        'beast.fd.dimension', required=True, ondelete='cascade',
        index=True)
    external_code = fields.Char(required=True, index=True)
    external_label = fields.Char()
    analytic_account_id = fields.Many2one(
        'account.analytic.account', required=True, ondelete='restrict')
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('dimension_code_uniq', 'unique(dimension_id, external_code)',
         'One crosswalk row per external code and dimension.'),
    ]
