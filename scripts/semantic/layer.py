"""Semantic layer of Assaf Market Research: one registry of every figure a reader sees (gen/semantic/metrics.json).

Each KPI tile and each table on every dashboard is an item with: page, tab, section, label, kind, unit, period,
last value, status and (optional) a definition. The release gate (scripts/gate_semantic.py) compares the site with
this registry, so anything new that enters the site is checked before it goes live:
  - a new item must carry a unit and a period that a reader can see (label, value, note, heading or tab);
  - a new item is not live until it is registered (python3 scripts/semantic/layer.py --register), after review;
  - the same KPI label on two pages must show the same value (0.5% rounding) unless the registry says why not
    (allow.json, kind "distinct");
  - items that existed before the layer (21.12.2026) and lack a visible period are listed as legacy debt.
"""
import json, os, re, sys, hashlib, datetime
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen', 'semantic')
REG = os.path.join(H, 'metrics.json')
CLEAN = str.maketrans({'\u2066':'','\u2067':'','\u2068':'','\u2069':'','\u200e':'','\u200f':'','−':'-','–':'-'})
PERIOD = re.compile(r'(?<!\d)(19[5-9]\d|20[0-3]\d)(?!\d)|Q[1-4]|רבעון|\d{1,2}\.20\d\d|חודש|שנתי|לשנה|בשנה|ינואר|פברואר|מרץ|אפריל|מאי|יוני|יולי|אוגוסט|ספטמבר|אוקטובר|נובמבר|דצמבר|סוף|12 חודשים|נכון ל|בעשור|מאז|היום|כרגע|עדכני|\d+ שנים|תקופה|שנה|תחזית|רבעונים')
def unit_of(v):
    v = v.translate(CLEAN)
    sc = next((w for w in ('טריליון', 'מיליארד', 'מיליון', 'מ׳', 'אלף', 'K') if w in v), '')
    if '%' in v: return '%'
    if '₪' in v: return '₪ ' + sc
    if '$' in v or '€' in v: return ('$ ' if '$' in v else '€ ') + sc
    m = re.search(r'\d[\d,.]*\s*([\u0590-\u05FF"׳״]+(?: [\u0590-\u05FF"׳״]+)?)', v)
    if m: return m.group(1)
    return 'מספר' if re.search(r'\d', v) else ''
def items(C):
    out = {}
    for page, blocks in C.items():
        meta = {}
        for b in blocks:
            if b['kind'] == 'meta': meta[b.get('tab','')] = b['t']
        for b in blocks:
            if b['kind'] == 'kpi':
                lines = [x.strip() for x in b['t'].split('\n') if x.strip()]
                if len(lines) < 2 or not re.search(r'\d', lines[1]): continue
                lab, val, note = lines[0], lines[1], ' '.join(lines[2:])
                key = f"{page}|{b.get('tab','').split(chr(10))[0]}|kpi|{lab}"
                ctx = ' '.join([lab, val, note, b.get('h') or '', b.get('tab') or '', meta.get(b.get('tab',''), '')])
                out[key] = dict(page=page, kind='kpi', label=lab, value=val, unit=unit_of(val),
                                period=bool(PERIOD.search(ctx)), note=note[:160])
            elif b['kind'] == 'table':
                head = b['head'][-1] if b['head'] else []
                if not head or not b['rows']: continue
                cells = [c for r in b['rows'] for c in r[1:]]
                if not cells or sum(1 for c in cells if re.search(r'\d', c)) < 0.3 * len(cells): continue  # text table, not data
                h = (b.get('h') or '').strip().replace('\n', ' ')
                sig = '·'.join(x for x in head[:4])
                key = f"{page}|{b.get('sec','')}|table|{sig}"
                ctx = ' '.join([h, b.get('sub') or '', b.get('cap') or '', ' '.join(head), ' '.join(' '.join(r) for r in b['rows'][:60]), ' '.join(' '.join(r) for r in b['foot']), b.get('tab') or '', meta.get(b.get('tab',''), '')])
                out[key] = dict(page=page, kind='table', label=h[:120], value=f"{len(b['rows'])} rows",
                                unit=unit_of(' '.join(head) + ' ' + ' '.join(' '.join(r[1:3]) for r in b['rows'][:3])),
                                period=bool(PERIOD.search(ctx)))
    return out
def load():
    return json.load(open(REG)) if os.path.exists(REG) else {'_doc': __doc__.strip().split('\n')[0], 'items': {}}
def diff(C, reg=None):
    reg = reg or load(); now = items(C); R = reg['items']
    new = {k: v for k, v in now.items() if k not in R}
    gone = [k for k in R if k not in now]
    bad_new = {k: v for k, v in new.items() if not v['period'] or not v['unit']}
    legacy = [k for k, v in R.items() if v.get('status') == 'legacy-no-period' and k in now]
    return now, new, gone, bad_new, legacy
def register(C, legacy=False):
    reg = load(); now = items(C); today = datetime.date.today().strftime('%d.%m.%Y'); n = 0
    for k, v in now.items():
        old = reg['items'].get(k)
        if old:
            old.update(value=v['value'], unit=v['unit'], period=v['period'])
            if v['period'] and old.get('status') == 'legacy-no-period': old['status'] = 'ok'
            continue
        if not v['period'] or not v['unit']:
            if not legacy: continue  # a new item without a visible period or unit is never registered
            st = 'legacy-no-period'
        else: st = 'ok'
        reg['items'][k] = dict(v, status=st, since=today, definition=''); n += 1
    for k in [k for k in reg['items'] if k not in now]: reg['items'].pop(k)
    json.dump(reg, open(REG, 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    return n, reg
if __name__ == '__main__':
    C = json.load(open(os.path.join(H, 'corpus.json')))
    if '--register' in sys.argv:
        n, reg = register(C, legacy='--baseline' in sys.argv)
        L = sum(1 for v in reg['items'].values() if v['status'] == 'legacy-no-period')
        print(f'registered {n} new; {len(reg["items"])} items; legacy without a visible period: {L}')
    else:
        now, new, gone, bad, legacy = diff(C)
        print(f'items {len(now)} · new {len(new)} · new without unit/period {len(bad)} · removed {len(gone)} · legacy debt {len(legacy)}')
        for k, v in list(bad.items())[:30]: print('  NEW WITHOUT', 'PERIOD' if not v['period'] else 'UNIT', '|', k, '|', v['value'])
