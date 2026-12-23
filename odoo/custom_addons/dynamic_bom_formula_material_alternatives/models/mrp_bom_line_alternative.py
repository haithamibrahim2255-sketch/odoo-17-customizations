from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class MrpBomLineAlternative(models.Model):
    _name = 'mrp.bom.line.alternative'
    _description = 'BoM Component Alternative'
    _order = 'sequence, id'

    bom_line_id = fields.Many2one(
        'mrp.bom.line', string='BoM Line', required=True,
        ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    product_id = fields.Many2one(
        'product.product', string='Alternative Product', required=True,
        domain="[('type', 'in', ['product', 'consu'])]")
    product_qty = fields.Float(
        string='Quantity', digits='Product Unit of Measure', default=0.0,
        help="Quantity of this alternative per BoM. Leave 0 to use the same "
             "quantity as the original component.")
    product_uom_id = fields.Many2one(
        related='bom_line_id.product_uom_id', string='Unit', readonly=True)

    _sql_constraints = [
        ('unique_product_per_line', 'unique(bom_line_id, product_id)',
         'The same alternative cannot be added twice to one component.'),
    ]

    @api.constrains('product_id', 'bom_line_id')
    def _check_alternative_product(self):
        for alt in self:
            line = alt.bom_line_id
            if alt.product_id == line.product_id:
                raise ValidationError(_(
                    "The original component (%s) cannot be one of its own alternatives.",
                    line.product_id.display_name))
            if alt.product_id.uom_id.category_id != line.product_uom_id.category_id:
                raise ValidationError(_(
                    "The unit of measure of %(alt)s is not in the same category as the "
                    "component's unit (%(uom)s).",
                    alt=alt.product_id.display_name, uom=line.product_uom_id.display_name))
