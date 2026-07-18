# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Catalogue',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Catalogue master, item types, visibility, GL/dimension mappings, new-item requests (ZCAT01-03)',
    'description': """
BEAST PROC — BEAST PROC Catalogue
=================================

Catalogue master, item types, visibility, GL/dimension mappings, new-item requests (ZCAT01-03)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'account', 'survey',
                'beast_proc_mof'],  # analytic.account.mixin incl. levels
                                    # 9-10 (FP&A item financial mapping)
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'data/beast_catalogue_sample_data.xml',
        'data/beast_catalogue_template_data.xml',
        'views/beast_catalogue_views.xml',
        'views/spend_pool_ext_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
