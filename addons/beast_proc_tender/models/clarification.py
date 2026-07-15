# -*- coding: utf-8 -*-
"""Clarifications (flow 9.7 steps 2–3).

Vendors ask questions through the portal ONLY — no direct business-user
communication. Answers are published to ALL bidders EQUALLY: the portal
list shows only ``published`` rows and never the asker's identity.
Publishing is blocked once submissions close (the record stays for the
audit trail). Clarifications never change material price/scope — that path
is the formal addendum (``beast.tender.addendum``).
"""
from odoo import api, fields, models, _


class BeastTenderClarification(models.Model):
    _name = 'beast.tender.clarification'
    _description = 'BEAST PROC Tender Clarification'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade', index=True)
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', string='Asked By (Invitation)',
        ondelete='set null', index=True,
        help="The asking vendor's invitation; empty = internal question. "
             "NEVER shown on the portal — answers are anonymous and equal.")
    question = fields.Text(required=True)
    asked_at = fields.Datetime(
        default=fields.Datetime.now, readonly=True, required=True)
    answer = fields.Text()
    answered_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    answered_at = fields.Datetime(readonly=True, copy=False)
    published = fields.Boolean(
        readonly=True, copy=False, index=True,
        help="Published answers are visible to ALL bidders equally, without "
             "the asker's identity.")
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)

    def name_get(self):
        return [(rec.id, '%s — Q#%s' % (rec.tender_id.reference, rec.id))
                for rec in self]

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec in records:
            rec.beast_audit(
                'TND-QA-ASK',
                portal_identity=(rec.invitation_id._portal_identity()
                                 if rec.invitation_id else False),
                reason=_('Clarification question received on tender %s '
                         '(%s).')
                       % (rec.tender_id.reference,
                          _('vendor via portal') if rec.invitation_id
                          else _('internal')))
        return records

    def action_publish_answer(self):
        """Publish the answer to ALL bidders equally. Blocked after
        submission close (TND-001) and without an answer text."""
        if not (self.env.user.has_group('beast_proc_core.group_role_tender_admin')
                or self.env.user.has_group('beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('publishing clarification answers requires the '
                         'Tender Administrator role (formal answers, no '
                         'direct business-user communication).'),
                required_action=_('Route the answer to the Tender '
                                  'Administrator.'),
                owner=_('Tender Administrator'))
        for rec in self:
            if rec.tender_id.state in ('submission_closed', 'evaluation',
                                       'awarded', 'cancelled'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('answers cannot be published after submissions '
                             'closed (tender %s is %s).')
                           % (rec.tender_id.reference, rec.tender_id.state),
                    required_action=_('No action — the clarification record '
                                      'remains for the audit trail.'),
                    reference=rec.tender_id.reference)
            if not (rec.answer or '').strip():
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('the clarification has no answer text — an '
                             'answer is required before publishing.'),
                    required_action=_('Record the formal answer, then '
                                      'publish it to all bidders equally.'),
                    owner=_('Tender Administrator'),
                    reference=rec.tender_id.reference)
            rec.write({
                'published': True,
                'answered_by_id': self.env.uid,
                'answered_at': fields.Datetime.now(),
            })
            rec.beast_audit(
                'TND-QA-PUBLISH',
                reason=_('Clarification answer published to ALL bidders '
                         'equally (asker identity withheld).'))
        return True

    @api.model
    def get_portal_visible(self, tender):
        """The portal Q&A projection: published rows only — equal visibility
        for every bidder, never exposing the asker."""
        return self.search([
            ('tender_id', '=', tender.id),
            ('published', '=', True),
        ], order='answered_at asc, id asc')
