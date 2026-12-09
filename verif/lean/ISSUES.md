# Findings registry

Three tables. Specification rows (`PHYS-NNN`) are tagged `SPEC-ISSUE: PHYS-NNN` at the Lean
declaration that models them (`scripts/check-lean-issues.sh` enforces the bijection) and cite
the vendored OpenUSD sources by document and line (`scripts/check-lean-spec-citations.py`
checks that quoted text sits at the cited lines). Implementation (`IMPL-NNN`) and dataset
(`DATA-NNN`) rows are evidence-backed observations that have no Lean declaration.

`spec` names a file under `openusd/26.11/`: `schema` = `schema.usda`,
`parsingUtils` = `parsingUtils.dox`, `overview` = `overview.dox`
(OpenUSD `v26.11.1`; see `openusd/26.11/PROVENANCE.md`).

Status: `confirmed` (reproduced against stock OpenUSD 26.11 by `tests/reference_replay.py`, or against a real asset),
`derived` (follows from the model or the shipped sources), `note` (underspecification with no
observable divergence yet), `fixed` (implementation bug, fixed in LightUSD).

Kinds: `spec-gap` (the text does not determine the behaviour), `spec-inconsistency`,
`impl-bug`, `dataset-gap`.

## Specification

| id | decl | spec | claim / defect | kind | status |
| --- | --- | --- | --- | --- | --- |
| PHYS-001 | `principalAxes_fallback_not_unit`, `axes_without_inertia_inert` | schema L265-277 | "Note if diagonalInertial is (0.0, 0.0, 0.0) it is ignored." The fallback of `physics:principalAxes` is `(0,0,0,0)`, which is not a unit quaternion, and no text says what authored principal axes mean when the diagonal inertia is zero. Five SimReady assets author `principalAxes` without `diagonalInertia` in their MuJoCo and Newton payloads. The model reads the axes as inert in that case. The OpenUSD schema API accepts the combination, but the reference validator `usdPhysicsValidators:RigidBodyChecker` reports it as an error (message: principalAxes and diagonalInertia must both be authored or neither authored), so the rule exists only in code, not in the schema text. | spec-gap | confirmed |
| PHYS-002 | `comState`, `com_partial_witness` | schema L252-257 | The fallback of `physics:centerOfMass` is `(-inf, -inf, -inf)`, an unstated sentinel for the unauthored case; the attribute doc only says "Center of mass in the prim's local space." A vector infinite in some components has no stated meaning. One SimReady asset (`cart_medical_utility_a01`) authors such a vector. | spec-gap | confirmed |
| PHYS-003 | `negative_mass_is_used` | schema L223-229 | "If non-zero, directly specifies the mass": a negative mass is non-zero and therefore authoritative per the text, yet the reference validator (`RigidBodyChecker.MassInvalidValues`) rejects it, so the non-negativity rule exists only in code; the text itself computes a child mass of -10 as an undesirable example (L225-228) but never forbids authoring it. Likewise negative density. | spec-gap | confirmed |
| PHYS-004 | `locked`, `equal_limits_not_locked` | schema L769-771 | "if the low limit is higher than the high limit, motion along this axis is considered locked." The rule is stated on `PhysicsLimitAPI` only; `lowerLimit`/`upperLimit` of the revolute and prismatic joints (L617, L656) say nothing about an inverted pair, and `low == high` is not "higher than". | spec-gap | confirmed |
| PHYS-005 | `dangling_looks_like_anchor`, `dangling_plus_anchor_unconstrained` | parsingUtils L343-348; schema L503 | "Empty SdfPath means, the joint does have a world anchor": the anchor is defined for an empty path, while `body0`/`body1` are "Relationship to any UsdGeomXformable" (schema L503). A target authored at a prim that does not exist or is not an Xformable is not addressed; the stock parser reports the same empty `body0` for a dangling target as for no target at all (the authored path survives only in `rel0`), so the joint silently becomes a world anchor; only the reference validator (`PhysicsJointChecker.JointInvalidPrimRel`, `JointNoEnabledRigidBody`) catches it, and the text does not say so. The validator message says such a joint will not be parsed, yet the parser returns it valid and enabled. Seven SimReady assets author such targets. | spec-gap | confirmed |
| PHYS-006 | `sdf_outside_allowed`, `sdf_accepted_with_extension` | schema L335-336 | `physics:approximation` lists six `allowedTokens`; PhysX content authors `sdf` together with `PhysxSDFMeshCollisionAPI`. A strict token check rejects shipped PhysX assets, and the text does not say whether vendor schemas may extend the token set. | spec-gap | confirmed |
| PHYS-010 | `negative_authored_is_discarded`, `posInf_not_requested` | schema L110-112 | "A negative value is a request to use a value equivalent to earth gravity": an authored `physics:gravityMagnitude = -9.81` (a natural way to write downward gravity) is discarded by a consumer that follows the text (the stock parser passes -9.81 through unchanged); `inf` is neither negative nor defined as a magnitude. | spec-gap | confirmed |

