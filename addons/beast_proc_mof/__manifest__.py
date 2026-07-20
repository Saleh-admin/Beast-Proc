# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Financial Dimensions (MoF)',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Dimension registry & rules over multilevel_analytic_accounting: levels 9-10, layer-1 rules, cost string, ZMOF01 (D4: adopt + extend, PR-level enforcement only)',
    'description': """
BEAST PROC — BEAST PROC Financial Dimensions (MoF)
==================================================

Dimension registry & rules over multilevel_analytic_accounting: levels 9-10, layer-1 rules, cost string, ZMOF01 (D4: adopt + extend, PR-level enforcement only)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'multilevel_analytic_accounting', 'hr'],
    'data': [
        'security/ir.model.access.csv',
        'security/b2_config_record_rules.xml',
        'data/beast_fd_dimension_data.xml',
        'views/mof_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
