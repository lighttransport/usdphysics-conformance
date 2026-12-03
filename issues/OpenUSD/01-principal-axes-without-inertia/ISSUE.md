<!-- Local draft, not filed. PHYS-001 in verif/lean/ISSUES.md. -->
# UsdPhysics: say what physics:principalAxes means without a non-zero diagonalInertia

`physics:diagonalInertia` is ignored when it is `(0, 0, 0)` ([`schema.usda` L265-267](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L265-L267)). `physics:principalAxes` ([`schema.usda` L270-277](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L270-L277)) has no stated relationship to it, and its fallback `(0, 0, 0, 0)` is not a unit quaternion.

The schema API accepts `principalAxes` on its own, but `usdPhysicsValidators:RigidBodyChecker` reports that as an error (the two must be authored together or not at all). The schema documentation does not state that rule. In a 576-scene subset of the public `nvidia/simready-assets` dataset (revision `99bb6c7c1247`), five assets author `principalAxes` this way in their MuJoCo and Newton variants.

## Steps to reproduce

```python
from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdValidation

stage = Usd.Stage.CreateInMemory()
body = UsdGeom.Xform.Define(stage, "/B").GetPrim()
UsdPhysics.RigidBodyAPI.Apply(body)
mass = UsdPhysics.MassAPI.Apply(body)
print("fallback principalAxes:", mass.GetPrincipalAxesAttr().Get())
mass.CreatePrincipalAxesAttr(Gf.Quatf(1, 0, 0, 0))
print("diagonalInertia:", mass.GetDiagonalInertiaAttr().Get())

validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith("usdPhysicsValidators:")]
for error in UsdValidation.ValidationContext(validators).Validate(stage):
    print("validator:", str(error.GetIdentifier()).split(":", 1)[1], "-", error.GetMessage())
```

## Observed

```
fallback principalAxes: (0, 0, 0, 0)
diagonalInertia: (0, 0, 0)
validator: RigidBodyChecker.InertiaInvalidValues - principalAxes and diagonalInertia must both be authored or neither authored, prim path: /B
```

## Requested change

Please document whether (a) `principalAxes` is meaningless without a non-zero `diagonalInertia` and must be authored together with it, or (b) it orients an inertia the implementation computes; and that `(0, 0, 0, 0)` means "not authored".

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
