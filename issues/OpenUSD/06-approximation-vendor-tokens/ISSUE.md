<!-- Local draft, not filed. PHYS-006 in verif/lean/ISSUES.md. -->
# UsdPhysics: say whether vendor schemas may extend physics:approximation tokens

`physics:approximation` lists six `allowedTokens` ([`schema.usda` L335-336](https://github.com/PixarAnimationStudios/OpenUSD/blob/v26.11.1/pxr/usd/usdPhysics/schema.usda#L335-L336)). PhysX content authors `sdf` together with `PhysxSDFMeshCollisionAPI`. The attribute accepts it and the parser reports it unchanged, but a consumer that checks `allowedTokens` rejects the asset.

## Steps to reproduce

```python
from pxr import Sdf, Usd, UsdGeom, UsdPhysics

stage = Usd.Stage.CreateInMemory()
prim = UsdGeom.Mesh.Define(stage, "/M").GetPrim()
UsdPhysics.CollisionAPI.Apply(prim)
approximation = UsdPhysics.MeshCollisionAPI.Apply(prim).CreateApproximationAttr("sdf")
print("allowedTokens:", approximation.GetMetadata("allowedTokens"))
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
print("parsed:", [d.approximation for d in records[UsdPhysics.ObjectType.MeshShape][1]])
```

## Observed

```
allowedTokens: [none, convexDecomposition, convexHull, boundingSphere, boundingCube, meshSimplification]
parsed: ['sdf']
```

## Requested change

Please say whether vendor schemas may add tokens, and how a consumer should treat a token it does not know.

## Environment

`usd-core` 26.11 wheel; text references are to tag `v26.11.1`.
