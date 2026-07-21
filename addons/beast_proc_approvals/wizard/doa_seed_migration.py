# -*- coding: utf-8 -*-
"""DoA seed migration (D9/R-003): ``hr.department.approver`` → ``beast.approval.matrix``.

The legacy PO-level DoA table (department × business case × amount band ×
sequence, with time-bound alternates and add-self-and-alt) becomes seed data
for the PR-level matrix — today's authorities and alternate mechanics are
preserved faithfully, they just apply at the AWARD stage of the PR lifecycle
instead of at the PO (the PO has no approval cycle).

Produces a mapping report (every legacy row → matrix row) and audits the run.
Idempotent: rows already migrated (matched on ``legacy_ref``) are skipped.
"""
from odoo import fields, models, _


class BeastDoaSeedMigration(models.TransientModel):
    _name = 'beast.doa.seed.migration'
    _description = 'Migrate hr.department.approver to the PR-level approval matrix'

    target_stage_code = fields.Char(
        default='awarded', required=True,
        help="PR-lifecycle stage receiving the migrated authorities. Default: "
             "awarded — the PR's is_approval award stage (the final authority "
             "step, D9). Must match the live workflow stage code or migrated "
             "rows never resolve.")
    dry_run = fields.Boolean(default=True, help="Report without creating rows.")
    report = fields.Text(readonly=True)
    migrated_count = fields.Integer(readonly=True)
    skipped_count = fields.Integer(readonly=True)

    def action_migrate(self):
        self.ensure_one()
        Matrix = self.env['beast.approval.matrix']
        legacy_rows = self.env['hr.department.approver'].search([], order='id')
        lines = [_('DoA seed migration — hr.department.approver → beast.approval.matrix'),
                 _('Target stage: %s · Mode: %s') % (
                     self.target_stage_code, _('DRY RUN') if self.dry_run else _('LIVE')),
                 '-' * 100]
        migrated = skipped = 0
        for row in legacy_rows:
            legacy_ref = 'hr.department.approver,%d' % row.id
            existing = Matrix.with_context(active_test=False).search(
                [('legacy_ref', '=', legacy_ref)], limit=1)
            if existing:
                skipped += 1
                lines.append('SKIP  #%-5d already migrated → matrix %d' % (row.id, existing.id))
                continue
            vals = {
                'stage_code': self.target_stage_code,
                'department_id': row.department_id.id,
                'org_unit_ref': row.department_id.complete_name or row.department_id.name,
                'company_id': (row.department_id.company_id or self.env.company).id,
                'sequence': row.sequence,
                'value_from': row.min_order_amount,
                'value_to': row.max_order_amount,
                'mode': 'sequential',
                'approver_user_id': row.user_id.id,
                'alt_user_id': row.alt_user_id.id or False,
                'alt_date_from': row.date_from or False,
                'alt_date_to': row.date_to or False,
                'include_both': row.add_self_and_alt,
                'legacy_ref': legacy_ref,
            }
            lines.append(
                'MAP   #%-5d %s / %s / %s–%s SAR / seq %s / %s%s%s' % (
                    row.id,
                    row.department_id.display_name,
                    '-',
                    int(row.min_order_amount), int(row.max_order_amount),
                    row.sequence,
                    row.user_id.login,
                    (' alt:%s' % row.alt_user_id.login) if row.alt_user_id else '',
                    ' (both)' if row.add_self_and_alt else ''))
            if not self.dry_run:
                Matrix.create(vals)
            migrated += 1
        lines.append('-' * 100)
        lines.append(_('%d mapped, %d skipped (already migrated), %d legacy rows total.')
                     % (migrated, skipped, len(legacy_rows)))
        self.write({
            'report': '\n'.join(lines),
            'migrated_count': migrated,
            'skipped_count': skipped,
        })
        if not self.dry_run:
            self.env['beast.audit.event'].log(
                'beast.approval.matrix', 0, 'APR-SEED-MIGRATION',
                reason='Migrated %d legacy DoA rows to stage %s'
                       % (migrated, self.target_stage_code),
                new_value=str(migrated))
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
