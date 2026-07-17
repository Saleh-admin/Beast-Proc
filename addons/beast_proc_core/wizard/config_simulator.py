# -*- coding: utf-8 -*-
"""Configuration SIMULATOR (merge plan 7.1, Ticket §11 / SA.89).

Administrators answer "what would the configuration DO for this
transaction?" WITHOUT creating one: sample inputs (amount, context, org,
category, user) resolve — read-only — into the workflow stages and
owners, the matrix-resolved approvers per approval stage, the enabled
financial dimensions and matching rules, the SoD pairs the sample user
could collide with, the notifications each stage entry would fire, and
the screens the user's roles grant."""
from odoo import api, fields, models, _
from odoo.tools import html_escape


class BeastConfigSimulator(models.TransientModel):
    _name = 'beast.config.simulator'
    _description = 'BEAST PROC Configuration Simulator'

    workflow_code = fields.Char(
        default='BEAST.PR', required=True,
        help="Workflow definition to resolve (e.g. BEAST.PR).")
    amount_sar = fields.Float(default=100000.0, string='Amount (SAR)')
    context_type = fields.Selection([
        ('corporate', 'Corporate'),
        ('event', 'Event'),
    ], default='corporate', required=True)
    org_unit_ref = fields.Char(string='Org Unit Ref')
    category = fields.Char(string='Category')
    risk = fields.Char(string='Risk Class')
    user_id = fields.Many2one(
        'res.users', string='Sample User',
        default=lambda self: self.env.uid,
        help="SoD exposure + screen access resolve against this user.")
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)
    result_html = fields.Html(readonly=True, sanitize=False)

    def action_simulate(self):
        self.ensure_one()
        esc = html_escape
        parts = []

        def section(title, rows, headers):
            head = ''.join('<th>%s</th>' % esc(h) for h in headers)
            body = ''.join(
                '<tr>%s</tr>' % ''.join('<td>%s</td>' % esc(str(c))
                                        for c in row)
                for row in rows) or (
                '<tr><td colspan="%d" class="text-muted">%s</td></tr>'
                % (len(headers), _('nothing matches')))
            parts.append(
                '<h4>%s</h4><table class="table table-sm table-striped">'
                '<thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
                % (esc(title), head, body))

        # 1. workflow stages + owners + SLAs
        workflow = self.env['beast.workflow.definition'].sudo().search(
            [('code', '=', self.workflow_code)], limit=1)
        stage_rows, approval_stages = [], []
        for stage in workflow.stage_ids.sorted('sequence'):
            stage_rows.append((
                stage.sequence, stage.code, stage.name,
                stage.owner_group_xmlid or '-',
                stage.sla_hours or '-',
                _('yes') if stage.is_approval else '-',
                _('yes') if stage.protected else '-'))
            if stage.is_approval:
                approval_stages.append(stage)
        section(_('Workflow stages (%s)') % (workflow.code or
                                             self.workflow_code),
                stage_rows,
                [_('Seq'), _('Code'), _('Stage'), _('Owner role'),
                 _('SLA h'), _('Approval'), _('Protected')])

        # 2. matrix resolution per approval stage
        Matrix = self.env['beast.approval.matrix'].sudo()
        matrix_rows = []
        for stage in approval_stages:
            rows = Matrix.resolve(
                stage.code, self.amount_sar, company=self.company_id,
                context_applicability=self.context_type,
                org_unit_ref=self.org_unit_ref or None,
                category=self.category or None, risk=self.risk or None)
            if not rows:
                matrix_rows.append((stage.code, _('NO ROW MATCHES'),
                                    '-', '-', '-'))
            for row in rows:
                users = row.get_approver_users()
                matrix_rows.append((
                    stage.code, row.display_name, row.mode or '-',
                    '%s-%s' % (row.value_from, row.value_to or '∞'),
                    ', '.join(users.mapped('login')) or _('(role empty)')))
        section(_('Approval matrix resolution (amount %.2f, %s%s)')
                % (self.amount_sar, self.context_type,
                   self.org_unit_ref and ' / %s' % self.org_unit_ref
                   or ''),
                matrix_rows,
                [_('Stage'), _('Row'), _('Mode'), _('Band'),
                 _('Resolved users')])

        # 3. financial dimensions + rules (when the MoF module is present)
        if 'beast.fd.dimension' in self.env:
            dims = self.env['beast.fd.dimension'].sudo().get_enabled(
                self.company_id, self.context_type)
            dim_rows = [(d.level_index, d.name, d.context_applicability,
                         _('yes') if d.mandatory else '-')
                        if 'mandatory' in d._fields
                        else (d.level_index, d.name,
                              d.context_applicability, '-')
                        for d in dims]
            section(_('Enabled financial dimensions (%s / %s)')
                    % (self.company_id.name, self.context_type),
                    dim_rows,
                    [_('Level'), _('Dimension'), _('Context'),
                     _('Mandatory')])
            if 'beast.fd.rule' in self.env:
                resolved = self.env['beast.fd.rule'].sudo().resolve_line(
                    company=self.company_id,
                    context_applicability=self.context_type,
                    gl_account=None, category=self.category or None,
                    product=None, partner=None)
                rule_rows = [
                    (level, spec.get('label') or '-',
                     spec.get('mode') or '-',
                     spec.get('default') and _('default set') or '-')
                    for level, spec in sorted(resolved.items())]
                section(_('Dimension rules resolved (most specific '
                          'wins)'), rule_rows,
                        [_('Level'), _('Label'), _('Mode'), _('Default')])

        # 4. SoD exposure of the sample user
        sod_rows = []
        for rule in self.env['beast.sod.rule'].sudo().search(
                [('active', '=', True)]):
            sod_rows.append((rule.code, rule.name or '-',
                             rule.action_a, rule.action_b))
        section(_('Segregation-of-duties pairs in force (checked live '
                  'against the audit trail at decision time)'),
                sod_rows,
                [_('Code'), _('Rule'), _('Action A'), _('Action B')])

        # 5. notifications each stage entry fires
        Rule = self.env['beast.notification.rule'].sudo()
        ntf_rows = []
        for stage in workflow.stage_ids.sorted('sequence'):
            for rule in Rule.search(
                    [('trigger_code', '=', 'WF-ENTER:%s' % stage.code)]):
                ntf_rows.append((stage.code, rule.code, rule.name,
                                 rule.channel, rule.recipient_mode))
        section(_('Stage-entry notifications'), ntf_rows,
                [_('Stage'), _('NTF'), _('Rule'), _('Channel'),
                 _('Recipients')])

        # 6. screens the sample user's roles grant
        tcodes = self.env['beast.tcode'].sudo().search([])
        access_rows = [
            (t.code, t.name)
            for t in tcodes if t._user_allowed(self.user_id)]
        section(_('Screens granted to %s') % self.user_id.name,
                access_rows, [_('T-code'), _('Screen')])

        self.result_html = (
            '<div class="o_beast_simulator">'
            '<p class="text-muted">%s</p>%s</div>'
            % (_('READ-ONLY simulation — nothing was created or '
                 'modified. Audited CONFIG-SIMULATE.'),
               ''.join(parts)))
        self.env['beast.audit.event'].sudo().log(
            self._name, self.id, 'CONFIG-SIMULATE',
            reason=_('Configuration simulated by %s: workflow %s, amount '
                     '%.2f, context %s, org %s, sample user %s.')
                   % (self.env.user.name, self.workflow_code,
                      self.amount_sar, self.context_type,
                      self.org_unit_ref or '-', self.user_id.login))
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
