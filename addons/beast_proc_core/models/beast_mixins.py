# -*- coding: utf-8 -*-
"""Standard transaction mixin (Ticket §7.3, Spec v3 §3).

Every BEAST PROC transaction form carries the standard tab set:
Workflow | Timeline | Document Log | Comments | Attachments | Tasks | Audit | Related.

Phase 1 provides the mixin with the document-log surface; the workflow,
timeline, task and audit surfaces attach in Phase 2 (the mixin is the single
place they plug into — transaction models only ever inherit this mixin plus
``mail.thread``/``mail.activity.mixin``).
"""
import json

from odoo import api, fields, models, _


class BeastAuthorityMixin(models.AbstractModel):
    """Config-first authority resolution (2026-07-19 directive: hard coding
    anything can kill the process — every role gate stays reconfigurable).
    A role gate resolves the groups that satisfy it from ir.config_parameter:
      * per-action override  'beast_authority.<param_key>'
      * per-role override     'beast_authority.role.<group_xmlid>'
    (comma-separated group xmlids). Unset falls back to the shipped group,
    so default behaviour is unchanged. Callers still allow beast admin / su.

    Deliberately field-free: master-data models (catalogue request/item, budget
    transfer, master/access request) can gate config-first WITHOUT inheriting
    the full transaction surface (workflow/timeline/document tabs).
    ``beast.transaction.mixin`` inherits this, so every transaction model keeps
    the resolver too.
    """
    _name = 'beast.authority.mixin'
    _description = 'BEAST PROC Authority Mixin'

    def _beast_authority_xmlids(self, group_xmlid, param_key=None):
        ICP = self.env['ir.config_parameter'].sudo()
        raw = ''
        if param_key:
            raw = ICP.get_param('beast_authority.%s' % param_key, '')
        if not raw:
            raw = ICP.get_param(
                'beast_authority.role.%s' % group_xmlid, '')
        xmlids = [x.strip() for x in raw.split(',') if x.strip()]
        return xmlids or [group_xmlid]

    def _beast_user_in_authority(self, group_xmlid, param_key=None):
        """True when the current user satisfies the (configurable) role gate,
        or is a beast admin. su is treated as authorised (sanctioned hook)."""
        if self.env.su:
            return True
        if self.env.user.has_group('beast_proc_core.group_beast_admin'):
            return True
        for xmlid in self._beast_authority_xmlids(group_xmlid, param_key):
            if self.env.ref(xmlid, raise_if_not_found=False) \
                    and self.env.user.has_group(xmlid):
                return True
        return False


class BeastFrozenChildMixin(models.AbstractModel):
    """Immutability dispatch for CHILD LINES of a freezable parent
    (Track C9): award lines / tender criteria / response-template fields all
    carried the identical create/write/unlink → assert-parent-editable
    boilerplate. A model inheriting this sets ``_frozen_parent_field`` (the
    m2o to the freezing parent) and implements ``_frozen_parent_assert``
    (raise when a parent is frozen — the predicate, bypass context and
    error wording stay model-specific)."""
    _name = 'beast.frozen.child.mixin'
    _description = 'BEAST PROC Frozen-Parent Child Guard'

    #: m2o field naming the parent whose freeze governs this line
    _frozen_parent_field = None

    def _frozen_parent_assert(self, parents):
        raise NotImplementedError

    @api.model_create_multi
    def create(self, vals_list):
        # validate the PROSPECTIVE parents BEFORE insertion (hardening,
        # external review 2026-07-23): a caller catching the error without
        # a savepoint must never retain a prohibited row.
        parent_model = self._fields[self._frozen_parent_field].comodel_name
        parents = self.env[parent_model].browse([
            vals[self._frozen_parent_field] for vals in vals_list
            if vals.get(self._frozen_parent_field)])
        self._frozen_parent_assert(parents)
        return super().create(vals_list)

    def write(self, vals):
        self._frozen_parent_assert(self.mapped(self._frozen_parent_field))
        return super().write(vals)

    def unlink(self):
        self._frozen_parent_assert(self.mapped(self._frozen_parent_field))
        return super().unlink()


class BeastFinancialLineMixin(models.AbstractModel):
    """The EFFECTIVE financial signature of a requirement line (corrective
    handoff §1.3/§3): one canonical server-side GL resolution that every
    consumer — clearance, validation, PO consolidation, reporting — uses
    instead of reading the raw stored field. Precedence: the governed
    explicit line GL, else the catalogue item's GL mapping, else the spend
    classification's L1 domain default.

    Duck-typed over OPTIONAL fields (``gl_account_id``,
    ``catalogue_item_id``, ``spend_pool_id``, the analytic level fields) so
    any line-shaped model participates without hard module dependencies."""
    _name = 'beast.financial.line.mixin'
    _description = 'BEAST PROC Financial Line Mixin'

    def effective_line_gl(self):
        """The line's effective GL account (may be an empty recordset —
        the signature is then genuinely incomplete)."""
        self.ensure_one()
        gl = getattr(self, 'gl_account_id', False)
        if gl:
            return gl
        item = getattr(self, 'catalogue_item_id', False)
        if item and getattr(item, 'gl_account_id', False):
            return item.gl_account_id
        pool = getattr(self, 'spend_pool_id', False)
        if pool and hasattr(pool, 'effective_gl_account'):
            gl = pool.effective_gl_account()
            if gl:
                return gl
        return self.env['account.account']

    def effective_gl_source(self):
        """Where the effective GL comes from — surfaced to the user
        (clearance workspace §2.2): 'explicit' | 'catalogue' |
        'inherited_l1' | 'none'."""
        self.ensure_one()
        if getattr(self, 'gl_account_id', False):
            return 'explicit'
        item = getattr(self, 'catalogue_item_id', False)
        if item and getattr(item, 'gl_account_id', False):
            return 'catalogue'
        pool = getattr(self, 'spend_pool_id', False)
        if pool and hasattr(pool, 'effective_gl_account') \
                and pool.effective_gl_account():
            return 'inherited_l1'
        return 'none'

    def effective_level_values(self, levels=None):
        """The line's OWN dimension values: ``{level_index: analytic
        account}`` for every set level field, optionally restricted to
        ``levels``."""
        self.ensure_one()
        out = {}
        for level in (levels if levels is not None else range(1, 11)):
            field = 'analytic_account_ids_level_%d' % level
            if field in self._fields and self[field]:
                out[level] = self[field]
        return out


