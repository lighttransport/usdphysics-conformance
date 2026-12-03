"""UsdPhysics: say whether vendor schemas may extend physics:approximation tokens"""
from pxr import Sdf, Usd, UsdGeom, UsdPhysics

stage = Usd.Stage.CreateInMemory()
prim = UsdGeom.Mesh.Define(stage, "/M").GetPrim()
UsdPhysics.CollisionAPI.Apply(prim)
approximation = UsdPhysics.MeshCollisionAPI.Apply(prim).CreateApproximationAttr("sdf")
print("allowedTokens:", approximation.GetMetadata("allowedTokens"))
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
print("parsed:", [d.approximation for d in records[UsdPhysics.ObjectType.MeshShape][1]])
