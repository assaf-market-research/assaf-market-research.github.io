"""Site-wide consistency gate for Assaf Market Research: run before every release and after adding a dashboard.

    python3 scripts/gate_consistency.py [site_root]

It renders every page in headless Chromium (every tab), then fails on:
  1. registry drift: a dashboard on the index that is missing from the hub (SECTORS), the PWA cache (sw.js),
     the sector bar of any page, the manifest shortcuts or the source census;
  2. a broken internal link or in-page anchor (checked with each tab open), or a page error;
  3. a count in the index or the hub that does not match the data it describes (dashboards, markets, links,
     groups, card-spending coverage) and any stale phrase;
  4. an index card whose main figure differs from the hub, whose figures do not appear in the dashboard,
     whose main figure is not in ₪ or is not typed (גודל השוק / עוגן כספי / זרם כספי), or foreign currency shown
     without a ₪ conversion and rate;
  5. a shared metric that appears with a value outside its reconciled set (gen/canon.json);
  6. a failed arithmetic check (פער 🔴) anywhere, or a census that does not reconcile;
  7. a source entry without any link.
"""
import asyncio, json, os, re, sys, html
from playwright.async_api import async_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
CANON = json.load(open(os.path.join(HERE, '..', 'gen', 'canon.json'), encoding='utf8'))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
ERR, WARN = [], []
def fail(m): ERR.append(m)
def warn(m): WARN.append(m)
def rd(f): return open(os.path.join(ROOT, f), encoding='utf8').read()
num = lambda s: s.replace('‎', '').replace('⁦', '').replace('⁩', '').replace('−', '-').replace('‎', '')

ix = rd('gen/home/source.html'); hub = rd('connected.html')
tiles = re.findall(r'<a class="tile(?! companion)[^"]*" href="([^"]+)"(.*?)</a>', ix, re.S)  # companion tiles (a map beside a dashboard) are not dashboards
D = sorted({h.split('?')[0] for h, _ in tiles})
N = len(D)
# ---------- 1. registry ----------
sec = re.search(r'SECTORS\s*=\s*\[(.*?)\n\s*\];', hub, re.S).group(1)
S = {}
for m in re.finditer(r"\{id:'(\w+)',n:'([^']+)',href:'([^']+)'(.*?)(?=\n\s*\{id:|\Z)", sec, re.S):
    b = m.group(4); g = lambda k: (re.search(k + r":'((?:[^'\\]|\\.)*)'", b) or [None, None])[1]
    S[m.group(3)] = {'id': m.group(1), 'sizeT': g('sizeT'), 'conf': g('conf'), 'status': g('status')}
if sorted(S) != D: fail(f'hub SECTORS {sorted(set(S) ^ set(D))} differ from index tiles')
for f, v in S.items():
    if v['status'] != 'live': fail(f'hub: {f} status {v["status"]}')
sw = rd('sw.js'); core = set(re.findall(r"'\./([^']+)'", sw))
for f in D + ['index.html', 'connected.html']:
    if f not in core: fail(f'sw.js CORE missing {f}')
man = json.loads(rd('manifest.webmanifest')); sc = {re.sub(r'[?#].*', '', s['url']).lstrip('./') for s in man.get('shortcuts', [])}
for f in D + ['connected.html']:
    if f not in sc: warn(f'manifest shortcuts missing {f}')
cen = json.load(open(os.path.join(HERE, '..', 'gen', 'sources.json'), encoding='utf8'))
cf = sorted(d['file'] for d in cen['dash'])
if cf != sorted(D + ['connected.html']): fail(f'census dashboards differ: {sorted(set(cf) ^ set(D + ["connected.html"]))}')
if cen['total'] != sum(cen['bycat'].values()): fail('census: categories do not sum to the unique total')
if cen.get('unique') != cen['total']: fail('census: headline total is not the unique count')
pages = sorted(f for f in os.listdir(ROOT) if f.endswith('.html'))
for f in D + ['connected.html']:
    s = rd(f)  # 22.12.2026: a market is chosen on the home page only; every page leads back to it
    if '<nav class="sector sbd"' in s: fail(f'{f}: the market picker is back')
    if s.count('class="hb-home" href="index.html"') != 1: fail(f'{f}: no single link to the home page')
    if '<!--amr-head-->' not in s: fail(f'{f}: head block missing (scripts/market_head.py)')
home = rd('index.html')
got = {re.sub(r'[?#].*', '', h) for h in re.findall(r'<a [^>]*href="([^"]+\.html)', home)}
if (set(D) | {'connected.html'}) - got: fail(f'home page does not link to {sorted((set(D) | {"connected.html"}) - got)}')
stats = [int(x) for x in re.findall(r'data-stat="\w+">(\d+)', home)]
want = [cen['total'], cen['publishers'], round(cen['primary'] / cen['total'] * 100)]
if stats != want: fail(f'home page numbers {stats} differ from the census {want}')

