"""Plan B phase 3: official CBS data each dashboard does not use yet.
For each dashboard, CBS series-database tables (level2/level3) and CBS price indices whose names match its subject,
that are fresh (updated in the last 6 months), carry at least 5 years, and have no series bound to any page.
One line per table, not per series. Output JSON + a short printout.
Usage: python3 scripts/planb/opportunities.py --cbs-series DIR --cbs-price FILE --out OUT.json"""
import json, glob, os, re, sys, argparse, collections
ap = argparse.ArgumentParser(); ap.add_argument('--cbs-series'); ap.add_argument('--cbs-price'); ap.add_argument('--out'); ap.add_argument('--since', default='2026-06-17')
A = ap.parse_args(); ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
# dashboard -> (CBS level1 topics, name regex)
MAP = {
 'banks': ([7, 47, 37], r'בנק|אשראי|פיקדונ|הלוואות'), 'capital-markets': ([47, 46, 7], r'ניירות ערך|מניות|אג"ח|קרנות|חיסכון|נכסים פיננסיים'),
 'cars': ([17, 20, 58], r'רכב|מנוע|נהג|רישיון|תאונ|קטנוע|אופנוע'), 'construction': ([44], r'.'), 'realestate': ([44], r'דירות|מחיר|עסקאות|משכנת|שכר דירה|נדל'),
 'defense': ([37, 40, 8], r'ביטחון|בטחון'), 'education': ([21, 56, 40], r'.'), 'energy': ([42], r'.'), 'entertainment': ([53, 71], r'.'),
 'fashion': ([16, 8], r'הלבשה|ביגוד|הנעלה|טקסטיל|אופנה'), 'food': ([16, 71, 12], r'מזון|משקאות|רשתות שיווק|מרכולים|קמעונא'),
 'food-producers': ([12, 36, 8], r'מזון|חקלא|משקאות|ירקות|פירות|חלב|בקר|עופות'), 'general-retail': ([16, 71, 28], r'קמעונא|מסחר|פדיון|רשתות|מכירות|צרכנ'),
 'government': ([47, 37, 40], r'ממשל|ציבורי|מסים|הוצאה'), 'health': ([4], r'.'), 'hitech': ([51, 39, 52, 36], r'.'),
 'home-electronics': ([16, 8, 71, 49], r'חשמל|אלקטרונ|מחשב|ריהוט|כלי בית|מוצרים בני קיימה'),
 'insurance': ([47, 37], r'ביטוח|פנסי|גמל'), 'logistics-imports': ([8, 17], r'יבוא|נמל|מטען|מכולות|הובלה|דואר'),
 'manufacturing': ([36], r'.'), 'media': ([49, 53, 17], r'תקשורת|פרסום|אינטרנט|טלוויזיה|עיתונ'), 'nonbank-credit': ([47, 7], r'אשראי|הלוואות|חוב'),
 'payments': ([71, 47], r'תשלום|כרטיס|מזומן'), 'police': ([18, 20], r'.'), 'restaurants': ([16, 27, 71], r'מסעד|הסעדה|אוכל בחוץ|בתי קפה|מזון מחוץ'),
 'state-revenue': ([47, 37], r'מסים|מס |הכנסות'), 'telecom': ([17, 49], r'תקשורת|טלפון|סלולר|אינטרנט|פס רחב'),
 'tourism': ([27, 17], r'.'), 'transport': ([17, 20], r'תחבורה ציבורית|אוטובוס|רכבת|נוסעים|מוניות'), 'water': ([38, 42], r'מים|ביוב|פסולת|סביבה|זיהום'),
 'wholesale': ([16, 8], r'סיטונא|מסחר סיטוני|הפצה'), 'business-services': ([54, 35, 33, 16], r'שירותים עסקיים|משרות|עסקים|שירותי'),
 'connected': ([37, 11, 47], r'סך הכל|סך כולל'),
}
bound = set()
for f in glob.glob(os.path.join(ROOT, 'data', 'bindings', '*.json')):
    if os.path.basename(f).startswith('_'): continue
    for b in json.load(open(f, encoding='utf8'))['bindings']: bound.update([b['series']] + b.get('alternates', []))
