import PhysSpec.Ext

/-!
# PhysicsMassAPI

SPEC: schema.usda L197-278
-/

namespace PhysSpec.Mass
open PhysSpec

/-- The authored (or fallback) `PhysicsMassAPI` attributes of one prim.
Schema fallbacks: mass 0, density 0, centerOfMass (-inf,-inf,-inf),
diagonalInertia (0,0,0), principalAxes (0,0,0,0). -/
structure Props where
  mass : Int := 0
  density : Int := 0
  centerOfMass : V3 := ⟨.negInf, .negInf, .negInf⟩
  diagonalInertia : V3 := V3.zero
  /-- quatf as (w,x,y,z). -/
  principalAxes : Int × Int × Int × Int := (0, 0, 0, 0)
deriving DecidableEq, Repr

/-- SPEC: schema.usda L229
CLAIM: "Note if mass is 0.0 it is ignored." (L229) -/
def massAuthored (p : Props) : Bool := p.mass != 0

/-- SPEC: schema.usda L248-250
CLAIM: "Note if density is 0.0 it is ignored." (L248-250) -/
def densityAuthored (p : Props) : Bool := p.density != 0

/-- SPEC: schema.usda L243-245
CLAIM: "mass has precedence over density." (L243-245)
`volume` is implementation defined (L240-242). -/
def effectiveMass (p : Props) (volume : Int) : Int :=
  if massAuthored p then p.mass else p.density * volume

theorem mass_precedes_density (p : Props) (v : Int) (h : p.mass ≠ 0) :
    effectiveMass p v = p.mass := by
  simp [effectiveMass, massAuthored, h]

theorem zero_mass_defers_to_density (p : Props) (v : Int) (h : p.mass = 0) :
    effectiveMass p v = p.density * v := by
  simp [effectiveMass, massAuthored, h]

/-- SPEC: schema.usda L223-224
CLAIM: "the precedence rule is 'parent mass overrides the" (L223-225)
Chain listed root first; the first non-zero mass wins. -/
def chainMass : List Int → Int
  | [] => 0
  | m :: rest => if m != 0 then m else chainMass rest

/-- SPEC: schema.usda L245-246
CLAIM: "child's prim's density overrides parent prim's density" (L245-246)
Chain listed root first; the deepest non-zero density wins; the material density
(weakest, L247-248) is the fallback. -/
def chainDensity (materialDensity : Int) (chain : List Int) : Int :=
  match chain.reverse.find? (· != 0) with
  | some d => d
  | none => materialDensity

theorem parent_mass_wins : chainMass [10, 20] = 10 := by decide
theorem child_density_wins : chainDensity 5 [1, 2] = 2 := by decide
theorem material_density_weakest : chainDensity 5 [0, 0] = 5 := by decide
theorem zero_density_skipped : chainDensity 5 [3, 0] = 3 := by decide

/-- SPEC-ISSUE: PHYS-003 — "if non-zero" admits negative mass; nothing excludes it.
SPEC: schema.usda L229 -/
theorem negative_mass_is_used :
    effectiveMass { mass := -10 } 1 = -10 := by decide

/-- SPEC: schema.usda L265-267
CLAIM: "Note if diagonalInertial is (0.0, 0.0, 0.0) it is" (L266-267) -/
def inertiaAuthored (p : Props) : Bool := p.diagonalInertia != V3.zero

/-- A principal-axes quaternion that differs from the schema fallback (0,0,0,0). -/
def axesAuthored (p : Props) : Bool := p.principalAxes != ((0 : Int), (0 : Int), (0 : Int), (0 : Int))

def quatNormSq : Int × Int × Int × Int → Int
  | (w, x, y, z) => w * w + x * x + y * y + z * z

/-- SPEC-ISSUE: PHYS-001 — the fallback of `physics:principalAxes` is not a unit
quaternion, and the text defines no meaning for authored axes when the diagonal
inertia is zero (the inertia is "ignored", L266-267, so the axes orient nothing).
SPEC: schema.usda L270-277 -/
theorem principalAxes_fallback_not_unit : quatNormSq ({} : Props).principalAxes ≠ 1 := by decide

/-- Strict reading: axes matter only together with a non-zero diagonal inertia. -/
def axesUsedStrict (p : Props) : Bool := inertiaAuthored p && axesAuthored p

/-- Authored axes with no inertia: the case the 576-asset SimReady corpus produces
(5 assets, MuJoCo and Newton variants). Under the strict reading the axes are inert. -/
theorem axes_without_inertia_inert :
    axesUsedStrict { principalAxes := (1, 0, 0, 0) } = false := by decide

/-- SPEC-ISSUE: PHYS-002 — the fallback `(-inf,-inf,-inf)` is a sentinel for "not
authored", but the text only says "Center of mass in the prim's local space"; a vector
that is infinite in some components only has no stated meaning.
SPEC: schema.usda L252-257 -/
inductive ComState where
  | unset
  | value (v : V3)
  | mixed (v : V3)
deriving DecidableEq, Repr

def comState (v : V3) : ComState :=
  if V3.all (· == .negInf) v then .unset
  else if V3.all Ext.isFinite v then .value v
  else .mixed v

theorem com_fallback_unset : comState ⟨.negInf, .negInf, .negInf⟩ = .unset := by decide
theorem com_partial_witness :
    comState ⟨.fin 0, .negInf, .fin 1⟩ = .mixed ⟨.fin 0, .negInf, .fin 1⟩ := by decide

/-!
## Enabled prims (OpenUSD 26.11)
-/

/-- One collider below a rigid body: its `physics:collisionEnabled` and the mass it implies. -/
structure Collider where
  enabled : Bool := true
  mass : Int

/-- SPEC: overview.dox L323-325
CLAIM: "Only enabled colliders count toward that total." (L323-325) -/
def implicitMass (cs : List Collider) : Int :=
  cs.foldl (fun total c => if c.enabled then total + c.mass else total) 0

/-- A disabled collider adds nothing, whatever mass it carries. -/
theorem disabled_collider_excluded :
    implicitMass [{ mass := 1000 }, { enabled := false, mass := 500 }] = 1000 := by decide

/-- SPEC: schema.usda L203-212
CLAIM: "physics:rigidBodyEnabled is false is not simulated, and its MassAPI is" (L206-208)
The MassAPI of one prim takes effect only while that prim is enabled. -/
def effectiveProps (primEnabled : Bool) (p : Props) : Props := if primEnabled then p else {}

theorem disabled_prim_mass_ignored :
    massAuthored (effectiveProps false { mass := 500 }) = false := by decide

/-- SPEC: overview.dox L231-234
CLAIM: "A nested rigid body whose physics:rigidBodyEnabled is false takes no part in" (L231-232)
Owner of a collider, given the `rigidBodyEnabled` flags of its rigid-body ancestors
listed nearest first: the index of the first enabled one. -/
def owningBody (ancestorsEnabled : List Bool) : Option Nat := ancestorsEnabled.findIdx? id

/-- A disabled nested body owns nothing: its colliders go to the enabled body above. -/
theorem disabled_nested_body_skipped : owningBody [false, true] = some 1 := by decide
theorem enabled_nested_body_owns : owningBody [true, true] = some 0 := by decide

end PhysSpec.Mass
