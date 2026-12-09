#!/usr/bin/env python3
"""Gate: the site stays in the Ora light theme (09.12.2026, after build steps restored dark colours).
Fails if any dark-theme colour from gen/ora_palette.json appears in a built page or in a build source.
Usage: python3 scripts/gate_light.py [SITE_DIR]   (default /home/claude/site). Exit 1 = GATE FAIL."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
def _palette():
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.path.join(here, '..', 'gen', 'ora_palette.json'), os.path.join(here, 'ora_palette.json')):
        if os.path.exists(c): return json.load(open(c, encoding='utf8'))['map']
    sys.exit('ora_palette.json not found (repo gen/ or next to this script)')
M = _palette()
site = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
targets = glob.glob(os.path.join(site, '*.html'))
for pat in ('uni/*.css', 'uni/*.js', 'uni/*.html', 'gen/*.py', 'gen/*.html', 'gen/sources.json', 'hub/*.css'):
    targets += glob.glob(os.path.join(ROOT, pat))
bad = []
for f in targets:
    s = open(f, encoding='utf8').read()
    hit = sorted(k for k in M if k in s)
    if hit: bad.append((os.path.relpath(f, ROOT) if f.startswith(ROOT) else os.path.basename(f), hit))
for f, h in bad: print('DARK', f, ', '.join(h))
print(('GATE FAIL' if bad else 'GATE PASS') + f' light theme · {len(targets)} files · {len(bad)} with dark colours')
sys.exit(1 if bad else 0)
