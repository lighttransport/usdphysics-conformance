#!/usr/bin/env python3
"""Replay the registry findings against stock OpenUSD (usd-core wheel).

Each check authors a tiny in-memory stage and asserts what the reference parser
(`UsdPhysics.UsdPhysicsLoadStageFromPrimRange`) and schema API report. Exit 0 = every
observation matches the claim in verif/lean/ISSUES.md; 77 = pxr not importable (skip).
PHYS rows use in-memory stages; the reference side of IMPL-006/007 uses tests/fixtures/.
"""
import math
import sys
import warnings
from pathlib import Path

warnings.simplefilter('ignore')
try:
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdPhysics, UsdValidation
except ImportError:
    print('SKIP: pxr not importable')
    sys.exit(77)

failures = []


def check(ident, cond, detail):
    print(('ok   ' if cond else 'FAIL ') + ident + ': ' + detail)
    if not cond:
        failures.append(ident)


def load(stage):
    return UsdPhysics.UsdPhysicsLoadStageFromPrimRange(stage, [Sdf.Path.absoluteRootPath])


def descs(records, kind):
    return {str(p): d for p, d in zip(*records[kind])} if kind in records else {}


st = Usd.Stage.CreateInMemory()
UsdGeom.SetStageUpAxis(st, 'Z')
UsdPhysics.Scene.Define(st, '/Scene').CreateGravityMagnitudeAttr(-9.81)
body = UsdGeom.Xform.Define(st, '/B')
UsdPhysics.RigidBodyAPI.Apply(body.GetPrim())
for name, (lo, hi) in {'inv': (10, 5), 'eq': (5, 5)}.items():
    j = UsdPhysics.RevoluteJoint.Define(st, '/J_' + name)
    j.CreateBody0Rel().SetTargets(['/B'])
    j.CreateAxisAttr('X')
    j.CreateLowerLimitAttr(lo)
    j.CreateUpperLimitAttr(hi)
dang = UsdPhysics.RevoluteJoint.Define(st, '/J_dangling')
dang.CreateBody0Rel().SetTargets(['/Nope'])
anchor = UsdPhysics.RevoluteJoint.Define(st, '/J_anchor')
mesh = UsdGeom.Mesh.Define(st, '/M')
UsdPhysics.CollisionAPI.Apply(mesh.GetPrim())
mca = UsdPhysics.MeshCollisionAPI.Apply(mesh.GetPrim())
mca.CreateApproximationAttr('sdf')
mass = UsdPhysics.MassAPI.Apply(mesh.GetPrim())

rec = load(st)
joints = descs(rec, UsdPhysics.ObjectType.RevoluteJoint)

# PHYS-001: fallback principalAxes is the zero quaternion (not unit); authoring axes alone is accepted.
q = mass.GetPrincipalAxesAttr().Get()
check('PHYS-001', abs(q.GetReal()) + sum(abs(c) for c in q.GetImaginary()) == 0
      and mass.GetDiagonalInertiaAttr().Get() == Gf.Vec3f(0, 0, 0),
      f'fallback principalAxes={q} is not unit; diagonalInertia fallback {mass.GetDiagonalInertiaAttr().Get()}')
mass.CreatePrincipalAxesAttr(Gf.Quatf(1, 0, 0, 0))
check('PHYS-001', mass.GetPrincipalAxesAttr().Get() == Gf.Quatf(1, 0, 0, 0)
      and mass.GetDiagonalInertiaAttr().Get() == Gf.Vec3f(0, 0, 0),
      'principalAxes authored without diagonalInertia is accepted without diagnostic')

# PHYS-002: fallback sentinel is all -inf; a partly infinite vector is accepted unchanged.
com = mass.GetCenterOfMassAttr().Get()
check('PHYS-002', all(math.isinf(c) and c < 0 for c in com), f'fallback centerOfMass={com}')
mass.CreateCenterOfMassAttr(Gf.Vec3f(0, -math.inf, 1))
com = mass.GetCenterOfMassAttr().Get()
check('PHYS-002', com[0] == 0 and com[1] == -math.inf and com[2] == 1, f'partly infinite centerOfMass kept: {com}')

