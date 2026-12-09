"""Reconciliation gate: every headline count on the site must agree.

Renders enter.html, index.html and connected.html in Chromium over HTTP and fails
(exit 1) if any of these disagree with the directory and gen/sources.json:
  - dashboards: directory tiles, filter chips (all + each group), every "N דשבורדים",
    "N הדשבורדים" and "N שווקים," headline, the enter page number and its group cards
  - unique sources and publishers: the enter page vs the index census
Usage: python3 scripts/numbers_gate.py [repo_root]
"""
import functools, http.server, json, os, re, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_port}/'
src = json.loads(re.search(r'const D=(\{"asOf".*?\});', open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()).group(1))
fail = []

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.goto(B + 'enter.html?motion=off'); pg.evaluate("sessionStorage.setItem('amr-terms','v2')")
    pg.goto(B + 'index.html?motion=off'); pg.wait_for_timeout(1500)
    ix = pg.evaluate("""()=>{
      const t=[...document.querySelectorAll('a.tile')].filter(a=>!a.classList.contains('companion')&&/^[a-z0-9-]+\\.html$/.test(a.getAttribute('href')));
      const g={};t.forEach(a=>g[a.dataset.g]=(g[a.dataset.g]||0)+1);
      const chips={};document.querySelectorAll('.fbar .fc').forEach(c=>chips[c.dataset.g||'all']=+c.querySelector('.n').textContent);
      return {n:t.length,g,chips,txt:document.body.innerText}}""")
    N = ix['n']
    if ix['chips'].get('all') != N: fail.append(f"index chip 'הכול' {ix['chips'].get('all')} != {N} tiles")
    for k, v in ix['g'].items():
        if ix['chips'].get(k) != v: fail.append(f"index chip {k} {ix['chips'].get(k)} != {v} tiles")
    pages = {'index.html': ix['txt']}
    pg.goto(B + 'connected.html?motion=off'); pg.wait_for_timeout(1500); pages['connected.html'] = pg.evaluate('document.body.innerText')
    pg.goto(B + 'enter.html?motion=off'); pg.wait_for_timeout(800)
    en = pg.evaluate("""()=>({nums:[...document.querySelectorAll('.nums b[data-to]')].map(b=>+b.textContent.replace(/[^0-9]/g,'')),
      cards:[...document.querySelectorAll('.cg .c')].map(c=>[c.querySelector('h3').textContent,+c.querySelector('b').textContent]),
      txt:document.body.innerText})""")
    pages['enter.html'] = en['txt']
    b.close()

for f, t in pages.items():
    for m in re.finditer(r'(?<![\d.,₪])(\d+) (?:ה)?דשבורדים', t):
        if int(m.group(1)) != N: fail.append(f'{f}: "{t[max(0,m.start()-20):m.end()+20].strip()}" says {m.group(1)}, directory has {N}')
    for m in re.finditer(r'(?<![\d.,₪·] )(?<![\d.,₪])(\d+) שווקים[,.]', t):
        if int(m.group(1)) != N: fail.append(f'{f}: "{t[max(0,m.start()-20):m.end()+20].strip()}" says {m.group(1)}, directory has {N}')
if en['nums'] != [N, src['unique'], src['publishers']]:
    fail.append(f"enter numbers {en['nums']} != [{N}, {src['unique']}, {src['publishers']}]")
names = dict(re.findall(r'data-g="([a-z]+)" aria-pressed="[a-z]+">([^<]+?) <span', open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()))
want = sorted((names[k], v) for k, v in ix['g'].items())
if sorted(map(tuple, en['cards'])) != want: fail.append(f"enter group cards {en['cards']} != directory {want}")
if sum(v for _, v in en['cards']) != N: fail.append('enter group cards do not sum to the dashboard count')
if src['unique'] != src['total']: fail.append('census unique != total')
if src.get('dashboards', N) != N: fail.append(f"census counted {src.get('dashboards')} dashboards, directory has {N}")

print('NUMBERS', 'dashboards', N, ix['g'], 'unique', src['unique'], 'publishers', src['publishers'])
if fail:
    print('\n'.join('FAIL ' + x for x in fail)); sys.exit(1)
print('PASS numbers gate')
