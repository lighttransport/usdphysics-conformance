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

## Git push policy (mandatory pre-push audit)

Commit locally. Pushing publishes history permanently, so before **any** `git push` (regular,
force or `--force-with-lease`) complete every step. Skipping one is a defect.

1. **Run the audit** over the exact range that would leave the machine:

   ```bash
   scripts/prepush-audit.sh            # default range: @{upstream}..HEAD
   scripts/prepush-audit.sh BASE..HEAD # explicit range
   ```

   It exits non-zero on any failure and never pushes. It covers:

   - **Check 1, credentials:** credential-shaped strings in the diff, secret-like tracked files,
     `gitleaks` (config `.gitleaks.toml` allowlists the verbatim `openusd/` sources) and
     `trufflehog` (tracked-file scan: the repo uses SHA-256 object names, which trufflehog's git
     backend cannot open). A missing scanner is reported as `skip`, not as clean.
   - **Check 1b, personal paths and private names:** `/home/<user>`, `/Users/<user>`,
     `C:\Users\` or machine mount paths in commit messages or tracked files must be absent.
     The script also lists asset-like filenames (`*.usd*`, images, meshes): **eyeball every one**.
     Generic names and public sample names are fine; private or customer asset names must be
     replaced with generic wording. The SimReady asset names in `verif/lean/ISSUES.md`
     (`DATA-NNN`) are the one deliberate exception: the dataset is public
     (<https://huggingface.co/datasets/nvidia/simready-assets>) and the registry carries its
     provenance.
   - **Check 2, build artifacts:** `build/`, `.lake/`, object files, wheels, CMake state,
     `__pycache__` must not be tracked.
   - **Check 3, binary and asset data:** no `.usdc/.usdz`, meshes, EXR/HDR/TIFF, PDFs, AI tool
     scratch directories, or tracked file over 256 KB. `.usd/.usda` files are allowed only under
     `openusd/` (verbatim spec sources), `issues/` and `tests/` as small reviewed fixtures.
     Dataset assets are never copied into this repo.
   - **Repo gates:** issue-tag bijection, spec citations, vendored-source hashes. Run the full
     `ctest --test-dir build` as well.

2. **If a check fails:**
   - credential: stop, tell the user, treat it as compromised (rotate first, scrub history
     second) even if the commit is local;
   - artifact or binary: drop it from history (`git filter-repo --invert-paths --path <p>`, or
     amend a single recent commit), fix `.gitignore`, then re-run the whole audit (hashes change);
   - private name or path in a commit message: rewrite the message, then re-run the audit.

3. **Ask the user (always, no exceptions).** After the audit passes, stop and ask before pushing,
   even if a push was approved earlier. Authorization is single-shot. The request must state the
   branch and remote, fast-forward vs force (name any orphaned commits), the commit count with
   one line each, the audit results, and the last ctest result. Prefer `--force-with-lease` to
   `--force` when a force-push is agreed.

4. **After a force-push**, record the previous remote tip in the conversation so it can be
   recovered. Do not delete branches the user did not ask to delete.
