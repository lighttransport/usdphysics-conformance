# Issue drafts

Local drafts for <https://github.com/PixarAnimationStudios/OpenUSD/issues>, mirroring the
`PHYS-NNN` rows of `verif/lean/ISSUES.md`. Each `ISSUE.md` is self-contained (spec quote, inline
repro, observed output) and `repro.py` is the same code as a file; run it with the official
`usd-core` wheel (`scripts/setup-oracle.sh`).

**No review or edit here authorizes an upstream post.** Before filing, a second agent or person
re-runs the repro from scratch and checks the live upstream tracker.

| Draft | Request |
|---|---|
| [`01`](OpenUSD/01-principal-axes-without-inertia/ISSUE.md) | say what physics:principalAxes means without a non-zero diagonalInertia |
| [`02`](OpenUSD/02-center-of-mass-partial-infinity/ISSUE.md) | document the physics:centerOfMass sentinel and partly infinite values |
| [`03`](OpenUSD/03-negative-mass-and-density/ISSUE.md) | state in the schema docs that mass and density must not be negative |
| [`04`](OpenUSD/04-limit-lock-rule-scope/ISSUE.md) | say whether the inverted-limit lock rule applies to revolute and prismatic joints |
| [`05`](OpenUSD/05-dangling-joint-target-is-anchor/ISSUE.md) | specify joints whose body0/body1 target does not resolve |
| [`06`](OpenUSD/06-approximation-vendor-tokens/ISSUE.md) | say whether vendor schemas may extend physics:approximation tokens |
| [`10`](OpenUSD/10-gravity-magnitude-negative-request/ISSUE.md) | say who applies the "negative gravityMagnitude means earth gravity" substitution |

## Upstream status

Searched on 2026-12-04: no open or closed issue found that duplicates a draft (keyword search,
so not proof of absence). Closest: [#4310](https://github.com/PixarAnimationStudios/OpenUSD/issues/4310)
(one-sided joint limits dropped), adjacent to draft 04 and referenced there. Draft 10 overlaps
local draft 15 of usdspec-conformance: file only one of the two.
