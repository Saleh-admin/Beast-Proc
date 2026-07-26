# -*- coding: utf-8 -*-
"""Workflow ↔ Tender wiring: the tender-route stage discipline.

The ticket's stage chain is entry = prior exit (§9.6–§9.11): on a
COMPETITIVE route (rfq / rfp / tender) the PR spine may only move when the
tender sub-transaction has actually reached the mandated milestone —

* leave **tendering** only when the tender's submissions are CLOSED and
  the valid bids are sealed (§9.7 exit: "Submission closed and valid bids
  sealed");
* leave **evaluation** only when the evaluation is completed/locked and
  the committee is closed (§9.11 entry: "Evaluation and committee closure
  completed").

Direct routes (framework call-off, direct low/urgent) skip the tender
chain — their stages stay a human hand-off, ungated. Fast Track skips
bypass with their own residual-action governance (§ FT stage selector
shows "Tender Preparation | Skip Requested").

And the HANDOFF automates (SA.37 "Create Event — Start new event from
approved sourcing strategy"): approving a competitive sourcing strategy
spawns the draft tender event on the case plus the Tender Administrator's
accountable task — the stage never waits silently for an event nobody
created.
"""
from odoo import models, _

PR_MODEL = 'beast.proc.request'

#: tender states proving "submissions closed and valid bids sealed"
SUBMISSIONS_CLOSED_STATES = ('submission_closed', 'evaluation', 'awarded')

#: tender states proving the bid window is OPEN (released) or beyond — the
#: Tendering stage exits into Bidding once the tender is released.
RELEASED_STATES = ('released', 'clarification', 'submission_closed',
                   'evaluation', 'awarded')


