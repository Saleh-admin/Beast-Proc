# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Evaluation & Committee',
    'version': '14.0.1.1.0',
    'category': 'BEAST PROC',
    'summary': 'Technical/commercial scorecards, COI, sealed-envelope blackout, moderation, quorum, voting, closure pack (flows 9.8-9.10, ZEVAL01)',
    'description': """
BEAST PROC — BEAST PROC Evaluation & Committee
==============================================

Technical/commercial scorecards, COI, sealed-envelope blackout, moderation, quorum, voting, closure pack (flows 9.8-9.10, ZEVAL01)

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_core', 'beast_proc_tender', 'survey', 'portal'],
    'data': [
        'security/ir.model.access.csv',
        'security/evaluation_security.xml',
        'data/evaluation_data.xml',
        'data/evaluation_template_data.xml',
        'data/policy_reseed_data.xml',
        'views/workflow_route_views.xml',
        'views/committee_template_views.xml',
        'views/evaluation_template_views.xml',
        'views/evaluation_views.xml',
        'views/pr_evaluation_views.xml',
        'views/survey_builder_views.xml',
        'views/reviewer_portal_templates.xml',
    ],
    'qweb': [
        'static/src/xml/engagement_survey_builder.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
