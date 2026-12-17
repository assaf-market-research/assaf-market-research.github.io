"""Plan B phase 3: find every number on the site that equals an official series.
Sources (downloaded beforehand): Bank of Israel flow CSVs (--boi DIR), CBS price indices (--cbs-price FILE),
CBS series database by topic (--cbs-series DIR). Each series is tried raw and as year-end, yearly sum, yearly
average, quarter-end, quarterly sum and quarterly average; for CBS prices also the yearly and monthly % change.
A page vector binds when >=80% of its points (and >=4) equal the source after scaling and the page's rounding.
Output: JSON list of bindings (--out). Pure read; changes nothing on the site."""
import csv, json, re, glob, os, sys, bisect, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series_lib import *
ap = argparse.ArgumentParser(); ap.add_argument('--site', default=os.path.join(os.path.dirname(__file__), '..', '..'))
ap.add_argument('--boi'); ap.add_argument('--cbs-price'); ap.add_argument('--cbs-series'); ap.add_argument('--ckan'); ap.add_argument('--out', required=True)
A = ap.parse_args(); dec = json.JSONDecoder()
SER = {}; META = {}
def add(sid, d, meta):
    if len(d) >= 4: SER[sid] = d; META[sid] = meta
if A.boi:
    for f in glob.glob(os.path.join(A.boi, '*.csv')):
        flow = os.path.basename(f)[:-4]; tmp = collections.defaultdict(dict); m = {}
        for r in csv.DictReader(open(f, encoding='utf8')):
            try: v = float(r['OBS_VALUE'])
            except Exception: continue
            tmp[r['SERIES_CODE']][r['TIME_PERIOD']] = v; m[r['SERIES_CODE']] = r
        for c, d in tmp.items(): add(f'boi.{flow.lower()}.{c.lower()}', d, {'src': 'boi', 'flow': flow, 'code': c})
if A.cbs_price:
    for c, x in json.load(open(A.cbs_price, encoding='utf8')).items():
        meta = {'src': 'cbs_price', 'code': c, 'name': x['name'], 'base': x['base']}
        add(f'cbs.price.{c}', {p[0]: p[1] for p in x['points']}, meta)
        add(f'cbs.price.{c}.mom', {p[0]: p[2] for p in x['points'] if p[2] is not None}, {**meta, 'measure': 'mom%'})
        add(f'cbs.price.{c}.yoy', {p[0]: p[3] for p in x['points'] if p[3] is not None}, {**meta, 'measure': 'yoy%'})
def cbsp(tp, fr):
    m = re.match(r'(\d{4})-(\d{2})', tp)
    if not m: return None
    return m[1] if fr == 'שנה' else (f'{m[1]}-Q{(int(m[2]) + 2) // 3}' if fr == 'רבע' else f'{m[1]}-{m[2]}')
if A.cbs_series:
    for f in glob.glob(os.path.join(A.cbs_series, '*.json')):
        for s in json.load(open(f, encoding='utf8')):
            fr = (s.get('time') or {}).get('name'); d = {}
            for o in s.get('obs') or []:
                p = cbsp(o['TimePeriod'], fr)
                if p and o.get('Value') is not None: d[p] = float(o['Value'])
            pth = s.get('path') or {}
            name = ' / '.join(x['name'] for k in ('level1', 'level2', 'level3', 'level4', 'name_id') for x in [pth.get(k)] if x)
            add(f'cbs.series.{s["id"]}', d, {'src': 'cbs_series', 'code': s['id'], 'name': name, 'unit': (s.get('unit') or {}).get('name'),
                                              'freq': fr, 'kind': (s.get('data') or {}).get('name'), 'price': (s.get('price') or {}).get('name')})
if A.ckan:
    for sid, x in json.load(open(A.ckan, encoding='utf8')).items(): add(sid, dict(x['points']), x['meta'])
print('series', len(SER), file=sys.stderr)
# period index: period -> sorted list of (value, sid, transform)
PI = collections.defaultdict(list); TRV = {}
for sid, d in SER.items():
    for tr, dd in variants(d):
        TRV[(sid, tr)] = dd
        for p, v in dd.items(): PI[p].append((v, sid, tr))
