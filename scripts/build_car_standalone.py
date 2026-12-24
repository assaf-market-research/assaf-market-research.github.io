#!/usr/bin/env python3
"""Build the car-market-only site (car/) from cars.html.

cars.html stays the only copy that is edited by hand. This script derives two pages
on every release, so nothing drifts:
- car/index.html     the entry page: the main entry design (scripts/templates/car_entry.html)
                     filled with numbers read from the rendered car dashboard, plus terms consent;
- car/dashboard.html the car dashboard itself, gated on the same consent key.
A prospective client sees the car market only: no market picker and no link
to another market. The logo and "דף הבית" lead to the home page of the full site (23.12.2026). The build fails if such a link remains.
No manifest and no service worker, so the folder also works as a claude.ai artifact.
Usage: python3 scripts/build_car_standalone.py [repo_root]
"""
import os, re, sys, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edition_home import add_home, home_link, is_home
from edition_assets import copy_assets, set_head_icons, check_folder, version_icons

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://assaf-market-research.github.io/'
OUT = os.path.join(ROOT, 'car')

src = open(os.path.join(ROOT, 'cars.html'), encoding='utf8').read()
enter = open(os.path.join(ROOT, 'gen', 'enter_source.html'), encoding='utf8').read()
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
    s = re.sub(r'<!--amr-head-->.*?<!--/amr-head-->', '', s, flags=re.S)  # the head block belongs to the full site
    i = s.find('<nav class="sector sbd"'); j = s.find('</nav>', i) + len('</nav>') if i > -1 else -1
    if i > 0: s = s[:i] + s[j:]  # no picker in the pages since 22.12.2026
    def link(m):
        cls, href, inner = m.group(1), m.group(2), m.group(3)
        if is_home(cls, href): return home_link(m.group(0))  # logo and "דף הבית" lead to the home page with all categories
        if href.startswith('cars.html'):
            return m.group(0).replace('href="cars.html', 'href="dashboard.html', 1)
        return f'<span class="{cls or ""}">{inner}</span>'
    s = re.sub(r'<a(?: class="([^"]*)")? href="((?:index|[a-z0-9-]+)\.html(?:#[^"]*)?)"[^>]*>(.*?)</a>', link, s, flags=re.S)
    s = s.replace(",[/^\\d+ הדשבורדים|^דשבורד /,'index.html']", '')
    s = re.sub(r'nav\.sector\.sbd a\[href="[^"]+"\] i\{[^}]*\}', '', s)
    for asset in ('favicon-32.png', 'apple-touch-icon.png', 'icon-192.png'):
        s = s.replace(f'href="{asset}"', f'href="{SITE}{asset}"')
    s = add_home(s)
    assert 'enter.html' not in s and 'manifest.webmanifest' not in s
    left = sorted(set(re.findall(r'href="((?:https://assaf-market-research\.github\.io/)?[a-z0-9-]+\.html[^"]*)"', s)) - {'dashboard.html'})
    left = [l for l in left if not l.startswith('dashboard.html')]
    assert not left, f'links to other pages remain: {left}'
    assert "'index.html']" not in s, 'script-built link to the index remains'
    s = version_icons(s, ROOT)
    open(os.path.join(OUT, 'dashboard.html'), 'w', encoding='utf8').write(s)
    copy_assets(ROOT, OUT)
    # the importers tab loads its data file next to the page
    import shutil
    for j in ('cars-ir.json', 'cars-world.json'): shutil.copyfile(os.path.join(ROOT, j), os.path.join(OUT, j))   # importers tab and world tab
    print(f'car/dashboard.html built from cars.html · {len(s):,} bytes')



def require_logo(path):
    """Every built page carries the brand logo (rule of 21.12.2026): the entry shows logo-horizontal-lg.png,
    the dashboards logo-horizontal.png, and the file sits next to the page."""
    s = open(path, encoding='utf8').read()
    imgs = re.findall(r'<img class="amr-logo" src="(logo-horizontal(?:-lg)?\.png)', s)
    assert imgs, f'brand logo missing in {path}'
    for f in set(imgs):
        assert os.path.exists(os.path.join(os.path.dirname(path), f)), f'logo file {f} missing next to {path}'


