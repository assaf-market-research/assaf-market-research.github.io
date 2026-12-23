#!/usr/bin/env python3
"""Build the real-estate-and-construction-only site (nadlan/) from the main pages.

The parent category "נדל״ן ובנייה" for a client who gets this category only:
- nadlan/index.html          entry page (scripts/templates/nadlan_entry.html), numbers read
                             from the rendered dashboards, plus terms consent;
- nadlan/realestate.html     derived from realestate.html
- nadlan/construction.html   derived from construction.html
- nadlan/plans-map.html      derived from plans-map.html
The three pages keep links to each other; every link to another page of the site is removed,
and the market picker shows this category only. Never edit nadlan/ by hand: the main pages
stay the only copy. No manifest and no service worker, so the folder also works as an artifact.
Usage: python3 scripts/build_nadlan_standalone.py [repo_root]
"""
import os, re, sys, asyncio, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edition_home import add_home, home_link, is_home
from edition_assets import copy_assets, set_head_icons, check_folder, version_icons

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://assaf-market-research.github.io/'
OUT = os.path.join(ROOT, 'nadlan')
PAGES = ['realestate.html', 'construction.html', 'plans-map.html']
CAT = 'נדל״ן ובנייה'
CHROME = '/usr/bin/google-chrome'

enter = open(os.path.join(ROOT, 'gen', 'enter_source.html'), encoding='utf8').read()
i = enter.find('<ol>', enter.find('id="terms"')); j = enter.find('</ol>', i) + len('</ol>')
assert i > 0 and j > i, 'terms list not found in enter.html'
TERMS = enter[i:j]


def build_page(name):
    s = open(os.path.join(ROOT, name), encoding='utf8').read()
    gate = re.search(r"<script>/\* terms gate v2.*?</script><noscript>.*?</noscript>", s, re.S)
    assert gate, f'terms gate not found in {name}'
    s = s[:gate.start()] + (
        "<script>/* category gate: consent on index.html of this folder, same key as the main site */(function(){var ok=false;"
        "try{ok=sessionStorage.getItem('amr-terms')==='v2'}catch(e){}if(!ok)ok=(window.name||'').indexOf('amr-terms-v2')>-1;"
        "if(!ok)location.replace('index.html')})()</script><noscript><meta http-equiv=\"refresh\" content=\"0;url=index.html\"></noscript>"
    ) + s[gate.end():]
    s = s.replace('<link rel="manifest" href="manifest.webmanifest">', '')
    s = re.sub(r"<script>if\('serviceWorker' in navigator\)\{.*?</script>", '', s, count=1, flags=re.S)
    # market picker: this category only, no link to the connected page
    s = re.sub(r'<!--amr-head-->.*?<!--/amr-head-->', '', s, flags=re.S)  # the head block belongs to the full site
    if name != 'plans-map.html' and '<nav class="sector sbd"' not in s:  # the pages carry no picker since 22.12.2026; this edition keeps its own, for moving between its three pages
        src = open(os.path.join(ROOT, 'gen', 'home', 'source.html'), encoding='utf8').read()
        pick = re.search(r'<nav class="sector sbd".*?</nav>', src, re.S).group(0).replace(' aria-current="page"', '')
        pick = re.sub(r'<details class="sbd-c[^"]*"(?: open)?>', '<details class="sbd-c on" open>', pick).replace(f'href="{name}"', f'href="{name}" aria-current="page"')
        s = re.sub(r'(<body[^>]*>\n?)', lambda m: m.group(1) + pick + '\n', s, count=1)
    i = s.find('<nav class="sector sbd"')
    if i > 0:
        j = s.find('</nav>', i) + len('</nav>')
        nav = s[i:j]
        cats = re.findall(r'<details class="sbd-c[^"]*" open>.*?</details>', nav, re.S)
        mine = [c for c in cats if f'<span class="t">{CAT}</span>' in c]
        assert len(mine) == 1, f'category block not found in {name}'
        nav = re.sub(r'<div class="sbd-g">.*</div></nav>', '<div class="sbd-g">' + mine[0] + '</div></nav>', nav, flags=re.S)
        nav = re.sub(r'<h2>[^<]*</h2>', f'<h2>{CAT}</h2>', nav, count=1)
        nav = re.sub(r'<span class="r">.*?</span></div>', '</div>', nav, count=1, flags=re.S)
        s = s[:i] + nav + s[j:]
    def link(m):
        cls, href, inner = m.group(1), m.group(2), m.group(3)
        if is_home(cls, href): return home_link(m.group(0))  # logo and "דף הבית" lead to the home page with all categories
        if href.split('?')[0].split('#')[0] in PAGES:
            return m.group(0)
        return f'<span class="{cls or ""}">{inner}</span>'
    s = re.sub(r'<a(?: class="([^"]*)")? href="([a-z0-9-]+\.html(?:[?#][^"]*)?)"[^>]*>(.*?)</a>', link, s, flags=re.S)
    s = re.sub(r'nav\.sector\.sbd a\[href="([^"]+)"\] i\{[^}]*\}', lambda m: m.group(0) if m.group(1) in PAGES else '', s)
    s = s.replace(",[/^\\d+ הדשבורדים|^דשבורד /,'index.html']", '')
    s = add_home(s)
    # links built at run time (business-ties map and the like): keep the text, drop links outside the category
    keep = '|'.join(re.escape(p) for p in PAGES)
    unlink = ("<script>/* category edition: links outside this category become plain text */(function(){var K=/^(" + keep + ")([?#]|$)/;"
              "function f(r){(r||document).querySelectorAll('a[href]').forEach(function(a){if(a.matches('.hb-home,.hb-brand,.hfab'))return;var h=a.getAttribute('href')||'';"
              "if(/^(https:\\/\\/assaf-market-research\\.github\\.io\\/)?[a-z0-9-]+\\.html/.test(h)&&!K.test(h.replace('https://assaf-market-research.github.io/',''))){"
              "var s=document.createElement('span');s.className=a.className;s.innerHTML=a.innerHTML;a.replaceWith(s)}})}"
              "f();new MutationObserver(function(){f()}).observe(document.documentElement,{childList:true,subtree:true})})()</script>")
    assert s.count('</body>') >= 1
    k = s.rfind('</body>'); s = s[:k] + unlink + s[k:]
    assert 'enter.html' not in s and 'manifest.webmanifest' not in s, f'main-site entry left in {name}'
    left = sorted({l for l in re.findall(r'href="((?:https://assaf-market-research\.github\.io/)?[a-z0-9-]+\.html[^"]*)"', s)
                   if l.split('?')[0].split('#')[0] not in PAGES})
    assert not left, f'links to other pages remain in {name}: {left}'
    assert "'index.html']" not in s, f'script-built link to the index remains in {name}'
    assert 'data-goatcounter' in s, f'visit counter missing in {name}'
    s = version_icons(s, ROOT)
    open(os.path.join(OUT, name), 'w', encoding='utf8').write(s)
    print(f'nadlan/{name} built from {name} · {len(s):,} bytes')



