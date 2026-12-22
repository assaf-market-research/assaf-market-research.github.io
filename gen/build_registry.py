#!/usr/bin/env python3
"""Source registry builder (09.12.2026) for the monthly refresh cycle.
Reads every dashboard's source list with the census rules (gen/sources_census.py: same unit = same source),
and writes gen/registry.json: one entry per unique source with family, trust tier, importance, cadence,
last period, last check and next due date. Existing manual fields in registry.json are kept (merge, never overwrite).
Usage: python3 gen/build_registry.py [SITE_DIR]   (pages are read from SITE_DIR, default the repo root)."""
import asyncio, json, os, re, sys, importlib.util, hashlib
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..'))
sys.argv = [sys.argv[0], SITE]
spec = importlib.util.spec_from_file_location('census', os.path.join(HERE, 'sources_census.py'))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
from playwright.async_api import async_playwright

TODAY = date.fromisoformat(os.environ["AMR_TODAY"]) if os.environ.get("AMR_TODAY") else date.today()  # was fixed at 09.12.2026, which left every next_due in the past (19.12.2026)
CYCLE_DAY = 18
JS = r'''(sel)=>{document.querySelectorAll('.sl-pub').forEach(a=>a.remove());const out=[];const seen=new Set();document.querySelectorAll(sel).forEach(c=>{
 let items=[...c.querySelectorAll('li, tbody tr, p')]; if(!items.length) items=[...c.querySelectorAll('tr')];
 items.forEach(x=>{if(x.closest('thead')||x.closest('tfoot'))return;
   let t=(x.tagName==='TR'?[...x.cells].map(td=>td.innerText.trim()).join(' | '):x.innerText).replace(/\s+/g,' ').trim();
   const a=x.querySelector('a[href^="http"]'); if(t&&!seen.has(t)){seen.add(t);out.push([t,a?a.href:''])}})});return out}'''

KP = {}
KJS = r'''()=>[...document.querySelectorAll('.kpi,.kpis > div,[class*=kpi] > div,.kv')].map(e=>(e.closest('.kpi')||e).innerText.replace(/\s+/g,' ').trim()).filter((t,i,a)=>t&&a.indexOf(t)===i).slice(0,60)'''

async def harvest(files):
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=C.CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1400, 'height': 900})
        await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
        for f in files:
            await pg.goto('file://' + os.path.join(SITE, f), wait_until='load'); await pg.wait_for_timeout(1200)
            out[f] = await pg.evaluate(JS, C.SEL)
            KP[f] = await pg.evaluate(KJS)
        await b.close()
    return out

T1 = r'בנק ישראל|edge\.boi|boi\.org|Bank of Israel|הלמ["״]?ס|למ["״]ס|api\.cbs|apis\.cbs|cbs\.gov|הלשכה המרכזית'
FILING = r'טבלאות הדוחות|maya\.tase|מאיה|דוח(ות)? (כספי|רבעוני|שנתי|תקופתי)|אתר המשקיעים|investor|הודעת החברה|הודעות החברה|מצגת משקיעים|דוחות רבעוניים'
PRESS = r'^(מעריב|כלכליסט|גלובס|דה ?מרקר|TheMarker|ynet|וואלה|מאקו|ice|funder|פאנדר|ישראל היום|הארץ|N12|ערוץ)'
def family(t, cat, dq, url=''):
    # Bizportal report tables transcribe company filings: company family, not API (lesson 09.12.2026)
    if re.search(r'Bizportal', t) and re.search(r'טבלאות הדוחות|capitalmarket/quote/reports', t + ' ' + (url or '')): return 'company'
    # a newspaper writing about a company's results is press, not a filing (lesson 09.12.2026)
    if re.search(PRESS, C.first_seg(t).strip()) and not re.search(r'maya\.tase', url or ''): return 'press'
    if re.search(r'אין API', t): return {'gov': 'gov', 'res': 'research', 'oecd': 'research'}.get(cat, 'gov')
    if dq == 'api' or re.search(r'\bAPI\b|SDMX|data\.gov\.il|CKAN|api\.cbs|apis\.cbs', t): return 'api'
    if cat == 'co': return 'company'
    if re.search(r'/news/|/article/|/articles/', url or '') and not re.search(r'capitalmarket/quote/reports|maya\.tase', url or ''):
        return {'gov': 'gov', 'res': 'research', 'oecd': 'research'}.get(cat, 'press')
    if re.search(FILING, t) or re.search(r'capitalmarket/quote/reports|maya\.tase|/investors', url or ''): return 'company'
    return {'gov': 'gov', 'res': 'research', 'oecd': 'research', 'med': 'press'}.get(cat, 'press')

