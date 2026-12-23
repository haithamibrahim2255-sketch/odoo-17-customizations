# Dynamic BoM Formula & Material Alternatives (Odoo 17)

This addon combines the two supplied addons:
- Formula-based BoM component quantity (`qty_formula`) using `square_meter`.
- BoM component alternatives and two wizards: maintain alternatives on the BoM,
  then substitute a component on a Manufacturing Order.

## Existing dimension dependency — REQUIRED

The supplied project already contains Width, Height and Square Meter fields in
its Manufacturing Order customization, but its Python source was supplied only
as compiled `.pyc`, not editable `.py`. This addon therefore does not recreate
those fields. It expects `mrp.production.square_meter` to exist.

Before installing:
1. Identify the technical folder/module name of the existing addon that defines
   `mrp.production.square_meter` (and width/height).
2. Add that technical name to `depends` in `__manifest__.py`, alongside `mrp`.
3. Ensure the dimension addon is installed and loaded before this addon.

## How formula quantities work

On a BoM component line, enter a formula in `Quantity Formula`, for example:
- `square_meter`
- `square_meter * 2.5`
- `square_meter * 1.1 + 0.5`

The result is treated as the component quantity for one finished unit and
scaled by the BoM/order factor. When `square_meter` changes on the MO, formula
lines are updated. Confirmation is blocked if a formula result is zero or
negative.

Note: the supplied implementation uses an optional formula text field, not a
separate Boolean checkbox. An empty formula leaves the standard BoM quantity
path in place.

## How alternatives work

1. Tick `Has Alternatives` on a BoM component line.
2. Save the BoM line, then use `Add Alternatives` to maintain substitute
   products and optional per-BoM quantities.
3. On an MO, use `Substitute` on the relevant raw-material move to choose one
   of the configured alternatives.
4. Substitution is blocked for done/cancelled moves/orders and already-picked
   components. Reserved quantities are unreserved and reassigned.

## Review notes / limitations in the supplied source

- The formula onchange shown in the supplied code listens to `square_meter`;
  it does not explicitly recompute formula moves on every possible change to
  MO quantity, BoM, or product.
- The formula is evaluated using Odoo `safe_eval`, with `square_meter` as the
  supplied variable. Validate formulas and behavior in a test database before
  production use.
- Alternative substitution updates the stock move product and quantity; test
  reservation, unit conversions, tracking, and downstream valuation behavior.
- The original dimension module's Python source was not included as readable
  `.py`, so its field definitions and calculation logic could not be merged
  into this addon or fully audited here.
