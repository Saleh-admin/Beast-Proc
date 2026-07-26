# -*- coding: utf-8 -*-
"""Automatic evaluation generation from the procurement route (req 1).

When a COMPETITIVE sourcing strategy is approved, the sourcing→tender handoff
(beast_proc_tender) already spawns the draft tender + the tender-admin task.
This module extends the SAME ``action_complete_strategy`` (super-chain:
sourcing base → tender ext → evaluation ext) so that, in the same act, the
system also:

* creates the ``beast.evaluation`` record (one per tender),
* resolves the **evaluation template** from the PR's spend pool and copies
  its criteria onto the tender (kind + weight),
* propagates the **response/survey template** onto the tender,
* creates the **committee(s)** from the template (weighted, typed) and
  assigns the configured **reviewers** (named users, else role members),
* links everything back to the tender / sourcing event,

so the buyer never hand-builds an evaluation. Idempotent: it never creates a
second evaluation for a tender. Non-competitive routes generate nothing.
"""
from odoo import fields, models, _


class BeastSourcingCaseEval(models.Model):
    _inherit = 'beast.sourcing.case'

    def action_complete_strategy(self):
        res = super().action_complete_strategy()
        for case in self:
            case._autogenerate_evaluation()
        return res

    def _autogenerate_evaluation(self):
        self.ensure_one()
        from odoo.addons.beast_proc_sourcing.models.sourcing_case import \
            COMPETITIVE_ROUTES
        if self.selected_route not in COMPETITIVE_ROUTES:
            return
        tender = self.env['beast.tender.event'].sudo().search(
            [('sourcing_case_id', '=', self.id),
             ('state', 'not in', ('cancelled', 'superseded'))],
            order='id desc', limit=1)
        if not tender:
            return
        Evaluation = self.env['beast.evaluation'].sudo()
        if Evaluation.search([('tender_id', '=', tender.id)], limit=1):
            return  # idempotent — never a second evaluation

        pr = self.pr_id
        Playbook = self.env['beast.procurement.playbook']
        playbook = Playbook.resolve_for(pr)
        Template = self.env['beast.evaluation.template']
        # the requester's suggested template wins over the playbook default
        # (the buyer confirms it during tendering)
        template = pr.suggested_evaluation_template_id or (
            Template.resolve_by_code(playbook.evaluation_template_code)
            if playbook else Template.browse())

        # config-first (task #38): the WORKFLOW route pins which tender
        # templates apply. If the chosen template conflicts with that set,
        # the route wins — fall back to its first allowed template. When
        # nothing was chosen, leave it unset for the buyer to pick.
        allowed = pr._allowed_evaluation_template_ids()
        if allowed and template and template not in allowed:
            template = allowed[:1]

        # criteria + committees + surveys + response template are applied by
        # the evaluation (shared with the buyer's tender-space re-apply)
        evaluation = Evaluation.create({'tender_id': tender.id})
        evaluation._apply_template(template, playbook=playbook)

        self.beast_audit(
            'SRC-EVAL-AUTOGEN', new_value=str(evaluation.id),
            reason=_('Evaluation auto-generated from the %s route: '
                     'template %s, %s committee(s), survey %s. The buyer '
                     'does not hand-create evaluations.')
            % (self.selected_route,
               template.code if template else _('(none — defaults)'),
               len(evaluation.committee_ids),
               tender.template_id.display_name if tender.template_id
               else _('(unset)')))
        return evaluation

    def _resolve_committee_reviewers(self, line):
        """Named reviewers if configured, else the members of the
        committee's reviewer role group (active users)."""
        users = self.env['res.users']
        if line.reviewer_user_ids:
            users |= line.reviewer_user_ids
        elif line.reviewer_role_xmlid:
            group = self.env.ref(line.reviewer_role_xmlid,
                                 raise_if_not_found=False)
            if group:
                users |= group.users.filtered('active')
        return users
