<!-- Local draft, not filed. PHYS-010 in verif/lean/ISSUES.md. -->
# UsdPhysics: say who applies the "negative gravityMagnitude means earth gravity" substitution

"A negative value is a request to use a value equivalent to earth gravity" ([`schema.usda` L110-112](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L110-L112)). So an authored `physics:gravityMagnitude = -9.81`, an easy way to write downward gravity, is a request for the default and not a magnitude. The parser passes `-9.81` through unchanged, leaving each consumer to apply the substitution. `+inf` is neither negative nor a usable magnitude.

## Steps to reproduce

```python
from pxr import Sdf, Usd, UsdPhysics

stage = Usd.Stage.CreateInMemory()
UsdPhysics.Scene.Define(stage, "/S").CreateGravityMagnitudeAttr(-9.81)
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
print("parsed gravityMagnitude:", records[UsdPhysics.ObjectType.Scene][1][0].gravityMagnitude)
```

## Observed

```
parsed gravityMagnitude: -9.8100004196167
```

## Requested change

Please say whether the parser or the consumer applies the substitution, and what `inf` means.

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
