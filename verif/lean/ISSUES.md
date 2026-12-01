# Findings registry

Three tables. Specification rows (`PHYS-NNN`) are tagged `SPEC-ISSUE: PHYS-NNN` at the Lean
declaration that models them (`scripts/check-lean-issues.sh` enforces the bijection) and cite
the vendored OpenUSD sources by document and line (`scripts/check-lean-spec-citations.py`
checks that quoted text sits at the cited lines). Implementation (`IMPL-NNN`) and dataset
(`DATA-NNN`) rows are evidence-backed observations that have no Lean declaration.

`spec` names a file under `openusd/26.05/`: `schema` = `schema.usda`,
`parsingUtils` = `parsingUtils.dox`, `overview` = `overview.dox`
(OpenUSD `v26.05-17-g2359187dc`; see `openusd/26.05/PROVENANCE.md`).

Status: `confirmed` (reproduced against stock OpenUSD 26.11 by `tests/reference_replay.py`, or against a real asset),
`derived` (follows from the model or the shipped sources), `note` (underspecification with no
observable divergence yet), `fixed` (implementation bug, fixed in LightUSD).

Kinds: `spec-gap` (the text does not determine the behaviour), `spec-inconsistency`,
`impl-bug`, `dataset-gap`.

## Specification

| id | decl | spec | claim / defect | kind | status |
| --- | --- | --- | --- | --- | --- |
| PHYS-001 | `principalAxes_fallback_not_unit`, `axes_without_inertia_inert` | schema L258-270 | "Note if diagonalInertial is (0.0, 0.0, 0.0) it is ignored." The fallback of `physics:principalAxes` is `(0,0,0,0)`, which is not a unit quaternion, and no text says what authored principal axes mean when the diagonal inertia is zero. Five SimReady assets author `principalAxes` without `diagonalInertia` in their MuJoCo and Newton payloads. The model reads the axes as inert in that case. The OpenUSD schema API accepts the combination, but the reference validator `usdPhysicsValidators:RigidBodyChecker` reports it as an error (message: principalAxes and diagonalInertia must both be authored or neither authored), so the rule exists only in code, not in the schema text. | spec-gap | confirmed |
| PHYS-002 | `comState`, `com_partial_witness` | schema L245-250 | The fallback of `physics:centerOfMass` is `(-inf, -inf, -inf)`, an unstated sentinel for the unauthored case; the attribute doc only says "Center of mass in the prim's local space." A vector infinite in some components has no stated meaning. One SimReady asset (`cart_medical_utility_a01`) authors such a vector. | spec-gap | confirmed |
| PHYS-003 | `negative_mass_is_used` | schema L216-222 | "If non-zero, directly specifies the mass": a negative mass is non-zero and therefore authoritative per the text, yet the reference validator (`RigidBodyChecker.MassInvalidValues`) rejects it, so the non-negativity rule exists only in code; the text itself computes a child mass of -10 as an undesirable example (L218-221) but never forbids authoring it. Likewise negative density. | spec-gap | confirmed |
| PHYS-004 | `locked`, `equal_limits_not_locked` | schema L758-760 | "if the low limit is higher than the high limit, motion along this axis is considered locked." The rule is stated on `PhysicsLimitAPI` only; `lowerLimit`/`upperLimit` of the revolute and prismatic joints (L606, L645) say nothing about an inverted pair, and `low == high` is not "higher than". | spec-gap | confirmed |
| PHYS-005 | `dangling_looks_like_anchor`, `dangling_plus_anchor_unconstrained` | parsingUtils L343-348; schema L492 | "Empty SdfPath means, the joint does have a world anchor": the anchor is defined for an empty path, while `body0`/`body1` are "Relationship to any UsdGeomXformable" (schema L492). A target authored at a prim that does not exist or is not an Xformable is not addressed; the stock parser reports the same empty `body0` for a dangling target as for no target at all (the authored path survives only in `rel0`), so the joint silently becomes a world anchor; only the reference validator (`PhysicsJointChecker.JointInvalidPrimRel`, `JointNoEnabledRigidBody`) catches it, and the text does not say so. Seven SimReady assets author such targets. | spec-gap | confirmed |
| PHYS-006 | `sdf_outside_allowed`, `sdf_accepted_with_extension` | schema L324-325 | `physics:approximation` lists six `allowedTokens`; PhysX content authors `sdf` together with `PhysxSDFMeshCollisionAPI`. A strict token check rejects shipped PhysX assets, and the text does not say whether vendor schemas may extend the token set. | spec-gap | confirmed |
| PHYS-010 | `negative_authored_is_discarded`, `posInf_not_requested` | schema L110-112 | "A negative value is a request to use a value equivalent to earth gravity": an authored `physics:gravityMagnitude = -9.81` (a natural way to write downward gravity) is discarded by a consumer that follows the text (the stock parser passes -9.81 through unchanged); `inf` is neither negative nor defined as a magnitude. | spec-gap | confirmed |