PV = {}
for p, l in PI.items(): l.sort(key=lambda x: x[0]); PV[p] = [x[0] for x in l]
SCALES = (1, 1e-3, 1e-6, 1e-9, 1e3, 1e6, 0.01, 100)
def match_rebased(vec):
    """a page index rebased to 100 in one period (2015=100, 2020=100): compare source/source[base]*100"""
    bases = [p for p, x in vec.items() if x == 100]
    if not bases: return None
    b = bases[0]; found = []; n = len(vec)
    for (sid, tr), dd in TRV.items():
        if not dd.get(b): continue
        hit = [x for p, x in vec.items() if p in dd and p != b and round(dd[p] / dd[b] * 100, dp(x)) == x]
        if len(hit) + 1 >= max(4, int(0.8 * n)) and len(set(hit)) >= 3:
            found.append(((len(hit) + 1, PREF.get(tr, 0)), sid, len(hit) + 1, n, 'rebase:' + b, tr))
    if not found: return None
    top = max(f[0] for f in found); tied = sorted(f for f in found if f[0] == top)
    tied.sort(key=lambda f: (0 if f[1].startswith('cbs') else 1, f[1], f[5]))
    t = tied[0]; return (t[1], t[2], t[3], t[4], t[5], sorted({f[1] for f in tied[1:]} - {t[1]}))
def match(vec):
    r = match_plain(vec)
    return r if r else match_rebased(vec)
def match_plain(vec):
    per = [(p, x) for p, x in vec.items() if x != 0]
    if len(per) < 4: return None
    sp = sorted(per); hits = set()
    for rp, rx in {sp[len(sp) // 2], sp[0], sp[len(sp) // 4]}:
      if rp not in PV: continue
      half = 0.5 * 10 ** -dp(rx) + 1e-12
      for sc in SCALES:
        lo, hi = (rx - half) / sc, (rx + half) / sc
        if lo > hi: lo, hi = hi, lo
        L = PI[rp]; i = bisect.bisect_left(PV[rp], lo); j = bisect.bisect_right(PV[rp], hi)
        if j - i > 400: continue
        for v, sid, tr in L[i:j]: hits.add((sid, tr, sc))
    found = []
    for sid, tr, sc in sorted(hits):
        dd = TRV[(sid, tr)]
        hit = [x for p, x in vec.items() if p in dd and round(dd[p] * sc, dp(x)) == x]; ok = len(hit); n = len(vec)
        # guard against chance matches: enough distinct, non-trivial values (small integers match too much)
        if len(set(hit)) < 4 or sum(1 for x in hit if abs(x) >= 10 or dp(x) >= 1) < 4: continue
        if ok < max(4, int(0.8 * n)): continue
        found.append(((ok, PREF.get(tr, 0)), sid, ok, n, sc, tr))
    if not found: return None
    top = max(f[0] for f in found); tied = sorted(f for f in found if f[0] == top)
    # identical series (a copy republished under another code, or a CBS original that BoI republishes) tie: CBS first, then the lowest code; the rest are kept as alternates
    tied.sort(key=lambda f: (0 if f[1].startswith('cbs') else 1, f[1], f[5]))
    b = tied[0]; return (b[1], b[2], b[3], b[4], b[5], sorted({f[1] for f in tied[1:]} - {b[1]}))
out = []; site = os.path.abspath(A.site)
for p in sorted(glob.glob(os.path.join(site, '*.html'))):
    s = open(p, encoding='utf8').read(); seen = set(); B = list(blocks(s))
    # period vectors held in their own variable (var YR=['2018',...]) pair with any numeric array of the same length
    pvars = pvars_of(B)
    def emit(name, path, vec, how, labels=None):
        key = (name, tuple(path), labels)
        if key in seen: return
        seen.add(key); m = match(vec)
        if m: out.append({'page': os.path.basename(p), 'block': name, 'path': list(path), 'labels_from': labels, 'series': m[0], 'ok': m[1], 'n': m[2],
                          'scale': m[3], 'transform': m[4], 'meta': META[m[0]], 'periods': [min(vec), max(vec)], 'format': how, 'alternates': m[5]})
    for name, o, how in B:
        for path, vec in cands(o): emit(name, path, vec, how)
        for path, arr in numarrays(o):
            for ln, ps in pvars.items():
                if ln != name and len(ps) == len(arr):
                    vec = {pp: x for pp, x in zip(ps, arr) if pp and num(x)}
                    if len(vec) >= 4: emit(name, path, vec, how, ln)
json.dump(out, open(A.out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
c = collections.Counter(x['page'] for x in out); print(len(out), 'bindings on', len(c), 'pages', dict(c), file=sys.stderr)
