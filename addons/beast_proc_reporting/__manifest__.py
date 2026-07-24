# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Reporting',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Governed semantic layer, ready-report catalogue, report builder, variants, scheduling, drill-down, ZHOME KPIs (Ticket 12, ZREP01/ZRPTB01/ZAUD01)',
    'description': """
BEAST PROC — BEAST PROC Reporting
=================================

Governed semantic layer, ready-report catalogue, report builder, variants, scheduling, drill-down, ZHOME KPIs (Ticket 12, ZREP01/ZRPTB01/ZAUD01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_mof', 'beast_proc_catalogue', 'beast_proc_pr', 'beast_proc_budget', 'beast_proc_sourcing', 'beast_proc_vendor', 'beast_proc_tender', 'beast_proc_evaluation', 'beast_proc_award', 'beast_proc_contract', 'beast_proc_po', 'beast_proc_delivery', 'beast_proc_fasttrack', 'beast_proc_approvals'],
    'data': [
        'security/ir.model.access.csv',
        'data/landing_data.xml',
        'views/assets.xml',
        'security/report_security.xml',
        'data/report_dataset_data.xml',
        'data/report_definition_data.xml',
        'data/report_catalogue_extra_data.xml',
        'views/report_execution_log_views.xml',
        'views/report_views.xml',
        'views/reconciliation_views.xml',
        'views/home_dashboard_views.xml',
        'views/menu.xml',
        'views/navigation_gating.xml',
        'views/worklist_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
