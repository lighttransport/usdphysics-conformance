# Clarify that an authored negative gravityMagnitude is a request, not a value

Local draft (PHYS-010 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

"A negative value is a request to use a value equivalent to earth gravity": an authored `physics:gravityMagnitude = -9.81`, a natural way to write downward gravity, is therefore replaced by earth gravity, while the stock parser passes `-9.81` through unchanged and leaves the decision to the consumer. `inf` is neither negative nor defined. [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

See also the existing local draft `15-physics-negative-gravity-magnitude`. Please say who applies the substitution (parser or consumer) and what `inf` means.

Run `python repro.py` with the OpenUSD bindings.
