# Clarify physics:principalAxes when diagonalInertia is zero

Local draft (PHYS-001 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

`physics:diagonalInertia` is documented as ignored when it is `(0,0,0)`, but `physics:principalAxes` has no stated relationship to it, and its fallback `(0,0,0,0)` is not a unit quaternion. [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

The schema API accepts `principalAxes` alone, but `usdPhysicsValidators:RigidBodyChecker` reports it as an error ("must both be authored or neither authored"), a rule the schema documentation never states; in a real asset set (576 SimReady scenes) five assets do exactly that in their MuJoCo and Newton payloads.

Please state (a) that `principalAxes` is meaningless without a non-zero `diagonalInertia`, or (b) that it orients an inertia computed by the implementation, and (c) that `(0,0,0,0)` means "not authored".

Run `python repro.py` with the OpenUSD bindings.
