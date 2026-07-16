# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Delivery & Receipt',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Delivery plans, GRN, service entry, milestones, NCR, invoice-status visibility and procurement closure (flows 9.14/9.15/9.17, ZDEL01/ZGRN01/ZSCC01)',
    'description': """
BEAST PROC — BEAST PROC Delivery & Receipt
==========================================

Delivery plans, GRN, service entry, milestones, NCR, corrective action
(flows 9.14-9.15, ZDEL01/ZGRN01/ZSCC01) plus read-only Odoo invoice-status
visibility and procurement closure (flow 9.17).

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
BEAST never writes accounting (D3); the wt_invoice_approval_workflow
field approved_for_payment is read defensively only (R-010, no
dependency).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': [
        'beast_proc_core',
        'beast_proc_po',
        'beast_proc_vendor',   # serious-NCR / closure scorecard triggers
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/delivery_data.xml',
        'views/delivery_views.xml',
        'views/pr_delivery_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
