# AGENTS.md

This repository holds a Lean 4 model of the OpenUSD UsdPhysics schema, a registry of
specification, implementation (LightUSD) and dataset (SimReady) findings, and the gates that
keep them honest. It follows `materialx-conformance`; see `README.md` for setup.

## Conventions

- Every normative definition in `verif/lean/PhysSpec` is a computable `def`; proofs are separate
  theorems. The first docstring line cites the vendored source:
  `SPEC: schema.usda L222`. A declaration that formalizes a literal sentence adds
  `CLAIM: "<quote>" (L222)`; the quote is machine-checked against the cited lines.
- A spec gap or inconsistency is tagged `SPEC-ISSUE: PHYS-NNN` at a witness theorem and gets a
  row in `verif/lean/ISSUES.md`. Implementation findings are `IMPL-NNN`, dataset findings
  `DATA-NNN` (no Lean tag).
- Core Lean only (no Mathlib). Model numbers are integers (`Ext` adds ±inf); only order and
  equality matter. Kernel `decide` must close every witness: no `sorry`, no project axioms, no
  `native_decide` (`scripts/audit-axioms.sh` enforces it).
- Files under `openusd/` are verbatim upstream copies. Never edit them.
- Dataset assets are read-only inputs and are never copied into this repo.

## Git

Commit locally; ask the user before every push.
