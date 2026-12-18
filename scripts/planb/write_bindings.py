"""Plan B phase 3: turn discover.py output into the repo's data layer.
Writes data/series/<id>.json (series contract v1) for every bound series and its alternates, and
data/bindings/<page>.json (one file per page). Confidence: full = every point equal; partial = >=80%.
Usage: python3 scripts/planb/write_bindings.py FOUND.json --boi DIR --cbs-price FILE --cbs-series DIR --ckan FILE"""
import json, os, sys, glob, csv, re, collections, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series_lib import normp, variants, page_vector, dp, blocks, keyed
ap = argparse.ArgumentParser(); ap.add_argument('found'); ap.add_argument('--boi'); ap.add_argument('--cbs-price'); ap.add_argument('--cbs-series'); ap.add_argument('--ckan')
ap.add_argument('--vintage', default='17.12.2026'); A = ap.parse_args()
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
found = json.load(open(A.found, encoding='utf8'))
need = set(); [need.update([b['series']] + b.get('alternates', [])) for b in found]
PTS, META = {}, {}
if A.boi:
    for f in glob.glob(os.path.join(A.boi, '*.csv')):
        flow = os.path.basename(f)[:-4]
        for r in csv.DictReader(open(f, encoding='utf8')):
            sid = f'boi.{flow.lower()}.{r["SERIES_CODE"].lower()}'
            if sid not in need or not r['OBS_VALUE']: continue
            PTS.setdefault(sid, {})[r['TIME_PERIOD']] = float(r['OBS_VALUE'])
            mult = {'0': '', '3': ' אלפים', '6': ' מיליון', '9': ' מיליארד'}.get(r.get('UNIT_MULT', ''), '')
            META[sid] = {'title': f'{flow} · {r["SERIES_CODE"]}', 'unit': (r.get('UNIT_MEASURE', '') + mult).strip(), 'publisher': 'בנק ישראל',
                         'url': f'https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/{flow}/1.0/?c%5BSERIES_CODE%5D={r["SERIES_CODE"]}&format=csv',
                         'frequency': {'M': 'month', 'Q': 'quarter', 'A': 'year', 'D': 'day'}.get(r.get('FREQ'), 'month'), 'published': ''}
if A.cbs_price:
    for c, x in json.load(open(A.cbs_price, encoding='utf8')).items():
        for suf, i, u in (('', 1, 'מדד, בסיס ' + str(x.get('base') or '')), ('.mom', 2, '% שינוי חודשי'), ('.yoy', 3, '% שינוי שנתי')):
            sid = f'cbs.price.{c}{suf}'
            if sid in need:
                PTS[sid] = {p[0]: p[i] for p in x['points'] if p[i] is not None}
                META[sid] = {'title': x['name'], 'unit': u, 'publisher': 'הלשכה המרכזית לסטטיסטיקה', 'frequency': x['freq'],
                             'url': f'https://api.cbs.gov.il/index/data/price?id={c}&format=json&download=false', 'published': ''}
if A.cbs_series:
    for f in glob.glob(os.path.join(A.cbs_series, '*.json')):
        for s in json.load(open(f, encoding='utf8')):
            sid = f'cbs.series.{s["id"]}'
            if sid not in need: continue
            fr = (s.get('time') or {}).get('name'); d = {}
            for o in s.get('obs') or []:
                m = re.match(r'(\d{4})-(\d{2})', o['TimePeriod'])
                if not m or o.get('Value') is None: continue
                p = m[1] if fr == 'שנה' else (f'{m[1]}-Q{(int(m[2]) + 2) // 3}' if fr == 'רבע' else f'{m[1]}-{m[2]}')
                d[p] = float(o['Value'])
            pth = s.get('path') or {}
            PTS[sid] = d; META[sid] = {'title': ' / '.join(x['name'] for k in ('level2', 'level3', 'level4', 'name_id') for x in [pth.get(k)] if x),
                                       'unit': (s.get('unit') or {}).get('name') or '', 'publisher': 'הלשכה המרכזית לסטטיסטיקה',
                                       'frequency': {'שנה': 'year', 'רבע': 'quarter', 'חודש': 'month'}.get(fr, fr), 'published': s.get('update') or '',
                                       'url': f'https://apis.cbs.gov.il/series/data/list?id={s["id"]}&format=json&download=false'}
