# -*- coding: utf-8 -*-
"""BEAST vendor profile — master data over ``res.partner`` (flow 9.5, ZVND01).

Design (Spec v3 D5 / R-002 / R-008):

* The profile is BEAST's procurement-control face of a vendor. KYC/onboarding
  data lives in ``portal.vendor`` (``custom_vendor_portal``) and is NEVER
  duplicated — it surfaces through related read-only fields only.
* The profile is **master data, not an engine transaction**: its
  ``qualification_status`` is a plain selection (no workflow instance), but
  every change is audited through the immutable trail (``VND-QUAL-*``).
* ``assert_invitable()`` is THE protected gate consumed by tender invitations
  (Phase 6): only qualified AND unrestricted vendors pass (QUO-001 otherwise).
* Restriction/suspension requires independent approval authority (Head of
  Procurement) with a mandatory reason; suspension raises the Guardian flag.
* Merge survival (R-008): the merge wizard re-points ``partner_id`` FKs; the
  profile carries a unique constraint per partner and a post-merge integrity
  check ``verify_partner_links()``.
"""
from datetime import timedelta

from odoo import api, fields, models, _

RESTRICTIONS = [
    ('none', 'None'),
    ('restricted', 'Restricted'),
    ('suspended', 'Suspended'),
]

CLASSIFICATIONS = [
    ('preferred', 'Preferred'),
    ('approved', 'Approved'),
    ('improvement_plan', 'Approved with Improvement Plan'),
    ('restricted', 'Restricted'),
    ('suspended', 'Suspended'),
    ('removal_recommended', 'Removal Recommended'),
]


