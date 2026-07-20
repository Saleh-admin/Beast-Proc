# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Fast Track & Guardian',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Emergency Fast Track, overrides, Guardian alerting (max 3), exception & breach registers, post-use review (Ticket 10, ZFAST01/ZGDN01/ZEXC01/ZBRE01)',
    'description': """
BEAST PROC — BEAST PROC Fast Track & Guardian
=============================================

Emergency Fast Track, overrides, Guardian alerting (max 3), exception & breach registers, post-use review (Ticket 10, ZFAST01/ZGDN01/ZEXC01/ZBRE01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_pr'],
    'data': [
        'security/ir.model.access.csv',
        'security/b2_config_record_rules.xml',
        'data/ir_sequence_data.xml',
        'data/ir_config_parameter_data.xml',
        'data/ir_cron_data.xml',
        'views/beast_fasttrack_views.xml',
        'views/beast_guardian_views.xml',
        'views/beast_register_views.xml',
        'views/beast_err_views.xml',
        'views/pr_fasttrack_views.xml',
        'views/menu.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
