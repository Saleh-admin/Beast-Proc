# -*- coding: utf-8 -*-
{
    'name': 'BEAST PROC Core',
    'version': '14.0.1.0.2',
    'category': 'BEAST PROC',
    'summary': 'Core framework: configuration engine, workflow engine, immutable audit & timeline, '
               'tasks/SLA, document controls, notifications, T-code registry, error standard',
    'description': """
BEAST PROC — Core Framework
===========================

Foundation of the BEAST PROC procurement control platform for MDLBEAST
(Master Ticket V-2608 / Technical Specification v3 FINAL).

Phase 1 delivers: T-code registry, error-message standard with seeded domain
codes, controlled document wrapper, standard transaction mixin, sequences and
base security groups. Phase 2 adds the configuration engine, workflow engine,
immutable hash-chained audit, timeline projection, roles/SoD and the
notification/SLA services.

Extends the existing MDLBEAST Odoo 14 Enterprise customization landscape
additively — never forks it (Phase 0 Reconciliation Register v1.1).
""",
    'author': 'MDLBEAST',
    'website': 'https://mdlbeast.com',
    'license': 'Other proprietary',
    'depends': ['base', 'mail', 'web', 'resource'],
    'data': [
        'security/beast_security.xml',
        'security/beast_security_roles.xml',
        'security/ir.model.access.csv',
        'security/b2_config_record_rules.xml',
        'data/ir_sequence_data.xml',
        'data/beast_error_code_data.xml',
        'data/beast_tcode_data.xml',
        'data/beast_sod_data.xml',
        'data/ir_cron_data.xml',
        'data/beast_matrix_template_data.xml',
        'data/beast_notification_template_data.xml',
        'data/beast_spend_pool_data.xml',
        'data/beast.spend.pool.csv',
        'data/beast_procurement_playbook_data.xml',
        'views/menu.xml',
        'views/beast_tcode_views.xml',
        'views/beast_error_code_views.xml',
        'views/beast_document_views.xml',
        'views/category_package_views.xml',
        'views/beast_config_views.xml',
        'views/beast_role_views.xml',
        'views/beast_task_views.xml',
        'views/res_company_views.xml',
        'views/config_simulator_views.xml',
        'views/beast_spend_pool_views.xml',
        'views/beast_event_views.xml',
        'views/beast_scope_package_views.xml',
        'views/beast_override_views.xml',
        'views/beast_comment_views.xml',
        'views/beast_notification_views.xml',
        'views/beast_integration_views.xml',
        'views/beast_audit_views.xml',
    ],
    'application': True,
    'installable': True,
    'auto_install': False,
}