def require_logo(path):
    """Every built page carries the brand logo (rule of 21.12.2026): the entry shows logo-horizontal-lg.png,
    the dashboards logo-horizontal.png, and the file sits next to the page."""
    s = open(path, encoding='utf8').read()
    imgs = re.findall(r'<img class="amr-logo" src="(logo-horizontal(?:-lg)?\.png)', s)
    assert imgs, f'brand logo missing in {path}'
    for f in set(imgs):
        assert os.path.exists(os.path.join(os.path.dirname(path), f)), f'logo file {f} missing next to {path}'


def hub_size(sid):
    h = open(os.path.join(ROOT, 'connected.html'), encoding='utf8').read()
    m = re.search(r"\{id:'" + sid + r"',[^{}]*?size:([\d.]+),sizeT:'([^']+)',def:'([^']+)',conf:'([^']+)'", h)
    assert m, f'sector {sid} not found in the hub'
    return float(m.group(1)), m.group(2), m.group(3), m.group(4)


def facts():
    from playwright.async_api import async_playwright
    RE = r"""()=>{const k={};document.querySelectorAll('#kpis .kpi').forEach(e=>{k[e.querySelector('.kl').textContent.trim()]={v:e.querySelector('.kv').textContent.trim(),n:e.querySelector('.kn').textContent.trim()}});
      const t=document.body.innerText;const d=(t.match(/נכון ל-(\d{2}\.\d{2}\.\d{4})/)||[])[1];
      const y0=+((document.querySelector('.lead p')||{}).textContent.match(/מ-(\d{4})/)||[])[1];
      const co=[...document.querySelectorAll('#t-co tbody tr')].filter(r=>r.cells.length&&!/^סה|^סך/.test(r.cells[0].textContent.trim())).length;
      const src=[...document.querySelectorAll('#s11 a[href^="http"]')].map(a=>a.href.split('#')[0]);
      const secs=document.querySelectorAll('main section[id] h3 .no').length;
      return {k,d,y0,co,src,secs}}"""
    CN = r"""()=>({src:[...document.querySelectorAll('#s-src a[href^="http"]')].map(a=>a.href.split('#')[0]),
      secs:[...document.querySelectorAll('main section[id]')].filter(s=>s.querySelector('h3,h2')).length})"""
    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch(**({'executable_path': CHROME} if os.path.exists(CHROME) else {}))
            out = {}
            for name, js in (('realestate.html', RE), ('construction.html', CN)):
                pg = await b.new_page(viewport={'width': 1440, 'height': 900})
                await pg.add_init_script("sessionStorage.setItem('amr-terms','v2')")
                await pg.goto('file://' + os.path.join(ROOT, name)); await pg.wait_for_timeout(3000)
                out[name] = await pg.evaluate(js); await pg.close()
            await b.close(); return out
    return asyncio.run(run())


