from odoo import _, api, models
from odoo.exceptions import UserError
from odoo.tools.safe_eval import safe_eval


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    # No new fields here: square_meter (and width / height) are defined in
    # your own module on mrp.production.

    def _get_formula_value(self, bom_line):
        """Evaluate the BOM line formula for ONE finished unit."""
        self.ensure_one()
        formula = (bom_line.qty_formula or '').strip()
        if not formula:
            return None
        return float(safe_eval(formula, {'square_meter': self.square_meter or 0.0}))

    def _get_bom_factor(self):
        """How many BOM batches this order represents (same factor Odoo uses)."""
        self.ensure_one()
        bom = self.bom_id
        if not bom or not bom.product_qty:
            return 1.0
        return self.product_uom_id._compute_quantity(
            self.product_qty, bom.product_uom_id) / bom.product_qty

    # 1) When components are generated from the BOM
    def _get_move_raw_values(self, product_id, product_uom_qty, product_uom,
                             operation_id=False, bom_line=False):
        vals = super()._get_move_raw_values(
            product_id, product_uom_qty, product_uom,
            operation_id=operation_id, bom_line=bom_line)
        if bom_line and (bom_line.qty_formula or '').strip():
            value = self._get_formula_value(bom_line)
            # product_uom_qty / line qty = the factor Odoo applied (units, sub-BOMs)
            factor = product_uom_qty / bom_line.product_qty if bom_line.product_qty else 1.0
            vals['product_uom_qty'] = value * factor
        return vals

    # 2) When square_meter changes on the order
    @api.onchange('square_meter')
    def _onchange_square_meter_formula(self):
        factor = self._get_bom_factor()
        for move in self.move_raw_ids:
            line = move.bom_line_id
            if line and (line.qty_formula or '').strip():
                move.product_uom_qty = self._get_formula_value(line) * factor

    # 3) Block confirmation when the formula gives zero
    def action_confirm(self):
        for mo in self:
            for move in mo.move_raw_ids:
                line = move.bom_line_id
                if line and (line.qty_formula or '').strip():
                    if mo._get_formula_value(line) <= 0:
                        raise UserError(_(
                            'The quantity formula of "%s" gives zero. '
                            'Please check Square Meter before confirming.',
                            move.product_id.display_name))
        return super().action_confirm()