def tier(t, cat, fam):
    pub = C.first_seg(t)
    if re.search(T1, pub) or (fam == 'api' and re.search(T1, t)): return 1
    if cat == 'gov' or fam == 'api': return 2
    if fam == 'company': return 3
    if cat in ('res', 'oecd') or fam == 'research': return 4
    return 5

def cadence(t, fam):
    if fam == 'api':
        if re.search(r'שנתי|\b20\d\d\b\s*$|דוחות מבוקרים|annual', t) and not re.search(r'\d{1,2}\.20\d\d|Q[1-4]', t): return 'annual'
        if re.search(r'Q[1-4] 20\d\d|רבעון|רבעוני', t) and not re.search(r'\b\d{1,2}\.20\d\d\b', t.split('נמשך')[0]): return 'quarterly'
        return 'monthly'
    if fam == 'company': return 'quarterly'
    if fam == 'press': return 'once'
    if re.search(r'רבעוני|רבעון|Q[1-4] 20\d\d', t): return 'quarterly'
    if re.search(r'חודשי|monthly', t): return 'monthly'
    return 'annual'

def pub_date(t):
    t2 = re.sub(r'(נמשך|נשלף|עודכן( במאגר)?)\s*\d{1,2}\.\d{1,2}\.20\d\d', '', t)
    d = re.findall(r'\b(\d{1,2})\.(\d{1,2})\.(20\d\d)\b', t2)
    if d: dd, mm, yy = d[-1]; return f'{int(dd):02d}.{int(mm):02d}.{yy}', 'day'
    m = re.findall(r'\b(0?[1-9]|1[0-2])[./](20\d\d)\b', t2)
    if m: return f'{int(m[-1][0]):02d}.{m[-1][1]}', 'month'
    y = re.findall(r'\b(20\d\d|19\d\d)\b', t2)
    return (y[-1], 'year') if y else ('', 'none')

def pulled(t):
    d = re.findall(r'(?:נמשך|נשלף)\s*(\d{1,2})\.(\d{1,2})\.(20\d\d)', t)
    return f'{int(d[-1][0]):02d}.{int(d[-1][1]):02d}.{d[-1][2]}' if d else ''

def last_period(t):
    q = re.findall(r'Q([1-4]) (20\d\d)', t)
    m = re.findall(r'[–-]\s*(\d{1,2})\.(20\d\d)', t) or re.findall(r'\b(\d{1,2})\.(20\d\d)\b', re.sub(r'\d{1,2}\.\d{1,2}\.20\d\d', '', t))
    if m: return f'{m[-1][1]}-{int(m[-1][0]):02d}'
    if q: return f'{q[-1][1]}-Q{q[-1][0]}'
    y = re.findall(r'[–-]\s*(20\d\d)\b', t)
    return y[-1] if y else ''

def next_cycle(d):
    n = date(d.year, d.month, CYCLE_DAY)
    return n if n > d else (date(d.year + (d.month == 12), d.month % 12 + 1, CYCLE_DAY))

def due(fam, cad, tr, checked):
    if cad == 'once': return ''
    if tr in (1, 2) or cad == 'monthly': return next_cycle(TODAY).strftime('%d.%m.%Y')
    if fam == 'company':  # annual reports by 31.03, quarters by end of the second month after quarter end
        for d in (date(2027, 4, CYCLE_DAY), date(2027, 6, CYCLE_DAY), date(2027, 9, CYCLE_DAY), date(2027, 12, CYCLE_DAY)):
            if d > TODAY: return d.strftime('%d.%m.%Y')
    if cad == 'quarterly': return date(2027, 3, CYCLE_DAY).strftime('%d.%m.%Y')
    return date(2027, 4, CYCLE_DAY).strftime('%d.%m.%Y')  # annual publications: checked in the April cycle, then yearly

# today's control (09.12.2026): figures compared with the source in this session
CHECKED_TODAY = [r'PS\b', r'NA\b', r'DEBT_AGG', r'\bPRI\b', r'LBM', r'INSINV', r'EXR', r'\bMF\b', r'\bBR\b', r'BOP', r'ZAHAV', r'MASAV',
                 r'CHEQUES', r'CARDS', r'ATM', r'BKN', r'BIR_MRTG', r'api\.cbs\.gov\.il', r'גמל-נט|פנסיה-נט|ביטוח-נט', r'תאונות דרכים',
                 r'דוחות מבוקרים של הרשויות', r'כלי רכב חדשים העולים', r'קרסו']
