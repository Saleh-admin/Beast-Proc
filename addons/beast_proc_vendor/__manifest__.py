# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Vendor Management',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Vendor profile over res.partner linked to portal.vendor: qualification, restrictions, scorecards, classification (flow 9.5/9.16, ZVND01/ZSCO01)',
    'description': """
BEAST PROC — BEAST PROC Vendor Management
=========================================

Vendor profile over res.partner linked to portal.vendor: qualification, restrictions, scorecards, classification (flow 9.5/9.16, ZVND01/ZSCO01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'purchase', 'custom_vendor_portal', 'survey',
                'beast_proc_catalogue'],  # P3.1 vendor→internal mapping
    'data': [
        'security/ir.model.access.csv',
        'security/b2_config_record_rules.xml',
        'security/vendor_catalogue_security.xml',
        'data/vendor_data.xml',
        'views/vendor_views.xml',
        'views/portal_vendor_views.xml',
        'views/vendor_catalogue_views.xml',
        'views/portal_catalogue_templates.xml',
        'wizard/vendor_recommend_wizard_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
