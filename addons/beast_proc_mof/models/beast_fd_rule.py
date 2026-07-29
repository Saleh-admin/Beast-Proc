# -*- coding: utf-8 -*-
"""Dimension resolution — GL-first (2026-07 redesign).

A dimension derives SOLELY from the GL account's GL Account Defaults
(``account.analytic.default``, the native multi-level-AA best-match engine)
crossed with the registry flags, plus the governed per-GL L2 override layer
(``beast.fd.gl.dimension`` curated lines).

The former L1 (context/department/category) / L3 (AA-group-sequence) RULE
LAYER is retired: its record fields, stricter-wins merge and specificity
ordering were removed once ``resolve_line`` stopped reading them. This model
remains as the resolution SERVICE (``resolve_line`` / ``validate_configuration``
and the Simulate wizard below); it holds no configuration records.

Every resolved rule set is snapshotted onto the transaction at submission
(version preservation): later config changes never mutate in-flight PRs.
"""
from odoo import api, fields, models, _

LAYER3_FLAG = 'beast_mof.enable_layer3'


class BeastFdRule(models.Model):
    _name = 'beast.fd.rule'
    _description = 'BEAST PROC Dimension Resolution (GL-first)'

    # ------------------------------------------------------------------
    # Resolution
    # ------------------------------------------------------------------
    @api.model
    def _layer3_enabled(self):
        return self.env['ir.config_parameter'].sudo().get_param(LAYER3_FLAG, 'False') \
            in ('True', 'true', '1')

    @api.model
    def _gl_default_record(self, gl_account, company=None, date=None,
                           product=None, partner=None):
        """The GL's best-match GL-Account-Defaults record. sudo: resolving
        dimension CONFIG is not user data (Ticket §8.2 — requesters hold no
        analytic ACLs). The dimension config (per-level group types + our
        curated lines) may live on EITHER an auto-assign default
        (is_default_domain=False) OR a "default domain" record
        (is_default_domain=True — the native home for per-level domain
        config). account_get filters on that flag, so we try BOTH and keep
        the match that actually carries dimension config."""
        if not gl_account:
            return self.env['account.analytic.default'].sudo()
        company = company or self.env.company
        Default = self.env['account.analytic.default'].sudo()
        date = date or fields.Date.context_today(self)
        # keep the accumulator SUDO too: recordset union keeps the LEFT
        # operand's env, so a plain-env accumulator silently strips the
        # sudo and the requester hits the accounting ACL on the reads
        # below (live finding: submit blew up on account.analytic.default)
        candidates = Default.browse()
        for as_domain in (False, True):
            rec = Default.account_get(
                product.id if product else None,
                partner.id if partner else None,
                gl_account.id, self.env.uid, date, company.id,
                as_domain=as_domain)
            if rec:
                candidates |= rec

        def _has_config(rec):
            if rec.beast_dimension_line_ids:
                return True
            return any(
                getattr(rec, 'analytic_group_type_id_%d' % i, False)
                or getattr(rec, 'boolean_account_%d' % i, False)
                for i in range(1, 11))
        return candidates.filtered(_has_config)[:1] or candidates[:1]

    # ------------------------------------------------------------------
    # THE canonical schema service (corrective handoff §3.1)
    # ------------------------------------------------------------------
    @api.model
    def resolve_schema(self, company=None, gl_account=None, context_type=None,
                       department=None, effective_date=None, product=None,
                       partner=None):
        """The ONE configured financial-dimension schema for a GL + context —
        every surface (PR, budget, clearance, transfers, PO, accounting
        prep) consumes THIS instead of reimplementing resolution.

        Precedence (§3.2): (1) the company MoF dimension tree is the
        BASELINE — every enabled, effective, company/context-scoped registry
        dimension applies with its tree mandate and value domain; (2) the
        GL's Account-Defaults record refines domains/static defaults (and
        ``is_tag_required`` strengthens the mandate); (3) the governed
        per-GL L2 curated lines are the REPLACEMENT set when present
        (production semantics, matching ``resolve_line``: covered dimensions
        carry the line's applicability/mandate/values; uncovered enabled
        dimensions do NOT apply under that GL). Explicit transaction values
        are the CALLER's to validate against this schema
        (``schema_missing`` / ``schema_conflicts``).

        NOTE the deliberate difference from legacy ``resolve_line``: with no
        GL (or no GL defaults record) the TREE BASELINE applies here
        (handoff §3.2), where ``resolve_line`` returns nothing-applicable.
        ``resolve_line`` keeps its behaviour for existing callers until each
        consumer migrates deliberately.

        Returns ``{'company_id', 'gl_account_id', 'effective_date',
        'dimensions': {level: spec}}`` — each spec carries ``code`` (stable
        identity), ``level``, ``label``, ``field``, ``applicable``,
        ``visible``, ``mandatory``, ``default``, ``domain`` and ``source``
        ('l1_tree' | 'analytic_default' | 'gl_exception' | 'none').
        """
        company = company or self.env.company
        effective_date = effective_date or fields.Date.context_today(self)
        dims = self.env['beast.fd.dimension'].get_enabled(
            company, context_type, effective_date)
        specs = {}
        for dim in dims:
            lvl = dim.level_index
            specs[lvl] = {
                'code': dim.code or 'DIM_%d' % lvl,
                'level': lvl,
                'label': dim.name,
                'field': dim.field_name
                or 'analytic_account_ids_level_%d' % lvl,
                'applicable': True, 'visible': True,
                'mandatory': dim.mandatory_default,
                'default': False,
                'domain': dim.value_domain(),
                'source': 'l1_tree',
            }
        default = self._gl_default_record(
            gl_account, company=company, date=effective_date,
            product=product, partner=partner) if gl_account else False
        if not default:
            return self._schema_result(company, gl_account, effective_date,
                                       specs)
        curated = default.sudo().beast_dimension_line_ids
        if curated:
            covered = set()
            for line in curated:
                dim = line.dimension_id
                lvl = dim.level_index
                covered.add(lvl)
                spec = specs.get(lvl)
                if spec is None:
                    # the GOVERNED per-GL exception may activate a dimension
                    # the L1 tree does not enable (S1g: richer GL schemas —
                    # a deviation, logged as FD-L2-DEVIATION by the L2 layer)
                    spec = specs[lvl] = {
                        'code': dim.code or 'DIM_%d' % lvl,
                        'level': lvl,
                        'label': dim.name,
                        'field': dim.field_name
                        or 'analytic_account_ids_level_%d' % lvl,
                        'applicable': False, 'visible': False,
                        'mandatory': False, 'default': False,
                        'domain': dim.value_domain(),
                        'source': 'gl_exception',
                    }
                if line.applicable:
                    # the per-GL row is the GL's LAW: it applies even when
                    # the tree row is disabled or context-scoped elsewhere
                    # (matches resolve_line, which never context-filters
                    # curated rows)
                    spec['applicable'] = True
                    spec['visible'] = True
                    spec['source'] = 'gl_exception'
                    spec['mandatory'] = line.mandatory_effective
                    if line.value_group_id:
                        spec['domain'] = [
                            ('group_id', '=', line.value_group_id.id)]
                    if line.default_account_id:
                        spec['default'] = line.default_account_id.id
                    elif getattr(default, 'boolean_account_%d' % lvl, False):
                        static_value = getattr(
                            default, 'analytic_account_ids_level_%d' % lvl,
                            False)
                        if static_value:
                            spec['default'] = static_value.id
                else:
                    # EXPLICIT per-GL exclusion — distinguishable (source)
                    # from a merely-uncovered dimension
                    spec.update(applicable=False, visible=False,
                                mandatory=False, source='gl_exception')
            for lvl, spec in specs.items():
                if lvl not in covered:
                    spec.update(applicable=False, visible=False,
                                mandatory=False, source='none')
            return self._schema_result(company, gl_account, effective_date,
                                       specs)
        # GL defaults with no curated lines: tree baseline + native
        # refinements (per-level group type domain, static account default,
        # is_tag_required mandate)
        require_all = bool(getattr(default, 'is_tag_required', False))
        for lvl, spec in specs.items():
            group_type = getattr(
                default, 'analytic_group_type_id_%d' % lvl, False)
            if group_type:
                spec['domain'] = [
                    ('group_id.analytical_group_type_id', '=',
                     group_type.id)]
                spec['source'] = 'analytic_default'
            if getattr(default, 'boolean_account_%d' % lvl, False):
                static_value = getattr(
                    default, 'analytic_account_ids_level_%d' % lvl, False)
                if static_value:
                    spec['default'] = static_value.id
                    spec['source'] = 'analytic_default'
            if require_all:
                spec['mandatory'] = True
        return self._schema_result(company, gl_account, effective_date,
                                   specs)

    @api.model
    def _schema_result(self, company, gl_account, effective_date, specs):
        return {
            'company_id': company.id,
            'gl_account_id': gl_account.id if gl_account else False,
            'effective_date': fields.Date.to_string(effective_date),
            'dimensions': specs,
        }

    @api.model
    def schema_by_code(self, schema):
        """The schema keyed by STABLE identity — the §5.2 mapping surface:
        cross-GL value transport matches by code, never by level."""
        return {spec['code']: spec
                for spec in schema['dimensions'].values()}

    @api.model
    def schema_missing(self, schema, values):
        """Mandatory + applicable dimensions with no value.
        ``values``: {level: record-or-id}. Returns the missing specs,
        level-ordered."""
        missing = []
        for lvl in sorted(schema['dimensions']):
            spec = schema['dimensions'][lvl]
            if spec['applicable'] and spec['mandatory'] \
                    and not (values or {}).get(
                        lvl, (values or {}).get(str(lvl))):
                missing.append(spec)
        return missing

    @api.model
    def assert_signature(self, lines, checkpoint, company=None,
                         context_type=None, reference=None):
        """§3.4 SERVER-SIDE enforcement — callable at EVERY control point
        (submission, award, PO readiness/confirm, transfer, accounting
        prep), not just PR submit. For each line: resolve the canonical
        schema for its EFFECTIVE GL and block on missing mandatory
        values, out-of-domain values, or populated non-applicable
        dimensions (§3.4 — stale values copied from another GL).
        Line models without dimension fields pass silently (nothing to
        validate)."""
        Error = self.env['beast.error.code']
        for line in lines:
            if 'analytic_account_ids_level_1' not in line._fields:
                continue
            gl = (line.effective_line_gl()
                  if hasattr(line, 'effective_line_gl')
                  else getattr(line, 'gl_account_id', False))
            schema = self.resolve_schema(
                company=company
                or getattr(line, 'company_id', False) or self.env.company,
                gl_account=gl or None, context_type=context_type)
            values = (line.effective_level_values()
                      if hasattr(line, 'effective_level_values')
                      else {lvl: line['analytic_account_ids_level_%d' % lvl]
                            for lvl in range(1, 11)
                            if 'analytic_account_ids_level_%d' % lvl
                            in line._fields
                            and line['analytic_account_ids_level_%d' % lvl]})
            missing = self.schema_missing(schema, values)
            conflicts = self.schema_conflicts(schema, values)
            if not (missing or conflicts):
                continue
            parts = []
            if missing:
                parts.append(_('missing mandatory dimension(s): %s')
                             % ', '.join(s['label'] for s in missing))
            for conflict in conflicts:
                label = (conflict['spec'] or {}).get(
                    'label', _('Level %d') % conflict['level'])
                parts.append(
                    _('%s: value outside the set GL %s allows')
                    % (label, gl and gl.code or '-')
                    if conflict['why'] == 'out_of_domain'
                    else _('%s carries a value although GL %s does not '
                           'apply it (stale copy?)')
                    % (label, gl and gl.code or '-'))
            Error.raise_error(
                'FD-001',
                reason=_('financial signature of line "%s" fails the %s '
                         'control point — %s.')
                % (line.display_name, checkpoint, '; '.join(parts)),
                required_action=_('Correct the line\'s GL/dimensions '
                                  '(governed correction), then retry — '
                                  'values are never silently dropped or '
                                  'remapped.'),
                owner=_('FP&A Reviewer / Budget Approver'),
                reference=reference or line.display_name)
        return True

    @api.model
    def schema_conflicts(self, schema, values):
        """Values that CONFLICT with the schema — populated on a
        non-applicable dimension, or outside the permitted domain. Conflicts
        are retained and flagged, never silently dropped (§3.3/§3.4).
        Returns [{'level', 'spec', 'value_id', 'why'}]."""
        AA = self.env['account.analytic.account'].sudo()
        conflicts = []
        for lvl, value in (values or {}).items():
            if not value:
                continue
            lvl = int(lvl)
            value_id = value.id if hasattr(value, 'id') else value
            spec = schema['dimensions'].get(lvl)
            if spec is None or not spec['applicable']:
                conflicts.append({'level': lvl, 'spec': spec,
                                  'value_id': value_id,
                                  'why': 'not_applicable'})
                continue
            domain = spec.get('domain')
            if domain and not AA.search_count(
                    [('id', '=', value_id)] + domain):
                conflicts.append({'level': lvl, 'spec': spec,
                                  'value_id': value_id,
                                  'why': 'out_of_domain'})
        return conflicts

    @api.model
    def resolve_line(self, company=None, context_applicability='corporate',
                     gl_account=None, category=None, product=None, partner=None,
                     date=None, dim0_account=None, department=None):
        """GL-FIRST resolution (2026-07 redesign — Spec: GL Account Defaults +
        registry unified). A dimension derives SOLELY from the GL account's
        GL Account Defaults (``account.analytic.default``, the native
        multi-level-AA best-match engine) crossed with the registry flags.

        The former L1 (context/department/category) and L3 (AA-group-sequence)
        layers are removed; their parameters (``context_applicability``,
        ``category``, ``dim0_account``, ``department``) are accepted but
        IGNORED so existing callers keep working unchanged.

        Returns ``{level_index: {'label','field','visible','mandatory',
        'default','domain','applicable'}}`` for the ENABLED dimensions. A
        dimension is ``applicable`` when the GL activates its level (a per-level
        analytic GROUP TYPE = the AAG/dynamic domain, or a STATIC account =
        fixed value). Only applicable dimensions are visible; whether an
        applicable dimension is mandatory is the REGISTRY's flag. No GL (or a
        GL with no defaults) ⇒ nothing applies.
        """
        company = company or self.env.company
        Dimension = self.env['beast.fd.dimension']
        result = {}
        default = self._gl_default_record(
            gl_account, company=company, date=date,
            product=product, partner=partner) if gl_account else False

        def _blank(dim):
            lvl = dim.level_index
            return lvl, {
                'label': dim.name,
                'field': dim.field_name or 'analytic_account_ids_level_%d' % lvl,
                'visible': False, 'mandatory': False, 'default': False,
                'domain': dim.value_domain(), 'applicable': False,
            }

        # No GL (or no matching GL rule) ⇒ nothing applies.
        if not default:
            for dim in Dimension.get_enabled(company):
                lvl, spec = _blank(dim)
                result[lvl] = spec
            return result

        curated = default.sudo().beast_dimension_line_ids
        if curated:
            # L2 GOVERNED SET: the per-GL curated dimension lines (auto-seeded
            # from the tree, then overridden by FP&A) drive the resolution.
            # Every applicable line's dimension applies — mandatory + value list
            # come from the line (overrides win over the tree). A line the buyer
            # removed (applicable=False) still emits a blank (not-applicable)
            # spec so callers see the level.
            covered = curated.mapped('dimension_id')
            for line in curated:
                dim = line.dimension_id
                lvl, spec = _blank(dim)
                if line.applicable:
                    spec['applicable'] = True
                    spec['visible'] = True
                    # mandatory: the L2 override, else inherit the tree (live).
                    spec['mandatory'] = line.mandatory_effective
                    # domain: the per-GL value-list override, else the registry
                    # group link (the tree's value set).
                    if line.value_group_id:
                        spec['domain'] = [
                            ('group_id', '=', line.value_group_id.id)]
                    # default: the line's static override, else the GL rule's
                    # native per-level static account (keeps the existing
                    # GL-defaults static-value mechanism working).
                    if line.default_account_id:
                        spec['default'] = line.default_account_id.id
                    elif getattr(default, 'boolean_account_%d' % lvl, False):
                        static_value = getattr(
                            default, 'analytic_account_ids_level_%d' % lvl,
                            False)
                        if static_value:
                            spec['default'] = static_value.id
                result[lvl] = spec
            # enabled tree dimensions the GL has no line for still appear.
            for dim in Dimension.get_enabled(company):
                if dim not in covered:
                    lvl, spec = _blank(dim)
                    result[lvl] = spec
            return result

        # FALLBACK — a legacy GL rule with no curated lines: the whole tree
        # applies (pre-curation behaviour). Domain from the GL rule's native
        # per-level group type (else the registry group link); default from the
        # GL rule's native per-level static account; mandatory from the registry
        # flag OR the GL rule's is_tag_required.
        require_all = bool(getattr(default, 'is_tag_required', False))
        for dim in Dimension.get_enabled(company):
            lvl, spec = _blank(dim)
            spec['applicable'] = True
            spec['visible'] = True
            spec['mandatory'] = dim.mandatory_default or require_all
            group_type = getattr(
                default, 'analytic_group_type_id_%d' % lvl, False)
            if group_type:
                spec['domain'] = [
                    ('group_id.analytical_group_type_id', '=', group_type.id)]
            if getattr(default, 'boolean_account_%d' % lvl, False):
                static_value = getattr(
                    default, 'analytic_account_ids_level_%d' % lvl, False)
                if static_value:
                    spec['default'] = static_value.id
            result[lvl] = spec
        return result

    @api.model
    def validate_configuration(self, company=None, context_applicability='corporate',
                               category=None):
        """Simulate-stage validation: a dimension resolving mandatory+hidden is
        a configuration error (must never surface at runtime)."""
        resolved = self.resolve_line(company=company,
                                     context_applicability=context_applicability,
                                     category=category)
        conflicts = [spec['label'] for spec in resolved.values()
                     if spec['mandatory'] and not spec['visible']]
        if conflicts:
            self.env['beast.error.code'].raise_error(
                'FD-001',
                reason=_('Configuration conflict: dimension(s) %s resolve to mandatory '
                         'AND hidden.') % ', '.join(conflicts),
                required_action=_('Adjust the rule layers so no mandatory dimension is '
                                  'hidden, then re-run Simulate.'),
                owner=_('Finance (Dimension Owner)'))
        return resolved


