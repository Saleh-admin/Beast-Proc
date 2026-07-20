# -*- coding: utf-8 -*-
"""L2 per-GL dimension rule — the governed override layer over the tree (L1).

Each GL Account Default (``account.analytic.default``) carries a curated set of
dimension lines, one per dimension. The set is AUTO-SEEDED from the registry
"tree" (``beast.fd.dimension``) — every enabled dimension, mandatory taken from
the tree's ``mandatory_default``. FP&A may then OVERRIDE per GL: make a dimension
non-mandatory, remove it (untick ``applicable``), add one, or change its value
list. Overrides win over the tree, take effect immediately, and every deviation
from the tree is LOGGED (``FD-L2-DEVIATION``) — never blocked, no approval.
"""
from odoo import api, fields, models, _

DEVIATION_KINDS = [
    ('none', 'Aligned to tree'),
    ('removed', 'Removed (not applicable)'),
    ('added', 'Added (disabled/absent in tree)'),
    ('mandatory', 'Mandatory overridden'),
    ('value', 'Value list changed'),
]

MANDATORY_MODES = [
    ('inherit', 'Inherit (tree)'),
    ('mandatory', 'Mandatory'),
    ('optional', 'Optional'),
]


class BeastFdGlDimension(models.Model):
    _name = 'beast.fd.gl.dimension'
    _description = 'BEAST PROC GL Dimension Rule (L2 per-GL override)'
    _order = 'default_id, dimension_id'

    default_id = fields.Many2one(
        'account.analytic.default', string='GL Rule', required=True,
        ondelete='cascade', index=True)
    dimension_id = fields.Many2one(
        'beast.fd.dimension', string='Dimension', required=True,
        ondelete='cascade', index=True)
    level_index = fields.Integer(
        related='dimension_id.level_index', store=True, readonly=True)
    applicable = fields.Boolean(
        string='Applies', default=True,
        help="Untick to REMOVE this dimension for this GL (a deviation from "
             "the tree).")
    mandatory_override = fields.Selection(
        MANDATORY_MODES, string='Mandatory', default='inherit', required=True,
        help="Inherit = follow the tree's mandatory default (live). Set "
             "Mandatory/Optional to override the tree for this GL (a logged "
             "deviation).")
    mandatory_effective = fields.Boolean(
        compute='_compute_mandatory_effective', string='Mandatory (effective)',
        help="The resolved mandatory state: the override, else the tree's "
             "mandatory default.")
    value_group_id = fields.Many2one(
        'account.analytic.group', string='Value List (override)',
        help="Per-GL override of the dimension's value list. Empty = use the "
             "tree's group.")
    default_account_id = fields.Many2one(
        'account.analytic.account', string='Static Value (override)',
        help="Optional fixed value auto-set for this GL. Must belong to the "
             "override value list when one is set.")
    is_deviation = fields.Boolean(
        compute='_compute_deviation', store=True, string='Deviation')
    deviation_kind = fields.Selection(
        DEVIATION_KINDS, compute='_compute_deviation', store=True,
        string='Deviation Kind', default='none')
    deviation_reason = fields.Char(
        string='Deviation Reason',
        help="Optional justification recorded with the deviation audit.")

    _sql_constraints = [
        ('gl_dimension_uniq', 'unique(default_id, dimension_id)',
         'A dimension appears once per GL rule.'),
    ]

    def name_get(self):
        return [(r.id, '%s / %s' % (
            r.default_id.account_id.code or r.default_id.display_name,
            r.dimension_id.name)) for r in self]

    @api.depends('mandatory_override', 'dimension_id.mandatory_default')
    def _compute_mandatory_effective(self):
        for rec in self:
            if rec.mandatory_override == 'mandatory':
                rec.mandatory_effective = True
            elif rec.mandatory_override == 'optional':
                rec.mandatory_effective = False
            else:  # inherit — follow the tree (live)
                rec.mandatory_effective = rec.dimension_id.mandatory_default

    # ------------------------------------------------------------------
    # Deviation-from-the-tree computation (L1 baseline = the registry row).
    # Only an EXPLICIT L2 edit is a deviation; an un-overridden line that
    # merely inherits the tree is aligned (tree changes are not deviations).
    # ------------------------------------------------------------------
    @api.depends('applicable', 'mandatory_override', 'value_group_id',
                 'default_account_id', 'dimension_id.enabled')
    def _compute_deviation(self):
        for rec in self:
            dim = rec.dimension_id
            kind = 'none'
            if not rec.applicable:
                # removing a tree dimension is a deviation; removing one the
                # tree doesn't enable is simply aligned (absent both places).
                kind = 'removed' if dim.enabled else 'none'
            elif not dim.enabled:
                kind = 'added'  # applies here but disabled in the tree
            elif rec.value_group_id or rec.default_account_id:
                kind = 'value'
            elif rec.mandatory_override != 'inherit':
                kind = 'mandatory'
            rec.deviation_kind = kind
            rec.is_deviation = kind != 'none'

    # ------------------------------------------------------------------
    # Deviation logging (log-only; never blocks — user decision)
    # ------------------------------------------------------------------
    def _log_deviations(self, previous=None):
        """Audit each row that IS a deviation from the tree. ``previous`` maps
        row-id -> prior deviation_kind so we only log genuine transitions on
        write (create logs any deviation)."""
        Audit = self.env['beast.audit.event'].sudo()
        for rec in self:
            if not rec.is_deviation:
                continue
            if previous is not None and previous.get(rec.id) == rec.deviation_kind:
                continue
            gl = rec.default_id.account_id
            Audit.log(
                'account.analytic.default', rec.default_id.id,
                'FD-L2-DEVIATION',
                new_value='%s: %s' % (rec.dimension_id.name,
                                      rec.deviation_kind),
                reason=_('GL %s — dimension "%s" deviates from the tree (%s)%s. '
                         'By %s.')
                       % (gl.code or gl.display_name or _('(GL rule)'),
                          rec.dimension_id.name,
                          dict(DEVIATION_KINDS).get(rec.deviation_kind,
                                                    rec.deviation_kind),
                          _(' — reason: %s') % rec.deviation_reason
                          if rec.deviation_reason else '',
                          self.env.user.name))
        return True

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._log_deviations()
        return records

    def write(self, vals):
        previous = {rec.id: rec.deviation_kind for rec in self}
        res = super().write(vals)
        # recompute is triggered by the stored compute; log genuine transitions
        self._log_deviations(previous=previous)
        return res
