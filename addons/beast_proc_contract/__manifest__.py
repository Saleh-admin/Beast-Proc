# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Contract & Juro Gate',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Contract index linked to juro.contract, coverage validation, work items, amendments, signature gate (flow 9.12, ZCTR01)',
    'description': """
BEAST PROC — BEAST PROC Contract & Juro Gate
============================================

Contract index linked to juro.contract, coverage validation, work items, amendments, signature gate (flow 9.12, ZCTR01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_award', 'wt_juro_contract_webhook'],
    'data': [
        'security/ir.model.access.csv',
        'security/b2_config_record_rules.xml',
        'data/contract_data.xml',
        'views/contract_views.xml',
        'views/pr_contract_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
