# -*- coding: utf-8 -*-
"""Server side of the visual workflow designer (ZWFD01).

Two @api.model endpoints consumed by the client action:

- ``designer_load(workflow_id)`` — one payload with everything the canvas
  needs (workflow list, role groups, users, and the selected workflow's
  stages + the approval-matrix rules keyed by stage code).
- ``designer_save(payload)`` — one transactional save: workflow header,
  stages (create/update/delete + resequence from the visual order) and
  matrix rules. The designer edits the SAME records ZWF01/ZAPR01 edit;
  it never introduces a parallel configuration store.
"""

from odoo import _, api, models
from odoo.exceptions import AccessError, UserError

STAGE_FIELDS = ('code', 'name', 'owner_group_xmlid', 'is_approval',
                'protected', 'auto_advance', 'sla_hours', 'parallel_group',
                'description')
RULE_FIELDS = ('stage_code', 'sequence', 'value_from', 'value_to', 'mode',
               'quorum_count', 'risk', 'context_applicability',
               'approver_group_id', 'approver_user_id')
#: workflow-route preconditions, configured IN the builder (guarded — the
#: designer works without beast_proc_pr installed).
ROUTE_FIELDS = ('name', 'sequence', 'context_type', 'department_id',
                'allowed_sourcing_routes', 'required_doc_types',
                'allow_dimension_override')


