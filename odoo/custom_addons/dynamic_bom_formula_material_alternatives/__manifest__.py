{
    'name': 'Dynamic BoM Formula & Material Alternatives',
    'version': '17.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Formula-based BoM quantities and alternative component substitution',
    # Add the technical name of the existing custom module that defines
    # mrp.production.width, height and square_meter to this depends list.
    'depends': ['mrp'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/bom_alternative_wizard_views.xml',
        'wizard/mo_substitute_wizard_views.xml',
        'views/mrp_bom_formula_qty.xml',
        'views/mrp_bom_alternatives.xml',
        'views/mrp_production_alternatives.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
