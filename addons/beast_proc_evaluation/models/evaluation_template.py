# -*- coding: utf-8 -*-
"""Evaluation Template — a configurable procurement methodology.

Each template captures how a class of procurement is evaluated: the scored
criteria (grouped into sections, per technical/commercial kind), the
committee structure (with per-committee weight for the full weighted-score
hierarchy), the response/survey template, the minimum score, the technical
pass threshold, the mandatory reviewers and the approval requirement.

Batch 1 delivers the CONFIG (models + seeds + resolution helpers). Batch 2
consumes it: when a sourcing event is launched the routing engine resolves
the template (via the Spend Pool's ``evaluation_template_code``) and
auto-generates the evaluation, committees, survey and reviewer assignments.

Section + per-committee weight are the layers the current evaluation lacks;
they exist here now so Batch 3's weighted-score hierarchy has a config home.
Soft ``*_code`` links avoid a dependency cycle with core's Spend Pool.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

CRITERION_KINDS = [('technical', 'Technical'), ('commercial', 'Commercial')]


class BeastEvaluationTemplate(models.Model):
    _name = 'beast.evaluation.template'
    _description = 'BEAST PROC Evaluation Template'
    _order = 'sequence, id'

    code = fields.Char(required=True, index=True, copy=False)
    name = fields.Char(required=True, translate=True)
    methodology = fields.Char(
        help="Human label for the procurement methodology, e.g. "
             "'High Value Procurement', 'Creative Services'.")
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    company_ids = fields.Many2many('res.company', string='Companies')
    context_applicability = fields.Selection(
        [('corporate', 'Corporate'), ('event', 'Events'), ('both', 'Both')],
        default='both', required=True)
    criterion_ids = fields.One2many(
        'beast.evaluation.template.criterion', 'template_id',
        string='Criteria', copy=True)
    committee_ids = fields.One2many(
        'beast.evaluation.template.committee', 'template_id',
        string='Committees', copy=True)

    technical_pass_threshold = fields.Float(
        default=70.0,
        help="Minimum technical score to qualify commercially. Policy "
             "ruling P-1: 70/100 is a FLOOR — templates may raise it, "
             "never lower it (beast_evaluation.technical_floor).")

    @api.constrains('technical_pass_threshold')
    def _check_policy_floor(self):
        floor = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_evaluation.technical_floor', '70'))
        for rec in self:
            if rec.technical_pass_threshold < floor:
                self.env['beast.error.code'].raise_error(
                    'THR-001',
                    reason=_('template %s sets a technical threshold of '
                             '%g — below the policy floor of %g/100 '
                             '(ruling P-1: raising is allowed, lowering '
                             'never).')
                    % (rec.code, rec.technical_pass_threshold, floor),
                    required_action=_('Set the threshold to %g or '
                                      'higher.') % floor,
                    owner=_('Head of Procurement'),
                    reference=rec.code)

    @api.model
    def _enforce_policy_floor(self):
        """Idempotent data-fix (runs on every upgrade): templates below
        the policy floor are raised to it with a guardian audit — the
        historic EVT-LOW 60 was a live policy violation."""
        floor = float(self.env['ir.config_parameter'].sudo().get_param(
            'beast_evaluation.technical_floor', '70'))
        below = self.search(
            [('technical_pass_threshold', '<', floor)])
        for rec in below:
            old = rec.technical_pass_threshold
            rec.technical_pass_threshold = floor
            self.env['beast.audit.event'].log(
                rec._name, rec.id, 'EVA-FLOOR-RESEED',
                old_value='%g' % old, new_value='%g' % floor,
                guardian_flag=True,
                reason=_('Template %s threshold raised %g → %g: the '
                         'policy 70/100 technical minimum is a floor '
                         '(ruling P-1).') % (rec.code, old, floor))
        return True

    @api.model
    def _seed_combined_weights(self):
        """Seed the policy 60/40 combined split ONCE (ruling A1/D1) —
        an existing configured value is an admin decision and stays."""
        icp = self.env['ir.config_parameter'].sudo()
        if not icp.get_param('beast_evaluation.combined_weights'):
            icp.set_param('beast_evaluation.combined_weights', '60,40')
        return True
    response_template_code = fields.Char(
        string='Response / Survey Template Code',
        help="Soft link to a beast.response.template (the survey).")
    allow_requester_recommendation = fields.Boolean(
        string='Requester May Recommend Vendors',
        help="When set, a requester whose PR suggests this tender template may "
             "recommend a vendor (by e-mail, with a reason + documents) — the "
             "permission travels with the methodology. The buyer can also "
             "enable it per request, and a global configuration policy still "
             "applies as a fallback.")
    notes = fields.Text()

    _sql_constraints = [
        ('code_uniq', 'unique(code)',
         'Evaluation Template code must be unique.'),
    ]

    def name_get(self):
        return [(r.id, '[%s] %s' % (r.code, r.name)) for r in self]

    @api.constrains('criterion_ids')
    def _check_criteria_weights(self):
        """Weights must total 100 per kind — same discipline as the tender
        criteria (only enforced when criteria of that kind exist)."""
        Rules = self.env['beast.scoring.rules']
        for tmpl in self:
            for kind, _label in CRITERION_KINDS:
                lines = tmpl.criterion_ids.filtered(
                    lambda c: c.kind == kind)
                if lines and not Rules.weights_total_100(
                        sum(lines.mapped('weight'))):
                    raise ValidationError(_(
                        "Template '%s': %s criteria weights must total 100 "
                        "(currently %.2f).")
                        % (tmpl.code, dict(CRITERION_KINDS)[kind],
                           sum(lines.mapped('weight'))))

    @api.constrains('committee_ids')
    def _check_committee_weights(self):
        for tmpl in self:
            # Only SCORING committees (weight > 0) drive the weighted supplier
            # score and must total 100. ENGAGEMENT committees carry weight 0
            # (non-scoring information capture, E3 engagement mode) and are
            # excluded from the total-100 discipline.
            scoring = tmpl.committee_ids.filtered(lambda c: c.weight > 0)
            if len(scoring) > 1 and not self.env[
                    'beast.scoring.rules'].weights_total_100(
                    sum(scoring.mapped('weight'))):
                raise ValidationError(_(
                    "Template '%s': scoring committee weights must total 100 "
                    "when more than one scoring committee is defined "
                    "(currently %.2f). Engagement committees (weight 0) are "
                    "excluded.")
                    % (tmpl.code, sum(scoring.mapped('weight'))))

    @api.model
    def resolve_by_code(self, code):
        """Resolve the template with this code (supplied by the procurement
        playbook), else empty recordset."""
        if not code:
            return self.browse()
        return self.search([('code', '=', code)], limit=1)


class BeastEvaluationTemplateCriterion(models.Model):
    _name = 'beast.evaluation.template.criterion'
    _description = 'BEAST PROC Evaluation Template Criterion'
    _order = 'template_id, kind, section, sequence, id'

    template_id = fields.Many2one(
        'beast.evaluation.template', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    kind = fields.Selection(CRITERION_KINDS, required=True, default='technical')
    section = fields.Char(
        help="Optional grouping (feeds the section-weight layer of the "
             "weighted-score hierarchy).")
    weight = fields.Float(
        required=True, default=0.0,
        help="Percentage weight within its kind (kind weights total 100).")
    is_price = fields.Boolean(
        string='Price Competitiveness (auto-scored)',
        help="Marks the commercial PRICE criterion (C1) — score auto-derived "
             "from the normalized/true cost (lowest = 100). Copied onto the "
             "tender criterion when the template is applied.")
    description = fields.Text()


class BeastEvaluationTemplateCommittee(models.Model):
    _name = 'beast.evaluation.template.committee'
    _description = 'BEAST PROC Evaluation Template Committee'
    _order = 'template_id, sequence, id'

    template_id = fields.Many2one(
        'beast.evaluation.template', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    committee_type = fields.Char(
        help="e.g. Technical, Commercial, Operations, Finance, Safety.")
    weight = fields.Float(
        default=100.0,
        help="Committee weight in the overall supplier score (scoring "
             "committee weights total 100 when more than one is defined). "
             "Set 0 for a non-scoring ENGAGEMENT committee — it captures "
             "information and is excluded from the weighted score.")
    quorum_count = fields.Integer(default=3)
    reviewer_role_xmlid = fields.Char(
        string='Reviewer Role',
        help="Optional group xmlid whose members are candidate reviewers "
             "(e.g. beast_proc_core.group_role_technical_evaluator).")
    reviewer_user_ids = fields.Many2many(
        'res.users', 'beast_eval_tmpl_committee_reviewer_rel',
        'committee_id', 'user_id', string='Named Reviewers')
    mandatory = fields.Boolean(default=True)
    is_approving = fields.Boolean(
        string='Approving Committee',
        help="When set, this committee's chair approves/rejects the outcome. "
             "Not every committee approves — others are evaluate/score-only.")
    committee_template_id = fields.Many2one(
        'beast.committee.template', string='Reusable Committee',
        help="Attach a preconfigured committee (its members + head). When "
             "set, the live committee is built from it; the weight below is "
             "the methodology's own weighting.")
