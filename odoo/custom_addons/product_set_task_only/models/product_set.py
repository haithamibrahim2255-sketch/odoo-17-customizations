from odoo import models, fields ,api

class ProductSet(models.Model):
    _name = 'product.set'
    _description = 'Product Set Component'

    product_id = fields.Many2one(
        'product.template',
        string='Set Product',
        ondelete='cascade',
        required=True
    )

    component_id = fields.Many2one(
        'product.template',
        string='Product',
        domain="[('sale_ok', '=', False), ('is_set_product', '=', False)]",
        required=True
    )

    quantity = fields.Float(
        string='Quantity',
        required=True
    )

    _sql_constraints = [
        (
            'unique_product_component',
            'UNIQUE(product_id, component_id)',
            'The same component cannot be added twice to the same set.'
        )
    ]

    #price_unit = fields.Float( related='product_id.list_price',string="Price Unit")
    #sub_total = fields.Float(compute='compute_sub_total' ,readonly=True)



# @api.depends('quantity', 'price_unit')
# def compute_sub_total(self):
#     for record in self:
#         record.sub_total = record.quantity * record.price_unit
