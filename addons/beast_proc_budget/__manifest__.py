# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Budget',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Budget versions/lines, reservations, external-confirmation mode (Day-1), reconciliation (flow 9.3, ZBUD01/ZFUND01)',
    'description': """
BEAST PROC — BEAST PROC Budget
==============================

Budget versions/lines, reservations, external-confirmation mode (Day-1), reconciliation (flow 9.3, ZBUD01/ZFUND01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_mof'],
    'data': [
        'security/ir.model.access.csv',
        'security/b2_config_record_rules.xml',
        'data/beast_budget_data.xml',
        'data/budget_policy_data.xml',
        'views/budget_views.xml',
        'views/budget_policy_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
