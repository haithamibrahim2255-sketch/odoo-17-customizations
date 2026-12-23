from odoo import models, fields

class Product(models.Model):
    _inherit = 'product.template'

    is_set_product = fields.Boolean(
        string='Is Set Product',
        default=False
    )

    calculated_by_square_meter= fields.Boolean(
        string='Calculated by Square Meter',
        default=False
    )

    product_set_ids = fields.One2many(
        'product.set',
        'product_id',
        string='Set Components'
    )


    #list_price = fields.Float(compute='compute_list_price',inverse="inverse_list_price", store=True )

# @api.depends('product_set_ids', 'product_set_ids.sub_total')
# def compute_list_price(self):
#    for line in self:
#       if line.is_set_product:
#          line.list_price = sum(line.product_set_ids.mapped('sub_total'))
#     else:
#        line.list_price = 0.0


#    def inverse_list_price(self):
#      for line in self:
#        if not line.is_set_product:
#         pass