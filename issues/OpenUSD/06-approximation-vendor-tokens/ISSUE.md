# Allow or forbid vendor tokens in physics:approximation

Local draft (PHYS-006 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

`physics:approximation` lists six `allowedTokens`, but PhysX content authors `sdf` together with `PhysxSDFMeshCollisionAPI`. The attribute accepts it, the parser reports it verbatim, and a strict token check rejects the asset. [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

Please say whether vendor schemas may extend the token set (and how a consumer should treat unknown tokens).

Run `python repro.py` with the OpenUSD bindings.
