"""UsdPhysics: say what physics:principalAxes means without a non-zero diagonalInertia"""
from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdValidation

stage = Usd.Stage.CreateInMemory()
body = UsdGeom.Xform.Define(stage, "/B").GetPrim()
UsdPhysics.RigidBodyAPI.Apply(body)
mass = UsdPhysics.MassAPI.Apply(body)
print("fallback principalAxes:", mass.GetPrincipalAxesAttr().Get())
mass.CreatePrincipalAxesAttr(Gf.Quatf(1, 0, 0, 0))
print("diagonalInertia:", mass.GetDiagonalInertiaAttr().Get())

validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith("usdPhysicsValidators:")]
for error in UsdValidation.ValidationContext(validators).Validate(stage):
    print("validator:", str(error.GetIdentifier()).split(":", 1)[1], "-", error.GetMessage())