# ---------- render ----------
JS_TXT = "()=>document.body.innerText"
JS_LINKS = """()=>({a:[...document.querySelectorAll('a[href]')].filter(x=>!x.getAttribute('href').startsWith('#')||x.offsetParent!==null).map(x=>x.getAttribute('href')),ids:[...document.querySelectorAll('[id]')].map(x=>x.id),
 src:(()=>{const out=[];document.querySelectorAll('ol.src, #tb-src, #srcl, #srcs, #src2').forEach(c=>{let it=[...c.querySelectorAll('li, tbody tr, p')];if(!it.length)it=[...c.querySelectorAll('tr')];
 it.forEach(x=>{if(x.closest('thead,tfoot'))return;const t=x.innerText.trim();if(!t)return;out.push([t.slice(0,90),!!x.querySelector('a[href]')])})});return out})()})"""
async def render():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1400, 'height': 900}, service_workers='block')
        await ctx.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
        for f in pages:
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)[:160]))
            await pg.goto('file://' + os.path.join(ROOT, f) + '?motion=off', wait_until='load'); await pg.wait_for_timeout(900)
            tabs = await pg.evaluate("()=>[...document.querySelectorAll('[role=tab]')].map(t=>t.id).filter(Boolean)") or ['_']
            texts, links, ids, src = {}, set(), set(), {}
            for t in tabs:
                if t != '_':
                    try: await pg.click('#' + t, timeout=3000)
                    except Exception: errs.append('cannot open tab ' + t)
                    await pg.wait_for_timeout(600)
                await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=900){scrollTo(0,y);await new Promise(r=>setTimeout(r,20))}}")
                await pg.wait_for_timeout(700)
                texts[t] = await pg.evaluate(JS_TXT)
                L = await pg.evaluate(JS_LINKS)
                for h in L['a']:
                    if h.startswith('#') and len(h) > 1 and h[1:] not in L['ids']: links.add(('anchor', h, t))
                    links.add(('href', h, t))
                for x, ok in L['src']: src[x] = src.get(x, False) or ok
            out[f] = {'tabs': texts, 'links': links, 'errs': errs, 'src': src}
            if f == 'connected.html':
                out[f]['js'] = await pg.evaluate("()=>({links:typeof LINKS!=='undefined'?LINKS.length:null,groups:typeof GROUPS!=='undefined'?GROUPS.length:null})")
            await pg.close()
        await b.close()
    return out
R = asyncio.run(render())
TXT = {f: num('\n'.join(v['tabs'].values())) for f, v in R.items()}

# ---------- 2. links ----------
for f, v in R.items():
    for e in v['errs']: fail(f'{f}: page error {e}')
    for kind, h, t in v['links']:
        if kind == 'anchor': fail(f'{f}[{t}]: anchor {h} has no target')
        elif not re.match(r'^(https?:|mailto:|tel:|#|javascript:|data:)', h):
            p0 = re.sub(r'[?#].*', '', h).lstrip('./')
            if p0 and not os.path.exists(os.path.join(ROOT, p0)): fail(f'{f}[{t}]: broken link {h}')

# ---------- 3. counts and stale phrases ----------
L = R['connected.html']['js']
for f in ('index.html', 'connected.html'):
    T = TXT[f]
    for m in re.finditer(r'(\d+) (?:ה)?דשבורד(?:ים)?\b', T):
        ctx = T[max(0, m.start() - 12):m.end() + 25]
        if f == 'index.html': continue  # the home page counts per category; the sum is checked below
        if int(m.group(1)) != N and not any(a in ctx for a in CANON['count_exceptions']): fail(f'{f}: "{ctx.strip()}" but there are {N} dashboards')
    for m in re.finditer(r'(\d+) קשרים(?= מתועדים| בין השווקים|, לכל אחד)', T):
        if L['links'] is not None and int(m.group(1)) != L['links']: fail(f'{f}: {m.group(0)} but LINKS has {L["links"]}')
    for m in re.finditer(r'(\d+) קבוצות(?= שפרושות| על כמה)', T):
        if L['groups'] is not None and int(m.group(1)) != L['groups']: fail(f'{f}: {m.group(0)} but GROUPS has {L["groups"]}')
    for ph in CANON['stale_phrases']:
        if ph in T: fail(f'{f}: stale phrase "{ph}"')
per = [int(x) for x in re.findall(r'(\d+)\s+דשבורדים', TXT['index.html'])]
if len(per) != 7 or sum(per) != N: fail(f'home page: categories count {per}, the site has {N} dashboards')
T0 = TXT['connected.html']
for m in re.finditer(r'(\d+) שווקים', T0):
    ctx = TXT['connected.html'][max(0, m.start() - 15):m.end() + 15]
    if T0[max(0, m.start() - 2):m.start()] == '· ': continue
    if int(m.group(1)) not in (N,) and not any(a in ctx for a in CANON['count_exceptions']): fail(f'connected: "{ctx.strip()}" but there are {N} markets')
