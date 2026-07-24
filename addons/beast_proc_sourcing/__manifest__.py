# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Sourcing',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Procurement intake, sourcing route engine, framework coverage, shortlist, strategy approval (flow 9.4, ZSRC01)',
    'description': """
BEAST PROC — BEAST PROC Sourcing
================================

Procurement intake, sourcing route engine, framework coverage, shortlist, strategy approval (flow 9.4, ZSRC01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_pr', 'beast_proc_vendor',
                'beast_proc_catalogue'],
    'data': [
        'security/ir.model.access.csv',
        'data/sourcing_data.xml',
        'views/sourcing_views.xml',
        'views/pr_sourcing_views.xml',
        'views/framework_coverage_ext_views.xml',
        'views/framework_calloff_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
