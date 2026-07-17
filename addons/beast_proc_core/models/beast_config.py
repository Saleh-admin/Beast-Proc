# -*- coding: utf-8 -*-
"""Configuration engine (Ticket §6, Spec v3 §3).

Everything that is policy — thresholds, routes, matrices, field mandates,
scoring, notifications — lives in versioned configuration, never code.

Lifecycle: Draft → Validated → Simulated → Under Review → Approved →
Published → Superseded, with maker-checker enforced (the publisher/approver
can never be the maker — SoD seed rule, Ticket §5.2). Published versions are
immutable; transactions snapshot the version set in force at submission
(version preservation — changing policy tomorrow never rewrites today's
transactions).
"""
import hashlib
import json

from odoo import api, fields, models, _

CONFIG_DOMAINS = [
    ('workflow', 'Workflow'),
    ('approval', 'Approval Matrix'),
    ('sod', 'Segregation of Duties'),
    ('fields', 'Field Definitions'),
    ('dimensions', 'Financial Dimensions'),
    ('policy', 'Policy & Thresholds'),
    ('catalogue', 'Catalogue'),
    ('notification', 'Notifications & SLA'),
    ('report', 'Reporting'),
    ('other', 'Other'),
]


class BeastConfigVersion(models.Model):
    _name = 'beast.config.version'
    _description = 'BEAST PROC Configuration Version'
    _inherit = ['mail.thread']
    _order = 'code, version desc'

    code = fields.Char(required=True, index=True, tracking=True,
                       help="Configuration set identifier; versions increment per code.")
    name = fields.Char(required=True)
    domain = fields.Selection(CONFIG_DOMAINS, required=True, default='other', index=True)
    version = fields.Integer(required=True, default=1, readonly=True)
    status = fields.Selection([
        ('draft', 'Draft'),
        ('validated', 'Validated'),
        ('simulated', 'Simulated'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
        ('superseded', 'Superseded'),
    ], default='draft', required=True, tracking=True, index=True)
    effective_from = fields.Datetime()
    effective_to = fields.Datetime()
    maker_id = fields.Many2one('res.users', string='Maker', readonly=True,
                               default=lambda self: self.env.uid)
    checker_id = fields.Many2one('res.users', string='Checker', readonly=True)
    published_at = fields.Datetime(readonly=True)
    checksum = fields.Char(readonly=True, help="SHA-256 over the rule content at publication.")
    rule_ids = fields.One2many('beast.config.rule', 'version_id')
    notes = fields.Text()
    sensitive = fields.Boolean(
        help="Merge plan 7.2: opening a SENSITIVE configuration is itself "
             "audited (CFG-ACCESS).")
    compare_html = fields.Html(
        readonly=True, copy=False, sanitize=False,
        string='Diff vs Previous Version',
        help="Side-by-side rule diff against the previous version of the "
             "same code (Compare with Previous).")
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    def read(self, fields=None, load='_classic_read'):
        result = super().read(fields=fields, load=load)
        # sensitive-config ACCESS audit (merge plan 7.2): a full form read
        # (no explicit field list or a wide one) of a flagged version is
        # recorded — list views read narrow field sets and stay quiet
        if not self.env.su and (fields is None or len(fields) > 6):
            for rec in self.filtered('sensitive'):
                try:
                    with self.env.cr.savepoint():
                        self.env['beast.audit.event'].sudo().log(
                            rec._name, rec.id, 'CFG-ACCESS',
                            reason=_('Sensitive configuration %s v%s '
                                     'opened by %s.')
                                   % (rec.code, rec.version,
                                      self.env.user.name))
                except Exception:  # noqa: BLE001 — auditing never breaks reads
                    pass
        return result

    _sql_constraints = [
        ('code_version_uniq', 'unique(code, version)',
         'A configuration code cannot have two rows with the same version number.'),
    ]

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def _assert_status(self, allowed, action):
        for rec in self:
            if rec.status not in allowed:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('%s is not allowed from status "%s".') % (action, rec.status),
                    required_action=_('Follow the configuration lifecycle: Draft → Validated → '
                                      'Simulated → Under Review → Approved → Published.'),
                    reference='%s v%s' % (rec.code, rec.version))

    def _log(self, action_code, **kw):
        for rec in self:
            self.env['beast.audit.event'].log(
                rec._name, rec.id, action_code,
                new_value=rec.status, config_version_ref='%s v%s' % (rec.code, rec.version), **kw)

    def action_validate(self):
        self._assert_status({'draft'}, _('Validation'))
        for rec in self:
            rec._validate_rules()
        self.write({'status': 'validated'})
        self._log('CFG-VALIDATE')

    def action_simulate(self):
        self._assert_status({'validated'}, _('Simulation'))
        self.write({'status': 'simulated'})
        self._log('CFG-SIMULATE')

    def action_submit_review(self):
        self._assert_status({'simulated'}, _('Review submission'))
        self.write({'status': 'under_review'})
        self._log('CFG-REVIEW')

    def action_approve(self):
        self._assert_status({'under_review'}, _('Approval'))
        for rec in self:
            # Maker-checker: protected invariant (SoD seed rule, Ticket §5.2).
            if self.env.uid == rec.maker_id.id and not self.env.su:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Maker-checker violation: the maker of a configuration version '
                             'cannot approve/publish their own change.'),
                    required_action=_('Route the version to a different authorized checker.'),
                    owner=_('System Administrator'),
                    reference='%s v%s' % (rec.code, rec.version))
        self.write({'status': 'approved', 'checker_id': self.env.uid})
        self._log('CFG-APPROVE')

    def action_publish(self):
        self._assert_status({'approved'}, _('Publication'))
        for rec in self:
            if self.env.uid == rec.maker_id.id and not self.env.su:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Maker-checker violation on publish.'),
                    required_action=_('A different authorized user must publish.'),
                    reference='%s v%s' % (rec.code, rec.version))
            # Supersede the previously published version of the same code.
            previous = self.search([
                ('code', '=', rec.code), ('status', '=', 'published'), ('id', '!=', rec.id)])
            previous.write({'status': 'superseded',
                            'effective_to': fields.Datetime.now()})
            previous._log('CFG-SUPERSEDE')
            rec.write({
                'status': 'published',
                'published_at': fields.Datetime.now(),
                'effective_from': rec.effective_from or fields.Datetime.now(),
                'checksum': rec._compute_checksum(),
            })
        self._log('CFG-PUBLISH')

    def action_back_to_draft(self):
        self._assert_status({'validated', 'simulated', 'under_review'}, _('Return to draft'))
        self.write({'status': 'draft'})
        self._log('CFG-DRAFT')

    def _previous_version(self):
        self.ensure_one()
        return self.search([
            ('code', '=', self.code),
            ('version', '<', self.version)], order='version desc', limit=1)

    def action_compare_previous(self):
        """Merge plan 7.2: side-by-side rule diff against the previous
        version of the same code — added / removed / changed rules keyed
        by rule name."""
        from odoo.tools import html_escape as esc
        for rec in self:
            previous = rec._previous_version()
            if not previous:
                rec.compare_html = '<p class="text-muted">%s</p>' % _(
                    'No previous version of code %s exists.') % esc(
                    rec.code)
                continue
            old_rules = {r.name: r for r in previous.rule_ids}
            new_rules = {r.name: r for r in rec.rule_ids}
            rows = []
            for name in sorted(set(old_rules) | set(new_rules)):
                old_rule, new_rule = old_rules.get(name), new_rules.get(name)

                def render(rule):
                    if not rule:
                        return '—'
                    return '%s | %s | %s' % (
                        rule.condition_domain or '-',
                        rule.action_type or '-',
                        (rule.outcome or '-')[:120])
                if old_rule and not new_rule:
                    kind = _('REMOVED')
                elif new_rule and not old_rule:
                    kind = _('ADDED')
                elif render(old_rule) != render(new_rule):
                    kind = _('CHANGED')
                else:
                    continue
                rows.append(
                    '<tr><td>%s</td><td><b>%s</b></td>'
                    '<td class="text-danger">%s</td>'
                    '<td class="text-success">%s</td></tr>'
                    % (esc(kind), esc(name),
                       esc(render(old_rule)), esc(render(new_rule))))
            rec.compare_html = (
                '<table class="table table-sm table-striped">'
                '<thead><tr><th>%s</th><th>%s</th><th>v%s</th>'
                '<th>v%s</th></tr></thead><tbody>%s</tbody></table>'
                % (_('Change'), _('Rule'), previous.version, rec.version,
                   ''.join(rows)
                   or '<tr><td colspan="4" class="text-muted">%s</td></tr>'
                   % _('No rule differences.')))
            rec._log('CFG-COMPARE',
                     reason=_('Compared v%s against v%s (%d difference '
                              'row(s)).') % (rec.version, previous.version,
                                             rec.compare_html.count('<tr>')
                                             - 1))
        return True

    def action_export_package(self):
        """Merge plan 7.2: TRANSPORT package — ids, dependencies and
        checksums as a JSON attachment wrapped in a controlled document;
        the receiving system verifies the checksum before applying."""
        import base64
        import hashlib
        import json as json_lib
        for rec in self:
            rules = [{
                'sequence': r.sequence,
                'name': r.name,
                'condition_domain': r.condition_domain or '',
                'action_type': r.action_type or '',
                'outcome': r.outcome or '',
                'active': r.active,
            } for r in rec.rule_ids.sorted(
                key=lambda r: (r.sequence, r.id))]
            payload = {
                'package_format': 'beast.config.transport/1',
                'code': rec.code,
                'name': rec.name,
                'domain': rec.domain,
                'version': rec.version,
                'status': rec.status,
                'depends': [],
                'rules': rules,
            }
            canonical = json_lib.dumps(payload, sort_keys=True,
                                       ensure_ascii=False)
            payload['checksum'] = hashlib.sha256(
                canonical.encode('utf-8')).hexdigest()
            data = json_lib.dumps(payload, indent=2, ensure_ascii=False)
            attachment = self.env['ir.attachment'].create({
                'name': 'config_%s_v%s.json' % (rec.code, rec.version),
                'datas': base64.b64encode(data.encode('utf-8')),
                'res_model': rec._name,
                'res_id': rec.id,
                'mimetype': 'application/json',
            })
            self.env['beast.document'].create({
                'name': _('Config transport %s v%s')
                        % (rec.code, rec.version),
                'attachment_id': attachment.id,
                'res_model': rec._name,
                'res_id': rec.id,
                'doc_type': 'report',
            })
            rec._log('CFG-EXPORT',
                     reason=_('Transport package exported by %s (checksum '
                              '%s).') % (self.env.user.name,
                                         payload['checksum'][:16]))
        return True

    def action_new_version(self):
        """Published config is immutable — changes happen in a new version."""
        self.ensure_one()
        latest = self.search([('code', '=', self.code)], order='version desc', limit=1)
        new = self.copy({
            'version': latest.version + 1,
            'status': 'draft',
            'maker_id': self.env.uid,
            'checker_id': False,
            'published_at': False,
            'checksum': False,
            'effective_from': False,
            'effective_to': False,
        })
        new._log('CFG-NEW-VERSION')
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': new.id,
            'view_mode': 'form',
        }

    # ------------------------------------------------------------------
    # Integrity
    # ------------------------------------------------------------------
    def _rules_canonical(self):
        self.ensure_one()
        return json.dumps([{
            'sequence': r.sequence,
            'name': r.name or '',
            'condition_domain': r.condition_domain or '',
            'action_type': r.action_type or '',
            'outcome': r.outcome or '',
            'active': r.active,
        } for r in self.rule_ids.sorted('sequence')], sort_keys=True)

    def _compute_checksum(self):
        self.ensure_one()
        return hashlib.sha256(self._rules_canonical().encode('utf-8')).hexdigest()

    def _validate_rules(self):
        """Hook: domain-specific validation (e.g. ZMOF01 mandatory+hidden conflict)
        extends this method per config domain."""
        self.ensure_one()

    def write(self, vals):
        # Published versions are immutable except for supersession metadata.
        allowed_on_published = {'status', 'effective_to'}
        for rec in self:
            if rec.status in ('published', 'superseded') and set(vals) - allowed_on_published:
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Published configuration versions are immutable.'),
                    required_action=_('Create a new version to change configuration.'),
                    reference='%s v%s' % (rec.code, rec.version))
        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.status != 'draft':
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Only draft configuration versions can be deleted.'),
                    required_action=_('Supersede published versions with a new version instead.'),
                    reference='%s v%s' % (rec.code, rec.version))
        return super().unlink()

    # ------------------------------------------------------------------
    # Version preservation (directive 6)
    # ------------------------------------------------------------------
    @api.model
    def snapshot_refs(self, codes=None):
        """Return the published version reference string for the given config
        codes (or all published sets) — stamped onto transactions at submit."""
        domain = [('status', '=', 'published')]
        if codes:
            domain.append(('code', 'in', codes))
        return ', '.join('%s v%s' % (v.code, v.version) for v in self.search(domain))


class BeastConfigRule(models.Model):
    _name = 'beast.config.rule'
    _description = 'BEAST PROC Configuration Rule'
    _order = 'version_id, sequence, id'

    version_id = fields.Many2one('beast.config.version', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True)
    condition_domain = fields.Char(
        help="Odoo domain evaluated against the transaction context.")
    action_type = fields.Char(help="Rule action discriminator (route, threshold, mandate, ...).")
    outcome = fields.Text(help="Rule outcome payload (value, route code, JSON, ...).")
    active = fields.Boolean(default=True)

    def write(self, vals):
        for rec in self:
            if rec.version_id.status in ('published', 'superseded'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Rules of a published configuration version are immutable.'),
                    required_action=_('Create a new configuration version.'),
                    reference='%s v%s' % (rec.version_id.code, rec.version_id.version))
        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.version_id.status in ('published', 'superseded'):
                self.env['beast.error.code'].raise_error(
                    'APR-001',
                    reason=_('Rules of a published configuration version are immutable.'),
                    required_action=_('Create a new configuration version.'),
                    reference='%s v%s' % (rec.version_id.code, rec.version_id.version))
        return super().unlink()
