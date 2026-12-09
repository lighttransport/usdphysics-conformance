# Status

OpenUSD baseline is v26.11.1 text (`openusd/26.11/`), with replays against the `usd-core` 26.11 wheel.
The historical SimReady corpus run was last checked on 2026-12-04.

Model: `verif/lean/PhysSpec` — 5 modules, 32 theorems, all closed by kernel `decide`/`simp`
(no `sorry`, no `native_decide`, axioms limited to the Lean core set).

| Area | Formalized | Not yet |
| --- | --- | --- |
| Mass | mass/density precedence, parent-mass / child-density chains, enabled colliders and bodies, sentinel states of `centerOfMass`, `diagonalInertia`, `principalAxes` | density × volume per collider, inertia composition (`massProperties.h`) |
| Collision | `approximation` token set and the PhysX `sdf` extension, plane colliders on static/kinematic bodies only | collision groups, filtered pairs |
| Joint | body resolution, anchor vs dangling target, constraint predicate, limit lock rule | joint frames, drives, articulation roots |
| Scene | gravity sentinels | gravity direction normalization with `upAxis` (see usdspec-conformance `PhysicsResolve.lean`) |

Findings: 7 specification (`PHYS-001..006, 010`), 7 implementation (7 fixes verified on the RC fixtures), 3 dataset.

- `tests/reference_replay.py` replays all seven specification rows and the reference side of
  IMPL-005 through IMPL-007 against the stock wheel (`scripts/setup-oracle.sh`; ctest `reference_replay`).
- The 26.11 text changes touch none of the seven specification rows.
- Dataset rows re-checked with `scripts/simready_validate.py` on the 576-scene subset of revision
  `99bb6c7c1247`: PhysX 569 clean roots, MuJoCo 565, Newton 565, with the same assets as before.

LightUSD `core_test_simready_physics` on the same subset: 2559 checks pass, 0 fail (573 physics
payloads, 258 runnables and 576 composed roots under each of the three variant selections).

## LightUSD v1.1.0 RC audit

This suite tracks LightUSD v1.1.0 (RC) at commit
`999072528e1ac2314cd1e01fe4099d56547eeebe`, after the integration merge.
[LightUSD RC source](https://github.com/lighttransport/LightUSD/tree/999072528e1ac2314cd1e01fe4099d56547eeebe)

All eight conformance checks passed on 2026-12-09 using the stock OpenUSD
wheel and the integration build of `lusdchecker` and `usd-mass-props`.
The native sources used by those tools are identical at the pinned RC commit.
The pin is a source commit because the RC is untagged.

| Check | Result |
| --- | --- |
| Lean build, axiom audit, issue tags, citations, source hashes | 6 passed |
| Reference replay | Passed with stock `usd-core==26.11` under Python 3.11 |
| Existing LightUSD regressions | IMPL-001/002 physics query and IMPL-004 weaker-reference graft passed. For IMPL-003, the checker accepted `sdf` with the PhysX extension and rejected it without the extension. |
| LightUSD replay | Passed IMPL-005 through IMPL-007 with the candidate's native tools |
| Stock joint parity | 3 fixtures passed, including the instance proxy, with 0 failures and 0 skips |
| Instancing parity | Mass properties and MJCF agreed for both instances |
| Pages demo smoke tests | SimReady and MuJoCo Menagerie passed on the built site using local fixtures |
| Menagerie MJCF/USD/MJCF closure | 69 of 69 models passed with the local pinned checkout |
| WASM browser feature contract | WASM32 and WASM64 passed in the browser and module Worker |
| SimReady corpus | Unverified. The pinned 576-scene subset was unavailable. The historical counts above come from a separate run. |

The LightUSD replay accepted the joint targeting an instance proxy in both layer
and composed validation. It also reproduced the stock 1,000 kg and 2,000 kg
masses, excluded the disabled nested body, rejected a dynamic plane, and
accepted static and kinematic planes.

Configure CTest with the stock oracle flags from `scripts/setup-oracle.sh` and
`-DLIGHTUSD_BUILD_DIR=<candidate build>`, then run
`ctest --test-dir build --output-on-failure`. The candidate build must contain
`usd-mass-props` and `lusdchecker`.
