# usdphysics-conformance

A Lean 4 model of the OpenUSD [UsdPhysics](https://openusd.org/release/api/usd_physics_page_front.html)
schema (mass properties, collision approximation, joints and limits, scene sentinels), plus a
registry of findings in three groups:

- **specification** gaps and inconsistencies (`PHYS-NNN`), each with a kernel-checked witness,
- **implementation** defects found in LightUSD while running the model against real assets (`IMPL-NNN`),
- **dataset** defects in the public NVIDIA [SimReady assets](https://huggingface.co/datasets/nvidia/simready-assets) (`DATA-NNN`).

Structure and conventions follow [materialx-conformance](https://github.com/lighttransport/materialx-conformance);
the broader USD model lives in [usdspec-conformance](https://github.com/lighttransport/usdspec-conformance)
(`UsdSpec/Domains/UsdPhysics.lean`, `PhysicsResolve.lean`).

Status and findings: [doc/STATUS.md](doc/STATUS.md), [verif/lean/ISSUES.md](verif/lean/ISSUES.md).

## LightUSD v1.1.0 RC

The suite tracks LightUSD v1.1.0 (RC) at
`999072528e1ac2314cd1e01fe4099d56547eeebe`. The audit records checked behavior
and the remaining corpus coverage. [RC audit](doc/STATUS.md#lightusd-v110-rc-audit)

## Layout

| Path | Contents |
| --- | --- |
| `openusd/26.11/` | Verbatim `schema.usda`, `overview.dox`, `parsingUtils.dox` (OpenUSD v26.11.1) with provenance and hashes; `26.05/` is the previous baseline |
| `verif/lean/PhysSpec/` | The model and proofs (`Ext`, `Mass`, `Collision`, `Joint`, `Scene`) |
| `verif/lean/ISSUES.md` | Findings registry |
| `scripts/` | Gates (issue tags, citations, axiom audit) and the SimReady validator |
| `tests/reference_replay.py` | Replays every PHYS row, and the reference side of IMPL-005 through IMPL-007, against stock OpenUSD (usd-core wheel) |
| `tests/lightusd_replay.py` | Checks IMPL-005 through IMPL-007 against LightUSD binaries from the candidate build |
| `tests/fixtures/` | Small repro stages for implementation rows |
| `issues/` | Draft upstream issue reports with repros |

## Quick start

```sh
cd verif/lean && lake build && cd ../..       # core Lean 4.35, no Mathlib
cmake -S . -B build $(scripts/setup-oracle.sh | tail -1)   # installs the usd-core wheel into build/
ctest --test-dir build --output-on-failure

# LightUSD replay (build lusdchecker and usd-mass-props in the candidate checkout):
cmake -S . -B build -DLIGHTUSD_BUILD_DIR=<LightUSD build>
ctest --test-dir build -R lightusd_replay --output-on-failure

# Optional dataset report (add the existing SimReady checkout):
cmake -S . -B build -DSIMREADY_ASSETS=<assets dir>
```

The LightUSD side of the work (corpus test `core_test_simready_physics`, `QueryPhysics`,
`lusdchecker --groups physics`) lives in the LightUSD repository.
