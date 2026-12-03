/-!
# Collision approximation

SPEC: schema.usda L319-353
-/

namespace PhysSpec.Collision

/-- SPEC: schema.usda L335-336
CLAIM: "allowedTokens = ["none","convexDecomposition","convexHull"," (L335-336) -/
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
SPEC: schema.usda L335-336 -/
theorem sdf_outside_allowed : approximationValid "sdf" = false := by decide

theorem sdf_accepted_with_extension : approximationValidExt true "sdf" = true := by decide
theorem sdf_rejected_without_extension : approximationValidExt false "sdf" = false := by decide

/-- SPEC: schema.usda L292-294
CLAIM: "A plane collider attached to a simulated (non-kinematic) rigid" (L293)
`body` is `none` for a static collider, else `(rigidBodyEnabled, kinematicEnabled)`
of the owning body. -/
def planeSupported : Option (Bool × Bool) → Bool
  | none => true
  | some (enabled, kinematic) => !enabled || kinematic

theorem plane_static_supported : planeSupported none = true := by decide
theorem plane_kinematic_supported : planeSupported (some (true, true)) = true := by decide
theorem plane_dynamic_unsupported : planeSupported (some (true, false)) = false := by decide

end PhysSpec.Collision
