#!/usr/bin/env python3
"""Run the offline checks of gen/lessons.json. Exit 1 if any lesson regressed.
Usage: python3 scripts/lessons_check.py [built_site_dir]"""
import json, os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
G = lambda f: os.path.join(ROOT, 'gen', f)
fails = []
def check(lid, ok, msg=''):
    print(('PASS ' if ok else 'FAIL ') + lid + (' · ' + msg if msg else ''))
    if not ok: fails.append(lid)
reg = json.load(open(G('registry.json'), encoding='utf8'))['sources']
kinds = {s['check_kind'] for s in reg}
check('L02', kinds <= {'מול המקור', 'מלוח הפרסומים', 'לא נבדק'} and len(reg) == len({s['unit'] for s in reg}), f'{len(reg)} מקורות, מצבים {sorted(kinds)}')
site = sys.argv[1] if len(sys.argv) > 1 else None
if site:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'gate_light.py'), site], capture_output=True, text=True)
    check('L03', r.returncode == 0, (r.stdout.strip().splitlines() or [''])[-1][:120])
else:
    print('SKIP L03 · צריך תיקיית אתר בנוי')
r = subprocess.run(['node', os.path.join(ROOT, 'scripts', 'fetch', 'test_core.cjs')], capture_output=True, text=True)
check('L04', r.returncode == 0)
cars = open(os.path.join(ROOT, 'cars.html'), encoding='utf8').read()
m = re.search(r'"s15":\s*"([^"]+)"', cars)
check('L05', bool(m) and '38%' in m.group(1) and '46%' not in m.group(1), (m.group(1)[:60] if m else 's15 לא נמצא'))
run = open(os.path.join(ROOT, 'scripts', 'fetch', 'run.cjs'), encoding='utf8').read()
check('L06', 'fetch_result.partial.json' in run and 'bad.length === res.results.length' in run)
bad7 = [s['id'] for s in reg if (s['family'] == 'api' and re.search(r'Bizportal.*טבלאות הדוחות', s['label'])) or
        (s['family'] == 'company' and re.match(r'(מעריב|כלכליסט|גלובס|דה ?מרקר)', s['label']))]
check('L07', not bad7, f'{len(bad7)} סיווגים שגויים')
bad8 = [s['id'] for s in reg for k, v in (s.get('manual') or {}).items() if s.get(k) != v]
check('L08', not bad8, f'{sum(1 for s in reg if s.get("manual"))} רשומות ידניות')
en = open(os.path.join(ROOT, 'enter.html'), encoding='utf8').read()
order = re.findall(r'<a class="c nl fly" data-g="([a-z]+)"', en)
need = ['עושים', 'סדר', 'במספרים', 'רוחב = מספר הדשבורדים', 'כל ישראל, מקצה לקצה', 'תוכנית ל-3 שנים', 'הפעל שוב']
check('L10', order == ['retail', 'fin', 'infra', 'ind', 'state', 'svc', 're'] and all(x in en for x in need) and os.path.exists(os.path.join(ROOT, 'design', 'enter-approved-2026-12-09.html')), 'סדר אריחים ' + ','.join(order))
import glob
bad11 = []
for f in glob.glob(os.path.join(ROOT, '*.html')):
    t = open(f, encoding='utf8').read()
    if re.search(r'class="band"[^>]*>\s*<(?!div class="kpi)\w+', t) and 'id="band-span"' not in t: bad11.append(os.path.basename(f))
check('L11', not bad11, ','.join(bad11) or 'פס המדדים פרוש בכל הדפים')
bad13 = []
for f in glob.glob(os.path.join(ROOT, '*.html')):
    t = open(f, encoding='utf8').read()
    if re.search(r'\.tm ?\{ ?position: ?absolute', t) and re.search(r'class="tm[ "][^>]*id="tm-|id="tm-[^"]*"[^>]*class="tm[ "]', t) and 'id="tm-box"' not in t: bad13.append(os.path.basename(f))
check('L13', not bad13, ','.join(bad13) or 'מכלי מפות השטח בזרימה')
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'sort_picker.py'), '--check'], capture_output=True, text=True)
check('L12', r.returncode == 0, r.stdout.strip()[:80])
print('lessons failed:', fails or 'none'); sys.exit(1 if fails else 0)