# PHYS-003: negative mass is stored and returned as authored.
mass.CreateMassAttr(-10)
check('PHYS-003', mass.GetMassAttr().Get() == -10, f'mass={mass.GetMassAttr().Get()}')

# PHYS-004: the parser reports an inverted and an equal limit pair verbatim, flagged enabled;
# no "locked" notion exists in the descriptor.
inv, eq = joints['/J_inv'], joints['/J_eq']
check('PHYS-004', inv.limit.enabled and (inv.limit.lower, inv.limit.upper) == (10, 5)
      and eq.limit.enabled and (eq.limit.lower, eq.limit.upper) == (5, 5),
      f'inverted ({inv.limit.lower},{inv.limit.upper}) and equal ({eq.limit.lower},{eq.limit.upper}) pairs passed through')

# PHYS-005: a target to a missing prim yields the same descriptor body as no target at all.
d, a = joints['/J_dangling'], joints['/J_anchor']
check('PHYS-005', str(d.body0) == str(a.body0) == '' and str(d.rel0) in ('', '/Nope') ,
      f'dangling body0={str(d.body0)!r} rel0={str(d.rel0)!r}; unauthored body0={str(a.body0)!r}')

check('PHYS-005', d.isValid and d.jointEnabled,
      f'dangling joint is still parsed: isValid={d.isValid} jointEnabled={d.jointEnabled}')

# PHYS-006: allowedTokens is the closed six-token list; 'sdf' is accepted and reported verbatim.
tokens = list(mca.GetApproximationAttr().GetMetadata('allowedTokens'))
mesh_desc = list(descs(rec, UsdPhysics.ObjectType.MeshShape).values())[0]
check('PHYS-006', tokens == ['none', 'convexDecomposition', 'convexHull', 'boundingSphere',
                             'boundingCube', 'meshSimplification'] and mesh_desc.approximation == 'sdf',
      f'allowedTokens={tokens}; parser approximation={mesh_desc.approximation!r}')

# PHYS-010: the scene descriptor carries the authored negative magnitude; the text calls it a request.
scene = list(descs(rec, UsdPhysics.ObjectType.Scene).values())[0]
check('PHYS-010', abs(scene.gravityMagnitude + 9.81) < 1e-5,
      f'authored -9.81 reported as {scene.gravityMagnitude} (not replaced by earth gravity)')

# Reference validators (usdPhysicsValidators): which rules the code enforces beyond the text.
validators = [v for v in UsdValidation.ValidationRegistry().GetOrLoadAllValidators()
              if v.GetMetadata().name.startswith('usdPhysicsValidators:')]
context = UsdValidation.ValidationContext(validators)


def validator_errors(build):
    stage = Usd.Stage.CreateInMemory()
    UsdGeom.SetStageUpAxis(stage, 'Z')
    build(stage)
    return {str(e.GetIdentifier().GetText() if hasattr(e.GetIdentifier(), 'GetText') else e.GetIdentifier())
            for e in context.Validate(stage)}


def rigid(stage):
    prim = UsdGeom.Xform.Define(stage, '/B').GetPrim()
    UsdPhysics.RigidBodyAPI.Apply(prim)
    return prim


def axes_only(stage):
    UsdPhysics.MassAPI.Apply(rigid(stage)).CreatePrincipalAxesAttr(Gf.Quatf(1, 0, 0, 0))


def negative_mass(stage):
    UsdPhysics.MassAPI.Apply(rigid(stage)).CreateMassAttr(-10)


def dangling(stage):
    rigid(stage)
    UsdPhysics.RevoluteJoint.Define(stage, '/J').CreateBody0Rel().SetTargets(['/Nope'])


def partial_com(stage):
    UsdPhysics.MassAPI.Apply(rigid(stage)).CreateCenterOfMassAttr(Gf.Vec3f(0, -math.inf, 1))