# fixed in phase 2 (09.12.2026): BFR_99 reads whole with a real CSV parser; CBS series ids saved in gen/api_series.json;
# HNP is not a BoI flow (label only). Live status of every API source now comes from gen/fetch_compare.json.
BROKEN = {}

FETCH = {}
_fc = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fetch_compare.json')
_fs = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'api_series.json')
if os.path.exists(_fc) and os.path.exists(_fs):
    _reg = {s['id']: s.get('registry', []) for s in json.load(open(_fs, encoding='utf8'))['series']}
    _run = json.load(open(_fc, encoding='utf8'))
    _day = (_run.get('ran_at') or '')[:10]
    _day = '.'.join(reversed(_day.split('-'))) if _day else ''
    _rank = {'fail': 0, 'stopped': 1, 'new': 2, 'revised': 3, 'changed': 3, 'unknown': 4, 'current': 5}
    for _r in _run['rows']:
        for _rid in _reg.get(_r['id'], []):
            _o = FETCH.get(_rid)
            if not _o or _rank[_r['status']] < _rank[_o['fetch_status']]:
                FETCH[_rid] = {'fetch_status': _r['status'], 'fetch_id': _r['id'], 'day': _day, 'why': _r.get('why')}

def apply_fetch(rec):
    f = FETCH.get(rec['id'])
    if not f: return rec
    rec['last_checked'], rec['check_kind'], rec['fetch_status'] = f['day'], 'מול המקור', f['fetch_status']
    if f['fetch_status'] == 'fail': rec['status'], rec['broken_why'] = 'broken', f['why']
    elif f['fetch_status'] in ('new', 'revised', 'stopped'): rec['status'] = 'stale'
    elif rec['status'] == 'broken': rec['status'] = 'current'; rec.pop('broken_why', None)
    return rec

def apply_manual(rec):
    """Manual fields win over the heuristics. Published press is never rescanned (rule of 09.12.2026):
    a press item with a fixed period is closed; the monthly press scan only looks for NEW items."""
    m = rec.get('manual') or {}
    for k, v in m.items():
        rec[k] = v
    if rec['family'] == 'press' and rec['status'] == 'needs_date' and 'status' not in m:
        rec['status'] = 'closed'
    # a filing that names its reporting quarter is dated by that quarter (Q3 2026 -> current until the next filing window)
    if rec['family'] == 'company' and rec['status'] == 'needs_date' and 'status' not in m and re.search(r'Q[1-4] 20\d\d', str(rec.get('last_period') or '') + ' ' + rec['label']):
        rec['status'] = 'current'; rec['pub_date_quality'] = 'quarter'
    return rec

