"""UsdPhysics: say who applies the "negative gravityMagnitude means earth gravity" substitution"""
from pxr import Sdf, Usd, UsdPhysics

stage = Usd.Stage.CreateInMemory()
UsdPhysics.Scene.Define(stage, "/S").CreateGravityMagnitudeAttr(-9.81)
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
print("parsed gravityMagnitude:", records[UsdPhysics.ObjectType.Scene][1][0].gravityMagnitude)
