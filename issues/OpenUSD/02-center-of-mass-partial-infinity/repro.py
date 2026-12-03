"""UsdPhysics: document the physics:centerOfMass sentinel and partly infinite values"""
from pxr import Gf, Usd, UsdPhysics

stage = Usd.Stage.CreateInMemory()
import math

mass = UsdPhysics.MassAPI.Apply(stage.DefinePrim("/P", "Xform"))
print("fallback:", mass.GetCenterOfMassAttr().Get())
mass.CreateCenterOfMassAttr(Gf.Vec3f(0, -math.inf, 1))
print("authored:", mass.GetCenterOfMassAttr().Get())
