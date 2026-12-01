/-!
# Collision approximation

SPEC: schema.usda L308-342
-/

namespace PhysSpec.Collision

/-- SPEC: schema.usda L324-325
CLAIM: "allowedTokens = ["none","convexDecomposition","convexHull"," (L324-325) -/
def approximationTokens : List String :=
  ["none", "convexDecomposition", "convexHull", "boundingSphere", "boundingCube", "meshSimplification"]

theorem six_tokens : approximationTokens.length = 6 := by decide

/-- Strict UsdPhysics: only the six allowed tokens. -/
def approximationValid (t : String) : Bool := approximationTokens.contains t

/-- Vendor extension: with `PhysxSDFMeshCollisionAPI` applied, PhysX also authors
`sdf`. The UsdPhysics text neither forbids nor lists it. -/
def approximationValidExt (physxSdfApplied : Bool) (t : String) : Bool :=
  approximationValid t || (physxSdfApplied && t == "sdf")

/-- SPEC-ISSUE: PHYS-006 — `allowedTokens` is closed, yet shipped PhysX content
authors `sdf`; a strict validator reports it as invalid.
SPEC: schema.usda L324-325 -/
theorem sdf_outside_allowed : approximationValid "sdf" = false := by decide

theorem sdf_accepted_with_extension : approximationValidExt true "sdf" = true := by decide
theorem sdf_rejected_without_extension : approximationValidExt false "sdf" = false := by decide

end PhysSpec.Collision