class BeastTransactionMixin(models.AbstractModel):
    _name = 'beast.transaction.mixin'
    _inherit = ['beast.authority.mixin']
    _description = 'BEAST PROC Transaction Mixin'

    beast_document_ids = fields.One2many(
        'beast.document', compute='_compute_beast_documents', string='Controlled Documents')
    beast_document_count = fields.Integer(compute='_compute_beast_documents')
    beast_instance_id = fields.Many2one(
        'beast.workflow.instance', compute='_compute_beast_instance',
        string='Workflow Instance')
    beast_timeline_json = fields.Text(
        compute='_compute_beast_timeline', string='Timeline',
        help="Timeline projection rendered by the YOU ARE HERE NOW widget.")
    beast_audit_count = fields.Integer(compute='_compute_beast_audit_count')

    def _compute_beast_instance(self):
        Instance = self.env['beast.workflow.instance']
        for rec in self:
            rec.beast_instance_id = Instance.search([
                ('model_name', '=', rec._name), ('res_id', '=', rec.id)],
                order='id desc', limit=1)

    def _compute_beast_timeline(self):
        Instance = self.env['beast.workflow.instance']
        for rec in self:
            rec.beast_timeline_json = json.dumps(
                Instance.get_timeline(rec._name, rec.id))

    def _compute_beast_audit_count(self):
        Audit = self.env['beast.audit.event'].sudo()
        for rec in self:
            rec.beast_audit_count = Audit.search_count([
                ('model_name', '=', rec._name), ('res_id', '=', rec.id)])

    # ------------------------------------------------------------------
    # Workflow shortcuts — transaction models NEVER write their own state;
    # they call these (directive 6: the engine is the sole state mutator).
    # ------------------------------------------------------------------
    def beast_start_workflow(self, workflow_code):
        self.ensure_one()
        instance = self.env['beast.workflow.instance'].start(
            self, workflow_code)
        # beast_instance_id is a non-stored compute without depends: any
        # value cached before the start would stay stale — drop it
        self.invalidate_cache(fnames=['beast_instance_id'], ids=self.ids)
        return instance

    def beast_advance(self, reason=None, fast_track=None):
        self.ensure_one()
        return self.beast_instance_id.advance(reason=reason, fast_track=fast_track)

    def beast_return_to(self, stage_code, reason):
        self.ensure_one()
        return self.beast_instance_id.return_to(stage_code, reason)

    def beast_reject(self, reason):
        self.ensure_one()
        return self.beast_instance_id.reject(reason)

    def beast_audit(self, action_code, **kw):
        self.ensure_one()
        return self.env['beast.audit.event'].log(self._name, self.id, action_code, **kw)

    def beast_override(self, action_code, reason, old_value=None,
                       new_value=None):
        """Record a governed override on this record (Overrider role +
        mandatory reason + old/new/user/timestamp + guardian-flagged
        audit). The single sanctioned way to override a restriction."""
        self.ensure_one()
        return self.env['beast.override.log'].record(
            self, action_code, reason,
            old_value=old_value, new_value=new_value)

    def action_view_beast_audit(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Audit Trail'),
            'res_model': 'beast.audit.event',
            'view_mode': 'tree,form',
            'domain': [('model_name', '=', self._name), ('res_id', '=', self.id)],
        }

    def _compute_beast_documents(self):
        docs = self.env['beast.document'].search([
            ('res_model', '=', self._name),
            ('res_id', 'in', self.ids or [0]),
        ])
        by_res = {}
        for doc in docs:
            by_res.setdefault(doc.res_id, []).append(doc.id)
        for rec in self:
            ids = by_res.get(rec.id, [])
            rec.beast_document_ids = [(6, 0, ids)]
            rec.beast_document_count = len(ids)

    def action_view_beast_documents(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Document Log'),
            'res_model': 'beast.document',
            'view_mode': 'tree,form',
            'domain': [('res_model', '=', self._name), ('res_id', '=', self.id)],
            'context': {'default_res_model': self._name, 'default_res_id': self.id},
        }

    def beast_attach_document(self, attachment, **vals):
        """Wrap an ``ir.attachment`` as a controlled document on this record."""
        self.ensure_one()
        return self.env['beast.document'].create(dict(
            name=vals.pop('name', attachment.name),
            attachment_id=attachment.id,
            res_model=self._name,
            res_id=self.id,
            **vals,
        ))
