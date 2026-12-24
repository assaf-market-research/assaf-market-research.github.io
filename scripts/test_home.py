#!/usr/bin/env python3
"""Gate of the home page (22.12.2026). Fails when, on any of 12 screens: something is cut or overflows, the page scrolls
(a phone lying on its side may scroll), the source numbers do not add up to the census, a link is dead, motion runs on a phone,
the terms or sources windows do not open from their addresses, a market page has no way home, or the app cannot open it offline.

    python3 scripts/test_home.py [SITE_DIR]"""
import functools, glob, http.server, json, os, re, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CEN = json.load(open(os.path.join(ROOT, 'gen', 'sources.json'), encoding='utf8')); N = {d['file'][:-5]: d['n'] for d in CEN['dash']}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_error(self, code, message=None, explain=None):   # as GitHub Pages does: 404.html for an address that does not exist
        f = os.path.join(ROOT, '404.html')
        if code != 404 or not os.path.exists(f): return super().send_error(code, message, explain)
        d = open(f, 'rb').read(); self.send_response(404); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://localhost:{srv.server_port}/'; ERR = []
def check(ok, m):
    if not ok: ERR.append(m); print('FAIL', m)
for _x in re.findall(r"'\./([^'?]+)", re.search(r'CORE = \[(.*?)\]', open(os.path.join(ROOT, 'sw.js'), encoding='utf8').read(), re.S).group(1)):
    check(os.path.exists(os.path.join(ROOT, _x)), f'sw.js lists {_x}, which does not exist')
