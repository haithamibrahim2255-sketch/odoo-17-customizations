from odoo import _, api, fields, models


class StockMove(models.Model):
    _inherit = 'stock.move'

    has_alternatives = fields.Boolean(
        compute='_compute_has_alternatives',
        help="Technical: the BoM line is flagged AND has at least one alternative.")
    original_product_id = fields.Many2one(
        'product.product', string='Original Component', readonly=True, copy=False)

    @api.depends('bom_line_id.allow_alternatives', 'bom_line_id.alternative_ids',
                 'raw_material_production_id')
    def _compute_has_alternatives(self):
        for move in self:
            line = move.bom_line_id
            move.has_alternatives = bool(
                move.raw_material_production_id
                and line
                and line.allow_alternatives
                and line.alternative_ids)

    def action_open_substitute_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Substitute Component'),
            'res_model': 'mrp.production.substitute.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_move_id': self.id},
        }
