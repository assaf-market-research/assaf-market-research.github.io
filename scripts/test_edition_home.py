#!/usr/bin/env python3
"""Client editions (car/, nadlan/): on every page, at phone, tablet and desktop width, a real click (a touch on phone and tablet) on the logo, on "דף הבית"
and on the floating button (page scrolled) opens the entry page of the same folder, and entering again needs one click.
Also: no link to a page outside the folder. Usage: python3 scripts/test_edition_home.py [SITE_DIR]"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://127.0.0.1:{srv.server_port}/'; bad = []; n = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for d in ('car', 'nadlan'):
        own = [f for f in sorted(os.listdir(os.path.join(ROOT, d))) if f.endswith('.html')]
        for f in own:
            if f == 'index.html': continue
            for w, h in ((390, 844), (820, 1180), (1024, 768), (1440, 900), (1920, 1080)):
                c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 900, has_touch=w < 900); c.route('**/*', lambda r: r.continue_() if r.request.url.startswith(B) else r.abort())
                c.add_init_script("sessionStorage.setItem('amr-terms','v2')"); g = c.new_page()
                for sel in ('.hb-brand', '.hb-home', '.hfab'):
                    n += 1
                    try:
                        g.goto(f'{B}{d}/{f}', wait_until='load'); g.wait_for_timeout(500)
                        if sel == '.hfab': g.evaluate('scrollTo(0,document.body.scrollHeight*.4)'); g.wait_for_timeout(500)
                        if sel == '.hfab' and g.locator('.hfab').is_hidden():
                            r = g.locator('.hb-home').bounding_box(); assert r and r['y'] >= 0, 'no way home after scrolling'; continue
                        (g.locator(sel).first.tap if w < 900 else g.locator(sel).first.click)(timeout=6000); g.wait_for_url(f'{B}{d}/index.html', timeout=8000)
                        if sel == '.hb-brand': assert g.locator('#agree').is_checked(), 'terms asked again'; g.evaluate("document.getElementById('go').click()"); g.wait_for_url(lambda u: not u.endswith('index.html'), timeout=8000)
                    except Exception as e: bad.append(f'{d}/{f} {w} {sel}: {str(e)[:140]}')
                g.goto(f'{B}{d}/{f}'); g.wait_for_timeout(500)
                out = g.evaluate("()=>[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>/\\.html/.test(h)&&(!/^http/.test(h)||h.includes('assaf-market')))")
                out = sorted({x for x in out if x.split('?')[0].split('#')[0] not in own}); 
                if out: bad.append(f'{d}/{f} {w}: links outside {out[:5]}')
                hs = g.evaluate('document.documentElement.scrollWidth>innerWidth+1')
                if hs: bad.append(f'{d}/{f} {w}: sideways scroll')
                c.close()
    b.close()
print('\n'.join(bad)); print(f'EDITION HOME {"FAIL" if bad else "PASS"} · {n} clicks'); sys.exit(bool(bad))
