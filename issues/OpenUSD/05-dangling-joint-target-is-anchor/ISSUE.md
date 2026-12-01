# Specify joints whose body0/body1 target does not resolve

Local draft (PHYS-005 in `verif/lean/ISSUES.md`), checked against the official OpenUSD 26.11 Python wheel with `tests/reference_replay.py`.

`parsingUtils.dox` says "Empty SdfPath means, the joint does have a world anchor", and `physics:body0/body1` are "Relationship to any UsdGeomXformable". A target authored at a missing prim (or a non-Xformable) is not addressed. The stock parser reports the same empty `body0` for such a joint as for one with no target, so the joint silently becomes a world anchor; the authored path survives only in `rel0`. Only `usdPhysicsValidators:PhysicsJointChecker` (`JointInvalidPrimRel`, `JointNoEnabledRigidBody`) reports it. Seven SimReady assets author such targets. [Schema](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.05/pxr/usd/usdPhysics/schema.usda)

Please define the behaviour (error, ignored joint, or anchor) and have the parser report it.

Run `python repro.py` with the OpenUSD bindings.
