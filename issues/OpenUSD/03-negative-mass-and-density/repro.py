"""UsdPhysics: state in the schema docs that mass and density must not be negative"""
from pxr import Usd, UsdGeom, UsdPhysics, UsdValidation

stage = Usd.Stage.CreateInMemory()
body = UsdGeom.Xform.Define(stage, "/B").GetPrim()
UsdPhysics.RigidBodyAPI.Apply(body)
mass = UsdPhysics.MassAPI.Apply(body)
mass.CreateMassAttr(-10)
print("mass:", mass.GetMassAttr().Get())

validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith("usdPhysicsValidators:")]
for error in UsdValidation.ValidationContext(validators).Validate(stage):
    print("validator:", str(error.GetIdentifier()).split(":", 1)[1], "-", error.GetMessage())
