# -*- coding: utf-8 -*-
"""Committee closure pack (flow 9.10 steps 6–7).

The pack aggregates composition + COI status, every effective score with
its reason (originals AND revisions — the moderation history stays
visible), the ranking with its calculation basis, every vote with its
reason, and the chair endorsement. Generation wraps the summary as a
controlled ``beast.document`` (doc_type 'report', confidentiality
'confidential'); freezing stage-locks the document — subsequent content
changes raise (versioned, frozen pack). Distribution is logged through
the document access log (every open records an access row).
"""
import base64

from odoo import fields, models, _

PACK_STATES = [('draft', 'Draft'), ('frozen', 'Frozen')]


class BeastClosurePack(models.Model):
    _name = 'beast.closure.pack'
    _description = 'BEAST PROC Committee Closure Pack'
    _inherit = ['beast.transaction.mixin', 'mail.thread']
    _order = 'id desc'

    committee_id = fields.Many2one(
        'beast.committee', required=True, ondelete='restrict', index=True)
    state = fields.Selection(
        PACK_STATES, default='draft', required=True, tracking=True,
        copy=False)
    generated_at = fields.Datetime(readonly=True, copy=False)
    generated_by_id = fields.Many2one('res.users', readonly=True, copy=False)
    content_summary = fields.Text(
        readonly=True, copy=False,
        help="Auto-built pack content: members + COI status, effective "
             "scores with reasons, ranking with basis, votes with "
             "reasons, moderation history, endorsement.")
    document_id = fields.Many2one(
        'beast.document', string='Pack Document', readonly=True, copy=False,
        help="Controlled document (report, confidential). Its access log "
             "is the distribution log of the pack.")
    company_id = fields.Many2one(
        related='committee_id.company_id', store=True, readonly=True)

    _sql_constraints = [
        ('committee_uniq', 'unique(committee_id)',
         'A committee has exactly one closure pack.'),
    ]

    def name_get(self):
        return [(rec.id, _('Closure Pack %s')
                 % (rec.committee_id.tender_id.reference or rec.id))
                for rec in self]

    def _raise(self, code, reason, required_action, owner):
        self.env['beast.error.code'].raise_error(
            code, reason=reason, required_action=required_action,
            owner=owner, reference=self.committee_id.tender_id.reference)

    def _assert_secretary_or_chair(self, what):
        self.ensure_one()
        if self.env.su or self.env.user.has_group(
                'beast_proc_core.group_beast_admin'):
            return
        allowed = self.committee_id.member_ids.filtered(
            lambda m: m.active and m.role in ('chair', 'secretary'))
        if self.env.user not in allowed.mapped('user_id'):
            self._raise(
                'APR-001',
                _('%s is reserved to the committee secretary or '
                  'chairperson.') % what,
                _('Route the action to the secretary (minutes/pack owner) '
                  'or the chair.'), _('Committee Secretary'))

    # ------------------------------------------------------------------
    # Content assembly
    # ------------------------------------------------------------------
    def _build_summary(self):
        self.ensure_one()
        committee = self.committee_id
        tender = committee.tender_id
        evaluation = self.env['beast.evaluation'].sudo().search(
            [('tender_id', '=', tender.id)], limit=1)
        lines = [
            _('COMMITTEE CLOSURE PACK — %s (%s)') % (tender.reference,
                                                     tender.name),
            _('Generated: %s by %s') % (fields.Datetime.now(),
                                        self.env.user.name),
            '',
            _('== COMPOSITION & COI =='),
        ]
        roles = dict(self.env['beast.committee.member']._fields[
            'role'].selection)
        for member in committee._all_members():
            status = []
            status.append(_('COI declared') if member.coi_declared
                          else _('COI NOT declared'))
            if member.coi_conflict:
                status.append(_('CONFLICT — replaced by %s')
                              % (member.replaced_by_id.user_id.name
                                 if member.replaced_by_id else _('nobody')))
            if not member.active:
                status.append(_('inactive'))
            note = _(' Note: %s') % member.coi_note if member.coi_note \
                else ''
            lines.append('- %s (%s): %s.%s' % (
                member.user_id.name, roles.get(member.role, member.role),
                '; '.join(status), note))
        lines += ['', _('== QUORUM =='),
                  _('Configured quorum: %s voting members. Voting closed: '
                    '%s.') % (committee.quorum_count,
                              committee.voting_closed)]
        lines += ['', _('== SCORES (effective; originals retained) ==')]
        originals = evaluation.score_ids.filtered(
            lambda s: not s.is_revision) if evaluation else []
        for original in originals:
            effective = original.effective()
            entry = ('- %s / "%s" / %s: %s (%s)' % (
                original.invitation_id.vendor_profile_id.partner_id.name,
                original.criterion_id.name, original.evaluator_id.name,
                effective.score, effective.reason))
            if effective != original:
                entry += _(' [moderated revision of original %s (%s)]') % (
                    original.score, original.reason)
            if effective.is_disqualifying:
                entry += _(' [DISQUALIFYING — evidence: %s]') \
                    % (effective.evidence_ref or '')
            lines.append(entry)
        lines += ['', _('== RANKING (with calculation basis) ==')]
        for line in (evaluation.ranking_line_ids if evaluation else []):
            lines.append('- #%s %s: technical %.2f / commercial %.2f / '
                         'combined %.2f%s' % (
                             line.rank or '-', line.vendor_name,
                             line.technical_score, line.commercial_score,
                             line.combined_score,
                             '' if line.qualified
                             else _(' [NOT QUALIFIED]')))
            lines.append('  %s' % (line.calculation_basis or '').replace(
                '\n', '\n  '))
        lines += ['', _('== MODERATION HISTORY ==')]
        for moderation in (evaluation.moderation_ids if evaluation else []):
            lines.append(
                '- %s requested by %s on %s (%s). Resolution: %s' % (
                    moderation.state, moderation.requested_by_id.name,
                    moderation.score_id.display_name, moderation.reason,
                    moderation.resolved_score_id.display_name
                    if moderation.resolved_score_id else _('pending')))
        lines += ['', _('== VOTES (mandatory reasons) ==')]
        decisions = dict(self.env['beast.committee.vote']._fields[
            'decision'].selection)
        for vote in committee.vote_ids:
            entry = '- %s: %s at %s. Reason: %s' % (
                vote.member_id.user_id.name,
                decisions.get(vote.decision, vote.decision), vote.cast_at,
                vote.reason)
            if vote.condition_note:
                entry += _(' Conditions: %s') % vote.condition_note
            lines.append(entry)
        lines += ['', _('== CHAIR ENDORSEMENT ==')]
        if committee.endorsed_at:
            lines.append('%s — %s (%s)' % (
                committee.endorsement, committee.endorsed_by_id.name,
                committee.endorsed_at))
        else:
            lines.append(_('Not yet endorsed.'))
        return '\n'.join(lines)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def action_generate(self):
        for rec in self:
            rec._assert_secretary_or_chair(_('Generating the closure pack'))
            if rec.state != 'draft':
                rec._raise(
                    'TND-001',
                    _('the closure pack is frozen — its content is final '
                      'and versioned.'),
                    _('A frozen pack never regenerates; corrections '
                      'require a formally approved new version.'),
                    _('Committee Secretary'))
            summary = rec._build_summary()
            attachment = self.env['ir.attachment'].create({
                'name': 'closure_pack_%s.txt'
                        % (rec.committee_id.tender_id.reference or rec.id),
                'datas': base64.b64encode(summary.encode('utf-8')),
                'res_model': rec._name,
                'res_id': rec.id,
                'mimetype': 'text/plain',
            })
            if rec.document_id:
                # Versioned: the chain is preserved, prior versions stay
                # readable.
                document = rec.document_id.action_new_version(attachment.id)
            else:
                document = self.env['beast.document'].create({
                    'name': _('Closure Pack %s')
                            % rec.committee_id.tender_id.reference,
                    'attachment_id': attachment.id,
                    'res_model': rec._name,
                    'res_id': rec.id,
                    'doc_type': 'report',
                    'confidentiality': 'confidential',
                })
            rec.write({
                'content_summary': summary,
                'generated_at': fields.Datetime.now(),
                'generated_by_id': self.env.uid,
                'document_id': document.id,
            })
            rec.beast_audit(
                'COM-PACK-GENERATE',
                new_value=document.reference,
                evidence_ref=document.reference,
                reason=_('Closure pack generated (version %s): '
                         'composition, COI, scores, ranking, votes, '
                         'moderation history, endorsement.')
                       % document.version)
        return True

    def action_freeze(self):
        for rec in self:
            rec._assert_secretary_or_chair(_('Freezing the closure pack'))
            if rec.state != 'draft':
                rec._raise(
                    'TND-001',
                    _('the closure pack is already frozen.'),
                    _('No action needed.'), _('Committee Secretary'))
            if not rec.document_id:
                rec._raise(
                    'ATT-001',
                    _('the closure pack has not been generated.'),
                    _('Generate the pack first.'), _('Committee Secretary'))
            rec.document_id.write({'stage_locked': True})
            rec.write({'state': 'frozen'})
            rec.beast_audit(
                'COM-PACK-FREEZE',
                new_value='frozen',
                evidence_ref=rec.document_id.reference,
                reason=_('Closure pack frozen — the pack document is '
                         'stage-locked; distribution stays logged through '
                         'its access log.'))
        return True

    def action_open_document(self):
        """Open the pack document — every open is a logged distribution
        event (document access log)."""
        self.ensure_one()
        if self.document_id:
            self.document_id.log_access(
                'read', _('Closure pack opened by %s') % self.env.user.name)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Closure Pack Document'),
            'res_model': 'beast.document',
            'view_mode': 'form',
            'res_id': self.document_id.id,
        }
