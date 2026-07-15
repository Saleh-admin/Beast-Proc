# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Delivery & Receipt',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Delivery plans, GRN, service entry, milestones, NCR, corrective action (flows 9.14-9.15, ZDEL01/ZGRN01/ZSCC01)',
    'description': """
BEAST PROC — BEAST PROC Delivery & Receipt
==========================================

Delivery plans, GRN, service entry, milestones, NCR, corrective action (flows 9.14-9.15, ZDEL01/ZGRN01/ZSCC01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_po'],
    'data': [],
    'application': False,
    'installable': True,
    'auto_install': False,
}
