"""Plan B phase 3: compare every bound number on the site with its series in data/series.
Per binding: points equal, points that differ (source revised or page stale), newer periods in the source the page lacks.
Exit 1 if a binding marked full no longer matches in full (the page or the source changed).
Usage: python3 scripts/planb/check_bindings.py [--json OUT]"""
import json, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series_lib import variants, page_vector, dp
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rep = []; broken = 0; cache = {}
for bf in sorted(f for f in glob.glob(os.path.join(ROOT, 'data', 'bindings', '*.json')) if not os.path.basename(f).startswith('_')):
    B = json.load(open(bf, encoding='utf8')); page = B['page']
    s = cache.setdefault(page, open(os.path.join(ROOT, page), encoding='utf8').read())
    for b in B['bindings']:
        ser = json.load(open(os.path.join(ROOT, 'data', 'series', b['series'] + '.json'), encoding='utf8'))
        d = dict(variants({p: v for p, v in ser['points']}))[b['transform']]
        vec = page_vector(s, b['block'], b['path'], b.get('labels_from'))
        if vec is None: rep.append({**b, 'page': page, 'error': 'block or path not found'}); broken += 1; continue
        same, diff = 0, []
        sc = b['scale']; base = str(sc).split(':')[1] if str(sc).startswith('rebase:') else None
        for p, v in vec.items():
            if p in d:
                e = round(d[p] / d[base] * 100, dp(v)) if base else round(d[p] * sc, dp(v))
                if e == v: same += 1
                else: diff.append([p, v, e])
        last = max(vec); newer = sorted(p for p in d if len(p) == len(last) and p > last)
        if b['confidence'] == 'full' and diff: broken += 1
        rep.append({'page': page, 'block': b['block'], 'path': b['path'], 'series': b['series'], 'confidence': b['confidence'],
                    'same': same, 'diff': diff, 'last_on_page': last, 'newer_in_source': newer})
for r in rep:
    if 'error' in r: print(f"{r['page']:<22} {r['series'][:44]:<44} ERROR {r['error']}"); continue
    print(f"{r['page']:<22} {r['series'][:44]:<44} {r['confidence']:<8} equal {r['same']:>2} · differ {len(r['diff'])} · page ends {r['last_on_page']} · newer {r['newer_in_source'][-3:]}")
print(f"{len(rep)} bindings · {broken} broken", file=sys.stderr)
if '--json' in sys.argv: json.dump(rep, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf8'), ensure_ascii=False, indent=1)
sys.exit(1 if broken else 0)
