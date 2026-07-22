# -*- coding: utf-8 -*-
"""Reusable committee configuration — a named committee = a fixed set of
members with a designated HEAD (chair), defined once and attached to many
evaluations/tenders (instead of re-listing reviewers on every methodology
template). The live committee + members are instantiated from it at tender
generation, preserving the head; surveys stay per (live) committee.
"""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .committee import MEMBER_ROLES


class BeastCommitteeTemplate(models.Model):
    _name = 'beast.committee.template'
    # The actual (standing) committee — a reusable body of people with a head.
    # Live per-tender activity is recorded on beast.committee ("Committee
    # Review"). Model id kept as-is; only the label changes.
    _description = 'BEAST PROC Committee'
    _order = 'name'

    code = fields.Char(index=True, copy=False)
    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    committee_type = fields.Char(
        help="e.g. Technical / Commercial / Operations / Finance / Safety.")
    quorum_count = fields.Integer(
        string='Quorum (voting members)', default=3,
        help="Minimum voting members (chair included); 3/5/7.")
    is_approving = fields.Boolean(
        string='Approving Committee',
        help="This committee's chair approves/rejects the outcome.")
    default_weight = fields.Float(
        string='Default Weight', default=100.0,
        help="Suggested weight when attached to an evaluation (the "
             "methodology may override it).")
    member_ids = fields.One2many(
        'beast.committee.template.member', 'template_id', string='Members')
    head_user_id = fields.Many2one(
        'res.users', string='Committee Head', compute='_compute_head',
        help="The member designated as chair (the head).")
    member_count = fields.Integer(compute='_compute_head')
    description = fields.Text()

    _sql_constraints = [
        ('code_uniq', 'unique(code)',
         'Committee template code must be unique.'),
    ]

    @api.depends('member_ids.role', 'member_ids.user_id')
    def _compute_head(self):
        for rec in self:
            chair = rec.member_ids.filtered(lambda m: m.role == 'chair')
            rec.head_user_id = chair[:1].user_id.id or False
            rec.member_count = len(rec.member_ids)

    @api.constrains('member_ids')
    def _check_single_head(self):
        for rec in self:
            chairs = rec.member_ids.filtered(lambda m: m.role == 'chair')
            if len(chairs) > 1:
                raise ValidationError(_(
                    "Committee '%s' can have only one head (chair) — mark "
                    "exactly one member as Chairperson.") % rec.name)
            secs = rec.member_ids.filtered(lambda m: m.role == 'secretary')
            if len(secs) > 1:
                raise ValidationError(_(
                    "Committee '%s' can have only one secretary.") % rec.name)


class BeastCommitteeTemplateMember(models.Model):
    _name = 'beast.committee.template.member'
    _description = 'BEAST PROC Committee Member'
    _order = 'sequence, id'

    template_id = fields.Many2one(
        'beast.committee.template', required=True, ondelete='cascade',
        index=True)
    sequence = fields.Integer(default=10)
    user_id = fields.Many2one('res.users', string='Member', required=True)
    role = fields.Selection(MEMBER_ROLES, required=True, default='voting')
    member_kind = fields.Selection(
        [('internal', 'Internal'), ('external', 'External')],
        default='internal', required=True,
        help="External = a portal reviewer (technical committee only).")

    _sql_constraints = [
        ('member_uniq', 'unique(template_id, user_id)',
         'A user can appear once per committee template.'),
    ]