class BeastWorkflowInstance(models.Model):
    _inherit = 'beast.workflow.instance'

    def _competitive_case(self, instance):
        """The PR's sourcing case when its confirmed route runs the tender
        chain; empty recordset otherwise."""
        from odoo.addons.beast_proc_sourcing.models.sourcing_case import \
            COMPETITIVE_ROUTES
        case = self.env['beast.sourcing.case'].sudo().search(
            [('pr_id', '=', instance.res_id)], limit=1)
        if case and case.selected_route in COMPETITIVE_ROUTES:
            return case
        return self.env['beast.sourcing.case'].sudo()

    def _live_tender(self, case):
        return self.env['beast.tender.event'].sudo().search(
            [('sourcing_case_id', '=', case.id),
             ('state', '!=', 'cancelled')], order='id desc', limit=1)

    def _require_tender_state(self, tender, allowed_states, case, *,
                              no_tender_reason, no_tender_action,
                              wrong_state_reason, wrong_state_action):
        """The tender exit-gate skeleton (Track C8) — Tendering and Bidding
        both gate on 'a live tender exists AND its state is in the allowed
        set'; only the allowed set and the wording differ per branch."""
        Error = self.env['beast.error.code']
        if not tender:
            Error.raise_error(
                'TND-001', reason=no_tender_reason,
                required_action=no_tender_action,
                owner=_('Tender Administrator'),
                reference=case.reference)
        if tender.state not in allowed_states:
            Error.raise_error(
                'TND-001',
                reason=wrong_state_reason % (tender.reference, tender.state),
                required_action=wrong_state_action,
                owner=_('Tender Administrator'),
                reference=tender.reference)

    def advance(self, reason=None, fast_track=None):
        Error = self.env['beast.error.code']
        for instance in self:
            stage = instance.current_stage_id
            if (fast_track or not stage
                    or instance.model_name != PR_MODEL
                    or stage.code not in ('tendering', 'bidding',
                                          'evaluation')):
                continue
            case = self._competitive_case(instance)
            if not case:
                continue  # direct route — no tender chain to enforce
            tender = self._live_tender(case)
            # config-aware split: when the workflow HAS a Bidding stage,
            # Tendering exits on release (bidding opens) and Bidding exits on
            # submissions-closed. Without a Bidding stage (legacy/custom
            # workflow), Tendering keeps its old submissions-closed exit.
            has_bidding = 'bidding' in stage.workflow_id.stage_ids.mapped(
                'code')
            if stage.code == 'tendering':
                self._require_tender_state(
                    tender,
                    RELEASED_STATES if has_bidding
                    else SUBMISSIONS_CLOSED_STATES,
                    case,
                    no_tender_reason=_(
                        'Route %s runs the tender chain: the Tendering '
                        'stage exits only through a tender event, and case '
                        '%s has none.')
                    % (case.selected_route, case.reference),
                    no_tender_action=_('Create and release the tender '
                                       '(Tender Monitor), collect bids '
                                       'and close submissions.'),
                    wrong_state_reason=(
                        _('The Tendering stage exits into Bidding once '
                          'the tender is RELEASED (vendors locked, bid '
                          'window open). Tender %s is %s.')
                        if has_bidding else
                        _('The Tendering stage exits only when '
                          'submissions are CLOSED and the valid bids '
                          'sealed (flow 9.7). Tender %s is %s.')),
                    wrong_state_action=(
                        _('Lock the vendors, set the bid dates and '
                          'release the tender.') if has_bidding else
                        _('Release the tender, collect the bids and close '
                          'the submission window first.')))
            elif stage.code == 'bidding':
                self._require_tender_state(
                    tender, SUBMISSIONS_CLOSED_STATES, case,
                    no_tender_reason=_('The Bidding stage runs a tender '
                                       'event, and case %s has none.')
                    % case.reference,
                    no_tender_action=_('Create and release the tender.'),
                    wrong_state_reason=_(
                        'Bidding exits only when the buyer OFFICIALLY '
                        'closes bidding — submissions CLOSED and the '
                        'valid bids sealed (flow 9.7). Tender %s is '
                        '%s.'),
                    wrong_state_action=_('Close the submission window '
                                         '(Close Bidding) first.'))
            else:  # evaluation
                evaluation = tender and self.env['beast.evaluation'].sudo(
                    ).search([('tender_id', '=', tender.id)],
                             order='id desc', limit=1)
                if not evaluation or evaluation.state not in (
                        'completed', 'locked'):
                    Error.raise_error(
                        'TND-001',
                        reason=_('The Evaluation stage exits only when the '
                                 'evaluation is COMPLETED (flow 9.11 entry: '
                                 'evaluation and committee closure '
                                 'completed). %s')
                        % (evaluation
                           and _('Evaluation %s is %s.')
                           % (evaluation.display_name, evaluation.state)
                           or _('Tender %s has no evaluation yet.')
                           % (tender and tender.reference or '-')),
                        required_action=_('Finish technical + commercial '
                                          'evaluation and complete it in '
                                          'the Evaluation Center.'),
                        owner=_('Committee Chairperson'),
                        reference=tender and tender.reference or '')
                committee = evaluation.committee_id
                if committee and committee.state != 'closed':
                    Error.raise_error(
                        'TND-001',
                        reason=_('The committee must CLOSE (votes + chair '
                                 'endorsement) before the PR leaves '
                                 'Evaluation. Committee "%s" is %s.')
                        % (committee.display_name, committee.state),
                        required_action=_('Close the voting and record the '
                                          'chair endorsement.'),
                        owner=_('Committee Chairperson'),
                        reference=tender.reference)
                # The engagement ruling vote is binding: a rejected engagement
                # stops here rather than flowing on to award.
                if evaluation.engagement_verdict == 'rejected':
                    Error.raise_error(
                        'TND-001',
                        reason=_('The ruling committee %s REJECTED the '
                                 'engagement — the PR cannot leave Evaluation '
                                 'toward award.')
                        % (evaluation.ruling_committee_id.display_name or '-'),
                        required_action=_('Re-open the engagement decision or '
                                          'close the PR as No Award.'),
                        owner=_('Committee Chairperson'),
                        reference=tender.reference)
        return super().advance(reason=reason, fast_track=fast_track)


