import PhysSpec.Ext

/-!
# PhysicsScene gravity sentinels

SPEC: schema.usda L96-116
-/

namespace PhysSpec.Scene
open PhysSpec

/-- SPEC: schema.usda L99-101
CLAIM: "A zero vector is a request to use the negative" (L99-101) -/
def directionRequestsUpAxis (v : V3) : Bool := v == V3.zero

/-- SPEC: schema.usda L110-112
CLAIM: "A negative value is a request to use a value equivalent to earth" (L110-112)
The fallback `-inf` is negative, so an unauthored magnitude is such a request. -/
def magnitudeRequestsEarth : Ext → Bool
  | .negInf => true
  | .fin q => decide (q < 0)
  | .posInf => false

theorem fallback_requests_earth : magnitudeRequestsEarth .negInf = true := by decide
theorem fallback_direction_requests_up : directionRequestsUpAxis V3.zero = true := by decide

/-- SPEC-ISSUE: PHYS-010 — a negative *authored* magnitude (e.g. -9.81, a natural way to
write a downward gravity) is silently a request for earth gravity, discarding the
authored number; `inf` is neither negative nor a usable magnitude. -/
theorem negative_authored_is_discarded : magnitudeRequestsEarth (.fin (-981)) = true := by decide
theorem posInf_not_requested : magnitudeRequestsEarth .posInf = false := by decide

end PhysSpec.Scene
