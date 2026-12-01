/-!
# Extended integers

UsdPhysics uses `-inf` / `inf` as sentinels (schema fallbacks of
`physics:centerOfMass`, `physics:gravityMagnitude`, `physics:low`, `physics:high`).
`Ext` is the model's number type: integers (the model is scale-free: only order and equality matter) plus the two infinities. `Float` is
never used, so every statement is decidable by the kernel.
-/

namespace PhysSpec

inductive Ext where
  | negInf
  | fin (q : Int)
  | posInf
deriving DecidableEq, Repr

namespace Ext

def isFinite : Ext → Bool
  | fin _ => true
  | _ => false

/-- Total order `-inf < fin q < inf`. -/
def le : Ext → Ext → Bool
  | negInf, _ => true
  | _, posInf => true
  | fin a, fin b => decide (a ≤ b)
  | _, _ => false

def lt (a b : Ext) : Bool := le a b && !le b a

end Ext

/-- A 3-vector over `Ext` (point3f / float3 attributes). -/
structure V3 where
  x : Ext
  y : Ext
  z : Ext
deriving DecidableEq, Repr

namespace V3
def all (p : Ext → Bool) (v : V3) : Bool := p v.x && p v.y && p v.z
def any (p : Ext → Bool) (v : V3) : Bool := p v.x || p v.y || p v.z
def ofInt (a b c : Int) : V3 := ⟨.fin a, .fin b, .fin c⟩
def zero : V3 := ofInt 0 0 0
end V3

end PhysSpec
