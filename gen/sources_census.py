"""Source census for the Assaf Market Research index.

Renders every dashboard linked from index.html in headless Chromium, reads the
source registry of each one (ol.src, #tb-src, #srcl, #srcs, #src2), dedupes it,
classifies every entry, writes gen/sources.json and injects the "מונה המקורות"
section plus a per-card source chip into index.html.

Run on every release, after the dashboards are built:
    python3 gen/sources_census.py [repo_root]

Gate: exits non-zero if a dashboard linked from the index has no sources,
if the sum does not reconcile, or if an entry falls into "other".
"""
import asyncio, json, os, re, sys, html
from datetime import date
from playwright.async_api import async_playwright

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
SEL = 'ol.src, #tb-src, #srcl, #srcs, #src2'
JS = r'''(sel)=>{document.querySelectorAll('.sl-pub').forEach(a=>a.remove());const out=[];const seen=new Set();document.querySelectorAll(sel).forEach(c=>{
 let items=[...c.querySelectorAll('li, tbody tr, p')];
 if(!items.length) items=[...c.querySelectorAll('tr')];
 items.forEach(x=>{if(x.closest('thead')||x.closest('tfoot'))return;
   let t=(x.tagName==='TR'?[...x.cells].map(td=>td.innerText.trim()).join(' | '):x.innerText).replace(/\s+/g,' ').trim();
   if(t&&!seen.has(t)){seen.add(t);out.push(t)}})});return out}'''

# ---------- classification ----------
CATS = [  # id, label, colour (distinct, non-bronze)
    ('gov', 'רשמי: בנק ישראל, ממשלה ורגולטורים', '#2459C4'),
    ('oecd', 'בין-לאומי: OECD, Eurostat ו-BIS', '#4AA8DE'),  # 21.12.2026: OECD sources counted apart, own colour
    ('co',  'דוחות ותוצאות חברות', '#14224F'),
    ('res', 'מחקר, דירוגים ונתוני ענף', '#E0A634'),
    ('med', 'משני: תקשורת, פורטלים וממסרים', '#1F8F86'),
]
OFFICIAL = r'בנק ישראל|מבקר המדינה|הביטוח הלאומי|עיריית |ה?למ["״]ס|data\.gov\.il|משרד |רשות |הכנסת|מרכז המחקר|ביטוח לאומי|החשב הכללי|הממונה|הרלב["״]ד|רשות שדות|נתב["״]ג|אתר הנדל|מנהל התכנון|מינהל הרכש|הכונס הרשמי|רמ["״]י|רשם |אגף הכלכלן|^אוצר'
OFFICIAL_ANY = r'פניות הציבור|רפורמה ברישוי|^רת["״]א|^השנתון הסטטיסטי של משטרת|^מפתח התקציב|^פרקליטות המדינה|^מאגר נתוני הפשיעה|^יחידות משטרה|^תשובות חופש מידע'
RESEARCH = r'OECD|^ACEA|^OICA|^Tax Foundation|^המנבר|התאחדות|^מיתר|מרכז טאוב|Franchise Expo|Simply Wall|מרכז הנדל|Duns|Dun.s|D&B|dunsguide|דנסגייד|Coface|KPMG|Euromonitor|Statista|GlobalData|ECDB|Research and Markets|MarketResearch|מכון|אוניברסיט|IBI|סטורנקסט|StoreNext|איגוד|לשכת|Lloyd.s|שב["״]א|Points|BDO|EY |Deloitte|PwC|מידרוג|S&P|מעלות'
RESULTS = r'Q[1-4]\b|תשקיף|FY ?20\d\d|9M 20\d\d|financialreports|רבעון|דוחות|דו["״]?ח (רווח|שנתי|תקופתי|דירקטוריון|כספי)|טבל(ת|אות) (ה)?(רבעונים|דוחות|רווח)|טבלאות הדוחות|9 חודשים|מחצית|הודעת תוצאות|הודעות התוצאות|הודעות תוצאות|מידע כספי|אתר המשקיעים|^מאיה|הודעה לעיתונות|קשרי משקיעים'
PORTALS = r'^(bizportal|ביזפורטל|funder|stockanalysis|sponser|news1|ice|אייס|פואנטה|prnewswire)'
MEDIA = r'JPost|ביזנעס|סרוגים|ויקיפדיה|Wikipedia|Gadgety|גלובס|כלכליסט|TheMarker|דה ?מרקר|\bice\b|אייס|ynet|וואלה|mako|מעריב|ישראל היום|N12|News1|כאן|TV10|Sponser|פואנטה|Moneyplan|אוטו|icar|מלכת הכביש|Times of Israel|Bizportal|ביזפורטל|FUNDER|Funder|PRNewswire|Stockanalysis|דפי זהב|savy|שירות פלוס|יד2|calcalist|globes|walla|bizportal|funder|PORT2PORT|הארץ|דבר|גיקטיים|Geektime|כיפה|בחדרי|JDN|i24|ערוץ|חדשות|Reuters|Bloomberg|CTech|הון|הידברות'
INTERNAL = r'^(עשרת הדשבורדים|\d+ הדשבורדים|דשבורד |התמונה המחוברת)'
PUB_ALIAS = [  # canonical publisher, regex on the first segment
    ('BIS', r'^BIS\b'), ('Eurostat', r'^Eurostat\b'),
    ('בנק ישראל', r'בנק ישראל'), ('הלמ"ס', r'ה?למ["״]ס'), ('data.gov.il', r'data\.gov\.il'),
    ('הכנסת · מרכז המחקר', r'הכנסת|מרכז המחקר'), ('רשות שוק ההון', r'רשות שוק ההון|הממונה'),
    ('D&B / Duns 100', r'Duns|Dun.s|D&B|dunsguide|דנסגייד'), ('Euromonitor', r'Euromonitor'),
    ('Bizportal', r'bizportal|ביזפורטל'), ('FUNDER', r'funder'), ('ice', r'^(ice|אייס)$'),
    ('כלכליסט', r'כלכליסט'), ('גלובס', r'גלובס'), ('TheMarker', r'themarker|דה ?מרקר'),
    ('משרד האוצר', r'משרד האוצר|החשב הכללי'), ('Statista', r'statista'), ('GlobalData', r'globaldata'),
]

