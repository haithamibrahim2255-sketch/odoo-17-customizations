from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.safe_eval import safe_eval


class MrpBomLine(models.Model):
    _inherit = 'mrp.bom.line'

    qty_formula = fields.Char(
        string='Quantity Formula',
        help="Optional. Leave empty to use the normal Quantity.\n"
             "The result is the component quantity for ONE finished unit.\n"
             "Available variable: square_meter (from the Manufacturing Order).\n"
             "Examples: square_meter\n"
             "          square_meter * 2.5\n"
             "          square_meter * 1.1 + 0.5")

    @api.constrains('qty_formula')
    def _check_qty_formula(self):
        for line in self:
            formula = (line.qty_formula or '').strip()
            if not formula:
                continue
            try:
                value = safe_eval(formula, {'square_meter': 1.0})
                float(value)
            except Exception as e:
                raise ValidationError(_(
                    'Invalid quantity formula "%(formula)s": %(error)s\n'
                    'Only the variable square_meter is allowed.',
                    formula=formula, error=e))
