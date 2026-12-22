"""Inputs of the external-data build. AMR_EXT_PULL = a pull file (gen/ext_pull.json, or base.json.gz: the data behind the live
sections). A part that failed in the pull stops the build; it is never filled from the older file."""
import json, gzip, os, collections
_B = os.path.dirname(os.path.abspath(os.environ['AMR_EXT_BUILD'] + '/x')); _p = os.environ['AMR_EXT_PULL']
PULL = json.load(gzip.open(_p, 'rt', encoding='utf8') if _p.endswith('.gz') else open(_p, encoding='utf8'))
if PULL.get('errors'): raise SystemExit('חלקים שנכשלו בשליפה: ' + json.dumps(PULL['errors'], ensure_ascii=False))
CX = collections.defaultdict(dict)
for _k, _v in PULL['comext']['series'].items(): CX[tuple(_k.split('|'))] = _v
BIS = PULL['bis']; BRANDS = json.load(open(_B + '/brands25.json', encoding='utf8'))
def _ct():
    if PULL.get('country_totals'): return PULL['country_totals']
    o = {}; s = lambda d, y, b: sum(v for t, v in d.items() if f'{y}-01' <= t <= f'{y}-{b}')
    for (f, r, p, fl, i), d in CX.items():
        if f == 'M' and r != 'E' and p == 'TOTAL' and i == 'V': o[r + fl] = [s(d, 2025, '12'), s(d, 2025, '10'), s(d, 2026, '10')]
    return o
COUNTRIES = _ct()
