# -*- coding: utf-8 -*-
"""Addenda (flow 9.6 AC 'released version cannot be silently edited;
addendum required' + flow 9.7 step 3).

The addendum is THE sanctioned change path for released tender content:
issuing one may extend the submission deadline (written through the
``beast_addendum_change`` context flag that bypasses the frozen-content
guard — the ONLY code path allowed to), notifies every bidder equally, and
every invitation must acknowledge it before that vendor can submit
(enforced in ``beast.bid.submission.action_vendor_submit``).
"""
from odoo import fields, models, _

ADDENDUM_STATES = [
    ('draft', 'Draft'),
    ('issued', 'Issued'),
]


class BeastTenderAddendum(models.Model):
    _name = 'beast.tender.addendum'
    _description = 'BEAST PROC Tender Addendum'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    tender_id = fields.Many2one(
        'beast.tender.event', required=True, ondelete='cascade', index=True)
    name = fields.Char(required=True)
    description = fields.Text(
        required=True,
        help="The formal content change — shared equally with every bidder.")
    issued_at = fields.Datetime(readonly=True, copy=False)
    issued_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    new_submission_deadline = fields.Datetime(
        help="Optional deadline extension — written onto the tender through "
             "the sanctioned addendum path when issued.")
    state = fields.Selection(
        ADDENDUM_STATES, default='draft', required=True, tracking=True,
        copy=False)
    acknowledgement_ids = fields.One2many(
        'beast.addendum.ack', 'addendum_id', string='Acknowledgements')
    company_id = fields.Many2one(
        related='tender_id.company_id', store=True, readonly=True)

    def name_get(self):
        return [(rec.id, '%s — %s' % (rec.tender_id.reference, rec.name))
                for rec in self]

    def action_issue(self):
        if not (self.env.user.has_group('beast_proc_core.group_role_tender_admin')
                or self.env.user.has_group('beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('issuing an addendum requires the Tender '
                         'Administrator role.'),
                required_action=_('Route the addendum to the Tender '
                                  'Administrator.'),
                owner=_('Tender Administrator'))
        now = fields.Datetime.now()
        for rec in self:
            tender = rec.tender_id
            if rec.state != 'draft':
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('addendum "%s" is already issued.') % rec.name,
                    required_action=_('Issue a further addendum for new '
                                      'changes.'),
                    reference=tender.reference)
            if tender.state not in ('released', 'clarification'):
                self.env['beast.error.code'].raise_error(
                    'TND-001',
                    reason=_('addenda apply to released tenders only '
                             '(tender %s is %s) — before release the content '
                             'is simply edited.')
                           % (tender.reference, tender.state),
                    required_action=_('Release the tender, or edit the draft '
                                      'content directly.'),
                    reference=tender.reference)
            old_deadline = tender.submission_deadline
            if rec.new_submission_deadline:
                if rec.new_submission_deadline <= now:
                    self.env['beast.error.code'].raise_error(
                        'TND-001',
                        reason=_('the extended submission deadline %s is not '
                                 'in the future (BEAST server clock).')
                               % rec.new_submission_deadline,
                        required_action=_('Set a future deadline extension.'),
                        reference=tender.reference)
                # THE sanctioned change path: the addendum context flag is
                # the only bypass of the frozen-content guard.
                tender.with_context(beast_addendum_change=True).write(
                    {'submission_deadline': rec.new_submission_deadline})
            rec.write({
                'state': 'issued',
                'issued_at': now,
                'issued_by_id': self.env.uid,
            })
            rec.beast_audit(
                'TND-ADDENDUM',
                old_value=str(old_deadline or ''),
                new_value=str(rec.new_submission_deadline or old_deadline or ''),
                reason=_('Addendum "%s" issued: %s%s')
                       % (rec.name, rec.description,
                          _(' Submission deadline extended to %s.')
                          % rec.new_submission_deadline
                          if rec.new_submission_deadline else ''))
            tender.beast_audit(
                'TND-ADDENDUM', new_value=rec.name,
                reason=_('Formal addendum issued — every bidder is notified '
                         'equally and must acknowledge before submitting.'))
            # Equal notification of every invited bidder
            partners = tender.invitation_ids.filtered(
                lambda i: i.state in ('invited', 'acknowledged')
            ).mapped('vendor_profile_id.partner_id')
            if partners:
                tender.message_post(
                    body=_('Addendum "%s" issued on tender %s: %s')
                         % (rec.name, tender.reference, rec.description),
                    partner_ids=partners.ids)
        return True

    def is_acknowledged_by(self, invitation):
        self.ensure_one()
        return bool(self.env['beast.addendum.ack'].search_count([
            ('addendum_id', '=', self.id),
            ('invitation_id', '=', invitation.id),
        ]))

    def action_portal_acknowledge(self, invitation):
        """Vendor acknowledgement (portal controller entry point) —
        idempotent; audited with the portal identity."""
        self.ensure_one()
        invitation.ensure_one()
        if self.state != 'issued':
            self.env['beast.error.code'].raise_error(
                'TND-001',
                reason=_('only issued addenda can be acknowledged.'),
                required_action=_('No action needed.'),
                reference=self.tender_id.reference)
        if self.is_acknowledged_by(invitation):
            return True
        self.env['beast.addendum.ack'].create({
            'addendum_id': self.id,
            'invitation_id': invitation.id,
        })
        self.beast_audit(
            'TND-ADDENDUM-ACK',
            new_value=invitation.vendor_profile_id.partner_id.display_name,
            portal_identity=invitation._portal_identity(),
            reason=_('Vendor acknowledged addendum "%s" on tender %s.')
                   % (self.name, self.tender_id.reference))
        return True


class BeastAddendumAck(models.Model):
    _name = 'beast.addendum.ack'
    _description = 'BEAST PROC Addendum Acknowledgement'
    _order = 'id desc'

    addendum_id = fields.Many2one(
        'beast.tender.addendum', required=True, ondelete='cascade',
        index=True)
    invitation_id = fields.Many2one(
        'beast.vendor.invitation', required=True, ondelete='cascade',
        index=True)
    acknowledged_at = fields.Datetime(
        default=fields.Datetime.now, readonly=True, required=True)

    _sql_constraints = [
        ('addendum_invitation_uniq', 'unique(addendum_id, invitation_id)',
         'This invitation already acknowledged this addendum.'),
    ]
