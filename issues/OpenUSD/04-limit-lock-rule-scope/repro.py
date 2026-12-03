"""UsdPhysics: say whether the inverted-limit lock rule applies to revolute and prismatic joints"""
from pxr import Sdf, Usd, UsdPhysics

stage = Usd.Stage.CreateInMemory()
UsdPhysics.RigidBodyAPI.Apply(stage.DefinePrim("/B", "Xform"))
for name, low, high in (("inverted", 10, 5), ("equal", 5, 5)):
    joint = UsdPhysics.RevoluteJoint.Define(stage, "/" + name)
    joint.CreateBody0Rel().SetTargets(["/B"])
    joint.CreateAxisAttr("X")
    joint.CreateLowerLimitAttr(low)
    joint.CreateUpperLimitAttr(high)
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
for path, desc in zip(*records[UsdPhysics.ObjectType.RevoluteJoint]):
    print(path, "enabled:", desc.limit.enabled, "lower:", desc.limit.lower, "upper:", desc.limit.upper)
