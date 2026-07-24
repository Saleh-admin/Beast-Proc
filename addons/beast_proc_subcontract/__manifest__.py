# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Subcontracting Engine',
    'version': '14.0.1.0.0',
    'category': 'BEAST PROC',
    'summary': 'Subcontracting policy engine: cumulative 30%/50% '
               'thresholds, four control points, unauthorized-use breach '
               'workflow (Procurement Policy; R9)',
    'description': """
BEAST PROC — Subcontracting Policy Engine
=========================================
No vendor engages a subcontractor without prior written Procurement
approval; second-tier subcontracting is prohibited; cumulative
percentage of the governing contract value routes the authority
(<=30%% Head of Procurement, <=50%% Procurement Committee, >50%%
Executive Procurement Committee exception).

Part of the BEAST PROC procurement control platform for MDLBEAST.
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['beast_proc_delivery', 'beast_proc_fasttrack'],
    'data': [
        'security/ir.model.access.csv',
        'security/subcontract_security.xml',
        'views/subcontract_views.xml',
    ],
    'application': False,
    'installable': True,
    'auto_install': False,
}