def car_facts():
    """Scope counts read from the rendered car dashboard (what was collected, not what it shows),
    so the entry page always matches it and reveals no finding."""
    from playwright.async_api import async_playwright
    chrome = '/usr/bin/google-chrome'
    JS = r"""()=>{const k={};document.querySelectorAll('#kpis .kpi').forEach(e=>{k[e.querySelector('.kl').textContent.trim()]={v:e.querySelector('.kv').textContent.trim(),n:e.querySelector('.kn').textContent.trim()}});
      const t=document.body.innerText,html=document.documentElement.innerHTML;
      const d=(t.match(/נכון ל-(\d{2}\.\d{2}\.\d{4})/)||[])[1];const yy=t.match(/שוק הרכב בישראל · (\d{4})[–-](\d{4})/);
      const imp=new Set(IMP.names.map(n=>n.startsWith('כלמוביל (')?'כלמוביל':n)).size;const small=+((html.match(/(\d+) יבואנים קטנים/)||[])[1]||0);
      const lead=(document.querySelector('.lead p')||{}).textContent||'';const lt=(lead.split('גלגלים:')[1]||'').split('.')[0];
      const types=lt.split(/,| ו(?=[א-ת])/).map(x=>x.trim()).filter(Boolean);
      const prop=Object.keys(TECH).flatMap(x=>x.split('/'));
      const pub=[...document.querySelectorAll('#t-qrev tbody tr')].filter(r=>r.cells.length&&!/^סה|^סך/.test(r.cells[0].textContent.trim())).length;  // companies in the quarterly-report table (p5)
      const s19=document.getElementById('s19');const srcs=s19?new Set([...s19.querySelectorAll('a[href^="http"]')].map(a=>a.href.split('#')[0])).size:0;
      return {k,d,y:yy?yy[1]+'–'+yy[2]:null,years:Y.length,deliv:TOTD.reduce((a,b)=>a+b,0),y0:Y[0],brands:BRAND.names.length,imp,small,
        types:types.length,typesList:types,prop:prop.length,propList:prop,sections:document.querySelectorAll('main section[id^="s"]').length,pub,srcs}}"""
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(**({'executable_path': chrome} if os.path.exists(chrome) else {}))
            pg = await b.new_page(viewport={'width': 1440, 'height': 900})
            await pg.add_init_script("sessionStorage.setItem('amr-terms','v2')")
            await pg.goto('file://' + os.path.join(ROOT, 'cars.html')); await pg.wait_for_timeout(2500)
            f = await pg.evaluate(JS); await b.close(); return f
    return asyncio.run(run())


def census_count(*files):
    """unique sources by the census rules, so the entry page shows the same number as the home page"""
    import subprocess
    return int(subprocess.run([sys.executable, os.path.join(ROOT, 'gen', 'count_sources.py'), *files], check=True, capture_output=True, text=True).stdout.split()[-1])


