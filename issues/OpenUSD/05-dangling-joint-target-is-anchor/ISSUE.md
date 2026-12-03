<!-- Local draft, not filed. PHYS-005 in verif/lean/ISSUES.md. -->
# UsdPhysics: specify joints whose body0/body1 target does not resolve

"Empty SdfPath means, the joint does have a world anchor" ([`parsingUtils.dox` L343-348](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/parsingUtils.dox#L343-L348)), and `physics:body0` / `body1` are a "Relationship to any UsdGeomXformable" ([`schema.usda` L503](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L503)). A target that points at a missing or non-Xformable prim is not addressed. The parser reports the same empty `body0` for it as for no target at all, so the joint silently becomes a world anchor; the authored path survives only in `rel0`. The validators also disagree with the parser: `JointInvalidPrimRel` says such a joint "will not be parsed", but the parser returns it with `isValid` and `jointEnabled` set. Seven assets in a 576-scene subset of `nvidia/simready-assets` author such targets.

## Steps to reproduce

```python
from pxr import Sdf, Usd, UsdPhysics, UsdValidation

stage = Usd.Stage.CreateInMemory()
UsdPhysics.RevoluteJoint.Define(stage, "/dangling").CreateBody0Rel().SetTargets(["/Nope"])
UsdPhysics.RevoluteJoint.Define(stage, "/anchor")
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
for path, desc in zip(*records[UsdPhysics.ObjectType.RevoluteJoint]):
    print(path, "valid=%s enabled=%s body0=%r rel0=%r" % (desc.isValid, desc.jointEnabled, str(desc.body0), str(desc.rel0)))

validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith("usdPhysicsValidators:")]
for error in UsdValidation.ValidationContext(validators).Validate(stage):
    print("validator:", str(error.GetIdentifier()).split(":", 1)[1], "-", error.GetMessage())
```

## Observed

```
/dangling valid=True enabled=True body0='' rel0='/Nope'
/anchor valid=True enabled=True body0='' rel0=''
validator: PhysicsJointChecker.JointInvalidPrimRel - Joint (/dangling) body relationship points to a non existent prim, joint will not be parsed.
validator: PhysicsJointChecker.JointNoEnabledRigidBody - Joint (/dangling) must have at least one body relationship pointing to a prim with an enabled RigidBodyAPI.
validator: PhysicsJointChecker.JointNoEnabledRigidBody - Joint (/anchor) must have at least one body relationship pointing to a prim with an enabled RigidBodyAPI.
```

## Requested change

Please define the behaviour (error, ignored joint, or world anchor) and have the parser report the unresolved target.

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