def first_seg(t):
    return re.split(r' · | \| |, |,|: | \(', t, maxsplit=1)[0].strip()

def canon_pub(p):
    for name, rx in PUB_ALIAS:
        if re.search(rx, p, re.I):
            return name
    return p

RELAY = r'(?:דרך|via)\s+(?:ה?(?:' + MEDIA.replace('\\b', '') + r'))'
def classify(t):
    p = first_seg(t)
    if re.search(INTERNAL, p):
        return 'int'
    # secondary first: a portal, or any source read through a media relay ("דרך כלכליסט"), is counted as media/portal
    if re.search(PORTALS, p, re.I) or re.search(RELAY, t, re.I):
        return 'med'
    if re.search(r'^(OECD|ITF|Eurostat|BIS)\b|^(הבנק העולמי|קרן המטבע|האו״ם|הנציבות האירופית|IEA$)', p):
        return 'oecd'
    if re.search(r'^(ממשלת בריטניה|EIA$|הלשכה לסטטיסטיקה של קנדה|משרד התחבורה הקוריאני)', p):
        return 'gov'  # official bodies abroad (24.12.2026)
    if re.search(OFFICIAL, p) or re.search(OFFICIAL_ANY, t):
        return 'gov'
    if re.search(RESEARCH, p, re.I):
        return 'res'
    if re.search(MEDIA, p, re.I):
        return 'med'  # a company figure read in a newspaper is secondary too (22.12.2026)
    head = ' | '.join(t.split(' | ')[:2])  # registry tables: skip the period/date columns
    if re.search(RESULTS, head) or re.search(r'רווח(י)? (של|כולל|נקי|שיא)', head):
        return 'co'
    tail = re.search(r'\(([^()]+)\)\s*(·|$)', t)
    tp = tail.group(1) if tail else ''
    if re.search(PORTALS, tp, re.I):
        return 'med'  # company results read through a portal are secondary
    if re.search(MEDIA, p, re.I) or (tp and re.search(MEDIA, tp, re.I)):
        return 'med'
    if re.search(r'^(לאומי|הפועלים|בנק |מזרחי|דיסקונט|הבינלאומי|בזק|פרטנר|סלקום|הוט|HOT|הבורסה|מיטב|מור|אלטשולר|אנליסט|ויקטורי|רמי לוי|שופרסל|וולוו)', p):
        return 'co'
    return 'oth'

