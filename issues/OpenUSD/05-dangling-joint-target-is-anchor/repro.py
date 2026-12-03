"""UsdPhysics: specify joints whose body0/body1 target does not resolve"""
from pxr import Sdf, Usd, UsdPhysics, UsdValidation

stage = Usd.Stage.CreateInMemory()
UsdPhysics.RevoluteJoint.Define(stage, "/dangling").CreateBody0Rel().SetTargets(["/Nope"])
UsdPhysics.RevoluteJoint.Define(stage, "/anchor")
records = UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])
for path, desc in zip(*records[UsdPhysics.ObjectType.RevoluteJoint]):
    print(path, "valid=%s enabled=%s body0=%r rel0=%r" % (desc.isValid, desc.jointEnabled, str(desc.body0), str(desc.rel0)))

validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith("usdPhysicsValidators:")]
for error in UsdValidation.ValidationContext(validators).Validate(stage):
    print("validator:", str(error.GetIdentifier()).split(":", 1)[1], "-", error.GetMessage())