FIT = '''()=>{const W=innerWidth,H=innerHeight,B=document.querySelector('#web').getBoundingClientRect(),r=[],vis=e=>e.getClientRects().length&&getComputedStyle(e).visibility!='hidden';
for(const e of document.querySelectorAll('h1,.st,.tt p,.cat>button,.cat h2,.all,.all h2,.sb,.cats:not(.has) .nm a,.cat.on .mk a,.gh,.gh b,.gh small,.gl button,.sp,.sp span,.np,.np *')){if(!vis(e))continue;const b=e.getBoundingClientRect(),h=e.matches('h1,.st,.tt p');
if(b.left<-1||b.right>W+1||(!h&&(b.top<B.top-2||b.bottom>B.bottom+2)))r.push('out: '+e.innerText.slice(0,24));if(e.scrollWidth>e.clientWidth+2&&e.clientWidth&&!e.matches('.gl button'))r.push('cut: '+e.innerText.slice(0,24))}
for(const s of document.querySelectorAll('.cats:not(.has) .cat')){const R=s.getBoundingClientRect();for(const a of s.querySelectorAll('.nm a')){const z=a.getBoundingClientRect();if(z.height&&z.bottom>R.bottom+1)r.push('name: '+a.innerText)}}
const c=document.querySelector('#cats').getBoundingClientRect(),last=document.querySelector('.cat:last-of-type').getBoundingClientRect();if(!document.querySelector('.cats.has')&&B.bottom-last.bottom>B.height*.16)r.push('list leaves '+Math.round(B.bottom-last.bottom)+'px empty');
return {r,s:document.documentElement.scrollHeight-H,o:document.documentElement.scrollWidth-W}}'''
SUM = '''()=>({g:[...document.querySelectorAll('.gh small')].filter(e=>e.getClientRects().length).reduce((s,e)=>s+ +e.querySelector('.n').textContent,0),l:[...document.querySelectorAll('.gl .n')].reduce((s,e)=>s+ +e.textContent,0),m:[...document.querySelectorAll('.cat.on .mk a[data-k]')].map(e=>[e.dataset.k,+e.querySelector('bdi').textContent]),p:[...document.querySelectorAll('.cat.on .sp b')].reduce((s,e)=>s+ +e.textContent,0)})'''
CONSENT = "try{sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'}catch(e){}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
    def page(w, h, phone, signed=True, **k):
        c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=phone, has_touch=phone, service_workers='block', **k); (c.add_init_script(CONSENT) if signed else None); g = c.new_page()
        g.on('pageerror', lambda e: check(False, f'{w}x{h}: script error {str(e)[:90]}')); return c, g
    for w, h, ph in ((2560, 1300, 0), (1920, 950, 0), (1440, 900, 0), (1366, 650, 0), (1280, 720, 0), (1024, 768, 0), (820, 1180, 1), (768, 1024, 1), (430, 932, 1), (390, 664, 1), (360, 640, 1), (844, 390, 1)):
        c, g = page(w, h, bool(ph)); g.goto(B + 'index.html'); g.wait_for_timeout(2200); lying = h < 541; at = f'{w}x{h}'
        def fit(where):
            v = g.evaluate(FIT)
            for x in v['r'][:3]: check(False, f'{at} {where}: {x}')
            check(v['o'] <= 0 and (lying or v['s'] <= 0), f'{at} {where}: scrolls {v["s"]}, sideways {v["o"]}')
        fit('rest'); small = w <= 900 or lying
        if small: check(g.evaluate("()=>getComputedStyle(document.querySelector('canvas')).display") == 'none', f'{at}: motion on a phone')
        for i in range(7):
            q = g.locator(f'.cat >> nth={i} >> .pm'); q.tap() if ph else q.click()
            if not ph: g.mouse.move(w / 2, 5)
            g.wait_for_timeout(500 if small else 3700); fit(f'category {i + 1}'); v = g.evaluate(SUM); tot = sum(N[k] for k, _ in v['m'])
            check(all(N[k] == n for k, n in v['m']), f'{at} category {i + 1}: market numbers {v["m"]}')
            check((v['p'] if small else v['g']) == tot and (small or v['l'] == tot), f'{at} category {i + 1}: sources {v["g"]}/{v["l"]}/{v["p"]} of {tot}')
            if not small:
                for k in range(g.locator('.cat.on .mk a[data-k]').count()):
                    a = g.locator('.cat.on .mk a[data-k]').nth(k); a.hover(); g.wait_for_timeout(60); v = g.evaluate(SUM); n = N[a.get_attribute('data-k')]
                    check(v['g'] == n == v['l'], f'{at}: market {a.get_attribute("data-k")} shows {v["g"]}/{v["l"]} of {n}')
        if not small:
            g.click('.all'); g.wait_for_timeout(1500); fit('connected'); check(g.locator('.nl strong').inner_text() != '', f'{at}: no link shown')
        c.close()
    # links, addresses, the way to a market and back
    c, g = page(1440, 900, False); g.goto(B + 'index.html'); hrefs = set(g.evaluate("()=>[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))"))
    for h in hrefs:
        if not re.match(r'mailto:|https?:|tel:', h): check(os.path.exists(os.path.join(ROOT, re.sub(r'[?#].*', '', h))), f'dead link {h}')
    for h, d in (('d-legal', 'legal'), ('h-legal', 'legal'), ('d-trust', 'read'), ('sources', 'src')):
        g.goto('about:blank'); g.goto(B + 'index.html#' + h); g.wait_for_timeout(500); check(g.locator(f'#g-{d}').is_visible(), f'#{h} does not open its window')
    for gid in re.findall(r'"(g-\w+)":', open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()):
        g.goto('about:blank'); g.goto(B + 'index.html#' + gid); g.wait_for_timeout(300); check(g.locator('.cat.on').count() == 1, f'#{gid} does not open its category')
    c.close()
    for w, h, ph in ((1440, 900, False), (390, 844, True)):
        c, g = page(w, h, ph)
        for f in [k + '.html' for k in N] + ['plans-map.html']:
            g.goto(B + f); g.wait_for_timeout(700); check(g.locator('.hb-home').first.is_visible(), f'{f} {w}: no home link'); check(g.locator('nav.sector.sbd').count() == 0, f'{f}: picker')
            g.evaluate('scrollTo(0,2600)'); g.wait_for_timeout(450)
            for _ in range(8):  # the header and the floating button settle after the jump
                ok = g.evaluate('''()=>[...document.querySelectorAll('.hb-home,.hfab')].some(e=>{const r=e.getBoundingClientRect();return r.width&&r.top>=0&&r.bottom<=innerHeight&&[.3,.5,.8].some(k=>{const x=document.elementFromPoint(r.left+r.width*k,r.top+r.height/2);return x&&e.contains(x)})})''')
                if ok: break
                g.wait_for_timeout(300)
            check(ok, f'{f} {w}: after scrolling there is no way home')
            check(g.evaluate('document.documentElement.scrollWidth-innerWidth') <= 0, f'{f} {w}: sideways scroll')
        c.close()
    # first visit: the approval of the terms is at the bottom of the home page, whole and in sight, and every market waits for it (23.12.2026)
    BAR = """()=>{const o=document.querySelector('#ok'),r=o.getBoundingClientRect(),f=[];if(o.hidden||!r.height)return ['the approval is missing'];if(r.bottom>innerHeight+1||r.top<innerHeight*.5)f.push('not at the bottom '+Math.round(r.top)+'-'+Math.round(r.bottom));
for(const e of o.querySelectorAll('p,button')){const z=e.getBoundingClientRect();if(!z.height)continue;if(z.left<-1||z.right>innerWidth+1||z.bottom>innerHeight+1||e.scrollWidth>e.clientWidth+2)f.push('cut '+e.innerText.slice(0,20));if(e.tagName=='BUTTON'){const h=document.elementFromPoint(z.left+z.width/2,z.top+z.height/2);if(h!==e&&!e.contains(h))f.push('covered '+e.innerText)}}return f}"""
    for w, h, ph in ((2560, 1300, 0), (1920, 950, 0), (1440, 900, 0), (1366, 650, 0), (1280, 720, 0), (1024, 768, 0), (820, 1180, 1), (430, 932, 1), (390, 664, 1), (360, 640, 1)):
        c, g = page(w, h, bool(ph), signed=False); g.goto(B + 'index.html'); g.wait_for_timeout(2000); at = f'{w}x{h} before approval'
        check('index.html' in g.url, f'{at}: sent away from the home page'); v = g.evaluate(FIT)
        for x in v['r'][:3] + g.evaluate(BAR): check(False, f'{at}: {x}')
        check(v['o'] <= 0 and v['s'] <= 0, f'{at}: scrolls {v["s"]}/{v["o"]}'); c.close()
    for ph in (False, True):
        for f in ('food.html', 'connected.html', 'plans-map.html'):
            c, g = page(390 if ph else 1440, 844 if ph else 900, ph, signed=False); g.goto(B + f); g.wait_for_timeout(1300)
            check('index.html' in g.url and g.locator('#okh').inner_text() != '', f'{f}: opens without an approval ({g.url[-40:]})'); q = g.locator('#agree'); q.tap() if ph else q.click(); g.wait_for_timeout(1300)
            check('/' + f in g.url, f'{f}: after the approval landed on {g.url[-40:]}'); g.goto(B + 'index.html'); g.wait_for_timeout(700); check(g.locator('#ok').is_hidden(), f'{f}: asked again after the approval'); c.close()
    # no entry page (24.12.2026): the file is gone, nothing leads to it, and an old address lands on the home page
    check(not os.path.exists(os.path.join(ROOT, 'enter.html')), 'enter.html is back')
    for f in [x for q in ('*.html', '*/*.html', '*.js', '*.webmanifest', 'uni/*') for x in glob.glob(os.path.join(ROOT, q)) if '/gen/' not in x and '/scripts/' not in x and os.path.isfile(x)]:
        check('404' in os.path.basename(f) or 'enter.html' not in open(f, encoding='utf8', errors='ignore').read(), f'{os.path.relpath(f, ROOT)}: leads to enter.html')
    c, g = page(1440, 900, False, signed=False); g.goto(B + 'enter.html?to=cars'); g.wait_for_timeout(1300); check('index.html?to=cars' in g.url, 'an old entry link does not reach the home page'); c.close()
    c = b.new_context(viewport={'width': 1440, 'height': 900}); c.add_init_script(CONSENT); g = c.new_page(); g.goto(B + 'index.html'); check(g.evaluate('Promise.race([navigator.serviceWorker.ready.then(()=>1),new Promise(r=>setTimeout(()=>r(0),60000))])'), 'the installed app does not install: a file on its list is missing')
    for _ in range(60):
        if g.evaluate("caches.keys().then(async k=>k.length?(await (await caches.open(k[0])).keys()).length:0)") >= 50: break
        g.wait_for_timeout(500)
    g.wait_for_timeout(1500); srv.shutdown(); srv.server_close(); g2 = c.new_page()
    try: g2.goto(B + 'index.html', timeout=15000); g2.wait_for_timeout(1500); check(g2.locator('.cat h2').count() == 8 and g2.evaluate("document.fonts.check('300 30px \"Heebo\"','אבג')"), 'offline: the home page does not open whole')
    except Exception as e: check(False, 'offline: ' + str(e)[:120])
    b.close()
print('GATE home', 'PASS' if not ERR else f'FAIL ({len(ERR)})'); sys.exit(1 if ERR else 0)
