#!/usr/bin/env python3
"""Build the car-market-only site (car/) from cars.html.

cars.html stays the only copy that is edited by hand. This script derives two pages
on every release, so nothing drifts:
- car/index.html     the entry page: the main entry design (scripts/templates/car_entry.html)
                     filled with numbers read from the rendered car dashboard, plus terms consent;
- car/dashboard.html the car dashboard itself, gated on the same consent key.
A prospective client sees the car market only: no market picker, no home link and no link
to any other page of the site. The build fails if such a link remains.
No manifest and no service worker, so the folder also works as a claude.ai artifact.
Usage: python3 scripts/build_car_standalone.py [repo_root]
"""
import os, re, sys, asyncio

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://assaf-market-research.github.io/'
OUT = os.path.join(ROOT, 'car')

src = open(os.path.join(ROOT, 'cars.html'), encoding='utf8').read()
enter = open(os.path.join(ROOT, 'enter.html'), encoding='utf8').read()
i = enter.find('<ol>', enter.find('id="terms"')); j = enter.find('</ol>', i) + len('</ol>')
assert i > 0 and j > i, 'terms list not found in enter.html'
TERMS = enter[i:j]


def build_dashboard():
    s = src
    # 1. consent: same key as the main site, granted on car/index.html
    gate = re.search(r"<script>/\* terms gate v2.*?</script><noscript>.*?</noscript>", s, re.S)
    assert gate, 'terms gate not found'
    s = s[:gate.start()] + (
        "<script>/* car gate: consent on car/index.html, same key as the main site */(function(){var ok=false;"
        "try{ok=sessionStorage.getItem('amr-terms')==='v2'}catch(e){}if(!ok)ok=(window.name||'').indexOf('amr-terms-v2')>-1;"
        "if(!ok)location.replace('index.html')})()</script><noscript><meta http-equiv=\"refresh\" content=\"0;url=index.html\"></noscript>"
    ) + s[gate.end():]
    # 2. no app install, no service worker
    s = s.replace('<link rel="manifest" href="manifest.webmanifest">', '')
    s, k = re.subn(r"<script>if\('serviceWorker' in navigator\)\{.*?</script>", '', s, count=1, flags=re.S)
    assert k == 1, 'service worker script not found'
    # 3. car market only
    i = s.find('<nav class="sector sbd"'); j = s.find('</nav>', i) + len('</nav>')
    assert i > 0 and j > i, 'market picker not found'
    s = s[:i] + s[j:]
    def link(m):
        cls, href, inner = m.group(1), m.group(2), m.group(3)
        if href.startswith('cars.html'):
            return m.group(0).replace('href="cars.html', 'href="dashboard.html', 1)
        return f'<span class="{cls or ""}">{inner}</span>'
    s = re.sub(r'<a(?: class="([^"]*)")? href="((?:index|[a-z0-9-]+)\.html(?:#[^"]*)?)"[^>]*>(.*?)</a>', link, s, flags=re.S)
    s = s.replace(",[/^\\d+ הדשבורדים|^דשבורד /,'index.html']", '')
    s = re.sub(r'<span class="hb-home">.*?<span>דף הבית</span></span>(<span class="hb-sep"[^>]*>[^<]*</span>)?', '', s, count=1, flags=re.S)
    s = re.sub(r'nav\.sector\.sbd a\[href="[^"]+"\] i\{[^}]*\}', '', s)
    for asset in ('favicon-32.png', 'apple-touch-icon.png', 'icon-192.png'):
        s = s.replace(f'href="{asset}"', f'href="{SITE}{asset}"')
    s = s.replace('</head>', '<style id="car-sa">.hb-home{pointer-events:none}</style></head>', 1)
    assert 'enter.html' not in s and 'manifest.webmanifest' not in s
    left = sorted(set(re.findall(r'href="((?:https://assaf-market-research\.github\.io/)?[a-z0-9-]+\.html[^"]*)"', s)) - {'dashboard.html'})
    left = [l for l in left if not l.startswith('dashboard.html')]
    assert not left, f'links to other pages remain: {left}'
    assert "'index.html']" not in s, 'script-built link to the index remains'
    open(os.path.join(OUT, 'dashboard.html'), 'w', encoding='utf8').write(s)
    print(f'car/dashboard.html built from cars.html · {len(s):,} bytes')


def car_facts():
    """Headline numbers read from the rendered car dashboard, so the entry page always matches it."""
    from playwright.async_api import async_playwright
    chrome = '/usr/bin/google-chrome'
    JS = r"""()=>{const k={};document.querySelectorAll('#kpis .kpi').forEach(e=>{k[e.querySelector('.kl').textContent.trim()]={v:e.querySelector('.kv').textContent.trim(),n:e.querySelector('.kn').textContent.trim()}});
      const t=document.body.innerText;const d=(t.match(/נכון ל-(\d{2}\.\d{2}\.\d{4})/)||[])[1];const y=t.match(/שוק הרכב בישראל · (\d{4})[–-](\d{4})/);
      const i=Y.indexOf(String(new Date().getFullYear()-1));const g={};IMP.names.forEach((n,x)=>{const m=n.startsWith('כלמוביל (')?'כלמוביל':n;g[m]=(g[m]||0)+IMP.units[x][i]});
      return {k,d,y:y?y[1]+'–'+y[2]:null,iy:Y[i],tot:TOTD[i],imp:Object.entries(g).sort((a,b)=>b[1]-a[1])}}"""
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(**({'executable_path': chrome} if os.path.exists(chrome) else {}))
            pg = await b.new_page(viewport={'width': 1440, 'height': 900})
            await pg.add_init_script("sessionStorage.setItem('amr-terms','v2')")
            await pg.goto('file://' + os.path.join(ROOT, 'cars.html')); await pg.wait_for_timeout(2500)
            f = await pg.evaluate(JS); await b.close(); return f
    return asyncio.run(run())


