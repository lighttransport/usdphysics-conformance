<!-- Local draft, not filed. PHYS-002 in verif/lean/ISSUES.md. -->
# UsdPhysics: document the physics:centerOfMass sentinel and partly infinite values

The fallback of `physics:centerOfMass` is `(-inf, -inf, -inf)`, but the documentation only says "Center of mass in the prim's local space." ([`schema.usda` L252-257](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L252-L257)). Nothing says that the fallback means "not authored", or what a vector that is infinite in only some components means. One asset in a 576-scene subset of `nvidia/simready-assets` authors such a vector.

## Steps to reproduce

```python
from pxr import Gf, Usd, UsdPhysics

stage = Usd.Stage.CreateInMemory()
import math

mass = UsdPhysics.MassAPI.Apply(stage.DefinePrim("/P", "Xform"))
print("fallback:", mass.GetCenterOfMassAttr().Get())
mass.CreateCenterOfMassAttr(Gf.Vec3f(0, -math.inf, 1))
print("authored:", mass.GetCenterOfMassAttr().Get())
```

## Observed

```
fallback: (-inf, -inf, -inf)
authored: (0, -inf, 1)
```

## Requested change

Please document the sentinel, and say whether a partly infinite vector is invalid, means "unset" per component, or is undefined.

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
