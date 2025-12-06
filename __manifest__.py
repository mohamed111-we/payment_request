# -*- coding: utf-8 -*-
{
    'name': 'Payment Request',
    'version': '16.0.1.0',
    'summary': 'Manage supplier payment requests',
    'description': """
        Module for managing and approving supplier payment requests.
        Includes PO linking, vendor autofill, and workflow approval.
    """,
    'author': 'Mohamed',
    'category': 'Purchases',
    'depends': [
        'base',
        'mail',
        'purchase',
        'project',
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/payment_request_views.xml',
        'views/purchase_order_and_line_view.xml',
        'wizard/payment_request_wizard.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
}
