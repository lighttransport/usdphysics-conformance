# Status

Baseline: OpenUSD v26.11.1 text (`openusd/26.11/`), replayed against the `usd-core` 26.11 wheel.
Last full re-check: 2026-12-04.

Model: `verif/lean/PhysSpec` — 5 modules, 32 theorems, all closed by kernel `decide`/`simp`
(no `sorry`, no `native_decide`, axioms limited to the Lean core set).

| Area | Formalized | Not yet |
| --- | --- | --- |
| Mass | mass/density precedence, parent-mass / child-density chains, enabled colliders and bodies, sentinel states of `centerOfMass`, `diagonalInertia`, `principalAxes` | density × volume per collider, inertia composition (`massProperties.h`) |
| Collision | `approximation` token set and the PhysX `sdf` extension, plane colliders on static/kinematic bodies only | collision groups, filtered pairs |
| Joint | body resolution, anchor vs dangling target, constraint predicate, limit lock rule | joint frames, drives, articulation roots |
| Scene | gravity sentinels | gravity direction normalization with `upAxis` (see usdspec-conformance `PhysicsResolve.lean`) |

Findings: 7 specification (`PHYS-001..006, 010`), 7 implementation (4 fixed, 3 open), 3 dataset.

- `tests/reference_replay.py` replays all seven specification rows and the reference side of
  IMPL-006/007 against the stock wheel (`scripts/setup-oracle.sh`; ctest `reference_replay`).
- The 26.11 text changes touch none of the seven specification rows.
- Open in LightUSD: IMPL-005 (instance policy), IMPL-006 (mass properties ignore the enable
  flags), IMPL-007 (no dynamic-plane diagnostic).
- Dataset rows re-checked with `scripts/simready_validate.py` on the 576-scene subset of revision
  `99bb6c7c1247`: PhysX 569 clean roots, MuJoCo 565, Newton 565, with the same assets as before.

LightUSD `core_test_simready_physics` on the same subset: 2559 checks pass, 0 fail (573 physics
payloads, 258 runnables and 576 composed roots under each of the three variant selections).
