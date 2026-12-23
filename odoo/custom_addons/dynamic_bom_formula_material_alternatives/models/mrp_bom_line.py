from odoo import _, api, fields, models
from odoo.exceptions import UserError


class MrpBomLine(models.Model):
    _inherit = 'mrp.bom.line'

    allow_alternatives = fields.Boolean(
        string='Has Alternatives', copy=True,
        help="Logic flag only: lets the Manufacturing Order know this component "
             "can be substituted.")
    alternative_ids = fields.One2many(
        'mrp.bom.line.alternative', 'bom_line_id', string='Alternatives', copy=True)

    def action_open_alternatives_wizard(self):
        self.ensure_one()
        if not self.id:
            raise UserError(_("Please save the Bill of Materials first, then add the alternatives."))
        if not self.allow_alternatives:
            raise UserError(_("Tick 'Has Alternatives' on this component first."))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Add Alternatives'),
            'res_model': 'mrp.bom.line.alternative.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_bom_line_id': self.id},
        }

    def _get_alternative_qty(self, product):
        """Quantity (per BoM) of `product` for this line: the original or one of its alternatives."""
        self.ensure_one()
        if product == self.product_id:
            return self.product_qty
        alt = self.alternative_ids.filtered(lambda a: a.product_id == product)[:1]
        return alt.product_qty or self.product_qty