def census_count(*files):
    """unique sources by the census rules, so the entry page shows the same number as the home page"""
    import subprocess
    return int(subprocess.run([sys.executable, os.path.join(ROOT, 'gen', 'count_sources.py'), *files], check=True, capture_output=True, text=True).stdout.split()[-1])


def build_entry():
    F = facts(); r, c = F['realestate.html'], F['construction.html']; k = r['k']
    need = ['עסקאות דירות, 12 חודשים', 'דירות חדשות שלא נמכרו', 'התחלות בנייה, 4 רבעונים', 'משכנתאות חדשות בחודש']
    for n in need: assert n in k, f'KPI missing on realestate.html: {n}'
    for n in ('d', 'y0', 'co'): assert r.get(n), f'scope fact missing: {n} = {r.get(n)}'
    num = lambda t: float(re.sub(r'[^0-9.]', '', t))
    tx = int(num(k['עסקאות דירות, 12 חודשים']['v'])); unsold = int(num(k['דירות חדשות שלא נמכרו']['v']))
    starts = int(num(k['התחלות בנייה, 4 רבעונים']['v']))
    mort = re.search(r'([\d.]+) מיליארד ב-12 חודשים', k['משכנתאות חדשות בחודש']['n']); assert mort, 'mortgage 12-month total not found'
    mort = float(mort.group(1))
    y1 = int(r['d'][-4:]); years = y1 - r['y0'] + 1
    srcs = census_count('realestate.html', 'construction.html'); secs = r['secs'] + c['secs']
    assert srcs and secs, f'sources {srcs} sections {secs}'
    ne, ne_t, ne_def, ne_conf = hub_size('ne'); cn, cn_t, cn_def, cn_conf = hub_size('cn')
    cols = ['#D6E2EE', '#E3DCEF', '#D7EAE4', '#EDE1D0', '#E6E3DC', '#DCE6F0', '#EFDCDC']
    fl = [('-520px', '380px', '-28deg', '2.2s'), ('-260px', '420px', '35deg', '1.6s'), ('560px', '360px', '-40deg', '2.4s'),
          ('-540px', '-400px', '30deg', '1.75s'), ('-320px', '-460px', '-45deg', '2.05s'), ('380px', '-440px', '38deg', '1.9s'), ('600px', '-380px', '-32deg', '2.5s')]
    def tile(x, val, label, w, fs=40):
        dx, dy, rr, d = fl[x]
        return (f'<div class="fly tile" style="--dx:{dx};--dy:{dy};--r:{rr};--d:{d};flex:{w} 1 0;background:{cols[x]}">'
                f'<span class="tno">{x+1:02d}</span><span class="tn" style="font-size:{fs}px">{val}</span>'
                f'<span class="tl" style="font-size:13px">{label}</span></div>')
    row1 = (tile(0, f'{tx:,}', 'עסקאות דירות ב-12 חודשים', 4) + tile(1, f'{starts:,}', 'התחלות בנייה ב-4 רבעונים', 4)
            + tile(2, f'{unsold:,}', 'דירות חדשות שעוד לא נמכרו', 4))
    row2 = (tile(3, f'{mort:.1f}', 'מיליארד ₪ במשכנתאות חדשות ב-12 חודשים', 4) + tile(4, str(r['co']), 'חברות נסחרות', 2)
            + tile(5, '7', 'מחוזות', 2) + tile(6, str(len(PAGES) - 1), 'דשבורדים ומפה', 2))
    stat = lambda d, inner, label: f'<div class="fly num" style="--dy:220px;--d:{d}">{inner}<span>{label}</span></div>'
    money = lambda v: f'<b style="direction:rtl"><bdi dir="ltr"><small>₪</small><i data-to="{v}" data-dp="{0 if v == int(v) else 1}">{v:g}</i></bdi><small> מיליארד</small></b>'
    nums = '\n'.join([
        stat('2.6s', f'<b data-to="{secs}">{secs}</b>', 'נושאים בשני הדשבורדים'),
        stat('2.72s', money(ne), f'{"אומדן " if ne_t.startswith("~") else ""}גודל שוק הדירות: {ne_def}'),
        stat('2.84s', money(cn), f'{"אומדן " if cn_t.startswith("~") else ""}בנייה ותשתיות: {cn_def}'),
        stat('2.96s', f'<b data-to="{srcs}">{srcs}</b>', 'מקורות, לכל מספר מקור ותאריך'),
    ])
    t = open(os.path.join(ROOT, 'scripts', 'templates', 'nadlan_entry.html'), encoding='utf8').read()
    rep = {'{{DATE}}': r['d'], '{{YEARS}}': f"{r['y0']}–{y1}", '{{TX}}': f'{tx:,}', '{{PUBCO}}': str(r['co']),
           '{{NDASH}}': str(len(PAGES) - 1), '{{ROW1}}': row1, '{{ROW2}}': row2, '{{NUMS}}': nums}
    for a, b in rep.items(): t = t.replace(a, b)
    t = re.sub(r'(<div class="terms" id="terms" hidden>\s*)<ol>.*?</ol>', lambda m: m.group(1) + TERMS, t, count=1, flags=re.S)
    assert '{{' not in t, 'template placeholder left'
    assert '%' not in re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S).replace('100%', ''), 'a share (%) leaked into the entry page'
    assert not re.search(r'href="(?!https://|#)[^"]+"', t), 'entry links outside the folder'
    t = set_head_icons(t, ROOT)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(t)
    shutil.copyfile(os.path.join(ROOT, 'logo-horizontal-lg.png'), os.path.join(OUT, 'logo-horizontal-lg.png'))
    print(f'nadlan/index.html built · as of {r["d"]} · years {r["y0"]}–{y1} · tx {tx:,} · starts {starts:,} · unsold {unsold:,} · '
          f'mortgages ₪{mort}B · listed cos {r["co"]} · sections {secs} · sources {srcs} · ne {ne_t} {ne_conf} · cn {cn_t} {cn_conf}')


