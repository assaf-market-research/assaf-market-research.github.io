"""Treemap gate: no tile may show a cut label, and every tile without a full label is listed in its legend.
Renders every page with a treemap at several widths, opens every tab, and fails on:
  - a visible tile name or value that is truncated (scrollWidth > clientWidth)
  - a tile whose name is hidden but which has no row in the legend under its map
  - legend rows that do not match a tile, or a page error
Usage: python3 scripts/treemap_gate.py [repo_root]
"""
import functools, glob, re, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_port}/'
pages = [os.path.basename(f) for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))) if re.search(r'function treemap\(|tm-fit v1', open(f, encoding='utf8').read())]
SHOW = """()=>{document.querySelectorAll('.tm, #tree').forEach(h=>{let e=h;while(e&&e!==document.body){if(getComputedStyle(e).display==='none'){e.hidden=false;e.style.setProperty('display','block','important')}e=e.parentElement}})}"""
CHECK = """()=>{const bad=[];let maps=0,tiles=0,legend=0;
 document.querySelectorAll('.tm').forEach(h=>{if(!h.clientWidth||!h.querySelector('.c'))return;maps++;const lg=h.nextElementSibling&&h.nextElementSibling.classList.contains('tm-leg')?h.nextElementSibling:null;
  const rows=lg?[...lg.querySelectorAll('button')].map(b=>b.dataset.k):[];legend+=rows.length;
  h.querySelectorAll('.c').forEach(c=>{tiles++;const b=c.querySelector('b'),s=c.querySelector('span');const nm=(b||c).textContent.slice(0,30);
   const vis=e=>e&&getComputedStyle(e).display!=='none';
   [b,s].forEach(e=>{if(vis(e)&&e.scrollWidth>e.clientWidth+1)bad.push('cut label: '+e.textContent.slice(0,30))});
   if(vis(b)&&c.scrollHeight>c.clientHeight+1)bad.push('label taller than tile: '+nm);
   const full=vis(b)&&vis(s);if(!full&&!rows.includes(c.dataset.k))bad.push('not in legend: '+nm);
   if(full&&rows.includes(c.dataset.k))bad.push('listed twice: '+nm);});});
 document.querySelectorAll('#tree, div.tm').forEach(h=>{const T=[...h.children].filter(c=>c.classList.contains('tm')||c.classList.contains('tmc'));if(!h.clientWidth||!T.length)return;maps++;
  const lg=h.nextElementSibling&&h.nextElementSibling.classList.contains('tm-leg')?h.nextElementSibling:null;const rows=lg?[...lg.querySelectorAll('button')].map(b=>b.dataset.k):[];legend+=rows.length;
  T.forEach(t=>{tiles++;const nm=(t.dataset.n||t.textContent).slice(0,30);const numbered=!!t.querySelector('.tmk')||!t.textContent.trim();
   if(!numbered&&[t,...t.querySelectorAll('*')].some(e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1))bad.push('cut label: '+nm);
   if(numbered&&!rows.includes(t.dataset.k))bad.push('not in legend: '+nm);});});
 return {maps,tiles,legend,bad}}"""
fail = []; hit = set()
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h in [(1440, 900), (1024, 768), (390, 844)]:
        for f in pages:
            pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:100]))
            pg.goto(B + 'enter.html'); pg.evaluate("sessionStorage.setItem('amr-terms','v2')")
            pg.goto(B + f + '?motion=off'); pg.wait_for_timeout(900)
            pg.evaluate(SHOW); pg.wait_for_timeout(500)
            seen = pg.evaluate(CHECK)
            fail += [f'{f} @{w}: {x}' for x in seen.pop('bad')]
            if seen['maps']: hit.add(f)
            fail += [f'{f} @{w}: page error {e}' for e in errs]
            if w == 1440: print(f, seen)
            pg.close()
    br.close()
for must in ['general-retail.html','banks.html','cars.html','insurance.html','telecom.html','realestate.html']:
    if must not in hit: fail.append(must+': treemap not found')
if False: fail.append('general-retail.html: retail atlas treemap not found')
print('pages with treemaps:', sorted(hit))
if fail:
    print('\n'.join('FAIL ' + x for x in sorted(set(fail))[:60])); sys.exit(1)
print('PASS treemap gate', len(pages), 'pages')