DATE_DAY = r'(?<!נמשך )(?<!נשלף )(?<!API, נמשך )\b\d{1,2}\.\d{1,2}\.20\d\d\b'
def date_q(t):
    t2 = re.sub(r'(נמשך|נשלף|עודכן)\s*\d{1,2}\.\d{1,2}\.20\d\d', '', t)
    if re.search(r'\b\d{1,2}\.\d{1,2}\.20\d\d\b', t2):
        return 'day'
    if re.search(r'API|SDMX|api\.|apis\.|CKAN|resource [0-9a-f]{6}|נמשך|נשלף', t):
        return 'api'  # live dataset or live table: the retrieval date and the data period are shown
    if re.search(r'\b(0?[1-9]|1[0-2])\.20\d\d\b|\b(0?[1-9]|1[0-2])/20\d\d\b', t2):
        return 'month'
    return 'year'

SAME = [  # one document that pages cite in different words is one source (22.12.2026)
    (r'Revenue Statistics', 'OECD::Revenue Statistics'),
    (r'Consumption Tax Trends 2026', 'OECD::Consumption Tax Trends 2026'),
    (r'ישראל במספרים ערב ראש השנה|הודעת ערב ראש השנה \(09\.09\.2026\)', 'הלמ"ס::ישראל במספרים, ערב ראש השנה תשפ"ז'),
    (r'הנחיה לכרית הון נגד-מחזורית', 'BIS::ועדת באזל, הנחיה לכרית הון נגד-מחזורית'),
]

def units(t):
    """The counting unit is one document or one dataset. A row from a source table ("s | w | p | d") is keyed on
    its source and content columns; an API row is split into one unit per dataset code, so the same Bank of Israel
    dataset used by five dashboards is one source, not five."""
    for rx, key in SAME:
        if re.search(rx, t):
            return [key]
    pub = canon_pub(first_seg(t))
    if re.search(r'API|SDMX', t):
        head = t.split(' | ')[0]
        codes = re.findall(r'\b[A-Z][A-Z_]{1,}[A-Z0-9_]*\b', re.sub(r'\b(API|SDMX|CKAN|PDF|BOI|CBS|URL|BIS)\b', '', head))
        if codes:
            return [pub + '::' + c for c in sorted(set(codes))]
    cols = t.split(' | ')
    body = ' | '.join(cols[:2]) if len(cols) >= 3 else t
    body = re.sub(r'https?://\S+', '', body)
    body = re.sub(r'(נמשך|נשלף|עודכן)\s*\d{1,2}\.\d{1,2}\.20\d\d', '', body)
    body = re.sub(r'\(?\b\d{1,2}\.\d{1,2}\.20\d\d\b\)?|[🟢🟡🟠🔴]', '', body)
    return [pub + '::' + norm(body)]

def norm(t):
    t = re.sub(r'נמשך \d{1,2}\.\d{1,2}\.\d{4}', '', t)
    return re.sub(r'[\s"״\'׳]+', ' ', t).strip().lower()

