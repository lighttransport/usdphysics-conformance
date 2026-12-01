"""Specify joints whose body0/body1 target does not resolve."""
from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics
import math, warnings
warnings.simplefilter("ignore")
st = Usd.Stage.CreateInMemory()
d = UsdPhysics.RevoluteJoint.Define(st, "/J_dangling"); d.CreateBody0Rel().SetTargets(["/Nope"])
UsdPhysics.RevoluteJoint.Define(st, "/J_anchor")
rec = UsdPhysics.LoadUsdPhysicsFromRange(st, [Sdf.Path.absoluteRootPath])
for p, x in zip(*rec[UsdPhysics.ObjectType.RevoluteJoint]):
    print(p, "body0=%r rel0=%r" % (str(x.body0), str(x.rel0)))
