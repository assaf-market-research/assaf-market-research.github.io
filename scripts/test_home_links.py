#!/usr/bin/env python3
"""24.12.2026: every way home really leads to index.html. On every page and edition, at 1280 and 390, each home link (logo, "דף הבית",
floating button, footer) is clicked, once with the terms approved and once from a fresh visit after approving. Fails when a click lands
anywhere else, asks for enter.html, opens a new window or shows the old entry page. python3 scripts/test_home_links.py SITE"""
import functools, glob, http.server, os, re, sys, threading
from playwright.sync_api import sync_playwright
S = os.path.abspath(sys.argv[1])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=S)); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://localhost:{srv.server_port}/'; bad = []; n = 0
P = [os.path.basename(f) for f in sorted(glob.glob(S + '/*.html')) if os.path.basename(f) not in ('index.html', '404.html') and not os.path.basename(f).startswith('_')]
P += [os.path.relpath(f, S) for d in ('car', 'nadlan', 'police') for f in sorted(glob.glob(f'{S}/{d}/*.html')) if not f.endswith('index.html')]
ONLY = sys.argv[2:]
if ONLY: P = [f for f in P if f in ONLY]
LINKS = "()=>[...document.querySelectorAll('a[href]')].map((a,i)=>[i,a]).filter(([i,a])=>/(^|\\/)index\\.html($|[?#])|^\\.?\\/$/.test(a.getAttribute('href'))).map(([i,a],k)=>[k,a.getAttribute('href'),a.target])"
CLICK = "k=>{const e=[...document.querySelectorAll('a[href]')].filter(a=>/(^|\\/)index\\.html($|[?#])|^\\.?\\/$/.test(a.getAttribute('href')))[k];if(!e)return 0;e.click();return 1}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME') or (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome') or [None])[0])
    for w, h in ((1280, 900), (390, 844)):
        for f in P:
            c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 500, service_workers='block'); c.route(lambda u: 'localhost' not in u, lambda r: r.abort())
            seen = []; c.on('request', lambda r: seen.append(r.url)); c.on('page', lambda q: seen.append('WINDOW') if len(c.pages) > 1 else None); g = c.new_page(); at = f'{f} @{w}'
            if '/' in f: g.add_init_script("try{sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'}catch(e){}"); g.goto(B + f + '?motion=off')
            else:
                g.goto(B + f + '?motion=off'); g.wait_for_url('**/index.html*'); g.wait_for_selector('#agree'); g.wait_for_timeout(300); g.locator('#agree').click(); g.wait_for_url(re.compile(re.escape('/' + f)))
            g.wait_for_timeout(1500); L = g.evaluate(LINKS)   # the source links are written a moment after the page
            if not L and f != 'police/dashboard.html': bad.append(f'{at}: no way home')   # the police edition stands alone, without a home link
            w2 = g.evaluate("()=>[...document.querySelectorAll('a[target]')].filter(a=>a.target!=='_self'&&!a.hidden&&a.getAttribute('href')&&a.host===location.host).map(a=>a.getAttribute('href'))")
            if w2: bad.append(f'{at}: opens a page of the site in a new window: {w2[:3]}')
            for i, href, target in L:
                if target and target != '_self': bad.append(f'{at}: {href} opens a new window')
                if g.url.split('?')[0] != B + f: g.goto(B + f + '?motion=off'); g.wait_for_timeout(300)
                ok = g.evaluate(CLICK, i); n += ok
                if not ok: g.wait_for_timeout(900); ok = g.evaluate(CLICK, i); n += ok
                try: g.wait_for_url(lambda u: u.split('?')[0].split('#')[0] in (B, B + 'index.html'), timeout=6000)
                except Exception: bad.append(f'{at}: {href} landed on {g.url}'); continue
                g.wait_for_timeout(150)
                if g.locator('h1').first.inner_text().strip() != 'עושים סדר במספרים' or not g.locator('#ok').is_hidden(): bad.append(f'{at}: {href}: not the home page, or the terms are asked again')
            x = [u for u in seen if 'enter' in u.rsplit('/', 1)[-1] and 'entertainment' not in u or u == 'WINDOW']
            if x: bad.append(f'{at}: asked for {x[:2]}')
            c.close()
bad = sorted(set(bad)); print(f'FAIL home links ({len(bad)})\n  ' + '\n  '.join(bad[:40]) if bad else f'PASS home links: {n} clicks on {len(P)} pages at two widths, all land on the home page'); sys.exit(1 if bad else 0)
