# -*- coding: utf-8 -*-
"""New-item catalogue request (flow 9.1 step 3, ZCAT03).

A requester who cannot find an item raises a linked request; the PR draft
stays available, but a PR line pointing at an unapproved request BLOCKS
submission (controlled-exception routes come with later phases).

This is a MASTER-DATA request, not a procurement transaction — a plain
selection state driven by explicit actions is deliberate (the workflow
engine governs transactions only). Creation raises a Category-Manager task
with a 16-working-hour SLA plus the CAT-REQUEST audit event.
"""
from odoo import api, fields, models, _
from odoo.addons.beast_proc_core.models.beast_role import FPA_GROUP_XMLID

from .beast_catalogue_item import ITEM_TYPES

REQUEST_SLA_HOURS = 16


class BeastCatalogueRequest(models.Model):
    _name = 'beast.catalogue.request'
    _description = 'BEAST PROC Catalogue New-Item Request'
    _inherit = ['beast.authority.mixin']
    _order = 'id desc'

    name = fields.Char(string='Requested Item', required=True)
    description = fields.Text()
    requester_id = fields.Many2one('res.users', string='Requester', required=True,
                                   default=lambda self: self.env.uid, index=True)
    needed_by = fields.Date()
    justification = fields.Text(required=True)
    # req 5: the proposal captures the procurement classification up front
    proposed_category = fields.Char(
        string='Procurement Category',
        help="Proposed procurement category for the new item.")
    context_applicability = fields.Selection(
        [('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        string='Business Context', default='both')
    suggested_spend_pool_id = fields.Many2one(
        'beast.spend.pool', string='Suggested Spend Pool',
        help="The requester's suggested spend pool — carried onto the "
             "created/merged catalogue item so routing resolves from it.")
    # Structured proposal data (vendor catalogue workbook import) — the
    # request arrives ALMOST READY: the Category Manager reviews instead
    # of re-keying. Copied onto the created item at validation.
    proposed_item_type = fields.Selection(
        ITEM_TYPES, string='Proposed Item Type',
        help="Goods/service/rental... as proposed by the submitter — "
             "copied onto the created catalogue item.")
    proposed_uom_id = fields.Many2one(
        'uom.uom', string='Proposed UoM',
        help="Unit of measure as proposed — copied onto the created "
             "catalogue item.")
    reference_unit_price = fields.Float(
        string='Reference Unit Price (SAR)',
        help="Indicative price stated at proposal time (e.g. the "
             "vendor's workbook price) — reference only, never a "
             "committed rate.")
    # merge: fold the proposal into an existing item instead of duplicating
    merge_target_item_id = fields.Many2one(
        'beast.catalogue.item', string='Merge Into',
        help="Category Manager: an existing catalogue item this proposal "
             "should merge into. The submitted wording is retained as a "
             "searchable synonym — no duplicate item is created.")
    merged_into_item_id = fields.Many2one(
        'beast.catalogue.item', string='Merged Into', readonly=True,
        copy=False)
    state = fields.Selection([
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('financial_mapping', 'Financial Mapping (FP&A)'),
        ('budget_exception', 'Budget Exception Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='new', required=True, index=True, copy=False,
        help="New → Procurement validates (In Review) → FP&A assigns the "
             "GL + financial dimensions (Financial Mapping) — or files a "
             "budget exception for the additional amount — → the item "
             "publishes and the requester is notified it is available.")
    exception_amount = fields.Float(
        string='Additional Amount (SAR)',
        help="FP&A: the amount NOT covered by existing budget — filed as a "
             "budget exception (ZEXC01) instead of direct mapping.")
    exception_reason = fields.Text(
        string='Exception Reason',
        help="Why the additional amount needs a budget exception.")
    exception_ref = fields.Char(
        readonly=True, copy=False, string='Exception Entry',
        help="The ZEXC01 exception register entry filed for the additional "
             "amount (model,id reference).")
    created_item_id = fields.Many2one(
        'beast.catalogue.item', string='Created Catalogue Item', readonly=True,
        copy=False, help="Draft item created on approval; the Category Manager "
                         "completes and publishes it.")
    rejection_reason = fields.Text(readonly=True, copy=False)
    pr_line_ref = fields.Char(
        string='PR Line Reference',
        help="Reference of the PR draft line waiting on this request.")
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        Task = self.env['beast.task'].sudo()
        group = self.env.ref('beast_proc_core.group_role_category_manager')
        for rec in records:
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST',
                reason=_('New catalogue item requested: %s') % rec.name,
                new_value=rec.pr_line_ref or '')
            # route to the SPECIFIC category manager who owns the suggested
            # spend-pool node when set (gap [965]); else the whole role pool.
            owner = rec.suggested_spend_pool_id.category_manager_id
            Task.create({
                'name': _('Resolve catalogue item request: %s') % rec.name,
                'model_name': rec._name,
                'res_id': rec.id,
                'role_group_id': group.id,
                'assignee_id': owner.id if owner else False,
                'sla_hours': REQUEST_SLA_HOURS,
                'deadline': Task.add_working_hours(
                    fields.Datetime.now(), REQUEST_SLA_HOURS),
                'description': rec.justification,
            })
        return records

    # ------------------------------------------------------------------
    # Resolution actions (Catalogue Admin / Category Manager)
    # ------------------------------------------------------------------
    def action_review(self):
        for rec in self:
            rec.write({'state': 'in_review'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-REVIEW', new_value='in_review')
        return True

    def _assert_fpa(self):
        if not self._beast_user_in_authority(
                FPA_GROUP_XMLID, param_key='budget.fpa'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('The financial mapping of a new catalogue item '
                         'belongs to FP&A (GL account + financial '
                         'dimensions, or a budget exception).'),
                required_action=_('Route the request to an FP&A Reviewer / '
                                  'Budget Approver.'),
                owner=_('FP&A Reviewer / Budget Approver'))

    def _close_worklist_tasks(self):
        self.ensure_one()
        self.env['beast.task'].sudo().search([
            ('model_name', '=', self._name), ('res_id', '=', self.id),
            ('status', 'in', ('open', 'in_progress', 'overdue')),
        ]).write({'status': 'completed'})

    def action_approve(self):
        """Procurement validation: create the draft catalogue item and hand
        the request to FP&A for the financial mapping (GL + dimensions, or
        a budget exception for the additional amount)."""
        Item = self.env['beast.catalogue.item']
        Task = self.env['beast.task'].sudo()
        fpa_group = self.env.ref(FPA_GROUP_XMLID, raise_if_not_found=False)
        for rec in self:
            if rec.state not in ('new', 'in_review'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Validation runs on new / in-review requests '
                             '(current state: %s).') % rec.state,
                    required_action=_('The request already moved on.'),
                    reference=rec.name)
            item = Item.create({
                'name': rec.name,
                'description': rec.description,
                'category': rec.proposed_category or False,
                'context_applicability': rec.context_applicability or 'both',
                'suggested_spend_pool_id': rec.suggested_spend_pool_id.id
                or False,
                'item_type': rec.proposed_item_type or 'goods',
                'uom_id': rec.proposed_uom_id.id or False,
                'company_ids': [(6, 0, rec.company_id.ids)] if rec.company_id else False,
            })
            rec.write({'state': 'financial_mapping',
                       'created_item_id': item.id})
            rec._close_worklist_tasks()   # the Category-Manager ticket
            if fpa_group:
                Task.create({
                    'name': _('Assign GL + financial dimensions: %s')
                    % item.display_name,
                    'model_name': item._name,
                    'res_id': item.id,
                    'role_group_id': fpa_group.id,
                    'sla_hours': REQUEST_SLA_HOURS,
                    'deadline': Task.add_working_hours(
                        fields.Datetime.now(), REQUEST_SLA_HOURS),
                    'description': _('New catalogue item validated by '
                                     'Procurement (request: %s). Assign the '
                                     'GL account and financial dimensions '
                                     'on the item, then complete the '
                                     'mapping on the request — or file a '
                                     'budget exception for the additional '
                                     'amount.') % rec.name,
                })
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-APPROVE',
                new_value=item.code,
                reason=_('Request validated — draft catalogue item %s '
                         'created; awaiting FP&A financial mapping')
                % item.code)
        return True

    def action_request_budget_exception(self):
        """FP&A path B: no budget for the new item — file a ZEXC01 budget
        exception for the additional amount instead of mapping directly."""
        for rec in self:
            rec._assert_fpa()
            if rec.state != 'financial_mapping':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Budget exceptions are filed during the FP&A '
                             'financial mapping (current state: %s).')
                    % rec.state,
                    required_action=_('Validate the request first.'),
                    reference=rec.name)
            if not (rec.exception_amount and
                    (rec.exception_reason or '').strip()):
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('A budget exception needs the ADDITIONAL '
                             'AMOUNT and its reason.'),
                    required_action=_('Fill "Additional Amount (SAR)" and '
                                      '"Exception Reason", then file '
                                      'again.'),
                    reference=rec.name)
            if 'beast.exception.register' not in self.env:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('The exception register (ZEXC01) is not '
                             'installed.'),
                    required_action=_('Install beast_proc_fasttrack or map '
                                      'the budget directly.'),
                    reference=rec.name)
            entry = self.env['beast.exception.register'].log_exception(
                'threshold_exception', rec._name, rec.id,
                _('BUDGET EXCEPTION — new catalogue item "%s": additional '
                  'amount %.2f SAR is not covered by existing budget. '
                  'Reason: %s') % (rec.name, rec.exception_amount,
                                   rec.exception_reason),
                severity='high')
            # authority asserted above (_assert_fpa) — the state move is
            # the sanctioned outcome, independent of raw model ACLs
            rec.sudo().write({'state': 'budget_exception',
                              'exception_ref': '%s,%s'
                              % (entry._name, entry.id)})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-BUDGET-EXC',
                new_value='%.2f' % rec.exception_amount,
                reason=rec.exception_reason)
        return True

    def _exception_entry(self):
        self.ensure_one()
        if not self.exception_ref:
            return None
        model, _sep, rid = self.exception_ref.partition(',')
        if model not in self.env or not rid.isdigit():
            return None
        return self.env[model].sudo().browse(int(rid)).exists() or None

    def action_complete_mapping(self):
        """FP&A path A (or B after the exception is reviewed): the item
        carries its GL + dimensions → publish it, notify the requester the
        item is now AVAILABLE, and auto-link the waiting PR lines."""
        for rec in self:
            rec._assert_fpa()
            if rec.state not in ('financial_mapping', 'budget_exception'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Financial mapping completes from the FP&A '
                             'stage (current state: %s).') % rec.state,
                    required_action=_('Validate the request first.'),
                    reference=rec.name)
            if rec.state == 'budget_exception':
                entry = rec._exception_entry()
                if entry and entry.state == 'open':
                    self.env['beast.error.code'].raise_error(
                        'THR-001',
                        reason=_('The budget exception for this item is '
                                 'still OPEN in the exception register '
                                 '(ZEXC01).'),
                        required_action=_('Have the exception reviewed '
                                          '(ZEXC01), then complete the '
                                          'mapping.'),
                        owner=_('FP&A Reviewer / Budget Approver'),
                        reference=rec.name)
            item = rec.created_item_id
            if not item:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('No draft item is linked to this request.'),
                    required_action=_('Validate the request first (it '
                                      'creates the draft item).'),
                    reference=rec.name)
            if not item.gl_account_id:
                self.env['beast.error.code'].raise_error(
                    'FD-001',
                    reason=_('Item %s has no GL account — the financial '
                             'mapping is incomplete.') % item.display_name,
                    required_action=_('Assign the GL account (and the '
                                      'financial dimensions) on the item, '
                                      'then complete the mapping.'),
                    owner=_('FP&A Reviewer / Budget Approver'),
                    reference=rec.name)
            if item.state != 'published':
                # sanctioned system step: Procurement validated the item at
                # the previous stage; FP&A's mapping completion publishes it
                item.sudo().action_publish()
            rec.sudo().write({'state': 'approved'})
            rec._close_worklist_tasks()
            self.env['beast.task'].sudo().search([
                ('model_name', '=', item._name), ('res_id', '=', item.id),
                ('status', 'in', ('open', 'in_progress', 'overdue')),
            ]).write({'status': 'completed'})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-PUBLISHED',
                new_value=item.code,
                reason=_('Financial mapping complete — item %s published '
                         'and the requester notified.') % item.code)
            rec._link_pr_lines_and_notify()
        return True

    def _link_pr_lines_and_notify(self):
        """The Amazon moment: the waiting PR lines auto-link to the now
        PUBLISHED item (inheriting its GL + dimension defaults where the
        line is empty) and the requester is told the item is available."""
        self.ensure_one()
        item = self.created_item_id
        todo = self.env.ref('mail.mail_activity_data_todo',
                            raise_if_not_found=False)

        def _notify(record, user, body):
            if hasattr(record, 'message_post'):
                record.message_post(
                    body=body,
                    partner_ids=user.partner_id.ids,
                    message_type='notification')
            if not todo:
                return
            try:
                with self.env.cr.savepoint():
                    self.env['mail.activity'].sudo().create({
                        'res_model_id': self.env['ir.model']._get_id(
                            record._name),
                        'res_id': record.id,
                        'activity_type_id': todo.id,
                        'user_id': user.id,
                        'summary': _('Catalogue item available: %s')
                        % item.display_name,
                        'note': body,
                    })
            except Exception:  # noqa: BLE001 — a notification must never
                # block the publication
                pass

        if 'beast.proc.request.line' not in self.env:
            if self.requester_id:
                _notify(self, self.requester_id,
                        _('Catalogue item %s is now AVAILABLE.')
                        % item.display_name)
            return
        lines = self.env['beast.proc.request.line'].sudo().search(
            [('pending_catalogue_request_id', '=', self.id)])
        for line in lines:
            vals = {'catalogue_item_id': item.id}
            if not line.uom_id and item.uom_id:
                vals['uom_id'] = item.uom_id.id
            if not line.gl_account_id and item.gl_account_id:
                vals['gl_account_id'] = item.gl_account_id.id
            for i in range(1, 11):
                field = 'analytic_account_ids_level_%d' % i
                if field in item._fields and field in line._fields \
                        and item[field] and not line[field]:
                    vals[field] = item[field].id
            line.write(vals)
        for pr in lines.mapped('request_id'):
            user = pr.requester_id or pr.create_uid
            _notify(pr, user,
                    _('Good news — catalogue item %s is now AVAILABLE and '
                      'has been linked to your line. Complete the request '
                      'and Submit it for approval.') % item.display_name)
        if not lines and self.requester_id:
            _notify(self, self.requester_id,
                    _('Catalogue item %s is now AVAILABLE — add it to your '
                      'request and Submit.') % item.display_name)

    def action_merge(self, target_item=None):
        """Category-Manager decision: fold this proposal into an EXISTING
        catalogue item instead of creating a duplicate (req 5). The
        submitted wording (requested name + description) is retained as a
        searchable SYNONYM on the target, so the catalogue grows richer
        without duplicates; waiting PR lines link to the target."""
        for rec in self:
            if not self._beast_user_in_authority(
                    'beast_proc_core.group_role_category_manager',
                    param_key='catalogue.merge'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Merging a catalogue request requires the '
                             'Category Manager role.'),
                    required_action=_('Route the request to a Category '
                                      'Manager.'),
                    owner=_('Category Manager'), reference=rec.name)
            if rec.state not in ('new', 'in_review'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Merge runs on new / in-review requests '
                             '(current state: %s).') % rec.state,
                    required_action=_('The request already moved on.'),
                    reference=rec.name)
            target = target_item or rec.merge_target_item_id
            if not target:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Pick the existing catalogue item to merge '
                             'into.'),
                    required_action=_('Set "Merge Into" on the request.'),
                    owner=_('Category Manager'), reference=rec.name)
            # the submitted wording becomes searchable synonyms on the target
            target.add_synonym(rec.name, source='merge', request=rec)
            if rec.description:
                target.add_synonym(rec.description, source='merge',
                                   request=rec)
            rec.write({'state': 'approved',
                       'merge_target_item_id': target.id,
                       'merged_into_item_id': target.id,
                       'created_item_id': target.id})
            rec._close_worklist_tasks()
            rec._link_pr_lines_and_notify()
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-MERGE',
                new_value=target.code,
                reason=_('Request "%s" merged into existing catalogue item '
                         '%s — submitted wording retained as searchable '
                         'synonym(s); no duplicate created.')
                % (rec.name, target.display_name))
        return True

    def action_reject(self, reason=None):
        if not reason:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Rejecting a catalogue item request requires a '
                         'mandatory reason.'),
                required_action=_('State why the item is rejected so the '
                                  'requester can adjust or escalate.'),
                owner=_('Category Manager'))
        for rec in self:
            rec.write({'state': 'rejected', 'rejection_reason': reason})
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'CAT-REQUEST-REJECT', reason=reason)
        return True


class BeastCatalogueRequestRejectWizard(models.TransientModel):
    """Minimal wizard collecting the mandatory rejection reason (UI path;
    the API path is ``action_reject(reason=...)`` directly)."""
    _name = 'beast.catalogue.request.reject.wizard'
    _description = 'BEAST PROC Catalogue Request Rejection'

    request_id = fields.Many2one(
        'beast.catalogue.request', required=True,
        default=lambda self: self.env.context.get('active_id'))
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        self.request_id.action_reject(reason=self.reason)
        return {'type': 'ir.actions.act_window_close'}
