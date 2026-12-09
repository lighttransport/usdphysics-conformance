#!/usr/bin/env python3
"""Replay LightUSD issues IMPL-005 through IMPL-007."""

import argparse
import json
import math
import os
import subprocess
from pathlib import Path


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run_json(command, expected_status):
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)
    if result.returncode != expected_status:
        raise RuntimeError(
            f"{command}: exit {result.returncode}, expected {expected_status}\n"
            f"{result.stdout}{result.stderr}"
        )
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build_dir", type=Path)
    build_dir = parser.parse_args().build_dir.resolve()
    suffix = ".exe" if os.name == "nt" else ""

    checker = build_dir / f"lusdchecker{suffix}"
    instance_joint = FIXTURES / "joint_instance_target.usda"
    for mode, options in (("layer", []), ("composed", ["--composed", "-s"])):
        run_json([checker, "--json", "--groups", "physics", *options, instance_joint],
                 expected_status=0)
        print(f"ok IMPL-005: {mode} checker accepts the joint targeting an instance proxy")

    report = run_json(
        [build_dir / f"usd-mass-props{suffix}", FIXTURES / "disabled_mass.usda", "--json"],
        expected_status=0,
    )
    masses = {body["path"]: body["mass"] for body in report["bodies"]}
    expected = {"/W/DisabledCollider": 1000, "/W/Outer": 2000}
    if masses.keys() != expected.keys() or any(
        not math.isclose(masses[path], mass, rel_tol=0, abs_tol=1e-3)
        for path, mass in expected.items()
    ):
        raise RuntimeError(f"IMPL-006: expected only {expected}, got {masses}")
    print(f"ok IMPL-006: {masses}")

    for fixture, dynamic in (("plane_dynamic.usda", True), ("plane_static_kinematic.usda", False)):
        report = run_json(
            [checker, "--json", "--groups", "physics", FIXTURES / fixture],
            expected_status=int(dynamic),
        )
        rules = {issue["ruleId"] for issue in report["issues"]}
        if ("physics.collider.planeDynamic" in rules) != dynamic:
            raise RuntimeError(f"IMPL-007: unexpected rules for {fixture}: {sorted(rules)}")
        print(f"ok IMPL-007: {fixture}")


if __name__ == "__main__":
    main()
