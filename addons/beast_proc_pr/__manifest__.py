# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Purchase Requests',
    'version': '14.0.1.2.0',
    'category': 'BEAST PROC',
    'summary': 'PR header/lines, Corporate/Event context, catalogue selection, smart questions, dimension capture, submission snapshot (flow 9.1, ZPR01/04/05)',
    'description': """
BEAST PROC — BEAST PROC Purchase Requests
=========================================

PR header/lines, Corporate/Event context, catalogue selection, smart questions, dimension capture, submission snapshot (flow 9.1, ZPR01/04/05)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_mof', 'beast_proc_catalogue', 'beast_proc_approvals', 'beast_proc_budget', 'beast_proc_vendor', 'survey', 'hr'],
    'data': [
        'security/ir.model.access.csv',
        'security/pr_record_rules.xml',
        'data/ir_sequence_data.xml',
        'data/beast_pr_workflow.xml',
        'views/master_request_views.xml',
        'data/master_request_data.xml',
        'views/apply_common_wizard_views.xml',
        'views/split_wizard_views.xml',
        'views/amend_wizard_views.xml',
        'views/catalogue_search_wizard_views.xml',
        'views/scope_document_wizard_views.xml',
        'views/dimension_override_wizard_views.xml',
        'wizard/buy_wizard_views.xml',
        'views/action_hq_views.xml',
        'views/workflow_route_views.xml',
        'views/beast_pr_views.xml',
        'views/budget_allocation_views.xml',
        'views/refuse_wizard_ext_views.xml',
        'data/scope_package_backfill.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
