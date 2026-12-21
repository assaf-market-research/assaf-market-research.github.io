"""Semantic gate for Assaf Market Research (runs in release.sh, after gate_consistency).

    python3 scripts/gate_semantic.py [site_root] [--no-extract]

1. Renders every page and tab (scripts/semantic/extract.py) -> gen/semantic/corpus.json.
2. Runs the detectors and the traceability check (scripts/semantic/trace.py: every number in interpretation
   text must be in the page's data or derivable from it)
3. Runs the detectors (scripts/semantic/checks.py): totals, index-as-%, verb vs sign, heading year, change columns,
   inline year-on-year, same KPI label with different values, growth claims vs the section table, partial-year
   claims, currency conversions, multipliers.
3. Compares the site with the semantic layer (gen/semantic/metrics.json, scripts/semantic/layer.py).
Fails on: a high-severity finding not reviewed in gen/semantic/allow.json; a new figure without a visible unit or
period; a new figure that was not registered; the same KPI label on two pages with different values (0.5%).
Reviewed false alarms go to allow.json with a reason; never to silence a real error.
"""
import json, os, re, subprocess, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, '..')
SITE = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), REPO))
H = os.path.join(REPO, 'gen', 'semantic')
sys.path.insert(0, os.path.join(HERE, 'semantic')); import layer
if '--no-extract' not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, 'semantic', 'extract.py'), SITE], check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, os.path.join(HERE, 'semantic', 'checks.py')], check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, os.path.join(HERE, 'semantic', 'trace.py')], check=True, stdout=subprocess.DEVNULL)
F = json.load(open(os.path.join(H, 'findings_all.json')))
T = json.load(open(os.path.join(H, 'trace.json')))
A = json.load(open(os.path.join(H, 'allow.json')))
fid = lambda f: hashlib.md5((f['code'] + '|' + f['page'] + '|' + re.sub(r'\s+', ' ', f['msg'])).encode()).hexdigest()[:12]
allowed = {a['id'] for a in A['findings']}
GATING = {'D1', 'D2', 'D3', 'D5', 'D6', 'D7', 'D9', 'D11', 'D12', 'D13', 'D19'}
ERR, WARN = [], []
for f in F:
    if f['code'] not in GATING or f['sev'] not in ('גבוה', 'בינוני'): continue
    if fid(f) in allowed: continue
    (ERR if f['sev'] == 'גבוה' or f['code'] == 'D7' else WARN).append(f"{f['code']} [{fid(f)}] {f['page']} {f['sec']}: {f['msg'][:220]}")
for p, xs in T.items():  # a number in interpretation that appears nowhere in the page's data
    for x in xs:
        if x['found'] == 'none' and not re.fullmatch(r'\d{1,2}\.\d{2}(\.\d{4})?', x['num']):
            ERR.append(f"D18 {p} {x['sec']}: המספר {x['num']} בפרשנות לא נמצא בנתוני הדף: {x['ctx'][:120]}")
C = json.load(open(os.path.join(H, 'corpus.json')))
now, new, gone, bad, legacy = layer.diff(C)
for k, v in bad.items(): ERR.append(f"פריט חדש בלי {'תקופה' if not v['period'] else 'יחידה'} גלויה: {k} = {v['value']}")
for k in new:
    if k not in bad: ERR.append(f'פריט חדש שלא נרשם בשכבה הסמנטית (בדוק, ואז layer.py --register): {k}')
print(f'semantic layer: {len(now)} items · new {len(new)} · removed {len(gone)} · legacy without visible period {len(legacy)}')
for w in WARN: print('WARN', w)
for e in ERR: print('FAIL', e)
print('GATE ' + ('FAIL' if ERR else 'PASS'), f'({len(ERR)} errors, {len(WARN)} warnings)')
sys.exit(1 if ERR else 0)
