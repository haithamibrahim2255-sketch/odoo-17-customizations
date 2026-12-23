
from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError


class BomLineAlternativeWizard(models.TransientModel):
    _name = 'mrp.bom.line.alternative.wizard'
    _description = 'BoM Line Alternatives Wizard'

    bom_line_id = fields.Many2one(
        'mrp.bom.line',
        required=True,
        readonly=True,
        ondelete='cascade',
    )

    original_product_id = fields.Many2one(
        related='bom_line_id.product_id',
        string='Original Component',
        readonly=True,
    )

    line_ids = fields.One2many(
        'mrp.bom.line.alternative.wizard.line',
        'wizard_id',
        string='Alternatives',
    )

    excluded_product_ids = fields.Many2many(
        'product.product',
        compute='_compute_excluded_product_ids',
    )

    @api.depends('original_product_id', 'line_ids.product_id')
    def _compute_excluded_product_ids(self):
        for wiz in self:
            wiz.excluded_product_ids = (
                wiz.original_product_id | wiz.line_ids.product_id
            )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)

        bom_line = self.env['mrp.bom.line'].browse(
            res.get('bom_line_id')
        )

        if bom_line.exists() and 'line_ids' in fields_list:
            res['line_ids'] = [
                Command.create({
                    'alternative_id': alt.id,
                    'sequence': alt.sequence,
                    'product_id': alt.product_id.id,
                    'product_qty': alt.product_qty,
                })
                for alt in bom_line.alternative_ids
            ]

        return res

    def action_save(self):
        self.ensure_one()

        bom_line = self.bom_line_id
        original = bom_line.product_id
        seen = set()

        for line in self.line_ids:
            if line.product_id == original:
                raise UserError(
                    _("The original component cannot be an alternative of itself.")
                )

            if line.product_id.id in seen:
                raise UserError(
                    _("%s is added more than once.", line.product_id.display_name)
                )

            seen.add(line.product_id.id)

        Alternative = self.env['mrp.bom.line.alternative']

        # Remove alternatives deleted in the wizard
        (bom_line.alternative_ids - self.line_ids.alternative_id).unlink()

        for line in self.line_ids:
            vals = {
                'sequence': line.sequence,
                'product_id': line.product_id.id,
                'product_qty': line.product_qty,
            }

            if line.alternative_id:
                line.alternative_id.write(vals)
            else:
                Alternative.create({
                    **vals,
                    'bom_line_id': bom_line.id,
                })

        return {
            'type': 'ir.actions.act_window_close',
        }


class BomLineAlternativeWizardLine(models.TransientModel):
    _name = 'mrp.bom.line.alternative.wizard.line'
    _description = 'BoM Line Alternatives Wizard Line'
    _order = 'sequence, id'

    wizard_id = fields.Many2one(
        'mrp.bom.line.alternative.wizard',
        required=True,
        ondelete='cascade',
    )

    alternative_id = fields.Many2one(
        'mrp.bom.line.alternative',
        ondelete='set null',
        readonly=True,
    )

    sequence = fields.Integer(
        default=10,
    )

    product_id = fields.Many2one(
        'product.product',
        string='Alternative Product',
        required=True,
    )

    product_qty = fields.Float(
        string='Quantity',
        digits='Product Unit of Measure',
        help="Leave 0 to use the same quantity as the original component.",
    )

    product_uom_id = fields.Many2one(
        related='wizard_id.bom_line_id.product_uom_id',
        string='Unit',
        readonly=True,
    )