class BeastSourcingCase(models.Model):
    _inherit = 'beast.sourcing.case'

    def action_complete_strategy(self):
        """Approving a COMPETITIVE strategy hands off into the tender chain
        automatically: a draft tender event on the case + the Tender
        Administrator's accountable task (never a silent wait)."""
        res = super().action_complete_strategy()
        from odoo.addons.beast_proc_sourcing.models.sourcing_case import \
            COMPETITIVE_ROUTES
        for case in self:
            if case.selected_route not in COMPETITIVE_ROUTES:
                continue
            Tender = self.env['beast.tender.event'].sudo()
            existing = Tender.search(
                [('sourcing_case_id', '=', case.id),
                 ('state', 'not in', ('cancelled', 'superseded'))], limit=1)
            if existing:
                continue
            pr = case.pr_id
            tender_vals = {
                'name': _('%s — %s') % (
                    dict(case._fields['selected_route'].selection).get(
                        case.selected_route, case.selected_route),
                    pr.reference or case.reference),
                'sourcing_case_id': case.id,
            }
            # Inherit the operational addendum set once at the EVENT level
            # (the tender template lives on the festival event).
            festival = pr.event_id if 'event_id' in pr._fields else False
            if festival and festival.operational_addendum_id:
                tender_vals['operational_addendum_id'] = \
                    festival.operational_addendum_id.id
            tender = Tender.create(tender_vals)
            group = self.env.ref(
                'beast_proc_core.group_role_tender_admin',
                raise_if_not_found=False)
            self.env['beast.task'].sudo().create({
                'name': _('Prepare and release tender %s')
                % tender.reference,
                'model_name': tender._name,
                'res_id': tender.id,
                'role_group_id': group.id if group else False,
                'description': _(
                    'Sourcing strategy approved on %s (route: %s) — the '
                    'draft tender event was created automatically. Assign '
                    'the template, envelopes, criteria/weights, committee '
                    'and deadlines, then approve release (flow 9.6).')
                % (case.reference, case.selected_route),
            })
            case.beast_audit(
                'SRC-TENDER-SPAWN', new_value=tender.reference,
                reason=_('Approved %s strategy handed off automatically: '
                         'draft tender %s created and the Tender '
                         'Administrator task opened.')
                % (case.selected_route, tender.reference))
        return res

class BeastTenderEventAutoAdvance(models.Model):
    _inherit = 'beast.tender.event'

    def action_release(self):
        """Auto-advance: releasing the tender locks the vendors and OPENS the
        bid window, so the PR moves Tendering → Bidding (when the workflow has
        a Bidding stage). The engine stays the sole state mutator."""
        res = super().action_release()
        for tender in self:
            pr = tender.pr_id
            if not pr:
                continue
            instance = pr.beast_instance_id
            if (instance and instance.status == 'running'
                    and instance.current_stage_id.code == 'tendering'
                    and 'bidding' in instance.workflow_id.stage_ids.mapped(
                        'code')):
                pr.beast_advance(
                    reason=_('Tender %s released — vendors locked and bidding '
                             'opened; auto-advanced to Bidding.')
                    % tender.reference)
        return res

    def action_close_submissions(self):
        """Auto-advance (phase 2B, updated for the Bidding split): the buyer
        officially closing the submission window completes Bidding, so the PR
        moves itself on to Evaluation. On a legacy workflow without a Bidding
        stage this still completes Tendering directly. The engine stays the
        sole state mutator."""
        res = super().action_close_submissions()
        for tender in self:
            pr = tender.pr_id
            if not pr:
                continue
            instance = pr.beast_instance_id
            if not (instance and instance.status == 'running'):
                continue
            code = instance.current_stage_id.code
            has_bidding = 'bidding' in instance.workflow_id.stage_ids.mapped(
                'code')
            if code == 'bidding' or (code == 'tendering' and not has_bidding):
                pr.beast_advance(
                    reason=_('Submissions closed on tender %s — Bidding '
                             'complete; auto-advanced to Evaluation.')
                    % tender.reference)
        return res