# ---------- index parsing ----------
def index_cards(ix):
    """Dashboards = the hub link plus every directory tile (a.tile) on the index. A new tile is counted automatically."""
    cards = [{'file': 'connected.html', 'title': 'התמונה המחוברת', 'color': '#E0A634'}]
    assert 'class="hub-main" href="connected.html"' in ix, 'hub link missing'
    for href, acc, body in re.findall(r'<a class="tile" href="([^"#?]+\.html)[^"]*"[^>]*style="--acc:(#[0-9a-fA-F]{6})">(.*?)</a>', ix, re.S):
        if any(c['file'] == href for c in cards):
            continue
        h3 = re.search(r'<h3>(.*?)</h3>', body, re.S).group(1)
        cards.append({'file': href, 'title': html.unescape(re.sub('<[^>]+>', '', h3)), 'color': acc})
    assert len(cards) > 1, 'no tiles found'
    return cards

SHORT = {'connected.html': 'התמונה המחוברת', 'fashion.html': 'אופנה', 'food.html': 'מזון וקמעונאות',
         'restaurants.html': 'מסעדנות', 'realestate.html': 'נדל״ן', 'cars.html': 'רכב', 'banks.html': 'בנקאות',
         'insurance.html': 'ביטוח ופיננסים', 'telecom.html': 'תקשורת וסלולר', 'tourism.html': 'תיירות ותעופה',
         'payments.html': 'תשלומים', 'capital-markets.html': 'שוק ההון', 'nonbank-credit.html': 'אשראי חוץ-בנקאי',
         'energy.html': 'אנרגיה', 'hitech.html': 'הייטק ויצוא', 'health.html': 'בריאות',
         'government.html': 'ממשלה והכנסת', 'home-electronics.html': 'אלקטרוניקה ובית',
         'logistics-imports.html': 'לוגיסטיקה ויבוא', 'food-producers.html': 'יצרני מזון',
         'defense.html': 'תעשייה ביטחונית', 'education.html': 'חינוך', 'state-revenue.html': 'הכנסות המדינה', 'entertainment.html': 'בידור ותרבות'}

async def harvest(files):
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1400, 'height': 900})
        await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
        for f in files:
            await pg.goto('file://' + os.path.join(ROOT, f), wait_until='load')
            await pg.wait_for_timeout(1200)
            out[f] = await pg.evaluate(JS, SEL)
        await b.close()
    return out

