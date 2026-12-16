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
 const sel=document.getElementById('ir-me');const shown=sel.options[sel.selectedIndex]?.text||'';const first=sel.options[0]?.text||'';
 const lab=[...document.querySelectorAll('#ir1 *')].find(e=>!e.children.length&&e.textContent.trim()==='אתה');
 let c=lab;for(let i=0;i<4&&c&&c.innerText.length<40;i++)c=c.parentElement;
 const card=(c?c.innerText:'').replace(/\\n+/g,' | ');
 const n=((card.match(/\\| ([\\d,]+) \\|/)||[])[1]||'0').replace(/,/g,'');
 return {f,k,sh,tm,shown,first,card:card.slice(0,50),n:+n}})()"""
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
                nopt = await pg.evaluate(f"document.querySelectorAll('#ir-f-{fid} label').length")
                # every option of propulsion, vehicle type and group (16.12.2026: petrol gave a wrong result); second and last elsewhere
                for opt in (range(nopt) if fid in ('fu', 'kind', 'sg') else (1, -1)):
                    await v.click(); await pg.wait_for_timeout(300)
                    labs = await pg.query_selector_all(f'#ir-f-{fid} label')
                    if len(labs) < 2: await pg.mouse.click(5, 5); break
                    lab = labs[opt]; name = (await lab.inner_text()).replace('\n', ' ')[:28]
                    await lab.click(); await pg.wait_for_timeout(1400); await pg.mouse.click(5, 5); await pg.wait_for_timeout(300)
                    r = await pg.evaluate(GET); checks += 1
                    if fid == 'fu': print(unit, name, '| me', r['shown'], r['n'], '| first', r['first'], '| total', r['f'])
                    nums = {x: num(r[x]) for x in ('f', 'k', 'sh', 'tm')}
                    same = len({x for x in nums.values() if x is not None}) == 1
                    empty = nums['f'] == 0
                    meok = empty or (r['shown'] and r['card'].startswith(r['shown']) and r['n'] > 0)
                    # with no manual pick, "me" is the largest player in the cut (the first in the picker), except where the
                    # largest is the no-importer bucket or personal import, which "me" skips
                    if not empty and fid not in ('imp', 'md', 'br') and r['shown'] != r['first'] and not re.match(r'^(ללא יבואן|יבוא אישי|לא זמין|לא ידוע)', r['first']):
                        bad.append(f'{unit} {fid} [{name}] default me={r["shown"]} but largest in the cut={r["first"]}')
                    if not (same and meok):
                        bad.append(f'{unit} {fid} [{name}] {nums} picker={r["shown"]} card={r["card"]}')
                    await pg.click('#ir-reset'); await pg.wait_for_timeout(1200)
                    back = (await pg.evaluate(GET))['shown']
                    if back != base: bad.append(f'{unit} {fid} [{name}] after reset picker={back}, expected {base}')
        # reported case: models tab, private + electric -> XPeng G6 (largest electric private model Jan–Nov 2026)
        await pg.click('#ir-utabs button[data-u="md"]'); await pg.wait_for_timeout(1500); await pg.click('#ir-reset'); await pg.wait_for_timeout(1200)
        for fid, lab in (('kind', 'רכב פרטי'), ('fu', 'חשמלי')):
            await pg.click('#ir-v-' + fid); await pg.wait_for_timeout(300)
            await (await pg.query_selector(f"#ir-f-{fid} label:has-text('{lab}')")).click(); await pg.wait_for_timeout(1400); await pg.mouse.click(5, 5)
        r = await pg.evaluate(GET); checks += 1
        print('case electric+private:', r['shown'], '/', r['first'], '/', r['card'][:40])
        if not (r['shown'] == r['first'] and r['card'].startswith(r['shown']) and r['n'] > 0): bad.append(f'electric+private: me={r["shown"]} largest={r["first"]}')
        await b.close()
    for x in bad: print('FAIL', x)
    if errs: print('FAIL page errors', errs[:3])
    ok = not bad and not errs
    print(f'GATE ir-filters {"PASS" if ok else "FAIL"} · {checks} filter checks')
    sys.exit(0 if ok else 1)
asyncio.run(main())
