# -*- coding: utf-8 -*-
"""Committee surveys (phase 2C.1) — per-committee weighted surveys.

Each committee (Technical / Commercial / Procurement / …) carries its own
list of surveys, of three kinds:

* ``self``       — the buyer / committee members score it;
* ``vendor``     — the vendor fills it (part of the response);
* ``engagement`` — the vendor fills it and the result is STORED as a
                   persistent engagement on the vendor.

Vendor and engagement surveys can only be filled by a vendor whose
``portal.vendor`` record is APPROVED (portal.vendor is the qualification
system of record); an unapproved vendor must first complete the existing
portal qualification survey. Surveys wrap Odoo's native ``survey.survey``
(the drag-drop builder is layered on that in 2C.3); BEAST adds the kind,
the weight and the gate. The template lines are the reusable configuration;
the live committee lines are instantiated from them at evaluation
auto-generation.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

SURVEY_KINDS = [
    ('self', 'Self — buyer / committee scores'),
    ('vendor', 'Vendor — the vendor fills it'),
    ('engagement', 'Engagement — vendor fills; stored on the vendor'),
]
#: kinds a vendor fills (gated on portal.vendor approval)
VENDOR_FILLED_KINDS = ('vendor', 'engagement')


def _check_survey_weight(records):
    """Shared weight discipline for template + live committee surveys.

    Self/vendor surveys are SCORING — they must carry a positive weight.
    ENGAGEMENT surveys are the non-scoring information-capture mode (B):
    they may be weightless (weight 0, excluded from the committee score);
    only a negative weight is ever rejected.
    """
    for rec in records:
        if rec.kind == 'engagement':
            if rec.weight < 0:
                raise ValidationError(_(
                    "An engagement survey's weight cannot be negative — "
                    "leave it at 0 (non-scoring information capture) or set "
                    "a positive weight to score it."))
        elif rec.weight <= 0:
            raise ValidationError(_(
                "Every scoring survey must carry a positive weight — "
                "engagement surveys capture information and may be "
                "weightless, but self/vendor surveys drive the outcome."))


class BeastEvaluationTemplateSurvey(models.Model):
    _name = 'beast.evaluation.template.survey'
    _description = 'BEAST PROC Evaluation Template Committee Survey'
    _order = 'committee_template_id, sequence, id'

    committee_template_id = fields.Many2one(
        'beast.evaluation.template.committee', required=True,
        ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    survey_id = fields.Many2one(
        'survey.survey', string='Survey', required=True, ondelete='restrict')
    kind = fields.Selection(SURVEY_KINDS, required=True, default='self')
    weight = fields.Float(
        default=100.0,
        help="Weight of this survey within its committee (self/vendor "
             "surveys must be weighted and feed survey → committee → "
             "overall). ENGAGEMENT surveys are non-scoring information "
             "capture and may be weightless (weight 0).")

    @api.constrains('weight', 'kind')
    def _check_weight_positive(self):
        _check_survey_weight(self)


class BeastCommitteeSurvey(models.Model):
    _name = 'beast.committee.survey'
    _description = 'BEAST PROC Committee Survey (live)'
    _order = 'committee_id, sequence, id'

    committee_id = fields.Many2one(
        'beast.committee', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    survey_id = fields.Many2one(
        'survey.survey', string='Survey', required=True, ondelete='restrict')
    kind = fields.Selection(SURVEY_KINDS, required=True, default='self')
    weight = fields.Float(
        default=100.0,
        help="Self/vendor surveys must be weighted; ENGAGEMENT surveys are "
             "non-scoring information capture and may be weightless "
             "(weight 0).")
    result_score = fields.Float(
        string='Achieved Score (%)', copy=False,
        help="The score achieved on this survey (0-100), taken from the "
             "completed survey response's native scoring; feeds the "
             "committee's weighted score.")
    min_pass = fields.Float(
        related='survey_id.scoring_success_min', readonly=True,
        string='Minimum to Pass (%)')

    @api.constrains('weight', 'kind')
    def _check_weight_positive(self):
        _check_survey_weight(self)

    def action_open_engagement_builder(self):
        """Open the drag-drop builder for this committee survey (from the
        committee's Surveys tab)."""
        self.ensure_one()
        if not self.survey_id:
            raise ValidationError(_("Attach a survey first."))
        return self.survey_id.action_open_engagement_builder()

    def record_result(self, user_input):
        """Store the native weighted score from a completed survey response
        onto this line (text answers are not scored natively, so they are
        excluded automatically)."""
        self.ensure_one()
        if user_input and user_input.state == 'done':
            self.result_score = user_input.scoring_percentage
        return self.result_score

    def can_vendor_fill(self, vendor_profile):
        """Vendor / engagement surveys are fillable only by an APPROVED
        portal vendor (else they must complete the portal qualification
        survey first). Self surveys are internal — not vendor-fillable."""
        self.ensure_one()
        if self.kind not in VENDOR_FILLED_KINDS:
            return False
        return bool(vendor_profile
                    and vendor_profile.portal_state == 'approved')

    def assert_vendor_can_fill(self, vendor_profile):
        self.ensure_one()
        if not self.can_vendor_fill(vendor_profile):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('The vendor must be APPROVED on the portal before '
                         'filling the "%s" survey — the portal '
                         'qualification survey comes first.')
                % (self.survey_id.display_name),
                required_action=_('Complete the portal vendor qualification '
                                  'survey; approval unlocks the tender '
                                  'surveys.'),
                owner=_('Vendor Qualification Officer'))
        return True