class BeastWorkflowDefinition(models.Model):
    _inherit = 'beast.workflow.definition'

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------
    def _designer_check_access(self):
        if not self.env.user.has_group('beast_proc_core.group_beast_admin'):
            raise AccessError(_(
                'Error Code: BP-SEC-001\n'
                'Reason: The Workflow Designer (ZWFD01) edits platform '
                'configuration and is restricted to BEAST administrators.\n'
                'Required Action: Request the System Administrator role '
                'through an Access Request.\n'
                'Owner: BEAST Administrator'))

    @api.model
    def _designer_role_groups(self):
        """The 22 canonical role groups + the two base groups, with their
        xml ids (stages reference owners BY xmlid)."""
        data = self.env['ir.model.data'].sudo().search([
            ('model', '=', 'res.groups'),
            ('module', '=', 'beast_proc_core'),
        ])
        out = []
        for imd in data.sorted(lambda d: d.name):
            group = self.env['res.groups'].browse(imd.res_id).exists()
            if not group:
                continue
            out.append({
                'id': group.id,
                'xmlid': '%s.%s' % (imd.module, imd.name),
                'name': group.name,
            })
        return out

    # ------------------------------------------------------------------
    # duplicate a workflow build (auto-generate a unique code)
    # ------------------------------------------------------------------
    def _designer_unique_code(self, base):
        """A unique workflow code, appending -COPY / -COPY2 … on collision."""
        Def = self.env['beast.workflow.definition'].with_context(
            active_test=False)
        base = (base or 'WORKFLOW').strip()
        candidate = '%s-COPY' % base
        n = 1
        while Def.search_count([('code', '=', candidate)]):
            n += 1
            candidate = '%s-COPY%d' % (base, n)
        return candidate

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.setdefault('code', self._designer_unique_code(self.code))
        default.setdefault('name', _('%s (copy)') % (self.name or self.code))
        new = super().copy(default)
        # deep-copy the stages (one2many is not copied by default)
        if not new.stage_ids:
            for stage in self.stage_ids.sorted(lambda s: (s.sequence, s.id)):
                stage.copy({'workflow_id': new.id})
        return new

    @api.model
    def designer_duplicate(self, workflow_id):
        """Clone a workflow build as a starting point and return the new
        canvas. Approver rules stay in the matrix (keyed by stage code); the
        copy shares them until its stage codes are changed."""
        self._designer_check_access()
        wf = self.browse(workflow_id).exists()
        if not wf:
            raise UserError(_(
                'Error Code: CFG-001\nReason: The workflow to duplicate no '
                'longer exists.\nRequired Action: Reload the designer.\n'
                'Owner: BEAST Administrator'))
        new = wf.copy()
        self.env['beast.audit.event'].log(
            'beast.workflow.definition', new.id, 'WFD-DUPLICATE',
            user_id=self.env.user.id,
            reason=_('Workflow duplicated from %s → %s (visual designer).')
            % (wf.code, new.code))
        return self.designer_load(new.id)

    # ------------------------------------------------------------------
    # load
    # ------------------------------------------------------------------
    @api.model
    def designer_load(self, workflow_id=False):
        self._designer_check_access()
        workflows = self.search([])
        payload = {
            'workflows': [{'id': w.id, 'code': w.code, 'name': w.name,
                           'model_name': w.model_name} for w in workflows],
            'groups': self._designer_role_groups(),
            'users': self.env['res.users'].search_read(
                [('share', '=', False), ('active', '=', True)],
                ['name'], order='name', limit=500),
            'workflow': None,
            'stages': [],
            'rules': [],
            'routes': [],
            'departments': (
                self.env['hr.department'].search_read(
                    [], ['name'], order='name', limit=500)
                if 'hr.department' in self.env else []),
            'has_routes': 'beast.workflow.route' in self.env,
        }
        wf = self.browse(workflow_id).exists() if workflow_id else self.browse()
        if not wf:
            return payload
        payload['workflow'] = {
            'id': wf.id, 'code': wf.code, 'name': wf.name,
            'model_name': wf.model_name,
            'entry_state': wf.entry_state, 'exit_state': wf.exit_state,
        }
        stages = wf.stage_ids.sorted(lambda s: (s.sequence, s.id))
        payload['stages'] = [{
            'id': s.id, 'sequence': s.sequence, 'code': s.code,
            'name': s.name, 'owner_group_xmlid': s.owner_group_xmlid or '',
            'is_approval': s.is_approval, 'protected': s.protected,
            'auto_advance': s.auto_advance, 'sla_hours': s.sla_hours,
            'parallel_group': s.parallel_group or '',
            'description': s.description or '',
        } for s in stages]
        # matrix resolution is keyed by stage_code, so every rule matching
        # one of this workflow's approval-stage codes belongs on the canvas
        codes = [s.code for s in stages if s.is_approval and s.code]
        if codes:
            rules = self.env['beast.approval.matrix'].search(
                [('stage_code', 'in', codes)],
                order='stage_code, sequence, value_to, id')
            payload['rules'] = [{
                'id': r.id, 'stage_code': r.stage_code,
                'sequence': r.sequence,
                'value_from': r.value_from, 'value_to': r.value_to,
                'mode': r.mode, 'quorum_count': r.quorum_count,
                'risk': r.risk or '',
                'context_applicability': r.context_applicability,
                'approver_group_id': r.approver_group_id.id or False,
                'approver_user_id': r.approver_user_id.id or False,
                'group_name': r.approver_group_id.name or '',
                'user_name': r.approver_user_id.name or '',
            } for r in rules]
        # workflow routes (preconditions) for this workflow, configured in the
        # builder — keyed by workflow_code (guarded: beast_proc_pr optional)
        Route = self.env.get('beast.workflow.route')
        if Route is not None and wf.code:
            routes = Route.search([('workflow_code', '=', wf.code)],
                                  order='sequence, id')
            payload['routes'] = [{
                'id': r.id, 'name': r.name, 'sequence': r.sequence,
                'context_type': r.context_type or '',
                'department_id': r.department_id.id or False,
                'department_name': r.department_id.name or '',
                'allowed_sourcing_routes': r.allowed_sourcing_routes or '',
                'required_doc_types': r.required_doc_types or '',
                'allow_dimension_override': r.allow_dimension_override,
            } for r in routes]
        return payload

    # ------------------------------------------------------------------
    # save
    # ------------------------------------------------------------------
    @api.model
    def designer_save(self, payload):
        self._designer_check_access()
        payload = payload or {}
        vals = payload.get('vals') or {}
        stages_in = payload.get('stages') or []

        codes = [(s.get('code') or '').strip() for s in stages_in]
        if any(not c for c in codes):
            raise UserError(_(
                'Error Code: CFG-001\n'
                'Reason: Every stage needs a technical code — it is the '
                'transaction state the engine writes.\n'
                'Required Action: Fill the empty stage code(s) on the '
                'canvas before saving.\n'
                'Owner: BEAST Administrator'))
        dupes = {c for c in codes if codes.count(c) > 1}
        if dupes:
            raise UserError(_(
                'Error Code: CFG-001\n'
                'Reason: Duplicate stage code(s) in this workflow: %s. '
                'Stage codes must be unique — they map 1:1 to states.\n'
                'Required Action: Rename the duplicated stage(s).\n'
                'Owner: BEAST Administrator') % ', '.join(sorted(dupes)))

        header = {k: vals[k] for k in ('code', 'name', 'model_name',
                                       'entry_state', 'exit_state')
                  if vals.get(k)}
        wf = self.browse(payload.get('workflow_id') or 0).exists()
        if wf:
            if header:
                wf.write(header)
        else:
            for req in ('code', 'name', 'model_name'):
                if not header.get(req):
                    raise UserError(_(
                        'Error Code: CFG-001\n'
                        'Reason: A new workflow needs a code, a name and '
                        'the governed model.\n'
                        'Required Action: Fill the workflow header in the '
                        'designer side panel.\n'
                        'Owner: BEAST Administrator'))
            wf = self.create(header)

        Stage = self.env['beast.workflow.stage']
        for rid in payload.get('deleted_stage_ids') or []:
            stage = Stage.browse(rid).exists()
            if stage and stage.workflow_id == wf:
                stage.unlink()
        for index, st in enumerate(stages_in):
            stage_vals = {k: st.get(k) for k in STAGE_FIELDS}
            stage_vals['sequence'] = (index + 1) * 10
            stage = Stage.browse(st.get('id') or 0).exists()
            if stage and stage.workflow_id == wf:
                stage.write(stage_vals)
            else:
                stage_vals['workflow_id'] = wf.id
                Stage.create(stage_vals)

        Matrix = self.env['beast.approval.matrix']
        for rid in payload.get('deleted_rule_ids') or []:
            rule = Matrix.browse(rid).exists()
            if rule:
                rule.unlink()
        stage_by_code = {s.code: s for s in wf.stage_ids if s.is_approval}
        for r in payload.get('rules') or []:
            rule_vals = {k: r.get(k) for k in RULE_FIELDS}
            rule_vals['risk'] = rule_vals.get('risk') or False
            stage = stage_by_code.get(rule_vals.get('stage_code'))
            if stage:
                rule_vals['stage_id'] = stage.id
            rule = Matrix.browse(r.get('id') or 0).exists()
            if rule:
                rule.write(rule_vals)
            else:
                Matrix.create(rule_vals)

        # workflow routes (preconditions) — configured in the builder, keyed to
        # this workflow's code (guarded: beast_proc_pr optional)
        Route = self.env.get('beast.workflow.route')
        if Route is not None:
            for rid in payload.get('deleted_route_ids') or []:
                route = Route.browse(rid).exists()
                if route:
                    route.unlink()
            for r in payload.get('routes') or []:
                route_vals = {k: r.get(k) for k in ROUTE_FIELDS}
                route_vals['workflow_code'] = wf.code
                route_vals['context_type'] = r.get('context_type') or False
                route_vals['department_id'] = r.get('department_id') or False
                route_vals['name'] = r.get('name') or _('Route')
                route = Route.browse(r.get('id') or 0).exists()
                if route:
                    route.write(route_vals)
                else:
                    Route.create(route_vals)

        self.env['beast.audit.event'].log(
            'beast.workflow.definition', wf.id, 'WFD-SAVE',
            user_id=self.env.user.id,
            reason=_('Workflow saved from the visual designer: %s stages, '
                   '%s approver rules touched.')
                 % (len(stages_in), len(payload.get('rules') or [])))
        return {'workflow_id': wf.id}
