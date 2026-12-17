"""Plan B, phase 2: extract the engine config (G={...}) embedded in each live engine page into gen/<id>.json,
and the data object D of capital-markets.html into gen/cm_data.json. The live page is the source of truth.
Usage: python3 scripts/planb/extract_configs.py [--write]   (without --write: report only)"""
import json, re, sys, os, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
dec = json.JSONDecoder(); write = '--write' in sys.argv; rep = []
for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    s = open(p, encoding='utf8').read(); i = s.find('G={"id"')
    if i < 0: continue
    g = dec.raw_decode(s[i + 2:])[0]; out = os.path.join(ROOT, 'gen', g['id'] + '.json')
    old = json.load(open(out, encoding='utf8')) if os.path.exists(out) else None
    state = 'new' if old is None else ('same' if old == g else 'differs:' + ','.join(k for k in g if g.get(k) != old.get(k)))
    rep.append((os.path.basename(p), g['id'], state))
    if write: json.dump(g, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
s = open(os.path.join(ROOT, 'capital-markets.html'), encoding='utf8').read()
m = re.search(r'(?:var|const|let)\s+D\s*=\s*\{', s); d = dec.raw_decode(s[m.end() - 1:])[0]
rep.append(('capital-markets.html', 'cm_data', 'data object D (presentation is hand-built)'))
if write: json.dump(d, open(os.path.join(ROOT, 'gen', 'cm_data.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for r in rep: print('\t'.join(r))
print(len(rep), 'pages', '(written)' if write else '(report only)')
