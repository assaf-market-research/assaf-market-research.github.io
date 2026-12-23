#!/usr/bin/env python3
"""Editions (car/, nadlan/): the visitor approves the terms once at the edition's entry; then on every page, at phone, tablet and
desktop width, a real click (a touch on phone and tablet) on the logo, on "דף הבית" and on the floating button opens the home page
with all the categories, and not an entry page. Also: a standalone copy points to the public site, and no other link leaves the folder.
Usage: python3 scripts/test_edition_home.py [SITE_DIR]"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve(d):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{s.server_port}/'
B = serve(ROOT); bad = []; n = 0; PUB = 'https://assaf-market-research.github.io/index.html'
only = lambda base: (lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for d in ('car', 'nadlan'):
        own = [f for f in sorted(os.listdir(os.path.join(ROOT, d))) if f.endswith('.html')]
        A = serve(os.path.join(ROOT, d))
        for w, h in ((390, 844), (820, 1180), (1024, 768), (1440, 900), (1920, 1080)):
            t = w < 900; c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=t, has_touch=t); c.route('**/*', only(B)); g = c.new_page()
            g.goto(f'{B}{d}/index.html'); g.wait_for_timeout(500); g.evaluate("document.getElementById('agree').click();document.getElementById('go').click()")
            g.wait_for_url(lambda u: not u.endswith('/index.html'), timeout=15000)
            for f in own:
                if f == 'index.html': continue
                for sel in ('.hb-brand', '.hb-home', '.hfab'):
                    n += 1
                    try:
                        g.goto(f'{B}{d}/{f}', wait_until='load'); g.wait_for_timeout(500)
                        if sel == '.hfab': g.evaluate('scrollTo(0,document.body.scrollHeight*.4)'); g.wait_for_timeout(500)
                        if sel == '.hfab' and g.locator('.hfab').is_hidden():
                            r = g.locator('.hb-home').bounding_box(); assert r and r['y'] >= 0, 'no way home after scrolling'; continue
                        e = g.locator(sel).first; (e.tap if t else e.click)(timeout=25000); g.wait_for_url(f'{B}index.html', timeout=15000); g.wait_for_timeout(300)
                        x = g.evaluate('document.body.innerText'); assert g.url == f'{B}index.html', f'landed on {g.url}'
                        miss = [k for k in ('התמונה המחוברת', 'מדינה וחברה', 'פיננסים', 'צרכנות ומסחר', 'תעשייה וייצור') if k not in x]; assert not miss, f'categories missing {miss}'
                    except Exception as ex: bad.append(f'{d}/{f} {w} {sel}: {str(ex)[:140]}')
                g.goto(f'{B}{d}/{f}'); g.wait_for_timeout(400)
                out = g.evaluate("()=>[...document.querySelectorAll('a[href]')].filter(a=>!a.matches('.hb-home,.hb-brand,.hfab,.fhome')).map(a=>a.getAttribute('href')).filter(h=>/\\.html/.test(h)&&(!/^http/.test(h)||h.includes('assaf-market')))")
                out = sorted({x for x in out if x.split('?')[0].split('#')[0] not in own})
                if out: bad.append(f'{d}/{f} {w}: links outside {out[:5]}')
                if g.evaluate('document.documentElement.scrollWidth>innerWidth+1'): bad.append(f'{d}/{f} {w}: sideways scroll')
            c.close()
        c = b.new_context(); c.route('**/*', only(A)); c.add_init_script("sessionStorage.setItem('amr-terms','v2')"); g = c.new_page()
        for f in own:
            if f == 'index.html': continue
            g.goto(A + f); g.wait_for_timeout(400)
            if g.evaluate("[...document.querySelectorAll('.hb-home,.hb-brand,.hfab')].map(a=>a.href+a.target)") != [PUB + '_blank'] * 3: bad.append(f'{d}/{f}: standalone copy home link')
        c.close()
    b.close()
print('\n'.join(bad)); print(f'EDITION HOME {"FAIL" if bad else "PASS"} · {n} clicks'); sys.exit(bool(bad))
