#!/usr/bin/env python3
"""Validate the physics of every SimReady scene root with lusdchecker (read-only).

Usage: python3 -I simready_validate.py ASSETS_DIR LUSDCHECKER [JOBS] [--variants "Set:Variant,..."]

Runs `lusdchecker --groups physics --composed -s ROOT` per scene
(ASSETS_DIR/<scene>/simready_usd/sm_<scene>_01.usd[a]); output is captured through
pipes, nothing is written to disk. Prints a TSV (severity, rule, findings, assets,
example) preceded by `# roots=N clean=M`. Exit 0 on a completed scan; a missing corpus or checker failure is an error.
"""
import re
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

args = [a for a in sys.argv[1:]]
variants = None
if '--variants' in args:
    i = args.index('--variants')
    variants = args[i + 1]
    del args[i:i + 2]
if len(args) < 2:
    sys.exit(__doc__)
assets, checker = Path(args[0]), args[1]
jobs = int(args[2]) if len(args) > 2 else 4

roots = []
for scene in sorted(p for p in assets.iterdir() if p.is_dir()):
    for ext in ('.usda', '.usd'):
        r = scene / 'simready_usd' / f'sm_{scene.name}_01{ext}'
        if r.is_file():
            roots.append(r)
            break

if not roots:
    sys.exit(f'No SimReady roots found in {assets}')

line_re = re.compile(r'^(ERROR|WARNING|WARN) \[([^\]]+)\] (\S+)')


def run(root):
    cmd = [checker, '--groups', 'physics', '--composed', '-s']
    if variants:
        cmd += ['--variants', variants]
    try:
        p = subprocess.run(cmd + [str(root)], stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return root, [('TIMEOUT', 'timeout', '')]
    out = []
    for l in p.stdout.splitlines():
        m = line_re.match(l)
        if m:
            msg = l.split('] ', 2)[-1] if '] ' in l else ''
            out.append((m.group(1), m.group(2), m.group(3) + ' :: ' + msg[-160:]))
    if p.returncode not in (0, 1) or (p.returncode == 1 and not out):
        out.append(('CRASH', f'rc={p.returncode}', ''))
    return root, out


by_rule, clean = defaultdict(list), 0
with ThreadPoolExecutor(jobs) as ex:
    for root, findings in ex.map(run, roots):
        clean += not findings
        for sev, rule, detail in findings:
            by_rule[(sev, rule)].append((root.parent.parent.name, detail))
print(f'# roots={len(roots)} clean={clean}')
print('severity\trule\tfindings\tassets\texample')
for (sev, rule), items in sorted(by_rule.items(), key=lambda kv: -len(kv[1])):
    print(f'{sev}\t{rule}\t{len(items)}\t{len({a for a, _ in items})}\t{items[0][0]} {items[0][1][:200]}')

sys.exit(1 if any(sev in ('CRASH', 'TIMEOUT') for sev, _ in by_rule) else 0)
