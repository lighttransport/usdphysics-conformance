<!-- Local draft, not filed. PHYS-003 in verif/lean/ISSUES.md. -->
# UsdPhysics: state in the schema docs that mass and density must not be negative

`physics:mass` "if non-zero, directly specifies the mass" and the same passage works through a child mass of -10 as an undesirable result ([`schema.usda` L223-229](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L223-L229)), but the documentation never says a negative mass or density is invalid. The schema API stores it as authored, while `usdPhysicsValidators:RigidBodyChecker` rejects it, so the rule exists only in code.

## Steps to reproduce

```python
from pxr import Usd, UsdGeom, UsdPhysics, UsdValidation

stage = Usd.Stage.CreateInMemory()
body = UsdGeom.Xform.Define(stage, "/B").GetPrim()
UsdPhysics.RigidBodyAPI.Apply(body)
mass = UsdPhysics.MassAPI.Apply(body)
mass.CreateMassAttr(-10)
print("mass:", mass.GetMassAttr().Get())

validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith("usdPhysicsValidators:")]
for error in UsdValidation.ValidationContext(validators).Validate(stage):
    print("validator:", str(error.GetIdentifier()).split(":", 1)[1], "-", error.GetMessage())
```

## Observed

```
mass: -10.0
validator: RigidBodyChecker.MassInvalidValues - Mass is negative, prim path: /B
```

## Requested change

Please document the non-negativity rule the validator already enforces, for `physics:mass` and `physics:density`.

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
