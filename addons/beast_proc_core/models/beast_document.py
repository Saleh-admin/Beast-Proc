# -*- coding: utf-8 -*-
"""Controlled document wrapper (Ticket §7.4, Spec v3 §3).

``beast.document`` wraps ``ir.attachment`` with the procurement controls the
native model lacks: document type, envelope tag (sealed-bid separation),
version chain, expiry, confidentiality, SHA-256 fingerprint, stage locking
and an access log. It complements — never replaces — native attachments and
must not break `documents_auto_allocate` / `odoo_sharepoint` (R-009): the
attachment stays a plain ``ir.attachment``; SharePoint references are
optional metadata columns here.
"""
import base64
import hashlib

from odoo import api, fields, models, _


class BeastDocument(models.Model):
    _name = 'beast.document'
    _description = 'BEAST PROC Controlled Document'
    _order = 'create_date desc'
    _inherit = ['mail.thread']

    name = fields.Char(required=True, tracking=True)
    reference = fields.Char(default=lambda self: _('New'), readonly=True, copy=False)
    attachment_id = fields.Many2one(
        'ir.attachment', required=True, ondelete='restrict', string='Attachment')
    res_model = fields.Char(string='Related Model', index=True)
    res_id = fields.Integer(string='Related Record', index=True)
    scope_package_id = fields.Many2one(
        'beast.scope.package', string='Scope Package', index=True,
        ondelete='set null',
        help="The procurement package this controlled document belongs to "
             "— documents are governed inside a Scope Package, not as loose "
             "attachments (req 11).")
    owner_id = fields.Many2one(
        'res.users', string='Document Owner',
        default=lambda self: self.env.uid,
        help="Accountable owner of this controlled document.")
    doc_type = fields.Selection([
        ('general', 'General'),
        ('specification', 'Specification'),
        ('quotation', 'Quotation'),
        ('justification', 'Justification'),
        ('declaration', 'Declaration'),
        ('contract', 'Contract Document'),
        ('submission', 'Vendor Submission'),
        ('evidence', 'Evidence'),
        ('certificate', 'Certificate'),
        ('report', 'Report'),
        ('other', 'Other'),
    ], default='general', required=True, tracking=True)
    validation_status = fields.Selection([
        ('pending', 'Pending Validation'),
        ('validated', 'Validated'),
        ('rejected', 'Rejected'),
    ], default='pending', tracking=True,
        help="Merge plan 8.2: human validation of the uploaded content "
             "(completeness/legibility) — independent of the virus scan.")
    virus_scan_status = fields.Selection([
        ('pending', 'Scan Pending'),
        ('clean', 'Clean'),
        ('infected', 'INFECTED'),
    ], default='pending', tracking=True,
        help="Anti-virus verdict recorded by the scanning integration "
             "(the scan itself is external; BEAST records the verdict).")
    envelope = fields.Selection([
        ('none', 'No Envelope'),
        ('technical', 'Technical Envelope'),
        ('commercial', 'Commercial Envelope'),
        ('administrative', 'Administrative Envelope'),
    ], default='none', required=True, tracking=True,
        help="Sealed-bid envelope classification. Commercial-envelope documents are hidden "
             "from technical evaluators until technical lock (protected invariant).")
    version = fields.Integer(default=1, readonly=True)
    prev_version_id = fields.Many2one('beast.document', string='Previous Version', readonly=True)
    is_current = fields.Boolean(default=True, readonly=True, index=True)
    expiry_date = fields.Date(tracking=True)
    confidentiality = fields.Selection([
        ('normal', 'Normal'),
        ('confidential', 'Confidential'),
        ('restricted', 'Restricted'),
    ], default='normal', required=True, tracking=True)
    stage_locked = fields.Boolean(
        default=False, tracking=True,
        help="Locked by a workflow stage (e.g. released tender content): replacing the file "
             "requires a formal addendum/amendment, never a silent edit.")
    sha256 = fields.Char(string='SHA-256', compute='_compute_sha256', store=True, readonly=True)
    sharepoint_ref = fields.Char(
        string='SharePoint Reference',
        help="Optional metadata carried for the existing SharePoint sync (R-009).")
    company_id = fields.Many2one(
        'res.company', default=lambda self: self.env.company, required=True)
    notes = fields.Text()
    access_ids = fields.One2many('beast.document.access', 'document_id', string='Access Log')

    @api.depends('attachment_id', 'attachment_id.datas')
    def _compute_sha256(self):
        for rec in self:
            datas = rec.attachment_id.datas
            if datas:
                rec.sha256 = hashlib.sha256(base64.b64decode(datas)).hexdigest()
            else:
                rec.sha256 = False

    @api.model
    def create(self, vals):
        if vals.get('reference', _('New')) == _('New'):
            vals['reference'] = self.env['ir.sequence'].next_by_code('beast.document') or _('New')
        return super().create(vals)

    def write(self, vals):
        content_fields = {'attachment_id', 'envelope', 'doc_type'}
        for rec in self:
            if rec.stage_locked and content_fields & set(vals):
                self.env['beast.error.code'].raise_error(
                    'ATT-001',
                    reason=_('Document %s is locked by its workflow stage.') % rec.display_name,
                    required_action=_('Issue a formal addendum/amendment through the owning '
                                      'transaction instead of editing the document.'),
                    reference=rec.reference,
                )
        return super().write(vals)

    def action_new_version(self, attachment_id):
        """Create the next version of this document; the chain is preserved
        and prior versions stay readable (append-only history)."""
        self.ensure_one()
        new = self.copy({
            'attachment_id': attachment_id,
            'version': self.version + 1,
            'prev_version_id': self.id,
            'is_current': True,
            'reference': _('New'),
            'stage_locked': False,
        })
        self.is_current = False
        return new

    def log_access(self, action='read', detail=False):
        """Record an access event (download, view, or refused attempt)."""
        self.env['beast.document.access'].sudo().create([{
            'document_id': rec.id,
            'user_id': self.env.uid,
            'action': action,
            'detail': detail or False,
        } for rec in self])


    def action_mark_validated(self):
        for rec in self:
            rec.write({'validation_status': 'validated'})
            self.env['beast.audit.event'].sudo().log(
                rec._name, rec.id, 'DOC-VALIDATED',
                reason=_('Document %s validated by %s.')
                       % (rec.display_name, self.env.user.name))
        return True

    def action_mark_rejected(self):
        for rec in self:
            rec.write({'validation_status': 'rejected'})
            self.env['beast.audit.event'].sudo().log(
                rec._name, rec.id, 'DOC-REJECTED',
                reason=_('Document %s REJECTED at validation by %s.')
                       % (rec.display_name, self.env.user.name))
        return True

    def record_scan_verdict(self, verdict):
        """Integration entry point: the scanner posts its verdict."""
        assert verdict in ('clean', 'infected')
        for rec in self:
            rec.sudo().write({'virus_scan_status': verdict})
            self.env['beast.audit.event'].sudo().log(
                rec._name, rec.id, 'DOC-SCAN',
                guardian_flag=(verdict == 'infected'),
                new_value=verdict,
                reason=_('Virus-scan verdict recorded: %s.') % verdict)
        return True


class BeastDocumentAccess(models.Model):
    """Append-only access log — no user may edit or delete entries."""
    _name = 'beast.document.access'
    _description = 'BEAST PROC Document Access Log'
    _order = 'create_date desc'

    document_id = fields.Many2one('beast.document', required=True, ondelete='cascade', index=True)
    user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.uid)
    action = fields.Selection([
        ('read', 'Viewed'),
        ('download', 'Downloaded'),
        ('attempt', 'Refused Attempt'),
    ], required=True, default='read')
    detail = fields.Char()

    def write(self, vals):
        self.env['beast.error.code'].raise_error(
            'ATT-001',
            reason=_('Document access log entries are append-only.'),
            required_action=_('Access history can never be edited.'),
        )

    def unlink(self):
        self.env['beast.error.code'].raise_error(
            'ATT-001',
            reason=_('Document access log entries are append-only.'),
            required_action=_('Access history can never be deleted.'),
        )
