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
             ('state', '!=', 'cancelled')], order='id desc', limit=1)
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

        # survey propagation: attach the resolved response template
        if template and template.response_template_code and not tender.template_id:
            rt = self.env['beast.response.template'].sudo().resolve_by_code(
                template.response_template_code)
            if rt:
                tender.template_id = rt.id

        # criteria from the template → the tender (draft = editable)
        if template and not tender.criteria_ids:
            Criterion = self.env['beast.tender.criterion'].sudo()
            for crit in template.criterion_ids:
                Criterion.create({
                    'tender_id': tender.id, 'name': crit.name,
                    'kind': crit.kind, 'weight': crit.weight,
                    'section': crit.section, 'sequence': crit.sequence,
                })

        eval_vals = {'tender_id': tender.id}
        if template:
            eval_vals['technical_pass_threshold'] = \
                template.technical_pass_threshold
            eval_vals['applied_template_id'] = template.id
        evaluation = Evaluation.create(eval_vals)

        # committees from the template (or one default when the pool
        # mandates a committee but the template defines none)
        committee_lines = list(template.committee_ids) if template else []
        if not committee_lines and playbook and playbook.committee_required:
            committee_lines = [None]  # sentinel → one default committee
        Committee = self.env['beast.committee'].sudo()
        Member = self.env['beast.committee.member'].sudo()
        lead = None
        for line in committee_lines:
            committee = Committee.create({
                'tender_id': tender.id,
                'evaluation_id': evaluation.id,
                'name': line.name if line else _('Evaluation Committee'),
                'committee_type': line.committee_type if line else False,
                'weight': line.weight if line else 100.0,
                'is_approving': bool(line.is_approving) if line else False,
                'quorum_count': max(3, (line.quorum_count if line else 3)),
            })
            reviewers = self._resolve_committee_reviewers(line) if line \
                else self.env['res.users']
            for index, user in enumerate(reviewers):
                Member.create({
                    'committee_id': committee.id,
                    'user_id': user.id,
                    'role': 'chair' if index == 0 else 'voting',
                })
            # phase 2C.1: instantiate the template committee's surveys
            # (self / vendor / engagement, weighted) onto the live committee
            CommitteeSurvey = self.env['beast.committee.survey'].sudo()
            for sline in (line.survey_line_ids if line
                          else self.env['beast.evaluation.template.survey']):
                CommitteeSurvey.create({
                    'committee_id': committee.id,
                    'survey_id': sline.survey_id.id,
                    'kind': sline.kind, 'weight': sline.weight,
                    'sequence': sline.sequence,
                })
            # the Technical committee (else the first) leads the overall
            # endorsement / closure pack
            is_technical = line and (line.committee_type or '').lower() \
                == 'technical'
            if lead is None or is_technical:
                lead = committee
        if lead:
            evaluation.committee_id = lead.id

        self.beast_audit(
            'SRC-EVAL-AUTOGEN', new_value=str(evaluation.id),
            reason=_('Evaluation auto-generated from the %s route: '
                     'template %s, %s committee(s), survey %s. The buyer '
                     'does not hand-create evaluations.')
            % (self.selected_route,
               template.code if template else _('(none — defaults)'),
               len(committee_lines),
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
