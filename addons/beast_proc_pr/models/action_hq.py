# -*- coding: utf-8 -*-
"""Action HQ — one hub on the PR to reach every related action / record.

A single "Action HQ" button opens a wizard listing every action available for
THIS request (given its state, related records and the user's role): governance
records, the current next-step, sourcing, tendering (incl. inviting vendors),
evaluation (incl. designing the engagement survey), emergency and post-award.

Extensible + dependency-correct: each downstream module contributes its own
actions by overriding ``_hq_actions`` (append) and ``action_hq_run`` (dispatch)
on ``beast.proc.request`` via its own model file — beast_proc_pr never
references the higher modules.
"""
from odoo import api, fields, models, _


class BeastActionHq(models.TransientModel):
    _name = 'beast.action.hq'
    _description = 'BEAST PROC Action HQ'

    pr_id = fields.Many2one('beast.proc.request', required=True, readonly=True)
    line_ids = fields.One2many('beast.action.hq.line', 'hq_id', readonly=True)

    def _populate(self):
        self.ensure_one()
        self.line_ids.unlink()
        Line = self.env['beast.action.hq.line']
        for act in self.pr_id._hq_actions():
            Line.create({
                'hq_id': self.id,
                'key': act['key'],
                'name': act['name'],
                'group_label': act.get('group') or _('General'),
                'sequence': act.get('sequence', 100),
            })


class BeastActionHqLine(models.TransientModel):
    _name = 'beast.action.hq.line'
    _description = 'BEAST PROC Action HQ Line'
    _order = 'sequence, id'

    hq_id = fields.Many2one('beast.action.hq', required=True,
                            ondelete='cascade')
    pr_id = fields.Many2one(related='hq_id.pr_id')
    key = fields.Char(required=True)
    name = fields.Char(required=True)
    group_label = fields.Char(string='Area')
    sequence = fields.Integer(default=100)

    def action_go(self):
        self.ensure_one()
        result = self.hq_id.pr_id.action_hq_run(self.key)
        # a perform-only action (returns True/None) just closes the hub
        if not isinstance(result, dict):
            return {'type': 'ir.actions.act_window_close'}
        return result


class BeastProcRequestActionHq(models.Model):
    _inherit = 'beast.proc.request'

    def action_open_hq(self):
        """Open the Action HQ hub for this request."""
        self.ensure_one()
        hq = self.env['beast.action.hq'].create({'pr_id': self.id})
        hq._populate()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Action HQ — %s') % (self.reference or self.display_name),
            'res_model': 'beast.action.hq',
            'res_id': hq.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def _hq_actions(self):
        """Return the ordered list of available action descriptors
        ``{key, name, group, sequence}`` for this request. Downstream modules
        override to append their own (super() + extend)."""
        self.ensure_one()
        acts = []
        # --- current next step ---
        if self.next_action_ready and self.next_action_code:
            acts.append({
                'key': 'next', 'group': _('Next step'), 'sequence': 1,
                'name': self.next_action_label or _('Next action')})
        # --- governance records ---
        acts.append({'key': 'documents', 'name': _('Documents (%d)')
                     % self.beast_document_count, 'group': _('Governance'),
                     'sequence': 20})
        acts.append({'key': 'scope_package', 'name': _('Scope Package'),
                     'group': _('Governance'), 'sequence': 21})
        if self.approval_count:
            acts.append({'key': 'approvals', 'name': _('Approvals (%d)')
                         % self.approval_count, 'group': _('Governance'),
                         'sequence': 22})
        if self.budget_reservation_count:
            acts.append({'key': 'budget', 'name': _('Budget (%d)')
                         % self.budget_reservation_count,
                         'group': _('Governance'), 'sequence': 23})
        acts.append({'key': 'audit', 'name': _('Audit trail'),
                     'group': _('Governance'), 'sequence': 24})
        return acts

    def action_hq_run(self, key):
        """Dispatch an Action HQ key to its action. Downstream modules
        override for their own keys (else super())."""
        self.ensure_one()
        if key == 'next':
            return self.action_do_next()
        if key == 'documents':
            return self.action_view_beast_documents()
        if key == 'scope_package':
            return self.action_open_scope_package()
        if key == 'approvals':
            return self.action_view_approvals()
        if key == 'budget':
            return self.action_view_budget_reservations()
        if key == 'audit':
            return self.action_view_beast_audit()
        raise NotImplementedError(_('Unknown Action HQ key: %s') % key)