## Implementation (LightUSD)

| id | area | finding | kind | status |
| --- | --- | --- | --- | --- |
| IMPL-001 | `QueryPhysics` | `Physx*` attributes were not recognised as physics namespaces, so a prim carrying only PhysX APIs produced no record. Fixed by adding the `Physx` prefix to the physics schema list. | impl-bug | fixed |
| IMPL-002 | `QueryPhysics`, `ResolvePhysics`, tydra annotations | Traversal skipped native-instance proxies, so colliders/bodies under instanced prims (SimReady `instances_<sim>.usda`) were reported as absent. Fixed with `Stage::TraverseInstanceProxies`. | impl-bug | fixed |
| IMPL-003 | `lusdchecker` validator | `physics:approximation = "sdf"` with `PhysxSDFMeshCollisionAPI` was reported as an invalid token (PHYS-006). The validator now accepts it only when the API is applied. | impl-bug | fixed |
| IMPL-004 | legacy `Compositor` (`lusdchecker --composed/--variants`) | A graft was deduplicated by destination path alone, so a variant payload's graft hid the base reference's graft onto the same prim. Physics properties from the weaker arc vanished (false `principalAxes` and dangling-target reports in the PhysX/MuJoCo variants). Fixed by keying on (source layer, destination path) and merging same-batch grafts; the checker now matches the PCP engine on all 576 SimReady roots. | impl-bug | fixed |
| IMPL-005 | validator vs. instances | Joint-target checks on the non-composed stage can flag targets that exist only inside an instance prototype/proxy. Policy not decided. | impl-bug | confirmed |

## Dataset (SimReady physics assets, 576 scenes)

Dataset: NVIDIA SimReady assets, public at <https://huggingface.co/datasets/nvidia/simready-assets>
(576 scene directories, each `<scene>/simready_usd/sm_<scene>_01.usd[a]`). Assets are read-only
inputs obtained from that dataset and are not redistributed here; asset names are the dataset's
public directory names. The dataset revision is not pinned by the local copy used for the run
(downloaded before this registry existed), so re-check a row against the current revision before
filing it upstream. Validated across the PhysX, MuJoCo and Newton variants; the asset files were
not modified.

| id | assets | finding | kind | status |
| --- | --- | --- | --- | --- |
| DATA-001 | 7: `cart_medical_utility_a01`, `chair_office_fabric_manager_a01`, `equipment_rolling_service_cabinet_e01`, `fixture_counter_a01`, `refrigerator_f01`, `serviceTool_engine_crane_a01`, `trolley_instrument_b07` | A `PhysicsJoint` `body0`/`body1` target does not resolve to an Xformable in any variant (PHYS-005). | dataset-gap | confirmed |
| DATA-002 | 1: `cart_medical_utility_a01` | `physics:centerOfMass` is infinite in some components only (PHYS-002). | dataset-gap | confirmed |
| DATA-003 | 5 (MuJoCo and Newton variants only) | `physics:principalAxes` authored without `physics:diagonalInertia` (PHYS-001). | dataset-gap | confirmed |