def inverted_limits(stage):
    rigid(stage)
    j = UsdPhysics.RevoluteJoint.Define(stage, '/J')
    j.CreateBody0Rel().SetTargets(['/B'])
    j.CreateAxisAttr('X')
    j.CreateLowerLimitAttr(10)
    j.CreateUpperLimitAttr(5)


def sdf(stage):
    m = UsdGeom.Mesh.Define(stage, '/M')
    UsdPhysics.CollisionAPI.Apply(m.GetPrim())
    UsdPhysics.MeshCollisionAPI.Apply(m.GetPrim()).CreateApproximationAttr('sdf')


R = 'usdPhysicsValidators:'
e = validator_errors(axes_only)
check('PHYS-001', R + 'RigidBodyChecker.InertiaInvalidValues' in e, f'reference validator on axes-only: {sorted(e)}')
e = validator_errors(negative_mass)
check('PHYS-003', R + 'RigidBodyChecker.MassInvalidValues' in e, f'reference validator on mass=-10: {sorted(e)}')
e = validator_errors(dangling)
check('PHYS-005', R + 'PhysicsJointChecker.JointInvalidPrimRel' in e, f'reference validator on dangling target: {sorted(e)}')
for ident, build in (('PHYS-002', partial_com), ('PHYS-004', inverted_limits), ('PHYS-006', sdf)):
    e = validator_errors(build)
    check(ident, not e, f'reference validator reports nothing: {sorted(e) or "none"}')

# OpenUSD 26.11 rules on enabled prims and plane colliders (no PHYS row: the reference follows them).
# The fixtures are the repros of IMPL-006 and IMPL-007 (both fixed in LightUSD).
FIXTURES = Path(__file__).resolve().parent / 'fixtures'

instance = Usd.Stage.Open(str(FIXTURES / 'joint_instance_target.usda'))
instance_errors = {str(e.GetIdentifier()) for e in context.Validate(instance)}
check('IMPL-005', instance.GetPrimAtPath('/World/Body/Rig/Target').IsInstanceProxy() and not instance_errors,
      f'reference validates the joint targeting an instance proxy: {sorted(instance_errors)}')


def unit_cube(prim):
    info = UsdPhysics.RigidBodyAPI.MassInformation()
    info.volume, info.inertia = 1.0, Gf.Matrix3f(1.0 / 6.0)
    info.centerOfMass = info.localPos = Gf.Vec3f(0)
    info.localRot = Gf.Quatf(1, 0, 0, 0)
    return info


stage = Usd.Stage.Open(str(FIXTURES / 'disabled_mass.usda'))
masses = {name: UsdPhysics.RigidBodyAPI(stage.GetPrimAtPath(f'/W/{name}')).ComputeMassProperties(unit_cube)[0]
          for name in ('DisabledCollider', 'Outer')}
check('IMPL-006', abs(masses['DisabledCollider'] - 1000) < 1e-3,
      f"disabled collider excluded: {masses['DisabledCollider']:g} kg from two unit cubes, one disabled")
check('IMPL-006', abs(masses['Outer'] - 2000) < 1e-3,
      f"colliders under a disabled nested body belong to the outer body: {masses['Outer']:g} kg")
plane = {str(e.GetIdentifier()) for e in context.Validate(Usd.Stage.Open(str(FIXTURES / 'plane_dynamic.usda')))}
check('IMPL-007', R + 'ColliderChecker.ColliderPlaneDynamic' in plane,
      f'plane collider on a dynamic body is reported: {sorted(plane)}')

static = {str(e.GetIdentifier()) for e in
          context.Validate(Usd.Stage.Open(str(FIXTURES / 'plane_static_kinematic.usda')))}
check('IMPL-007', R + 'ColliderChecker.ColliderPlaneDynamic' not in static,
      f'static and kinematic planes do not trigger the dynamic-plane rule: {sorted(static)}')

print(f'{len(failures)} failing observation(s)')
sys.exit(1 if failures else 0)