class BeastVendorProfile(models.Model):
    _name = 'beast.vendor.profile'
    _description = 'BEAST PROC Vendor Profile'
    _inherit = ['beast.transaction.mixin', 'mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'partner_id'

    partner_id = fields.Many2one(
        'res.partner', string='Vendor', required=True, ondelete='restrict',
        index=True, tracking=True,
        help="The Odoo partner (AVL identity). One profile per partner; "
             "partner merges re-point this FK (R-008), never duplicate profiles.")
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    # ------------------------------------------------------------------
    # Portal link (R-002/D5) — KYC data surfaces read-only, never duplicated
    # ------------------------------------------------------------------
    portal_vendor_id = fields.Many2one(
        'portal.vendor', string='Portal Onboarding Record', ondelete='set null',
        help="System of record for KYC/onboarding. Auto-resolved from "
             "partner.vendor_id; data is surfaced via related fields only.")
    portal_state = fields.Selection(
        related='portal_vendor_id.state', string='Portal Onboarding State',
        store=True, readonly=True)
    portal_info_validated = fields.Boolean(
        related='portal_vendor_id.info_validated', string='Portal Info Validated',
        readonly=True)

    # ------------------------------------------------------------------
    # Qualification (flow 9.5)
    # ------------------------------------------------------------------
    qualification_status = fields.Selection([
        ('unqualified', 'Unqualified'),
        ('in_progress', 'Qualification In Progress'),
        ('qualified', 'Qualified'),
        ('expired', 'Qualification Expired'),
    ], default='unqualified', required=True, tracking=True, index=True)
    qualification_survey_id = fields.Many2one(
        'survey.survey', string='Qualification Survey',
        help="Versioned pre-qualification questionnaire (D7).")
    qualification_input_id = fields.Many2one(
        'survey.user_input', string='Qualification Response')
    qualified_on = fields.Date(readonly=True, tracking=True)
    qualification_expiry = fields.Date(tracking=True)
    categories = fields.Char(
        help="Comma-separated procurement category codes the vendor is "
             "qualified for.")

    # ------------------------------------------------------------------
    # Restriction (independent approval authority, flow 9.16 controls)
    # ------------------------------------------------------------------
    restriction = fields.Selection(
        RESTRICTIONS, default='none', required=True, tracking=True, index=True)
    restriction_reason = fields.Text(readonly=True)
    restricted_by_id = fields.Many2one('res.users', readonly=True)

    # ------------------------------------------------------------------
    # Classification & performance (flow 9.16 foundations)
    # ------------------------------------------------------------------
    classification = fields.Selection(
        CLASSIFICATIONS, default='approved', required=True, tracking=True,
        help="Vendor relationship classification. Low scorecard totals soft-flag "
             "to 'Approved with Improvement Plan' (D10) — never auto-restrict.")
    risk_rating = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ], compute='_compute_risk_rating', string='Risk Rating',
        help="Merge plan 6.2: rolling score + restriction, live. "
             ">=80 low, >=60 medium, else high; any restriction = high.")
    rolling_score = fields.Float(
        readonly=True, digits=(6, 2),
        help="Simple mean of approved scorecard totals (Phase 10 wires triggers).")
    last_scorecard_id = fields.Many2one(
        'beast.vendor.scorecard', readonly=True, string='Last Scorecard')
    scorecard_ids = fields.One2many(
        'beast.vendor.scorecard', 'vendor_profile_id', string='Scorecards')
    scorecard_count = fields.Integer(compute='_compute_scorecard_count')

    _sql_constraints = [
        ('partner_uniq', 'unique(partner_id)',
         'A vendor profile already exists for this partner — one profile per '
         'partner (merges re-point the existing profile, R-008).'),
    ]

    def _compute_scorecard_count(self):
        data = self.env['beast.vendor.scorecard'].read_group(
            [('vendor_profile_id', 'in', self.ids)], ['vendor_profile_id'],
            ['vendor_profile_id'])
        counts = {d['vendor_profile_id'][0]: d['vendor_profile_id_count'] for d in data}
        for rec in self:
            rec.scorecard_count = counts.get(rec.id, 0)

    # ------------------------------------------------------------------
    # ORM — creation, portal sync, audited writes
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._sync_portal_link()
        for rec in records:
            rec.beast_audit('VND-CREATE', new_value=rec.partner_id.display_name)
        return records

    def write(self, vals):
        # Restriction decisions must flow through the guarded actions —
        # direct edits would bypass the independent-approval control.
        if 'restriction' in vals and not self.env.context.get(
                'beast_restriction_action') and not self.env.su:
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('restriction requires independent approval authority'),
                required_action=_('Use the Restrict / Lift Restriction actions '
                                  '(Head of Procurement) — direct edits are not '
                                  'permitted.'),
                owner=_('Head of Procurement'))
        if 'classification' in vals and not self.env.su                 and not (self.env.user.has_group(
                    'beast_proc_core.group_role_vendor_performance_owner')
                    or self.env.user.has_group(
                        'beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('the vendor classification is the Vendor '
                         'Performance Owner role decision (merge plan '
                         '6.2).'),
                required_action=_('Route the classification change to the '
                                  'Vendor Performance Owner.'),
                owner=_('Vendor Performance Owner'))
        audited = {'qualification_status', 'classification'} & set(vals)
        old = {rec.id: {f: rec[f] for f in audited} for rec in self} if audited else {}
        res = super().write(vals)
        for rec in self:
            before = old.get(rec.id, {})
            if ('qualification_status' in before
                    and before['qualification_status'] != rec.qualification_status):
                rec.beast_audit(
                    self.env.context.get('beast_qual_audit_code', 'VND-QUAL-CHANGE'),
                    old_value=before['qualification_status'],
                    new_value=rec.qualification_status,
                    reason=self.env.context.get('beast_audit_reason') or False)
            if ('classification' in before
                    and before['classification'] != rec.classification):
                rec.beast_audit(
                    'VND-CLASSIFY',
                    old_value=before['classification'],
                    new_value=rec.classification,
                    reason=self.env.context.get('beast_audit_reason') or False)
        return res

    def _sync_portal_link(self):
        """Resolve/refresh the portal.vendor link from the identity chain
        ``res.partner.vendor_id`` (PORTAL_CONTRACT §1). Additive only — the
        portal record is never modified."""
        for rec in self:
            portal = rec.partner_id.vendor_id
            if portal and rec.portal_vendor_id != portal:
                rec.write({'portal_vendor_id': portal.id})
                rec.beast_audit(
                    'VND-PORTAL-LINK',
                    new_value='portal.vendor,%s' % portal.id,
                    reason=_('Linked to portal onboarding record (KYC system of '
                             'record — data surfaced, never duplicated).'))
        return True

    @api.model
    def _find_or_create_for_partner(self, partner):
        """Idempotent profile resolution (merge survival, R-008): merges keep
        the surviving partner's single profile; new partners get one lazily."""
        partner.ensure_one()
        profile = self.with_context(active_test=False).search(
            [('partner_id', '=', partner.id)], limit=1)
        return profile or self.create({'partner_id': partner.id})

    @api.model
    def verify_partner_links(self):
        """Post-merge integrity check (R-008): profiles whose partner is
        missing or archived. Returns the broken profiles recordset."""
        broken = self.browse()
        for profile in self.with_context(active_test=False).search([]):
            partner = profile.partner_id.exists()
            if not partner or not partner.active:
                broken |= profile
        return broken

    # ------------------------------------------------------------------
    # Qualification lifecycle (flow 9.5)
    # ------------------------------------------------------------------
    def action_start_qualification(self):
        for rec in self:
            rec.with_context(
                beast_qual_audit_code='VND-QUAL-START').write(
                {'qualification_status': 'in_progress'})
            rec._create_qualification_task(
                _('Complete vendor qualification assessment: %s')
                % rec.partner_id.display_name)
        return True

    @api.depends('rolling_score', 'restriction')
    def _compute_risk_rating(self):
        for rec in self:
            if rec.restriction and rec.restriction != 'none':
                rec.risk_rating = 'high'
            elif rec.rolling_score >= 80.0:
                rec.risk_rating = 'low'
            elif rec.rolling_score >= 60.0:
                rec.risk_rating = 'medium'
            else:
                rec.risk_rating = 'high'

    def action_renew_qualification(self):
        """Merge plan 6.2: EXPLICIT renewal — never a silent rollover."""
        from datetime import timedelta
        if not (self.env.user.has_group(
                'beast_proc_core.group_role_vendor_performance_owner')
                or self.env.user.has_group(
                    'beast_proc_core.group_beast_admin')):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('renewing a qualification is the Vendor '
                         'Performance Owner role decision.'),
                required_action=_('Route the renewal to the Vendor '
                                  'Performance Owner.'),
                owner=_('Vendor Performance Owner'))
        validity = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_vendor.qualification_validity_days', '365'))
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.qualification_status not in ('qualified', 'expired'):
                self.env['beast.error.code'].raise_error(
                    'QUO-001',
                    reason=_('only qualified/expired vendors renew '
                             '(status: %s) — first-time qualification '
                             'runs the full assessment.')
                           % rec.qualification_status,
                    required_action=_('Run the qualification flow.'),
                    reference=rec.partner_id.name)
            rec.sudo().write({
                'qualification_status': 'qualified',
                'qualification_expiry': today + timedelta(days=validity),
            })
            rec.beast_audit(
                'VND-RENEW',
                new_value=str(today + timedelta(days=validity)),
                reason=_('Qualification RENEWED by %s until %s.')
                       % (self.env.user.name,
                          today + timedelta(days=validity)))
        return True

    def _create_qualification_task(self, name):
        """Worklist entry for the buyer role (no named users — Ticket §11.5)."""
        self.ensure_one()
        Task = self.env['beast.task']
        existing = Task.search([
            ('model_name', '=', self._name), ('res_id', '=', self.id),
            ('name', '=', name),
            ('status', 'in', ('open', 'in_progress', 'overdue')),
        ], limit=1)
        if existing:
            return existing
        sla = int(self.env['ir.config_parameter'].sudo().get_param(
            'beast_vendor.qualification_task_sla_hours', '40'))
        return Task.create({
            'name': name,
            'model_name': self._name,
            'res_id': self.id,
            'stage_code': 'qualification',
            'role_group_id': self.env.ref('beast_proc_core.group_role_buyer').id,
            'sla_hours': sla,
            'deadline': Task.add_working_hours(fields.Datetime.now(), sla),
        })

    def action_mark_qualified(self):
        Param = self.env['ir.config_parameter'].sudo()
        validity = int(Param.get_param(
            'beast_vendor.qualification_validity_days', '365'))
        for rec in self:
            if rec.qualification_survey_id:
                answered = (rec.qualification_input_id
                            and rec.qualification_input_id.survey_id
                            == rec.qualification_survey_id
                            and rec.qualification_input_id.state == 'done')
                if not answered:
                    self.env['beast.error.code'].raise_error(
                        'ATT-001',
                        reason=_('The qualification survey "%s" has not been '
                                 'completed for vendor %s.')
                               % (rec.qualification_survey_id.title,
                                  rec.partner_id.display_name),
                        required_action=_('Have the vendor complete the '
                                          'qualification survey, then link the '
                                          'completed response.'),
                        reference=rec.display_name)
            today = fields.Date.context_today(rec)
            rec.with_context(beast_qual_audit_code='VND-QUALIFIED').write({
                'qualification_status': 'qualified',
                'qualified_on': today,
                'qualification_expiry': today + timedelta(days=validity),
            })
        return True

    @api.model
    def _cron_expire_qualifications(self):
        """Daily: expired validity → status 'expired' + re-qualification task."""
        today = fields.Date.context_today(self)
        expired = self.search([
            ('qualification_status', '=', 'qualified'),
            ('qualification_expiry', '!=', False),
            ('qualification_expiry', '<', today),
        ])
        for rec in expired:
            rec.with_context(
                beast_qual_audit_code='VND-QUAL-EXPIRED',
                beast_audit_reason=_('Qualification validity elapsed on %s.')
                                   % rec.qualification_expiry).write(
                {'qualification_status': 'expired'})
            rec._create_qualification_task(
                _('Re-qualify vendor: %s') % rec.partner_id.display_name)
        return expired

    # ------------------------------------------------------------------
    # Restriction — independent approval authority (Head of Procurement)
    # ------------------------------------------------------------------
    def _check_restriction_authority(self, reason):
        if not self.env.user.has_group(
                'beast_proc_core.group_role_head_procurement'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('restriction requires independent approval authority'),
                required_action=_('Route the restriction decision to the Head '
                                  'of Procurement.'),
                owner=_('Head of Procurement'))
        if not reason or not reason.strip():
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('A documented reason is mandatory for every vendor '
                         'restriction decision.'),
                required_action=_('Provide the reason (evidence-backed) for the '
                                  'restriction decision.'),
                owner=_('Head of Procurement'))

    def action_restrict(self, restriction, reason):
        if restriction not in ('restricted', 'suspended'):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('Invalid restriction level "%s".') % restriction,
                required_action=_('Use "restricted" or "suspended".'))
        self._check_restriction_authority(reason)
        for rec in self:
            old = rec.restriction
            rec.with_context(beast_restriction_action=True).write({
                'restriction': restriction,
                'restriction_reason': reason,
                'restricted_by_id': self.env.uid,
            })
            rec.beast_audit(
                'VND-RESTRICT', old_value=old, new_value=restriction,
                reason=reason, guardian_flag=(restriction == 'suspended'))
        return True

    def action_lift_restriction(self, reason):
        self._check_restriction_authority(reason)
        for rec in self:
            old = rec.restriction
            rec.with_context(beast_restriction_action=True).write({
                'restriction': 'none',
                'restriction_reason': reason,
                'restricted_by_id': self.env.uid,
            })
            rec.beast_audit('VND-RESTRICT-LIFT', old_value=old,
                            new_value='none', reason=reason)
        return True

    # ------------------------------------------------------------------
    # THE protected invitation gate (consumed by Phase 6 tender invitations)
    # ------------------------------------------------------------------
    def assert_invitable(self, reference=None):
        """Raise QUO-001 unless qualified AND unrestricted. The message names
        the vendor and the actual blocker(s). Protected invariant — no
        configuration or Fast Track may bypass it."""
        restriction_labels = dict(RESTRICTIONS)
        status_labels = dict(self._fields['qualification_status'].selection)
        for rec in self:
            blockers = []
            if rec.qualification_status != 'qualified':
                blockers.append(
                    _('qualification status is "%s" (must be "Qualified")')
                    % status_labels.get(rec.qualification_status,
                                        rec.qualification_status))
            if rec.restriction != 'none':
                blockers.append(
                    _('vendor is %s')
                    % restriction_labels.get(rec.restriction, rec.restriction))
            if blockers:
                self.env['beast.error.code'].raise_error(
                    'QUO-001',
                    reason=_('Vendor %s cannot be invited: %s.')
                           % (rec.partner_id.display_name, '; '.join(blockers)),
                    required_action=_('Qualify the vendor (or lift the '
                                      'restriction via the Head of Procurement) '
                                      'before invitation.'),
                    reference=reference or rec.display_name)
        return True

    @api.model
    def get_invitable_profiles(self, domain=None):
        """Convenience: profiles currently passing the invitation gate."""
        return self.search(
            [('qualification_status', '=', 'qualified'),
             ('restriction', '=', 'none')] + list(domain or []))

    # ------------------------------------------------------------------
    # UI helpers
    # ------------------------------------------------------------------
    def action_view_scorecards(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Vendor Scorecards'),
            'res_model': 'beast.vendor.scorecard',
            'view_mode': 'tree,form',
            'domain': [('vendor_profile_id', '=', self.id)],
            'context': {'default_vendor_profile_id': self.id},
        }
