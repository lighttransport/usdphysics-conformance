# Status

Model: `verif/lean/PhysSpec` — 5 modules, 25 theorems, all closed by kernel `decide`/`simp`
(no `sorry`, no `native_decide`, axioms limited to the Lean core set).

| Area | Formalized | Not yet |
| --- | --- | --- |
| Mass | mass/density precedence, parent-mass / child-density chains, sentinel states of `centerOfMass`, `diagonalInertia`, `principalAxes` | density × volume per collider, inertia composition (`massProperties.h`) |
| Collision | `approximation` token set and the PhysX `sdf` extension | `collisionEnabled` ownership rules, collision groups, filtered pairs |
| Joint | body resolution, anchor vs dangling target, constraint predicate, limit lock rule | joint frames, drives, articulation roots |
| Scene | gravity sentinels | gravity direction normalization with `upAxis` (see usdspec-conformance `PhysicsResolve.lean`) |

Findings: 7 specification (`PHYS-001..006, 010`, all confirmed against OpenUSD 26.11), 5 implementation (4 fixed), 3 dataset.
`tests/reference_replay.py` replays all seven spec rows against the stock OpenUSD 26.11 wheel (`scripts/setup-oracle.sh`; ctest `reference_replay`). Dataset rows are confirmed against the SimReady corpus (`scripts/simready_validate.py`, LightUSD `core_test_simready_physics`).

Corpus result behind the DATA/IMPL rows (LightUSD, 576 SimReady roots, PhysX/MuJoCo/Newton):
`lusdchecker --variants` agrees with the PCP engine; PhysX 569 clean roots, MuJoCo 565,
Newton 565; 2559 value comparisons, 0 failures in `core_test_simready_physics`.