## Implementation (LightUSD)

| id | area | finding | kind | status |
| --- | --- | --- | --- | --- |
| IMPL-001 | `QueryPhysics` | `Physx*` attributes were not recognised as physics namespaces, so a prim carrying only PhysX APIs produced no record. Fixed by adding the `Physx` prefix to the physics schema list. | impl-bug | fixed |
| IMPL-002 | `QueryPhysics`, `ResolvePhysics`, tydra annotations | Traversal skipped native-instance proxies, so colliders/bodies under instanced prims (SimReady `instances_<sim>.usda`) were reported as absent. Fixed with `Stage::TraverseInstanceProxies`. | impl-bug | fixed |
| IMPL-003 | `lusdchecker` validator | `physics:approximation = "sdf"` with `PhysxSDFMeshCollisionAPI` was reported as an invalid token (PHYS-006). The validator now accepts it only when the API is applied. | impl-bug | fixed |
| IMPL-004 | legacy `Compositor` (`lusdchecker --composed/--variants`) | A graft was deduplicated by destination path alone, so a variant payload's graft hid the base reference's graft onto the same prim. Physics properties from the weaker arc vanished (false `principalAxes` and dangling-target reports in the PhysX/MuJoCo variants). Fixed by keying on (source layer, destination path) and merging same-batch grafts; the checker now matches the PCP engine on all 576 SimReady roots. | impl-bug | fixed |
| IMPL-005 | validator vs. instances | Joint-target checks could flag a valid body target below an instance. The v1.1.0 RC accepts the instance-proxy target in `tests/fixtures/joint_instance_target.usda` in both authored-layer and composed validation. The reference replay verifies that the target is an instance proxy. | impl-bug | fixed |
| IMPL-006 | `tydra` mass properties (`usd-mass-props`) | The generator ignored `physics:collisionEnabled` and `physics:rigidBodyEnabled`, against the rules added in OpenUSD 26.11 (overview L323-330): on `tests/fixtures/disabled_mass.usda` it gave 2000 kg and 1000 kg where the reference `ComputeMassProperties` gives 1000 and 2000. Fixed in LightUSD `d113415f5`: disabled colliders carry no mass, disabled bodies are skipped and their colliders go to the enabled body above. | impl-bug | fixed |
| IMPL-007 | `lusdchecker` validator | A `UsdGeomPlane` collider on a dynamic rigid body passed, while the reference reports `ColliderChecker.ColliderPlaneDynamic` (`tests/fixtures/plane_dynamic.usda`; schema L292-294); the parity corpus had no such file. Fixed in LightUSD `d113415f5` with rule `physics.collider.planeDynamic`, a parity mapping and fixtures. | impl-bug | fixed |

## Dataset (SimReady physics assets, 576-scene subset)

Dataset: NVIDIA SimReady assets, public at <https://huggingface.co/datasets/nvidia/simready-assets>,
revision `99bb6c7c1247ff3a1f63e484996336e9e35b9cf8` (CC-BY-4.0). The rows come from a 576-scene
subset of it (one variant per base scene, size-stratified, so not a random sample); each scene's
root is `<scene>/simready_usd/sm_<scene>_01.usd[a]`. Assets are read-only inputs and are not
redistributed here; asset names are the dataset's public directory names. Validated across the
PhysX, MuJoCo and Newton variants with `scripts/simready_validate.py` (`lusdchecker --groups
physics --composed`); the asset files were not modified. Rows were last re-checked on 2026-12-04.

| id | assets | finding | kind | status |
| --- | --- | --- | --- | --- |
| DATA-001 | 7: `cart_medical_utility_a01`, `chair_office_fabric_manager_a01`, `equipment_rolling_service_cabinet_e01`, `fixture_counter_a01`, `refrigerator_f01`, `serviceTool_engine_crane_a01`, `trolley_instrument_b07` | A `PhysicsJoint` `body0`/`body1` target does not resolve to an Xformable in any variant (PHYS-005). | dataset-gap | confirmed |
| DATA-002 | 1: `cart_medical_utility_a01` | `physics:centerOfMass` is infinite in some components only (PHYS-002). | dataset-gap | confirmed |
| DATA-003 | 5 (MuJoCo and Newton variants only): `bodyPart_car_view_mirror_a01`, `fixture_counter_a01`, `rack_composition_l08`, `trashCan_wheeled_green_a01`, `vehicle_forklift_orange_a01` | `physics:principalAxes` authored without `physics:diagonalInertia` (PHYS-001). | dataset-gap | confirmed |
