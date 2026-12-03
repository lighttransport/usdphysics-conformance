#!/usr/bin/env bash
# Pre-push audit over the commits that would leave the machine.
# Usage: scripts/prepush-audit.sh [RANGE]   (default: @{upstream}..HEAD, else the whole history)
# Exit 0 = checks 1-3 clean (still ask the user before pushing: check 4). Never pushes.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
EMPTY=4b825dc642cb6eb9a060e54bf8d69288fbee4904
if [ $# -ge 1 ]; then RANGE="$1"
elif up=$(git rev-parse --abbrev-ref --symbolic-full-name '@{upstream}' 2>/dev/null); then RANGE="$up..HEAD"
else RANGE="$EMPTY..HEAD"; fi
rc=0; fail() { echo "FAIL: $*"; rc=1; }
echo "range: $RANGE ($(git rev-list --count "${RANGE/$EMPTY../}" 2>/dev/null || echo '?') commits)"
diff_() { git diff "$RANGE" "$@"; }
commits() { if [ "${RANGE%%..*}" = "$EMPTY" ]; then git log --format="$1"; else git log "$RANGE" --format="$1"; fi; }

echo "== check 1: credentials"
diff_ -- ':!**/*.md' ':!**/*.txt' | grep '^+' | grep -nIE \
  'AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|-----BEGIN [A-Z ]*PRIVATE KEY|(api[_-]?key|secret|token|password|passwd|bearer|private[_-]?key)[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"']{8,}' \
  && fail "credential-shaped string" || echo "ok: no credential-shaped strings"
git ls-files | grep -iE '(^|/)(\.env|\.netrc|\.npmrc|id_rsa|credentials[^/]*)$' && fail "secret-like file" || echo "ok: no secret-like files"
if command -v gitleaks >/dev/null; then
  gitleaks detect --source . --redact --config .gitleaks.toml ${RANGE:+--log-opts="$RANGE"} >/dev/null 2>&1 && echo "ok: gitleaks clean" || fail "gitleaks"
else echo "skip: gitleaks not installed"; fi
TF="${TRUFFLEHOG:-$HOME/go/bin/trufflehog}"; [ -x "$TF" ] || TF="$(command -v trufflehog || true)"
if [ -n "$TF" ] && [ -x "$TF" ]; then
  # The repo uses SHA-256 object names, which trufflehog's git backend cannot open:
  # scan the tracked files instead (current tree; history is covered by gitleaks).
  git ls-files -z | grep -zv '^openusd/' | xargs -0 "$TF" filesystem --fail --no-update >/dev/null 2>&1 \
    && echo "ok: trufflehog clean (tracked files)" || fail "trufflehog"
else echo "skip: trufflehog not installed"; fi

echo "== check 1b: personal paths and private asset names (messages + content)"
{ commits '%B'; git ls-files -z -- ':!AGENTS.md' ':!scripts/prepush-audit.sh' | xargs -0 grep -IhE '.' 2>/dev/null; } \
  | grep -inE '/home/[a-z]|/Users/[A-Za-z]|C:\\Users\\|/mnt/[a-z]' | head \
  && fail "personal path" || echo "ok: no personal paths"
echo "asset-like tokens (eyeball; generic names are fine):"
{ commits '%B'; git ls-files -z -- ':!AGENTS.md' ':!scripts/prepush-audit.sh' | xargs -0 grep -IhE '.' 2>/dev/null; } \
  | grep -oiE '[A-Za-z0-9_-]{3,}\.(usdz|usda|usdc|usd|png|jpg|exr|gltf|glb|fbx|obj)' | sort -u | head -20

echo "== check 2: build artifacts"
git ls-files | grep -E '^(build|build_[a-z_]+)/|/CMakeFiles/|\.(a|o|obj|so|dylib|dll|lib|pdb|pyc|whl)$|/CMakeCache\.txt$|/CTestTestfile\.cmake$|(^|/)\.lake/|__pycache__|node_modules' \
  && fail "build artifact tracked" || echo "ok: no build artifacts"

echo "== check 3: binary / asset data"
git ls-files | grep -iE '\.(blend|fbx|glb|gltf|abc|mb|ma|exr|hdr|tif|tiff|pdf|usdz|usdc)$|(^|/)\.(claude|codex)/' \
  && fail "binary/asset path" || echo "ok: no flagged binary paths"
git ls-files | grep -E '\.usd[a]?$' | grep -vE '^(openusd/|issues/|tests/)' && fail "usd file outside fixtures" || echo "ok: no stray usd files"
git ls-files -z | xargs -0 du -k 2>/dev/null | awk '$1 > 256 {print "large(>256KB): "$2" "$1"KB"}'
git grep -IlP '\x00' >/dev/null 2>&1; git ls-files -z | xargs -0 file --mime 2>/dev/null | grep -v 'text/\|inode/x-empty\|application/json' | head

echo "== repo gates"
bash scripts/check-lean-issues.sh >/dev/null && echo "ok: issue tags" || fail "issue tags"
python3 scripts/check-lean-spec-citations.py --max-unverified 0 >/dev/null && echo "ok: citations" || fail "citations"
for d in openusd/*/; do (cd "$d" && sha256sum -c SHA256SUMS >/dev/null) || fail "spec hashes: $d"; done; echo "checked: spec hashes"

echo "== check 4: ask the user before pushing (never automatic)"
exit $rc