def main():
    ix = open(os.path.join(SITE, 'gen', 'home', 'source.html'), encoding='utf8').read()
    cards = C.index_cards(ix)
    raw = asyncio.run(harvest([c['file'] for c in cards]))
    hub = set()
    for t, u in raw.get('connected.html', []): hub.update(C.units(t))
    reg = {}
    for c in cards:
        for t, url in raw[c['file']]:
            cat = C.classify(t)
            if cat in ('int', 'oth'): continue
            for un in C.units(t):
                e = reg.setdefault(un, {'unit': un, 'label': t[:300], 'url': url, 'cat': cat, 'dq': C.date_q(t), 'dashboards': []})
                if c['file'] not in e['dashboards']: e['dashboards'].append(c['file'])
                if url and not e['url']: e['url'] = url
    # headline importance: a source whose publisher (and date, when the KPI shows one) appears in a KPI card of its dashboard
    kpi_of = {}
    for f, kp in KP.items():
        for k in kp:
            for un, e in reg.items():
                if f not in e['dashboards']: continue
                pub = C.canon_pub(C.first_seg(e['label']))
                if len(pub) < 2 or pub not in k: continue
                kd = set(re.findall(r'\d{1,2}\.\d{1,2}\.20\d\d|\b20\d\d\b', k)); ld = set(re.findall(r'\d{1,2}\.\d{1,2}\.20\d\d|\b20\d\d\b', e['label']))
                if re.search(r'\d{1,2}\.\d{1,2}\.20\d\d', k) and not (kd & ld): continue
                kpi_of.setdefault(un, []).append((f, k[:160]))
    old = {}
    p = os.path.join(HERE, 'registry.json')
    if os.path.exists(p):
        old = {e['unit']: e for e in json.load(open(p, encoding='utf8'))['sources']}
    out = []
    for un, e in sorted(reg.items()):
        t = e['label']; fam = family(t, e['cat'], e['dq'], e['url']); tr = tier(t, e['cat'], fam); cad = cadence(t, fam)
        pd, pq = pub_date(t); pl = pulled(t)
        imp = 3 if (un in hub or len(e['dashboards']) >= 2 or un in kpi_of) else (2 if fam in ('api', 'company', 'gov') else 1)
        chk, kind = '', 'לא נבדק'
        if any(re.search(rx, t) for rx in CHECKED_TODAY) and fam in ('api', 'company'):
            chk, kind = '09.12.2026', 'מול המקור'
        elif pl:
            chk, kind = pl, 'מול המקור'
        status = 'closed' if cad == 'once' else 'current'
        for rx, why in BROKEN.items():
            if re.search(rx, t): status = 'broken'; e['broken_why'] = why
        if pq in ('year', 'none') and fam != 'api': status = status if status == 'broken' else ('needs_date' if cad != 'once' or imp == 3 else status)
        sid = hashlib.md5(un.encode()).hexdigest()[:8]
        rec = {'id': sid, 'unit': un, 'family': fam, 'tier': tr, 'publisher': C.canon_pub(C.first_seg(t)),
               'dashboards': e['dashboards'], 'importance': imp, 'importance_basis': ('KPI' if un in kpi_of else 'hub/≥2 dashboards') if imp == 3 else 'family default',
               'cadence': cad, 'pub_date': pd, 'pub_date_quality': pq, 'last_period': last_period(t), 'last_checked': chk,
               'check_kind': kind, 'next_due': due(fam, cad, tr, chk), 'status': status, 'url': e['url'], 'label': t}
        if 'broken_why' in e: rec['broken_why'] = e['broken_why']
        if un in kpi_of: rec['kpis'] = [f'{f}: {k}' for f, k in kpi_of[un][:4]]
        o = old.get(un, {})
        for k in ('manual', 'note', 'fetch'):  # never overwrite manual fields
            if k in o: rec[k] = o[k]
        out.append(apply_fetch(apply_manual(rec)))
    # pinned sources (19.12.2026): additions whose source is not in a page's source list (wave 4) live in registry_extra.json;
    # they are kept on every rebuild, with the last check carried over from the previous registry
    px = os.path.join(HERE, 'registry_extra.json')
    if os.path.exists(px):
        have = {r['unit'] for r in out}
        for e in json.load(open(px, encoding='utf8')):
            if e['unit'] in have: continue
            o = old.get(e['unit'], {}); rec = dict(e)
            for k in ('last_checked', 'check_kind', 'last_period', 'pub_date', 'status', 'manual', 'note', 'fetch'):
                if k in o: rec[k] = o[k]
            rec['next_due'] = due(rec['family'], rec['cadence'], rec['tier'], rec['last_checked'])
            out.append(apply_manual(rec))
    meta = {'built': TODAY.strftime('%d.%m.%Y'), 'cycle_day': CYCLE_DAY, 'count': len(out),
            'doc': 'One entry per unique source (census unit). family: api/gov/company/research/press. tier 1=BoI+CBS, 2=other official, 3=company filings, 4=research, 5=press. importance 3 headline (hub or ≥2 dashboards), 2 body, 1 context. check_kind: מול המקור / מלוח הפרסומים / לא נבדק.'}
    json.dump({'meta': meta, 'sources': out}, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    # upgrade queue: KPI cards whose only matched sources are research/press, or with no matched source and an estimate marker
    by = {}
    for r in out:
        for k in r.get('kpis', []): by.setdefault(k, []).append(r)
    q = []
    for f, kp in KP.items():
        for k in kp:
            key = f'{f}: {k[:160]}'; rs = by.get(key, [])
            if rs and min(r['tier'] for r in rs) >= 4:
                q.append({'dashboard': f, 'kpi': k[:160], 'why': 'נשען על מחקר או עיתונות בלבד', 'sources': [r['publisher'] for r in rs]})
            elif not rs and re.search(r'🟠|🔴', k):
                q.append({'dashboard': f, 'kpi': k[:160], 'why': 'אומדן בלי מקור מזוהה', 'sources': []})
    json.dump({'built': meta['built'], 'items': q}, open(os.path.join(HERE, 'upgrade_queue.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('registry', len(out), 'sources · upgrade queue', len(q))

if __name__ == '__main__':
    main()
