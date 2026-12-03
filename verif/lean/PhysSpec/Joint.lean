import PhysSpec.Ext

/-!
# Joints, bodies and limits

SPEC: schema.usda L491-513
-/

namespace PhysSpec.Joint
open PhysSpec

/-- One prim of the composed ancestor chain of a joint/collider target, leaf first. -/
structure ChainPrim where
  path : String
  enabledBody : Bool
  collision : Bool
deriving Repr, DecidableEq

/-- The reference parser's joint body: first enabled rigid body walking up from the
target, otherwise the highest collision prim, otherwise none (cf. the usdspec model
`UsdSpec.Domains.PhysicsResolve.jointBody`). -/
def jointBody : List ChainPrim → Option String
  | [] => none
  | p :: rest =>
    if p.enabledBody then some p.path
    else match jointBody rest with
      | some b => some b
      | none => if p.collision then some p.path else none

/-- What a `physics:body0/body1` relationship can hold after composition. -/
inductive Target where
  /-- No target authored: SPEC says a world anchor. -/
  | anchor
  /-- Target resolves to a composed prim with this ancestor chain. -/
  | prim (chain : List ChainPrim)
  /-- A target path is authored, but no prim exists there (or it is not an Xformable). -/
  | dangling (path : String)
deriving Repr

/-- SPEC: parsingUtils.dox L343-344
CLAIM: "Empty SdfPath means, the joint does have a world anchor" (L343-344)
Body path for one side; `none` is a world anchor. -/
def sideBody : Target → Option String
  | .anchor => none
  | .prim c => jointBody c
  | .dangling _ => none

/-- SPEC-ISSUE: PHYS-005 — an authored target that resolves to nothing yields the same
body (`none`) as an empty target, i.e. silently becomes a world anchor. The text
defines the anchor only for an *empty* path ("Relationship to any UsdGeomXformable").
SPEC: schema.usda L503 -/
theorem dangling_looks_like_anchor (p : String) :
    sideBody (.dangling p) = sideBody .anchor := rfl

/-- SPEC: parsingUtils.dox L343-344
CLAIM: "at least one dynamic body should be defined for body0 or body1." (L343-348)
`dynamic` marks a side that resolved to a rigid body. -/
def jointConstrains (b0 b1 : Option String) : Bool := b0.isSome || b1.isSome

theorem both_anchors_unconstrained : jointConstrains none none = false := by decide

/-- A joint with one dangling target and one anchor constrains nothing, even though
both relationships are authored. -/
theorem dangling_plus_anchor_unconstrained (p : String) :
    jointConstrains (sideBody (.dangling p)) (sideBody .anchor) = false := by
  simp [jointConstrains, sideBody]

/-- SPEC: schema.usda L781-786
CLAIM: "-inf means not limited in negative direction." (L782) -/
def lowFree : Ext → Bool
  | .negInf => true
  | _ => false

/-- SPEC: schema.usda L769-771
CLAIM: "if the low limit is higher than the high limit, motion along this axis is considered locked." (L769-771) -/
def locked (low high : Ext) : Bool := Ext.lt high low

theorem locked_when_inverted : locked (.fin 2) (.fin 1) = true := by decide
theorem free_not_locked : locked .negInf .posInf = false := by decide

/-- SPEC-ISSUE: PHYS-004 — the lock rule is stated on `PhysicsLimitAPI` only. The
revolute/prismatic joints document `lowerLimit`/`upperLimit` (L617, L656) without
saying what an inverted pair means, and `low = high` (a point) is not covered by
"higher than". SPEC: schema.usda L769-771 -/
theorem equal_limits_not_locked : locked (.fin 1) (.fin 1) = false := by decide

end PhysSpec.Joint
