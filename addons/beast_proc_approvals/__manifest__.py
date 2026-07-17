# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Approvals Bridge',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Enterprise Approvals app fronting beast.approval.matrix for PR-lifecycle stages; hr.department.approver seed migration; legacy PO-approval decommission shims (D9)',
    'description': """
BEAST PROC — BEAST PROC Approvals Bridge
========================================

Enterprise Approvals app fronting beast.approval.matrix for PR-lifecycle stages; hr.department.approver seed migration; legacy PO-approval decommission shims (D9)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'approvals', 'purchase_approvals_flow'],
    'data': [
        'security/ir.model.access.csv',
        'security/approval_rules.xml',
        'views/delegate_wizard_views.xml',
        'views/approvals_views.xml',
        'views/refuse_wizard_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
