# State whether negative physics:mass / physics:density are valid

Local draft (PHYS-003 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

`physics:mass` "if non-zero, directly specifies the mass", and the documentation itself works through a child mass of -10 as an undesirable outcome. Nothing forbids authoring a negative mass or density, and the schema API stores it as authored. [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

Please add a validity statement (for example "must be non-negative") or say that the value is passed through unchanged.

Run `python repro.py` with the OpenUSD bindings.
