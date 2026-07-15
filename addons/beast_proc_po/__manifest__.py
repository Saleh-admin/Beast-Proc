# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Purchase Orders',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'PO readiness checklist, merged confirm guard (no PO approval cycle, D9), issue/acknowledge, amendments via purchase_order_revision, closeout (flow 9.13, ZPO01)',
    'description': """
BEAST PROC — BEAST PROC Purchase Orders
=======================================

PO readiness checklist, merged confirm guard (no PO approval cycle, D9), issue/acknowledge, amendments via purchase_order_revision, closeout (flow 9.13, ZPO01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_contract', 'purchase', 'purchase_order_revision'],
    'data': [],
    'application': False,
    'installable': True,
    'auto_install': False,
}
