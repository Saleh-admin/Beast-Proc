# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Tender & Bidding',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Tender builder, envelopes, invitations, clarifications, addenda, sealed submissions; vendor-portal pages (flows 9.6-9.7, ZTND01-03/ZBID01)',
    'description': """
BEAST PROC — BEAST PROC Tender & Bidding
========================================

Tender builder, envelopes, invitations, clarifications, addenda, sealed submissions; vendor-portal pages (flows 9.6-9.7, ZTND01-03/ZBID01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    # 'portal' is transitive via custom_vendor_portal but listed explicitly:
    # this module inherits portal.CustomerPortal and portal QWeb templates.
    'depends': ['beast_proc_core', 'beast_proc_sourcing', 'beast_proc_vendor',
                'survey', 'portal', 'custom_vendor_portal'],
    'data': [
        'security/ir.model.access.csv',
        'security/tender_security.xml',
        'data/tender_data.xml',
        'data/addendum_std_seed.xml',
        'data/beast_response_template_data.xml',
        'views/invite_vendor_wizard_views.xml',
        'wizard/recommend_vendor_pr_ext_views.xml',
        'views/tender_views.xml',
        'views/operational_addendum_views.xml',
        'views/addendum_applicability_views.xml',
        'views/addendum_typed_views.xml',
        'views/portal_typed_addendum_templates.xml',
        'views/portal_assets.xml',
        'views/pr_vendor_recommendation_views.xml',
        'views/pr_tender_views.xml',
        'views/portal_templates.xml',
    ],
    'demo': [
        'demo/soundstorm_cleaning_demo.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
