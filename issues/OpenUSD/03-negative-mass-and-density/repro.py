"""State whether negative physics:mass / physics:density are valid."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
m = UsdPhysics.MassAPI.Apply(st.DefinePrim("/P", "Xform"))
m.CreateMassAttr(-10)
print("mass:", m.GetMassAttr().Get())
