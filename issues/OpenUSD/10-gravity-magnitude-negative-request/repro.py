"""Clarify that an authored negative gravityMagnitude is a request, not a value."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
UsdPhysics.Scene.Define(st, "/S").CreateGravityMagnitudeAttr(-9.81)
rec = UsdPhysics.LoadUsdPhysicsFromRange(st, [Sdf.Path.absoluteRootPath])
print("descriptor gravityMagnitude:", rec[UsdPhysics.ObjectType.Scene][1][0].gravityMagnitude)
