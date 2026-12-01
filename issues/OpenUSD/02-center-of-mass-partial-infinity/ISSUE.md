# Define physics:centerOfMass sentinel and partly infinite values

Local draft (PHYS-002 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

The fallback of `physics:centerOfMass` is `(-inf, -inf, -inf)`, which implementations treat as "not authored", but the attribute documentation only says "Center of mass in the prim's local space." [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

A vector that is infinite in only some components (one real asset authors such a value) is stored unchanged and has no defined meaning.

Please document the sentinel and say whether a partly infinite vector is invalid, per-component "unset", or undefined.

Run `python repro.py` with the OpenUSD bindings.