class BeastFdSimulate(models.TransientModel):
    """ZMOF01 simulation: pick sample line inputs → see which dimensions
    apply, which are mandatory, and the resulting cost string."""
    _name = 'beast.fd.simulate'
    _description = 'BEAST PROC Dimension Rule Simulation'

    company_id = fields.Many2one('res.company', required=True,
                                 default=lambda self: self.env.company)
    context_applicability = fields.Selection([
        ('corporate', 'Corporate'), ('event', 'Events')],
        default='corporate', required=True)
    gl_account_id = fields.Many2one('account.account', string='GL Account')
    category = fields.Char()
    department_id = fields.Many2one('hr.department', string='Department')
    product_id = fields.Many2one('product.product')
    partner_id = fields.Many2one('res.partner')
    dim0_account_id = fields.Many2one('account.analytic.account',
                                      string='Dimension 0 (native analytic)')
    result = fields.Text(readonly=True)

    def action_simulate(self):
        self.ensure_one()
        resolved = self.env['beast.fd.rule'].validate_configuration(
            company=self.company_id,
            context_applicability=self.context_applicability,
            category=self.category)
        resolved = self.env['beast.fd.rule'].resolve_line(
            company=self.company_id,
            context_applicability=self.context_applicability,
            gl_account=self.gl_account_id,
            category=self.category,
            product=self.product_id,
            partner=self.partner_id,
            dim0_account=self.dim0_account_id,
            department=self.department_id or None)
        lines = []
        for level in sorted(resolved):
            spec = resolved[level]
            lines.append('L%-2d %-30s visible=%-5s mandatory=%-5s default=%s' % (
                level, spec['label'], spec['visible'], spec['mandatory'],
                spec['default'] or '-'))
        lines.append('')
        lines.append('Layer 3 flag: %s' % (
            'ENABLED' if self.env['beast.fd.rule']._layer3_enabled() else 'off (default)'))
        self.result = '\n'.join(lines)
        self.env['beast.audit.event'].log(
            self._name, self.id, 'FD-SIMULATE',
            reason='ZMOF01 simulation run', new_value=self.result[:500])
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
