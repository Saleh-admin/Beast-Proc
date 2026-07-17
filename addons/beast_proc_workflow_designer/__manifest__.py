# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Workflow Designer',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Visual drag-and-drop workflow builder with inline approver '
               'matrix editing (ZWFD01)',
    'description': """
BEAST PROC — Workflow Designer
==============================

Visual canvas for building beast.workflow.definition records: stages are
drag-and-drop cards on a lane, approval stages carry their DoA matrix rules
as editable chips. Everything writes back to the SAME configuration models
the engine already reads (beast.workflow.stage / beast.approval.matrix) —
the designer is a UI, never a fork of the configuration.

Part of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).
Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['web', 'beast_proc_core'],
    'data': [
        'views/assets.xml',
        'views/designer_views.xml',
        'data/tcode_data.xml',
    ],
    'qweb': [
        'static/src/xml/workflow_designer.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
