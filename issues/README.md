# Issue drafts

Local drafts for upstream OpenUSD, each with a minimal `repro.py` (run against the official
`usd-core` wheel, see `scripts/setup-oracle.sh`). They mirror the `PHYS-NNN` rows of
`verif/lean/ISSUES.md`. **No review or edit here authorizes an upstream post**: a second agent
or person re-runs each repro from scratch and checks live upstream status before anything is filed.

| Dir | Target | Items |
|---|---|---|
| `OpenUSD/` | https://github.com/PixarAnimationStudios/OpenUSD/issues | [`01` (physics:principalAxes when diagonalInertia is zero...)](OpenUSD/01-principal-axes-without-inertia/ISSUE.md), [`02` (physics:centerOfMass sentinel and partly infinite ...)](OpenUSD/02-center-of-mass-partial-infinity/ISSUE.md), [`03` (whether negative physics:mass / physics:density ar...)](OpenUSD/03-negative-mass-and-density/ISSUE.md), [`04` (the inverted-limit lock rule to revolute/prismatic...)](OpenUSD/04-limit-lock-rule-scope/ISSUE.md), [`05` (joints whose body0/body1 target does not resolve...)](OpenUSD/05-dangling-joint-target-is-anchor/ISSUE.md), [`06` (or forbid vendor tokens in physics:approximation...)](OpenUSD/06-approximation-vendor-tokens/ISSUE.md), [`10` (that an authored negative gravityMagnitude is a re...)](OpenUSD/10-gravity-magnitude-negative-request/ISSUE.md). `PHYS-010` overlaps the local draft `15` in usdspec-conformance. |
