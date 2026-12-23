from odoo import _, api, fields, models
from odoo.exceptions import UserError


class MrpProductionSubstituteWizard(models.TransientModel):
    _name = 'mrp.production.substitute.wizard'
    _description = 'Substitute Component in Manufacturing Order'

    move_id = fields.Many2one('stock.move', required=True, readonly=True, ondelete='cascade')
    current_product_id = fields.Many2one(
        related='move_id.product_id', string='Current Component', readonly=True)
    available_product_ids = fields.Many2many(
        'product.product', compute='_compute_available_product_ids')
    new_product_id = fields.Many2one('product.product', string='Substitute With', required=True)

    @api.depends('move_id')
    def _compute_available_product_ids(self):
        for wiz in self:
            line = wiz.move_id.bom_line_id
            products = line.product_id | line.alternative_ids.product_id
            wiz.available_product_ids = products - wiz.move_id.product_id

    def action_confirm(self):
        self.ensure_one()
        move = self.move_id
        line = move.bom_line_id
        production = move.raw_material_production_id
        new = self.new_product_id

        if not line or new not in (line.product_id | line.alternative_ids.product_id):
            raise UserError(_("%s is not an alternative of this component.", new.display_name))
        if production.state in ('done', 'cancel') or move.state in ('done', 'cancel'):
            raise UserError(_("You cannot substitute a component of a finished or cancelled order."))
        if move.picked:
            raise UserError(_("This component is already consumed; it cannot be substituted."))

        current_qty = line._get_alternative_qty(move.product_id)
        new_qty = line._get_alternative_qty(new)
        ratio = new_qty / current_qty if current_qty else 1.0

        was_reserved = move.state in ('assigned', 'partially_available')
        if was_reserved:
            move._do_unreserve()

        old_product = move.product_id
        vals = {
            'product_id': new.id,
            'product_uom': line.product_uom_id.id,
            'product_uom_qty': move.product_uom_qty * ratio,
            # going back to the BoM's main component clears the marker
            'original_product_id': False if new == line.product_id else (
                move.original_product_id.id or old_product.id),
        }
        move.write(vals)
        if was_reserved:
            move._action_assign()

        production.message_post(body=_(
            "Component substituted: %(old)s → %(new)s",
            old=old_product.display_name, new=new.display_name))
        return {'type': 'ir.actions.act_window_close'}
