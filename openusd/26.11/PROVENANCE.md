# Provenance

Verbatim copies of files from OpenUSD (Apache-2.0 modified Apache; see `LICENSE`).
Do not edit them; to update, add a new version directory and regenerate `SHA256SUMS`.

- Upstream: <https://github.com/PixarAnimationStudios/OpenUSD>
- Upstream tag: `v26.11.1`, commit `96c1989167d2aaab5bd34627f32a321a6b79866b`
  (the four files are identical at tag `v26.11`)

| Path here | Upstream path |
| --- | --- |
| `schema.usda` | `pxr/usd/usdPhysics/schema.usda` |
| `overview.dox` | `pxr/usd/usdPhysics/overview.dox` |
| `parsingUtils.dox` | `pxr/usd/usdPhysics/parsingUtils.dox` |
| `LICENSE` | `LICENSE.txt` |

`L<n>` citations in `verif/lean` and `ISSUES.md` refer to these copies.
`openusd/26.05/` is the previous baseline, kept for history.

Changes in UsdPhysics text from 26.05: a disabled collider or rigid body has its `MassAPI`
ignored and contributes no mass; a disabled nested body does not split the subtree; plane
colliders are defined and limited to static or kinematic bodies.

```bash
cd openusd/26.11 && sha256sum -c SHA256SUMS
```
