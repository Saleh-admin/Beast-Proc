# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Tender & Bidding',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Tender builder, envelopes, invitations, clarifications, addenda, sealed submissions; vendor-portal pages (flows 9.6-9.7, ZTND01-03/ZBID01)',
    'description': """
BEAST PROC — BEAST PROC Tender & Bidding
========================================

Tender builder, envelopes, invitations, clarifications, addenda, sealed submissions; vendor-portal pages (flows 9.6-9.7, ZTND01-03/ZBID01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_sourcing', 'beast_proc_vendor', 'survey', 'custom_vendor_portal'],
    'data': [],
    'application': False,
    'installable': True,
    'auto_install': False,
}