def build_entry():
    f = car_facts(); f['srcs'] = census_count('cars.html'); k = f['k']
    for n in ['צי פעיל (פרטי+מסחרי)', 'גודל שוק הרכב החדש', 'העברות בעלות ביד שנייה']:
        assert n in k, f'KPI missing on cars.html: {n}'
    for n in ['d', 'y', 'deliv', 'brands', 'imp', 'small', 'types', 'prop', 'sections', 'pub', 'srcs']:
        assert f.get(n), f'scope fact missing: {n} = {f.get(n)}'
    num = lambda t: float(re.sub(r'[^0-9.]', '', t))
    yr = lambda note: (re.match(r'(\d{4})', note) or [None, ''])[1]
    recs = int(num(k['צי פעיל (פרטי+מסחרי)']['v'])); mkt = num(k['גודל שוק הרכב החדש']['v']); mkt_y = yr(k['גודל שוק הרכב החדש']['n'])
    used = int(num(k['העברות בעלות ביד שנייה']['v'])); used_y = yr(k['העברות בעלות ביד שנייה']['n'])
    imps = f['imp'] + f['small']
    cols = ['#D6E2EE', '#E3DCEF', '#D7EAE4', '#EDE1D0', '#E6E3DC', '#DCE6F0', '#EFDCDC']
    fl = [('-520px', '380px', '-28deg', '2.2s'), ('-260px', '420px', '35deg', '1.6s'), ('560px', '360px', '-40deg', '2.4s'),
          ('-540px', '-400px', '30deg', '1.75s'), ('-320px', '-460px', '-45deg', '2.05s'), ('380px', '-440px', '38deg', '1.9s'), ('600px', '-380px', '-32deg', '2.5s')]
    def tile(x, val, label, w, fs):
        dx, dy, r, d = fl[x]
        return (f'<div class="fly tile" style="--dx:{dx};--dy:{dy};--r:{r};--d:{d};flex:{w} 1 0;background:{cols[x]}">'
                f'<span class="tno">{x+1:02d}</span><span class="tn" style="font-size:{fs}px">{val}</span>'
                f'<span class="tl" style="font-size:13px">{label}</span></div>')
    M = lambda n: f'<span style="direction:rtl;unicode-bidi:isolate">{n/1e6:.1f}<small style="font-size:18px"> מיליון</small></span>'
    row1 = (tile(0, f'{recs:,}', 'רשומות רישוי, נספרו אחת-אחת', 5, 40) + tile(1, M(f['deliv']), f'מסירות של רכב חדש מאז {f["y0"]}', 3, 40)
            + tile(2, M(used), f'העברות בעלות ביד שנייה ב-{used_y}', 3, 40))
    row2 = (tile(3, str(imps), 'יבואנים, מהגדולים ועד יבוא אישי', 3, 40) + tile(4, str(f['brands']), 'מותגים', 2, 40)
            + tile(5, str(f['types']), 'סוגי כלי רכב, מאופנוע ועד משאית', 3, 40) + tile(6, str(f['prop']), 'סוגי הנעה', 2, 40))
    stat = lambda d, inner, label: f'<div class="fly num" style="--dy:220px;--d:{d}">{inner}<span>{label}</span></div>'
    nums = '\n'.join([
        stat('2.6s', f'<b data-to="{f["sections"]}">{f["sections"]}</b>', 'נושאים בדשבורד, מהפילוח ועד התחזית'),
        stat('2.72s', f'<b style="direction:rtl"><bdi dir="ltr"><small>₪</small><i data-to="{mkt}" data-dp="1">{mkt}</i></bdi><small> מיליארד</small></b>',
             f'גודל שוק הרכב החדש{" ב-" + mkt_y if mkt_y else ""}, במחיר מחירון'),
        stat('2.84s', f'<b data-to="{f["years"]}">{f["years"]}</b>', f'שנות נתונים, {f["y"]}'),
        stat('2.96s', f'<b data-to="{f["srcs"]}">{f["srcs"]}</b>', 'מקורות, לכל מספר מקור ותאריך'),
    ])
    t = open(os.path.join(ROOT, 'scripts', 'templates', 'car_entry.html'), encoding='utf8').read()
    rep = {'{{DATE}}': f['d'], '{{YEARS}}': f['y'], '{{FLEET_M}}': f'{recs/1e6:.1f}', '{{PUBCO}}': str(f['pub']),
           '{{ROW1}}': row1, '{{ROW2}}': row2, '{{NUMS}}': nums}
    for a, b in rep.items(): t = t.replace(a, b)
    t = re.sub(r'(<div class="terms" id="terms" hidden>\s*)<ol>.*?</ol>', lambda m: m.group(1) + TERMS, t, count=1, flags=re.S)
    assert '{{' not in t, 'template placeholder left'
    assert '%' not in re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S).replace('100%', ''), 'a share (%) leaked into the entry page'
    assert not re.search(r'href="(?!https://|#|dashboard\.html)[^"]+"', t), 'entry links outside the car folder'
    t = set_head_icons(t, ROOT)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(t)
    import shutil
    for lf in ('logo-horizontal-lg.png', 'logo-horizontal.png'):
        shutil.copyfile(os.path.join(ROOT, lf), os.path.join(OUT, lf))
    print(f'car/index.html built · records {recs:,} · deliveries {f["deliv"]:,} since {f["y0"]} · used {used:,} · importers {f["imp"]}+{f["small"]} · '
          f'brands {f["brands"]} · vehicle types {f["types"]} {f["typesList"]} · propulsion {f["prop"]} {f["propList"]} · sections {f["sections"]} · '
          f'years {f["years"]} · sources {f["srcs"]} · public cos {f["pub"]} · market ₪{mkt}B')


def check_entry():
    """Fails the build if a number or label spills out of its box, at phone and desktop widths."""
    from playwright.async_api import async_playwright
    chrome = '/usr/bin/google-chrome'
    JS = """()=>({over:[...document.querySelectorAll('.tn,.num b,.tl,.num span')].filter(e=>{const p=e.closest('.tile,.num');const a=e.getBoundingClientRect(),c=p.getBoundingClientRect();
      return e.scrollWidth>e.clientWidth+1||a.left<c.left-1||a.right>c.right+1}).map(e=>e.textContent.trim().slice(0,24)),hs:document.documentElement.scrollWidth>innerWidth+1})"""
    async def run():
        bad = []
        async with async_playwright() as p:
            b = await p.chromium.launch(**({'executable_path': chrome} if os.path.exists(chrome) else {}))
            for w, h in ((360, 780), (390, 844), (430, 932), (768, 1024), (1440, 900), (1920, 1080)):
                pg = await b.new_page(viewport={'width': w, 'height': h})
                await pg.goto('file://' + os.path.join(OUT, 'index.html')); await pg.wait_for_timeout(5000)
                r = await pg.evaluate(JS); await pg.close()
                if r['over'] or r['hs']: bad.append((w, r))
            await b.close()
        return bad
    bad = asyncio.run(run())
    assert not bad, f'entry page overflow: {bad}'
    print('car/index.html layout check: no overflow at 360/390/430/768/1440/1920')


os.makedirs(OUT, exist_ok=True)
build_dashboard()
build_entry()
for p in ('dashboard.html', 'index.html'): require_logo(os.path.join(OUT, p))
print('logo present on every page of car/')
check_folder(OUT, ['index.html', 'dashboard.html'], ROOT)
check_entry()