class BeastEvaluationTemplateCommittee(models.Model):
    _inherit = 'beast.evaluation.template.committee'

    survey_line_ids = fields.One2many(
        'beast.evaluation.template.survey', 'committee_template_id',
        string='Surveys', copy=True)


class BeastCommittee(models.Model):
    _inherit = 'beast.committee'

    survey_line_ids = fields.One2many(
        'beast.committee.survey', 'committee_id', string='Surveys')


class BeastVendorEngagement(models.Model):
    _name = 'beast.vendor.engagement'
    _description = 'BEAST PROC Vendor Engagement'
    _order = 'id desc'

    vendor_profile_id = fields.Many2one(
        'beast.vendor.profile', string='Vendor', required=True,
        ondelete='cascade', index=True)
    tender_id = fields.Many2one('beast.tender.event', string='Tender',
                                ondelete='set null', index=True)
    committee_id = fields.Many2one('beast.committee', string='Committee',
                                   ondelete='set null')
    survey_id = fields.Many2one('survey.survey', string='Engagement Survey')
    user_input_id = fields.Many2one(
        'survey.user_input', string='Response',
        help="The vendor's engagement-survey response.")
    engagement_date = fields.Date(default=fields.Date.context_today)
    score = fields.Float(help="Engagement score (if scored).")
    notes = fields.Text()
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    @api.model
    def record_engagement(self, vendor_profile, survey, user_input=None,
                          tender=None, committee=None, score=0.0, notes=None):
        """Store a persistent engagement for the vendor (req: engagements
        stored for the vendor). Idempotent per (vendor, survey, tender)."""
        existing = self.search([
            ('vendor_profile_id', '=', vendor_profile.id),
            ('survey_id', '=', survey.id),
            ('tender_id', '=', tender.id if tender else False)], limit=1)
        vals = {
            'vendor_profile_id': vendor_profile.id,
            'survey_id': survey.id,
            'user_input_id': user_input.id if user_input else False,
            'tender_id': tender.id if tender else False,
            'committee_id': committee.id if committee else False,
            'score': score, 'notes': notes or False,
        }
        if existing:
            existing.write(vals)
            return existing
        return self.create(vals)


class BeastVendorProfileEngagement(models.Model):
    _inherit = 'beast.vendor.profile'

    engagement_ids = fields.One2many(
        'beast.vendor.engagement', 'vendor_profile_id',
        string='Engagements')
    engagement_count = fields.Integer(compute='_compute_engagement_count')

    def _compute_engagement_count(self):
        for rec in self:
            rec.engagement_count = len(rec.engagement_ids)