def build_entry():
    f = car_facts(); k = f['k']
    for n in ['צי פעיל (פרטי+מסחרי)', 'גודל שוק הרכב החדש', 'נתח סין במסירות', 'רכב פרטי חדש מחושמל']:
        assert n in k, f'KPI missing on cars.html: {n}'
    deliv = max((l for l in k if l.startswith('מסירות ') and re.search(r'\d{4}', l)), key=lambda l: re.search(r'\d{4}', l).group(0), default=None)  # latest year
    assert deliv and f['d'] and f['y'] and f['tot'] and f['iy'], f'facts missing: {deliv} {f["d"]} {f["y"]} {f["iy"]}'
    num = lambda t: float(re.sub(r'[^0-9.]', '', t))
    yr = lambda note: (re.match(r'(\d{4})', note) or [None, ''])[1]
    fleet = num(k['צי פעיל (פרטי+מסחרי)']['v']); mkt = num(k['גודל שוק הרכב החדש']['v']); dv = int(num(k[deliv]['v']))
    cn = k['נתח סין במסירות']['v'].strip(); ev = k['רכב פרטי חדש מחושמל']['v'].strip()
    cn_y = yr(k['נתח סין במסירות']['n']) or f['y'][-4:]; ev_y = yr(k['רכב פרטי חדש מחושמל']['n'])
    mkt_y = yr(k['גודל שוק הרכב החדש']['n'])
    tot = f['tot']; top = f['imp'][:6]; rest = tot - sum(v for _, v in top)
    cols = ['#D6E2EE', '#E3DCEF', '#D7EAE4', '#EDE1D0', '#E6E3DC', '#DCE6F0', '#EFDCDC']
    fl = [('-520px', '380px', '-28deg', '2.2s'), ('-260px', '420px', '35deg', '1.6s'), ('560px', '360px', '-40deg', '2.4s'),
          ('-540px', '-400px', '30deg', '1.75s'), ('-320px', '-460px', '-45deg', '2.05s'), ('380px', '-440px', '38deg', '1.9s'), ('600px', '-380px', '-32deg', '2.5s')]
    def tile(x, name, v):
        sh = v / tot * 100; dx, dy, r, d = fl[x]; fs = 56 if sh >= 15 else 44 if sh >= 10 else 32
        return (f'<div class="fly tile" style="--dx:{dx};--dy:{dy};--r:{r};--d:{d};flex:{sh:.1f} 1 0;background:{cols[x]}">'
                f'<span class="tno">{x+1:02d}</span><span class="tn" style="font-size:{fs}px">{sh:.0f}%</span>'
                f'<span class="tl" style="font-size:13px">{name}</span></div>')
    row1 = ''.join(tile(x, n, v) for x, (n, v) in enumerate(top[:3]))
    row2 = ''.join(tile(x + 3, n, v) for x, (n, v) in enumerate(top[3:6])) + tile(6, 'כל השאר', rest)
    stat = lambda d, inner, label: f'<div class="fly num" style="--dy:220px;--d:{d}">{inner}<span>{label}</span></div>'
    nums = '\n'.join([
        stat('2.6s', f'<b style="direction:rtl"><i data-to="{fleet/1e6:.1f}" data-dp="1">{fleet/1e6:.1f}</i><small> מיליון</small></b>', 'כלי רכב בצי הפעיל, פרטי ומסחרי'),
        stat('2.72s', f'<b data-to="{dv}">{dv:,}</b>', deliv),
        stat('2.84s', f'<b style="direction:rtl"><bdi dir="ltr"><small>₪</small><i data-to="{mkt}" data-dp="1">{mkt}</i></bdi><small> מיליארד</small></b>',
             f'גודל שוק הרכב החדש{" ב-" + mkt_y if mkt_y else ""}, במחיר מחירון'),
        stat('2.96s', f'<b><i data-to="{num(cn)}" data-dp="1">{num(cn)}</i><small>%</small></b>', f'מהמסירות ממותגים סיניים, {cn_y}'),
    ])
    t = open(os.path.join(ROOT, 'scripts', 'templates', 'car_entry.html'), encoding='utf8').read()
    rep = {'{{DATE}}': f['d'], '{{YEARS}}': f['y'], '{{FLEET_M}}': f'{fleet/1e6:.1f}', '{{CN_Y}}': cn_y, '{{CN}}': cn,
           '{{EV}}': ev, '{{IYR}}': str(f['iy']), '{{ROW1}}': row1, '{{ROW2}}': row2, '{{NUMS}}': nums}
    for a, b in rep.items(): t = t.replace(a, b)
    t = re.sub(r'(<div class="terms" id="terms" hidden>\s*)<ol>.*?</ol>', lambda m: m.group(1) + TERMS, t, count=1, flags=re.S)
    assert '{{' not in t, 'template placeholder left'
    assert not re.search(r'href="(?!https://|#|dashboard\.html)[^"]+"', t), 'entry links outside the car folder'
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(t)
    print(f'car/index.html built · fleet {fleet:,.0f} · {deliv} {dv:,} · market ₪{mkt}B · China {cn} ({cn_y}) · EV {ev} ({ev_y}) · '
          f'importers {f["iy"]}: ' + ', '.join(f'{n} {v/tot*100:.1f}%' for n, v in top))


os.makedirs(OUT, exist_ok=True)
build_dashboard()
build_entry()