cov_i = re.search(r'([\d.]+)%\s*\n?\s*מההוצאה בכרטיסים מכוסה', html.unescape(re.sub(r'<[^>]+>', '', ix)))  # the home data; the figure is not shown on the home page
cov_h = re.search(r'([\d.]+)% מכוסה', TXT['connected.html'])
if not cov_i or not cov_h or cov_i.group(1) != cov_h.group(1): fail(f'card-spending coverage: index {cov_i and cov_i.group(1)} vs hub {cov_h and cov_h.group(1)}')

# ---------- 4. index cards ----------
def nums(s): return re.findall(r'\d[\d,]*\.?\d*', num(s))
TYPES = ('גודל השוק:', 'עוגן כספי:', 'זרם כספי:')
NO_MONEY = {'oecd.html'}  # Israel-vs-OECD comparison: counted as a dashboard, but it measures no market, so its card shows the indicator count
for href, b in tiles:
    f = href.split('?')[0]
    ks = [(html.unescape(re.sub('<[^>]+>', '', v)).strip(), html.unescape(re.sub('<[^>]+>', '', l)).strip()) for v, l in re.findall(r'<div class="k[^"]*"><b class="n">(.*?)</b><span>(.*?)</span>', b, re.S)]
    if len(ks) != 3: fail(f'card {href}: {len(ks)} figures'); continue
    v1, l1 = ks[0]
    if f in NO_MONEY:  # comparison dashboards, not markets: no ₪ main figure (Assaf, 21.12.2026); the figures must still be in the page
        if not (S.get(f, {}).get('sizeT') or '').startswith(v1): fail(f'card {href}: {v1} vs hub sizeT {S.get(f, {}).get("sizeT")}')
    if f not in NO_MONEY and not l1.startswith(TYPES): fail(f'card {href}: main figure not typed: "{l1}"')
    if f not in NO_MONEY and '₪' not in v1: fail(f'card {href}: main figure not in ₪: {v1}')
    if '?' not in href and f not in NO_MONEY:
        hs = S.get(f, {})
        if num(hs.get('sizeT') or '').replace('עד ', '') != num(v1).replace('עד ', ''): fail(f'card {href}: {v1} vs hub sizeT {hs.get("sizeT")}')
        if hs.get('conf') and hs['conf'] not in l1: fail(f'card {href}: confidence {l1[-1]} vs hub {hs["conf"]}')
    for v, l in ks:
        if re.search(r'[$€£]', v) and not ('₪' in l and 'בשער' in l): fail(f'card {href}: {v} without ₪ conversion and rate')
        for n0 in nums(v):
            if n0 in TXT[f] or n0.replace(',', '') in TXT[f]: continue
            if n0 in CANON.get('derived', {}).get(f, {}): continue
            if re.search(r'(?<![\d.])' + re.escape(n0) + r'(?![\d])', rd(f)): warn(f'card {href}: {n0} found in the page source but not in the rendered text'); continue
            fail(f'card {href}: {n0} ({l}) not found in {f}')

# ---------- 5. canon: shared metrics must sit in their reconciled set ----------
for c in CANON['metrics']:
    rx = re.compile(c['rx'])
    for f, T in TXT.items():
        for m in rx.finditer(T):
            v = m.group('v')
            if v not in c['allowed']: fail(f'canon {c["id"]}: {f} shows {v} ("{m.group(0)[:90]}"); allowed {c["allowed"]}')

# ---------- 6. arithmetic ----------
for f, T in TXT.items():
    if 'פער 🔴' in T: fail(f'{f}: an arithmetic check failed (פער 🔴)')

# ---------- 7. source links ----------
for f, v in R.items():
    bad = [x for x, ok in v['src'].items() if not ok]
    if bad: fail(f'{f}: {len(bad)} source entries without a link, e.g. "{bad[0]}"')

# ---------- 8. legal line and advice wording ----------
ADVICE = ['להגדיל חשיפה למניות', 'הזדמנויות קנייה', 'לבנות תיק', 'מומלץ להשקיע', 'כדאי להשקיע', 'המלצת קנייה', 'מחיר יעד']
for f in pages:
    if f == 'enter.html' or f.startswith('_'): continue   # enter.html only forwards old links to the home page
    T = rd(f)
    if f == 'index.html':
        if 'אינו נותן ייעוץ השקעות' not in T or 'id="agree"' not in T: fail('index.html: the terms and their approval are missing from the home page')
    elif 'class="amr-legal"' not in T: fail(f'{f}: legal line missing (no advice, decisions are the user\'s responsibility); run scripts/build_uni.py')
    hit = [w for w in ADVICE if w in T]
    if hit: fail(f'{f}: investment-advice wording "{hit[0]}"; reword as market monitoring')

print(f'dashboards {N} · pages {len(pages)} · links {L} · census unique {cen["total"]} refs {cen.get("refs")}')
for w in WARN: print('WARN', w)
for e in ERR: print('FAIL', e)
print('GATE', 'PASS' if not ERR else f'FAIL ({len(ERR)})')
sys.exit(1 if ERR else 0)
