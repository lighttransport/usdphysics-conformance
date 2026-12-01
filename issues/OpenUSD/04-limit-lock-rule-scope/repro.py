"""Apply the inverted-limit lock rule to revolute/prismatic joints too."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
b = st.DefinePrim("/B", "Xform"); UsdPhysics.RigidBodyAPI.Apply(b)
for name, lo, hi in (("inv", 10, 5), ("eq", 5, 5)):
    j = UsdPhysics.RevoluteJoint.Define(st, "/J_" + name)
    j.CreateBody0Rel().SetTargets(["/B"]); j.CreateAxisAttr("X")
    j.CreateLowerLimitAttr(lo); j.CreateUpperLimitAttr(hi)
rec = UsdPhysics.LoadUsdPhysicsFromRange(st, [Sdf.Path.absoluteRootPath])
for p, d in zip(*rec[UsdPhysics.ObjectType.RevoluteJoint]):
    print(p, d.limit.enabled, d.limit.lower, d.limit.upper)
