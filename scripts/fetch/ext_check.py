#!/usr/bin/env python3
"""What the monthly pull (gen/ext_pull.json) changes in the external-data sections (Eurostat, BIS, fuel, customs, exchange rates).
Two separate answers, because these sources also revise old periods:
  new      periods the site does not show yet, per source
  revised  figures for periods the site already shows; the sections are rebuilt on the same periods and every displayed
           number that moved is listed with its block
python3 scripts/fetch/ext_check.py [pull.json]   → gen/ext_check.json and a table. Read-only: no page is touched."""
import gzip, json, os, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(H, '..', '..', 'gen'); B = os.path.join(GEN, 'ext', 'build')
sys.path.insert(0, B)
from run import build, J  # noqa: E402

HE = {'comext': 'Eurostat Comext', 'bis': 'BIS', 'orl': 'מחירי דלק בשער בית הזיקוק', 'excise': 'בלו', 'releasespeed': 'שחרור מהמכס', 'fx': 'שערים יציגים'}


def flat(d, part):
    """{group: {key: (period, value)}}; the group is what gets its own 'last period'"""
    x = d.get(part); o = {}
    if x is None: return o
    if part == 'comext':
        for k, s in x['series'].items():
            f, r, p, _, _ = k.split('|')
            if r != 'E' and p == 'TOTAL': continue   # country totals: not in the base file series, checked through the rebuild
            for t, v in s.items(): o.setdefault('חודשי' if f == 'M' else 'שנתי', {})[k + '|' + t] = (t, v)
    elif part == 'bis':
        n = {'spp': 'מחירי דיור', 'tc_': 'אשראי', 'gap': 'פער אשראי', 'eer': 'שער ריאלי', 'pol': 'ריביות'}
        for s in ('spp_sel', 'tc_sel', 'gapIL', 'eer_sel', 'pol_sel'):
            for r in x[s]: o.setdefault(n[s[:3]], {})['|'.join([s] + r[:-1])] = (r[-2], float(r[-1]))
    elif part == 'fx':
        for c, s in x.items():
            for t, v in s.items(): o.setdefault('יומי', {})[c + '|' + t] = (t, v)
    elif part == 'releasespeed':
        for r in x:
            t = f"{int(r['שנה'])}-{int(r['חודש']):02d}"
            for f in ('כמות הצהרות', 'זמן ממוצע בדקות'): o.setdefault('חודשי', {})['|'.join([t, r['בית מכס'], r['תהליך להצהרה'], r['סוג תהליך'], f])] = (t, float(r[f] or 0))
    else:
        for r in x: o.setdefault('חודשי', {})[r['מוצר'] + '|' + r['תאריך'][:10]] = (r['תאריך'][:7], float(r['מחיר']))
    return o


def cut(p, base):
    """the pull, cut to the last period the site shows, so that only revisions remain"""
    q = json.loads(json.dumps(p)); top = lambda it: max(it)
    for k, s in q['comext']['series'].items():
        m = top(t for kk, ss in base['comext']['series'].items() if kk[0] == k[0] for t in ss)
        q['comext']['series'][k] = {t: v for t, v in s.items() if t <= m}
    for n, rows in q['bis'].items():
        m = top(r[-2] for r in base['bis'][n]); q['bis'][n] = [r for r in rows if r[-2] <= m]
    for c, s in q['fx'].items(): m = top(base['fx'][c]); q['fx'][c] = {t: v for t, v in s.items() if t <= m}
    for n in ('orl', 'excise'): m = top(r['תאריך'][:7] for r in base[n]); q[n] = [r for r in q[n] if r['תאריך'][:7] <= m]
    ym = lambda r: (int(r['שנה']), int(r['חודש'])); m = top(ym(r) for r in base['releasespeed'])
    q['releasespeed'] = [r for r in q['releasespeed'] if ym(r) <= m]
    return q


def moved(a, b, path=''):
    """leaves that differ between two JSON trees"""
    if isinstance(a, dict) and isinstance(b, dict): return [x for k in sorted(set(a) | set(b)) for x in moved(a.get(k), b.get(k), f'{path}/{k}')]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b): return [x for i, (p, q) in enumerate(zip(a, b)) for x in moved(p, q, f'{path}/{i}')]
    return [] if a == b else [dict(at=path, site=a if not isinstance(a, (list, dict)) else '…', source=b if not isinstance(b, (list, dict)) else '…')]


def main():
    pull = J(sys.argv[1] if len(sys.argv) > 1 else os.path.join(GEN, 'ext_pull.json'))
    base = json.load(gzip.open(os.path.join(B, 'base.json.gz'), 'rt', encoding='utf8')); rows = []
    for part in HE:
        if part in pull['errors']: rows.append(dict(source=HE[part], group='', status='fail', why=pull['errors'][part])); continue
        a, b = flat(base, part), flat(pull, part)
        for g in a:
            la = max(t for t, _ in a[g].values()); nb = b.get(g, {}); lb = max((t for t, _ in nb.values()), default='')
            rev = [(k, v[1], nb[k][1]) for k, v in a[g].items() if k in nb and abs(nb[k][1] - v[1]) > 1e-9 * max(1, abs(v[1]))]
            gone = sum(1 for k in a[g] if k not in nb and k.split('|')[0] not in ('spp_sel', 'tc_sel', 'eer_sel', 'pol_sel'))
            back = sorted({t for k, (t, _) in nb.items() if t <= la and k not in a[g]} if part in ('orl', 'excise', 'releasespeed') else [])
            rows.append(dict(source=HE[part], group=g, site_last=la, source_last=lb, new=sorted({t for t, _ in nb.values() if t > la}), compared=len(a[g]) - gone if gone else sum(k in nb for k in a[g]),
                             revised=len(rev), missing=gone, late_rows=back, biggest=[dict(key=k, site=x, source=y) for k, x, y in sorted(rev, key=lambda r: -abs(r[2] - r[1]) / max(abs(r[1]), 1e-9))[:5]],
                             status='new' if lb > la else 'revised' if rev or gone or back else 'current'))
    out = dict(pulled=pull['pulled'], base=base['pulled'], comext_updated=(pull.get('comext') or {}).get('updated'), rows=rows, blocks=None)
    if pull['errors']: out['blocks_why'] = 'לא נבנה מחדש, כי חלק מהשליפה נכשל'
    else:
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'cut.json'); json.dump(cut(pull, base), open(f, 'w', encoding='utf8'), ensure_ascii=False)
            try:
                build(f, d); new, old = J(d + '/blocks.json'), J(os.path.join(GEN, 'ext', 'blocks.json'))
                out['blocks'] = {k: m for k in old for m in [moved(old[k], new.get(k))] if m}
                m = moved(J(os.path.join(GEN, 'oecd', 'bis_rank.json')), J(d + '/bis_rank.json'))
                if m: out['blocks']['oecd'] = m
            except RuntimeError as e: out['blocks_why'] = str(e)
    json.dump(out, open(os.path.join(GEN, 'ext_check.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for r in rows:
        print(f"{r['status']:8} {r['source']} · {r['group']}" + (f" · {r['why']}" if r['status'] == 'fail' else f" · site {r['site_last']} · source {r['source_last']} · compared {r['compared']} · revised {r['revised']} · missing {r['missing']}"))
    print('displayed figures moved by revisions:', out.get('blocks_why') or {k: len(v) for k, v in out['blocks'].items()} or 'none')


if __name__ == '__main__': main()
