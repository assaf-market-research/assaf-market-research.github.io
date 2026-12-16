#!/usr/bin/env python3
"""Importer room, every filter in both tabs (importers, models): after choosing the second option of a filter,
 - the filter summary, "מי אתה ומול מי", market share and the segment map all count the same number of vehicles;
 - the "you" card names the player shown in the picker and has vehicles in the cut;
 - after "reset", the player chosen before the filter is back.
Usage: gate_ir_filters.py [site dir] [page]   (default /home/claude/site cars.html)"""
import asyncio, sys, os, re, http.server, threading, functools
from playwright.async_api import async_playwright
SITE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
PAGE = sys.argv[2] if len(sys.argv) > 2 else 'cars.html'
CHROME = os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/{PAGE}'
GET = """(()=>{const tx=id=>(document.getElementById(id)?.innerText||'');
 const f=(tx('ir-fsum').match(/([\\d,]+) כלים בתקופה/)||[])[1];
 const k=(tx('ir1').match(/סה"כ בחיתוך: ([\\d,]+)/)||[])[1];
 const sh=(tx('ir8').match(/מתוך כלל ([\\d,]+) הכלים/)||[])[1];
 const tm=(tx('ir-tmleg').match(/סה"כ\\s*([\\d,]+)/)||[])[1];
 const sel=document.getElementById('ir-me');const shown=sel.options[sel.selectedIndex]?.text||'';
 const lab=[...document.querySelectorAll('#ir1 *')].find(e=>!e.children.length&&e.textContent.trim()==='אתה');
 let c=lab;for(let i=0;i<4&&c&&c.innerText.length<40;i++)c=c.parentElement;
 const card=(c?c.innerText:'').replace(/\\n+/g,' | ');
 const n=((card.match(/\\| ([\\d,]+) \\|/)||[])[1]||'0').replace(/,/g,'');
 return {f,k,sh,tm,shown,card:card.slice(0,50),n:+n}})()"""
num = lambda s: int(s.replace(',', '')) if s else None
async def main():
    bad = []; checks = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        pg = await b.new_page(viewport={'width': 1440, 'height': 1000}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
        await pg.goto(URL); await pg.wait_for_timeout(2500)
        if await pg.query_selector('[data-tab="ir"]'): await pg.click('[data-tab="ir"]')
        await pg.wait_for_timeout(5000)
        fids = await pg.evaluate("[...document.querySelectorAll('#ir2 [id^=ir-v-]')].map(e=>e.id.slice(5))")
        for unit in ('imp', 'md'):
            await pg.click(f'#ir-utabs button[data-u="{unit}"]'); await pg.wait_for_timeout(2000)
            await pg.click('#ir-reset'); await pg.wait_for_timeout(1200)
            base = (await pg.evaluate(GET))['shown']
            for fid in fids:
                v = await pg.query_selector('#ir-v-' + fid)
                if not v or not await v.is_visible(): continue
                for opt in (1, -1):                      # the second option and the last one (often a small one)
                    await v.click(); await pg.wait_for_timeout(300)
                    labs = await pg.query_selector_all(f'#ir-f-{fid} label')
                    if len(labs) < 2: await pg.mouse.click(5, 5); break
                    lab = labs[opt]; name = (await lab.inner_text()).replace('\n', ' ')[:28]
                    await lab.click(); await pg.wait_for_timeout(1400); await pg.mouse.click(5, 5); await pg.wait_for_timeout(300)
                    r = await pg.evaluate(GET); checks += 1
                    nums = {x: num(r[x]) for x in ('f', 'k', 'sh', 'tm')}
                    same = len({x for x in nums.values() if x is not None}) == 1
                    empty = nums['f'] == 0
                    meok = empty or (r['shown'] and r['card'].startswith(r['shown']) and r['n'] > 0)
                    if not (same and meok):
                        bad.append(f'{unit} {fid} [{name}] {nums} picker={r["shown"]} card={r["card"]}')
                    await pg.click('#ir-reset'); await pg.wait_for_timeout(1200)
                    back = (await pg.evaluate(GET))['shown']
                    if back != base: bad.append(f'{unit} {fid} [{name}] after reset picker={back}, expected {base}')
        await b.close()
    for x in bad: print('FAIL', x)
    if errs: print('FAIL page errors', errs[:3])
    ok = not bad and not errs
    print(f'GATE ir-filters {"PASS" if ok else "FAIL"} · {checks} filter checks')
    sys.exit(0 if ok else 1)
asyncio.run(main())
