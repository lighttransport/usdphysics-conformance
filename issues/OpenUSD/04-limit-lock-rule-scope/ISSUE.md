<!-- Local draft, not filed. PHYS-004 in verif/lean/ISSUES.md. -->
# UsdPhysics: say whether the inverted-limit lock rule applies to revolute and prismatic joints

`PhysicsLimitAPI` says "if the low limit is higher than the high limit, motion along this axis is considered locked." ([`schema.usda` L769-771](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L769-L771)). The `lowerLimit` / `upperLimit` attributes of revolute and prismatic joints ([`schema.usda` L617](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L617), [`schema.usda` L656](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L656)) do not carry that rule, and `low == high` is not covered by "higher than". The parser reports inverted and equal pairs unchanged, with the limit enabled.

Related but distinct: #4310 (limits set on one side only are dropped by the parser).

## Steps to reproduce

```python
from pxr import Sdf, Usd, UsdPhysics

stage = Usd.Stage.CreateInMemory()
UsdPhysics.RigidBodyAPI.Apply(stage.DefinePrim("/B", "Xform"))
for name, low, high in (("inverted", 10, 5), ("equal", 5, 5)):
    joint = UsdPhysics.RevoluteJoint.Define(stage, "/" + name)
    joint.CreateBody0Rel().SetTargets(["/B"])
    joint.CreateAxisAttr("X")
    joint.CreateLowerLimitAttr(low)
    joint.CreateUpperLimitAttr(high)
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
for path, desc in zip(*records[UsdPhysics.ObjectType.RevoluteJoint]):
    print(path, "enabled:", desc.limit.enabled, "lower:", desc.limit.lower, "upper:", desc.limit.upper)
```

## Observed

```
/inverted enabled: True lower: 10.0 upper: 5.0
/equal enabled: True lower: 5.0 upper: 5.0
```

## Requested change

Please say whether the lock rule applies to the joint-specific limit attributes, and what an equal pair means.

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
