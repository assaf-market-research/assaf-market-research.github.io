#!/usr/bin/env python3
"""L38 (22.12.2026): every tap on the entry button gets an answer, on every entry page.
On 5 phone sizes: a tap without approval shows what is missing; after ticking, one tap opens the next page once, also with impatient taps;
after Back the button still works; a hanging font server blocks nothing. On a desktop the same. The approved look is not touched.
Usage: python3 scripts/test_entry_tap.py [site_dir]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
SITE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); B = f'http://localhost:{srv.server_port}/'
ENTRY = [(e, n) for e, n in (('index.html', 'index.html'), ('enter.html', 'index.html'), ('enter.html?to=food', 'food.html'), ('car/index.html', 'car/dashboard.html'), ('nadlan/index.html', 'nadlan/realestate.html'), ('police/index.html', 'police/dashboard.html')) if os.path.exists(os.path.join(SITE, e.split('?')[0]))]
PHONES = [(320, 568), (360, 640), (390, 664), (430, 932), (844, 390)]
fails = []
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def open_(w, h, phone, hang=False):
            c = await b.new_context(viewport={'width': w, 'height': h}, has_touch=phone, is_mobile=phone, reduced_motion='no-preference' if w == 360 or not phone else 'reduce', service_workers='block')
            async def ext(r):
                if hang and 'fonts' in r.request.url: return   # never answered: a font server that hangs
                try: await r.abort()
                except Exception: pass
            await c.route(lambda u: 'localhost' not in u, ext)
            return c, await c.new_page()
        for e, n in ENTRY:
            for w, h in PHONES:
                tag = f'{e} {w}x{h}'; c, pg = await open_(w, h, True, hang=(w == 390)); hits = []
                pg.on('request', lambda r: hits.append(r.url) if r.is_navigation_request() else None)
                try:
                    await pg.goto(B + e, wait_until='commit'); await pg.wait_for_function("document.getElementById('go')", timeout=5000); await pg.wait_for_timeout(4500 if w == 360 else 600)   # one size with the full entrance motion
                    async def tap(sel):
                        u = await pg.evaluate("s=>{const e=document.querySelector(s);e.scrollIntoView({block:'center',behavior:'instant'});const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);return [x,y,!!t&&(t===e||e.contains(t))]}", sel)
                        if not u[2]: fails.append(f'{tag}: {sel} is covered')
                        await asyncio.wait_for(pg.touchscreen.tap(u[0], u[1]), 4)
                    t0 = await pg.inner_text('#hint'); await tap('#go'); await pg.wait_for_timeout(200)
                    if await pg.inner_text('#hint') == t0: fails.append(f'{tag}: tap without approval gets no answer'); continue
                    if 'amr-terms' in await pg.evaluate("window.name+(sessionStorage.getItem('amr-terms')?'amr-terms':'')"): fails.append(f'{tag}: approved without the box')
                    await tap('#agree'); hits.clear()
                    await pg.evaluate("()=>{const e=document.getElementById('go');e.addEventListener('click',()=>setTimeout(()=>{e.click();e.click()},0),{once:true})}")
                    await tap('#go')
                    await pg.wait_for_url(lambda x: x.split('?')[0].split('#')[0] == B + n, timeout=5000, wait_until='commit'); await pg.wait_for_timeout(500)
                    if pg.url.split('?')[0].split('#')[0] != B + n: fails.append(f'{tag}: sent back to {pg.url}')
                    if sum(x.split('?')[0] == B + n for x in hits) != 1: fails.append(f'{tag}: page loaded {hits}')
                    if '?' not in e and e != 'index.html':
                        await pg.go_back(wait_until='commit'); await pg.wait_for_timeout(4500 if w == 360 else 1000)   # the button flies in for 3 s
                        if not await pg.evaluate("document.getElementById('agree').checked"): await tap('#agree')
                        await tap('#go'); await pg.wait_for_url(lambda x: x.split('?')[0].split('#')[0] == B + n, timeout=5000, wait_until='commit')
                except Exception as x: fails.append(f'{tag}: {type(x).__name__} {str(x).splitlines()[0][:110]}')
                finally: await c.close(); print('  ', tag, flush=True) if '-v' in sys.argv else None
            c, pg = await open_(1440, 900, False)
            try:
                await pg.goto(B + e); await pg.wait_for_timeout(3000)
                async def click(sel):
                    r = await pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}", sel); await pg.mouse.click(*r)
                t0 = await pg.inner_text('#hint'); await click('#go'); await pg.wait_for_timeout(200)
                if pg.url.split('?')[0].endswith(n) and e != 'index.html' and not await pg.query_selector('#go'): fails.append(f'{e} desktop: entered without approval')
                if not await pg.query_selector('label.flash') or await pg.inner_text('#hint') == t0: fails.append(f'{e} desktop: click without approval gets no answer')
                await click('#agree'); await click('#go'); await pg.wait_for_url(lambda x: x.split('?')[0].split('#')[0] == B + n, timeout=5000, wait_until='commit')
            except Exception as x: fails.append(f'{e} desktop: {type(x).__name__} {str(x).splitlines()[0][:110]}')
            await c.close()
        await b.close()
    print('FAIL entry tap (' + str(len(fails)) + ')\n  ' + '\n  '.join(fails[:12]) if fails else f'PASS entry tap: every tap answered on {len(ENTRY)} entries, {len(PHONES)} phone sizes and a desktop')
asyncio.new_event_loop().run_until_complete(main()); sys.stdout.flush(); os._exit(1 if fails else 0)
