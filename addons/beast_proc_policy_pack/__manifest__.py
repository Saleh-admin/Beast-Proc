# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC — Procurement Policy Pack',
    'version': '14.0.1.0.0',
    'category': 'Purchases',
    'summary': 'Preconfigured policy data encoding the MDLBEAST Procurement '
               'Policy (scorecards, committees, vendor KPI sets).',
    'description': "Seed data configuring existing BEAST PROC engines to obey "
                   "the MDLBEAST Procurement Policy (no new models). Batch 1: "
                   "Standard Tender Scorecard (Policy 3.4) and vendor "
                   "performance KPI sets (Policy 5.4). See "
                   "docs/PROCUREMENT_POLICY_FIT.md.",
    'author': 'MDLBEAST',
    'depends': [
        'beast_proc_evaluation',
        'beast_proc_vendor',
    ],
    'data': [
        'data/scorecard_data.xml',
        'data/vendor_kpi_data.xml',
    ],
    'installable': True,
    'application': False,
}
