"""Clarify physics:principalAxes when diagonalInertia is zero."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
p = st.DefinePrim("/P", "Xform")
UsdPhysics.RigidBodyAPI.Apply(p)
m = UsdPhysics.MassAPI.Apply(p)
print("fallback principalAxes:", m.GetPrincipalAxesAttr().Get())
m.CreatePrincipalAxesAttr(Gf.Quatf(1, 0, 0, 0))
print("authored axes:", m.GetPrincipalAxesAttr().Get(), "diagonalInertia:", m.GetDiagonalInertiaAttr().Get())
