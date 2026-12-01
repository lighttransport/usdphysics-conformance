#!/usr/bin/env bash
# Every `SPEC-ISSUE: PHYS-NNN` tag in verif/lean/PhysSpec must have a row in
# verif/lean/ISSUES.md, and every PHYS registry row must be tagged somewhere.
# IMPL-NNN and DATA-NNN rows describe implementation and dataset findings and
# are not tied to a Lean declaration.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
lean="$root/verif/lean"
tags=$(grep -rhoE 'SPEC-ISSUE: PHYS-[0-9]+' "$lean/PhysSpec" | sed 's/SPEC-ISSUE: //' | sort -u)
rows=$(grep -oE '^\| PHYS-[0-9]+' "$lean/ISSUES.md" | sed 's/| //' | sort -u)
rc=0
for t in $tags; do
  grep -q "^| $t " "$lean/ISSUES.md" || { echo "untracked tag: $t"; rc=1; }
done
for r in $rows; do
  grep -rq "SPEC-ISSUE: $r" "$lean/PhysSpec" || { echo "registry row without tag: $r"; rc=1; }
done
[ $rc -eq 0 ] && echo "check-lean-issues: $(echo "$tags" | wc -w) tags OK"
exit $rc
