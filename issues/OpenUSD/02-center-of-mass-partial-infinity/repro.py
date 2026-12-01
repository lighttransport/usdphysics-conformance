"""Define physics:centerOfMass sentinel and partly infinite values."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
m = UsdPhysics.MassAPI.Apply(st.DefinePrim("/P", "Xform"))
print("fallback:", m.GetCenterOfMassAttr().Get())
m.CreateCenterOfMassAttr(Gf.Vec3f(0, -math.inf, 1))
print("authored:", m.GetCenterOfMassAttr().Get())
