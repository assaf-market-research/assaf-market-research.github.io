"""Plan B phase 3: compare every bound number on the site with its series in data/series.
Reports, per binding: points equal, points that differ (source revised or page stale), and newer periods the page lacks.
Usage: python3 scripts/planb/check_bindings.py [--json OUT]"""
import json, re, os, sys, glob, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); dec = json.JSONDecoder()
def normp(l):
    l = str(l).strip(); m = re.fullmatch(r'Q([1-4])\s*(\d{4})', l)
    if m: return f'{m.group(2)}-Q{m.group(1)}'
    return l if re.fullmatch(r'\d{4}(-\d{2})?', l) else None
def dp(x): s = repr(x); return len(s.split('.')[1]) if '.' in s and not s.endswith('.0') else 0
def derive(points, tr):
    d = dict(points)
    if tr == 'raw': return d
    ye, ys, yc = {}, collections.defaultdict(float), collections.Counter()
    for p, v in d.items():
        y = p[:4]
        if p.endswith('-12') or p.endswith('-Q4'): ye[y] = v
        if len(p) > 4: ys[y] += v; yc[y] += 1
    full = {y for y in ys if yc[y] in (4, 12)}
    if tr == 'yearend': return {**d, **ye}
    if tr == 'yearsum': return {**d, **{y: ys[y] for y in full}}
    return {**d, **{y: ys[y] / yc[y] for y in full}}
def block(page, name):
    s = open(os.path.join(ROOT, page), encoding='utf8').read()
    for m in re.finditer(r'(?:var|const|let)\s+' + name + r'\s*=\s*([\[{])', s):
        try: o, e = dec.raw_decode(s[m.start(1):])
        except Exception: continue
        if e > 300: return o
def get(o, path):
    for k in path: o = o[k]
    return o
rep = []
for b in json.load(open(os.path.join(ROOT, 'data', 'bindings', 'boi.json'), encoding='utf8'))['bindings']:
    o = block(b['page'], b['block']); ser = json.load(open(os.path.join(ROOT, 'data', 'series', b['series'] + '.json'), encoding='utf8'))
    d = derive(ser['points'], b['transform']); node = get(o, b['path'])
    if isinstance(node, dict): vec = {normp(k): v for k, v in node.items()}
    else:
        parent = get(o, b['path'][:-1]); labels = parent.get('labels') or get(o, b['path'][:-3]).get('labels')
        vec = {normp(l): v for l, v in zip(labels, node) if normp(l) and v is not None}
    same, diff = 0, []
    for p, v in vec.items():
        if p in d:
            exp = round(d[p] * b['scale'], dp(v))
            if exp == v: same += 1
            else: diff.append((p, v, exp))
    last_page = max(vec); newer = sorted(p for p in d if len(p) == len(last_page) and p > last_page)
    rep.append({**b, 'same': same, 'diff': diff, 'newer': newer[-3:], 'last_on_page': last_page})
for r in rep:
    print(f"{r['page']:<22} {r['series'][:44]:<44} {r['confidence']:<8} equal {r['same']:>2} · differ {len(r['diff'])} · page ends {r['last_on_page']} · newer in source {r['newer']}")
if '--json' in sys.argv: json.dump(rep, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf8'), ensure_ascii=False, indent=1)
