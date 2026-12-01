"""Allow or forbid vendor tokens in physics:approximation."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
m = UsdGeom.Mesh.Define(st, "/M")
UsdPhysics.CollisionAPI.Apply(m.GetPrim())
a = UsdPhysics.MeshCollisionAPI.Apply(m.GetPrim()); a.CreateApproximationAttr("sdf")
print("allowedTokens:", a.GetApproximationAttr().GetMetadata("allowedTokens"))
rec = UsdPhysics.LoadUsdPhysicsFromRange(st, [Sdf.Path.absoluteRootPath])
print("parser approximation:", [d.approximation for d in rec[UsdPhysics.ObjectType.MeshShape][1]])