tables = collections.defaultdict(lambda: {'n': 0, 'freq': collections.Counter(), 'last': '', 'first': '9999', 'bound': 0, 'ids': [], 'update': ''})
seen = set()
for f in glob.glob(os.path.join(A.cbs_series, '*.json')):
    for s in json.load(open(f, encoding='utf8')):
        if s['id'] in seen: continue
        seen.add(s['id']); pth = s.get('path') or {}; l1 = (pth.get('level1') or {}).get('value')
        name = lambda k: (pth.get(k) or {}).get('name') or ''
        key = (l1, name('level1').strip(), name('level2').strip(), name('level3').strip())
        obs = s.get('obs') or []
        if not obs: continue
        t = tables[key]; t['n'] += 1; t['freq'][(s.get('time') or {}).get('name')] += 1
        obs = [o for o in obs if o['TimePeriod'][:4] <= '2030' and o.get('Value') is not None]
        if not obs: t['n'] -= 1; continue
        ps = [o['TimePeriod'] for o in obs]; t['last'] = max(t['last'], max(ps)); t['first'] = min(t['first'], min(ps))
        t['update'] = max(t['update'], s.get('update') or '')
        if f'cbs.series.{s["id"]}' in bound: t['bound'] += 1
        if len(t['ids']) < 5: t['ids'].append(s['id'])
        t.setdefault('vals', []).extend(o['Value'] for o in sorted(obs, key=lambda o: o['TimePeriod'])[-3:])
def fmts(v):
    v = float(v); out = {f'{v:,.0f}', f'{v:.0f}', f'{v:,.1f}', f'{v:.1f}', f'{v / 1000:,.1f}', f'{v / 1000:.1f}'}
    return {x for x in out if len(x.replace(',', '').replace('.', '')) >= 3}
PAGE = {d: open(os.path.join(ROOT, d + '.html'), encoding='utf8').read() for d in MAP}
def on_page(d, vals):
    txt = PAGE[d]; return any(any(re.search(r'(?<![\d.,])' + re.escape(f) + r'(?![\d])', txt) for f in fmts(v)) for v in vals[:15])
PRICE = json.load(open(A.cbs_price, encoding='utf8')) if A.cbs_price else {}
out = {}
for dash, (topics, rx) in MAP.items():
    R = re.compile(rx); L = []
    for key, t in tables.items():
        l1, n1, n2, n3 = key
        if l1 not in topics or not (R.search(n2) or R.search(n3)): continue
        if t['bound'] or t['update'] < A.since: continue
        years = int(t['last'][:4]) - int(t['first'][:4])
        if years < 5: continue
        fq = t['freq'].most_common(1)[0][0]
        score = (2 if fq == 'חודש' else 1 if fq == 'רבע' else 0) + min(years, 15) / 15 + (1 if t['last'] >= '2026-06' else 0)
        L.append({'topic': n1, 'table': n2 + (' / ' + n3 if n3 else ''), 'freq': fq, 'from': t['first'][:4], 'last': t['last'], 'series': t['n'],
                  'updated': t['update'], 'example_ids': t['ids'], 'score': round(score, 2), 'values_seen_on_page': on_page(dash, t.get('vals', []))})
    if A.cbs_price:
        for c, x in PRICE.items():
            if f'cbs.price.{c}' in bound or not x['points'] or x['points'][-1][0] < '2026-06' or dash in ('connected',): continue
            if R.pattern != '.' and R.search(x['name']) and len(x['points']) >= 60:
                L.append({'topic': 'מדדי מחירים', 'table': x['name'], 'freq': 'חודש' if x['freq'] == 'month' else 'רבע', 'from': x['points'][0][0][:4],
                          'last': x['points'][-1][0], 'series': 1, 'updated': '', 'example_ids': [c], 'score': 2.5,
                          'values_seen_on_page': on_page(dash, [p[1] for p in x['points'][-3:]])})
    L.sort(key=lambda x: (x['values_seen_on_page'], -x['score'])); out[dash] = L
json.dump(out, open(A.out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for d, L in out.items():
    new = [x for x in L if not x['values_seen_on_page']]
    print(f'{d:<18} {len(new):>3} new / {len(L):>3} · ' + ' | '.join(f"{x['table'][:38]} ({x['freq']}, {x['last']})" for x in new[:2]))