def check_entry():
    from playwright.async_api import async_playwright
    JS = """()=>({over:[...document.querySelectorAll('.tn,.num b,.tl,.num span')].filter(e=>{const p=e.closest('.tile,.num');const a=e.getBoundingClientRect(),c=p.getBoundingClientRect();
      return e.scrollWidth>e.clientWidth+1||a.left<c.left-1||a.right>c.right+1}).map(e=>e.textContent.trim().slice(0,24)),hs:document.documentElement.scrollWidth>innerWidth+1})"""
    async def run():
        bad = []
        async with async_playwright() as p:
            b = await p.chromium.launch(**({'executable_path': CHROME} if os.path.exists(CHROME) else {}))
            for w, h in ((360, 780), (390, 844), (430, 932), (768, 1024), (1440, 900), (1920, 1080)):
                pg = await b.new_page(viewport={'width': w, 'height': h})
                await pg.goto('file://' + os.path.join(OUT, 'index.html')); await pg.wait_for_timeout(5000)
                r = await pg.evaluate(JS); await pg.close()
                if r['over'] or r['hs']: bad.append((w, r))
            await b.close()
        return bad
    bad = asyncio.run(run())
    assert not bad, f'entry page overflow: {bad}'
    print('nadlan/index.html layout check: no overflow at 360/390/430/768/1440/1920')


os.makedirs(OUT, exist_ok=True)
copy_assets(ROOT, OUT)
for p in PAGES: build_page(p)
build_entry()
for p in PAGES + ['index.html']: require_logo(os.path.join(OUT, p))
print('logo present on every page of nadlan/')
check_folder(OUT, PAGES + ['index.html'], ROOT)
check_entry()