if A.ckan:
    for sid, x in json.load(open(A.ckan, encoding='utf8')).items():
        if sid in need:
            m = x['meta']; PTS[sid] = dict(x['points'])
            META[sid] = {'title': ' · '.join(str(v) for v in (m.get('dataset'), m.get('field'), m.get('group_value')) if v), 'unit': m.get('unit', ''),
                         'publisher': 'data.gov.il', 'frequency': 'month', 'published': '',
                         'url': f'https://data.gov.il/api/3/action/datastore_search?resource_id={m["resource"]}'}
def ptype(sid, meta):
    t = (meta['title'] + ' ' + meta['unit'] + ' ' + sid).lower()
    if '%' in t or 'r_gdp' in t or 'אחוז' in t or 'שיעור' in t: return 'rate' if ('ריבית' in t or 'ue_r' in t or 'שיעור' in t) else 'share'
    if sid.startswith('cbs.price') or '.pri.' in sid or 'מדד' in t: return 'price_index'
    if 'מספר' in t or '_vm_' in t or 'em_' in t or 'מועסקים' in t: return 'count'
    return 'amount'
os.makedirs(os.path.join(ROOT, 'data', 'series'), exist_ok=True)
for sid in sorted(need):
    if sid not in PTS: print('no points for', sid, file=sys.stderr); continue
    m = META[sid]
    doc = {'id': sid, 'title': m['title'], 'unit': m['unit'], 'frequency': m['frequency'],
           'source': {'registry_id': '', 'publisher': m['publisher'], 'url': m['url'], 'published': m['published']},
           'license': 'open', 'param_type': ptype(sid, m), 'overwrites': False, 'vintage': A.vintage, 'status': 'verified-source',
           'points': sorted([p, v] for p, v in PTS[sid].items())}
    json.dump(doc, open(os.path.join(ROOT, 'data', 'series', sid + '.json'), 'w', encoding='utf8'), ensure_ascii=False)
by = collections.defaultdict(list); PAGES = {}
for b in found:
    # full = every page point that the source has is equal; points the source lacks (a partial current year) are listed, not counted against
    s = PAGES.setdefault(b['page'], open(os.path.join(ROOT, b['page']), encoding='utf8').read())
    vec = page_vector(s, b['block'], b['path'], b.get('labels_from')) or {}
    d = dict(variants(PTS.get(b['series'], {})))[b['transform']]; sc = b['scale']
    base = str(sc).split(':')[1] if str(sc).startswith('rebase:') else None
    diff = [p for p, v in vec.items() if p in d and (round(d[p] / d[base] * 100, dp(v)) if base else round(d[p] * sc, dp(v))) != v]
    absent = sorted(p for p in vec if p not in d)
    _o = next((ob for nm, ob, _ in blocks(s) if nm == b['block']), None); b = dict(b, path=keyed(_o, b['path']) if _o is not None else b['path'])  # keyed: survives inserted sections
    by[b['page']].append({k: b[k] for k in ('block', 'path', 'labels_from', 'format', 'series', 'transform', 'scale', 'alternates')} |
                         {'match': f"{b['ok']}/{b['n']}", 'confidence': 'full' if not diff else 'partial', 'differs': diff, 'not_in_source': absent, 'periods': b['periods']})
bd = os.path.join(ROOT, 'data', 'bindings'); os.makedirs(bd, exist_ok=True)
for f in glob.glob(os.path.join(bd, '*.json')):
    if not os.path.basename(f).startswith('_'): os.remove(f)
for page, L in sorted(by.items()):
    json.dump({'page': page, 'found': A.vintage, 'method': 'scripts/planb/discover.py: every number on the page compared with Bank of Israel, CBS and data.gov.il series',
               'bindings': L}, open(os.path.join(bd, page[:-5] + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(need), 'series files ·', sum(len(v) for v in by.values()), 'bindings ·', len(by), 'pages')