def main():
    ixp = os.path.join(ROOT, 'gen', 'home', 'source.html')  # the home data source; index.html is built from it (scripts/build_home.py)
    ix = open(ixp, encoding='utf8').read()
    cards = index_cards(ix)
    raw = asyncio.run(harvest([c['file'] for c in cards]))
    errors, dash, site, pubs, owners = [], [], {}, set(), {}
    for c in cards:
        items, seen, excluded, mine = [], set(), 0, {}
        for t in raw[c['file']]:
            cat = classify(t)
            if cat == 'int':
                excluded += 1
                continue
            if cat == 'oth':
                errors.append(f'unclassified in {c["file"]}: {t[:90]}')
            us = [u for u in units(t) if u not in mine]
            if not us:
                continue
            dq = date_q(t)
            for u in us:
                mine[u] = cat
                site.setdefault(u, {'cat': cat, 'dq': dq})
                owners.setdefault(u, set()).add(c['file'])
            items.append([cat, t, len(us), dq])
            pubs.add(canon_pub(first_seg(t)))
        if not items:
            errors.append(f'no sources found in {c["file"]}')
        cnt = {k: sum(1 for v in mine.values() if v == k) for k, _, _ in CATS}
        dash.append({'file': c['file'], 'name': SHORT.get(c['file'], c['title']), 'color': c['color'],
                     'n': len(mine), 'cnt': cnt, 'excl': excluded, 'units': sorted(mine), 'items': items})
    for d in dash:
        d['shared'] = sum(1 for u in d['units'] if len(owners[u]) > 1)
        del d['units']
    total = len(site)
    bycat = {k: sum(1 for v in site.values() if v['cat'] == k) for k, _, _ in CATS}
    if sum(bycat.values()) != total:
        errors.append('category sum does not reconcile with total')
    refs = sum(d['n'] for d in dash)
    dated = {q: sum(1 for v in site.values() if v['dq'] == q) for q in ('day', 'month', 'api', 'year')}
    prim = bycat['gov'] + bycat['oecd'] + bycat['co']
    # coverage from the source registry (phase 5, 09.12.2026): how many unique sources were checked against the source
    cov = None
    rp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'registry.json')
    if os.path.exists(rp):
        from datetime import datetime as _dt
        _R = json.load(open(rp, encoding='utf8'))['sources']
        def _d(x):
            try: return _dt.strptime(x, '%d.%m.%Y').date()
            except (TypeError, ValueError): return None
        _chk = [_d(r.get('last_checked')) for r in _R if r.get('check_kind') == 'מול המקור']
        _chk = [d for d in _chk if d]
        cov = {'n': len(_R), 'src90': sum(1 for d in _chk if (date.today() - d).days <= 90),
               'publist': sum(1 for r in _R if r.get('check_kind') == 'מלוח הפרסומים'),
               'closed': sum(1 for r in _R if r.get('status') == 'closed'),
               'last': max(_chk).strftime('%d.%m.%Y') if _chk else None, 'next': '18 בכל חודש'}
    data = {'asOf': date.today().strftime('%d.%m.%Y'), 'coverage': cov, 'cats': CATS, 'total': total, 'unique': total, 'refs': refs,
            'publishers': len(pubs), 'primary': prim, 'bycat': bycat, 'dated': dated, 'dashboards': len(dash) - 1,
            'excluded': sum(d['excl'] for d in dash), 'dash': dash}
    json.dump(data, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for d in dash:
        print(f'{d["n"]:4} {d["file"]:24} {d["cnt"]}')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'undated_sources.txt'), 'w', encoding='utf8') as fh:
        fh.write('# Sources with no publication day or month - work queue (generated by sources_census.py)\n')
        for d in dash:
            for cat, t, n, dq in d['items']:
                if dq == 'year':
                    fh.write(f'{d["file"]}\t{t}\n')
    print('UNIQUE', total, 'REFS', refs, 'PUBLISHERS', len(pubs), 'PRIMARY', prim, bycat, 'DATED', dated)
    if errors:
        print('\n'.join('GATE: ' + e for e in errors))
        sys.exit(1)
    open(ixp, 'w', encoding='utf8').write(inject(ix, data))
    import subprocess  # headline counts on index + enter follow the census in the same run
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sync_counts.py'), ROOT], check=True)

# ---------- index injection ----------
def chip_inject(ix, data):
    for d in data['dash']:
        ix = re.sub(r'(<span class="srcchip" data-f="' + re.escape(d['file']) + r'">)[^<]*(</span>)', lambda m: m.group(1) + f'{d["n"]} מקורות' + m.group(2), ix)
    return ix

def inject(ix, data):
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sources_census.tpl.html'), encoding='utf8').read()
    block = tpl.replace('/*@@DATA@@*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    block = block.replace('@@TOTAL@@', str(data['total'])).replace('@@ASOF@@', data['asOf'])
    block = '<!--SRC-CENSUS:START-->' + block + '<!--SRC-CENSUS:END-->'
    assert '<!--SRC-CENSUS:START-->' in ix, 'census marker missing in index.html'
    ix = re.sub(r'<!--SRC-CENSUS:START-->.*?<!--SRC-CENSUS:END-->', lambda m: block, ix, flags=re.S)
    return chip_inject(ix, data)

if __name__ == '__main__':
    main()
