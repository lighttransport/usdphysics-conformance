#!/usr/bin/env bash
# No sorry, no project axioms, no native_decide: every PhysSpec theorem may depend
# only on propext, Quot.sound and Classical.choice.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"; lean="$root/verif/lean"
if grep -rnE '\bsorry\b|native_decide|^axiom\b' "$lean/PhysSpec"; then echo "forbidden construct"; exit 1; fi
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# theorems live in nested namespaces: resolve by trying each namespace prefix.
{ echo "import PhysSpec"
  for f in "$lean"/PhysSpec/*.lean; do
    ns=$(grep -m1 -oE '^namespace [A-Za-z.]+' "$f" | awk '{print $2}')
    [ -n "$ns" ] || continue
    { grep -oE '^theorem [A-Za-z0-9_.]+' "$f" || true; } | awk -v ns="$ns" '{print "#print axioms " ns "." $2}'
  done; } > "$tmp/A.lean"
out=$(cd "$lean" && lake env lean "$tmp/A.lean" 2>&1)
if echo "$out" | grep -q 'error'; then echo "$out"; exit 1; fi
extra=$(echo "$out" | grep -oE 'depends on axioms: \[[^]]*\]' | sed 's/.*\[//; s/\]//' | tr ',' '\n' | tr -d ' ' \
        | grep -vxE 'propext|Quot.sound|Classical.choice|' || true)
if [ -n "$extra" ]; then echo "disallowed axioms: $extra"; exit 1; fi
echo "audit-axioms: $(grep -c '^#print' "$tmp/A.lean") theorems OK"
