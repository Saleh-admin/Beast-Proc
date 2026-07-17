# -*- coding: utf-8 -*-
"""Structured collaboration (merge plan 8.1, Ticket §7).

The ticket bans stock chatter as THE collaboration surface:
``beast.comment`` is a first-class record — generic (model/res_id),
mention-aware (each mention notifies), optionally VENDOR-VISIBLE (the
portal only ever shows flagged comments), and convertible into a
worklist task when the comment is actually work."""
from odoo import api, fields, models, _


class BeastComment(models.Model):
    _name = 'beast.comment'
    _description = 'BEAST PROC Comment'
    _order = 'id desc'

    model_name = fields.Char(required=True, index=True)
    res_id = fields.Integer(required=True, index=True)
    body = fields.Text(required=True)
    author_id = fields.Many2one(
        'res.users', required=True, readonly=True,
        default=lambda self: self.env.uid)
    mention_ids = fields.Many2many(
        'res.users', 'beast_comment_mention_rel', 'comment_id', 'user_id',
        string='Mentions',
        help="Every mentioned user gets an activity pointing at the "
             "governed record.")
    vendor_visible = fields.Boolean(
        help="ONLY flagged comments ever reach the vendor portal — "
             "internal notes stay internal by default.")
    task_id = fields.Many2one(
        'beast.task', readonly=True, copy=False,
        string='Converted Task')
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company)

    def name_get(self):
        return [(c.id, '%s: %s' % (c.author_id.name,
                                   (c.body or '')[:60])) for c in self]

    @api.model_create_multi
    def create(self, vals_list):
        comments = super().create(vals_list)
        for comment in comments:
            for user in comment.mention_ids:
                try:
                    with self.env.cr.savepoint():
                        self.env['mail.activity'].sudo().create({
                            'res_model_id': self.env['ir.model']._get_id(
                                comment.model_name),
                            'res_id': comment.res_id,
                            'activity_type_id': self.env.ref(
                                'mail.mail_activity_data_todo').id,
                            'user_id': user.id,
                            'summary': _('Mentioned by %s')
                            % comment.author_id.name,
                            'note': comment.body,
                        })
                except Exception:  # noqa: BLE001 — a mention never blocks
                    pass
            self.env['beast.audit.event'].sudo().log(
                comment.model_name, comment.res_id, 'COMMENT',
                reason=_('Comment by %s%s%s: %s')
                       % (comment.author_id.name,
                          comment.mention_ids and _(' (mentions: %s)')
                          % ', '.join(comment.mention_ids.mapped('name'))
                          or '',
                          comment.vendor_visible
                          and _(' [VENDOR-VISIBLE]') or '',
                          (comment.body or '')[:300]))
        return comments

    def write(self, vals):
        if {'body', 'author_id', 'model_name', 'res_id'} & set(vals):
            self.env['beast.error.code'].raise_error(
                'APR-001',
                reason=_('comments are append-only — the record is the '
                         'collaboration evidence.'),
                required_action=_('Post a new comment instead.'))
        return super().write(vals)

    def action_convert_to_task(self):
        """A comment that is actually WORK becomes a worklist task —
        linked both ways, audited."""
        Task = self.env['beast.task'].sudo()
        for comment in self:
            if comment.task_id:
                continue
            task = Task.create({
                'name': _('Follow up: %s') % (comment.body or '')[:80],
                'model_name': comment.model_name,
                'res_id': comment.res_id,
                'assignee_id': (comment.mention_ids[:1].id
                                if comment.mention_ids else False),
                'sla_hours': 16,
                'deadline': Task.add_working_hours(
                    fields.Datetime.now(), 16),
                'description': comment.body,
            })
            comment.sudo().write({'task_id': task.id})
            self.env['beast.audit.event'].sudo().log(
                comment.model_name, comment.res_id, 'COMMENT-TO-TASK',
                reason=_('Comment converted to task by %s: %s')
                       % (self.env.user.name, (comment.body or '')[:120]))
        return True
