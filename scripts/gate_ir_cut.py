#!/usr/bin/env python3
"""Importer room: a filter that drops "me" must move "me" into the cut (16.12.2026 fault: models tab,
segment filter 'פנאי-יוקרה בינוני', the picker showed Mercedes GLC while the cards still showed the
previous model at 0 and "no competitors"). Usage: gate_ir_cut.py [site dir]  (default /home/claude/site)"""
import asyncio, sys, os, http.server, threading, functools
from playwright.async_api import async_playwright
SITE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
CHROME = os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
H = functools.partial(Q, directory=SITE)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/cars.html'
JS = """(()=>{const sel=document.getElementById('ir-me');const shown=sel.options[sel.selectedIndex]?.text||'';
 const lab=[...document.querySelectorAll('#ir1 *')].find(e=>!e.children.length&&e.textContent.trim()==='אתה');
 let c=lab;for(let i=0;i<4&&c&&c.innerText.length<40;i++)c=c.parentElement;
 return {shown, card:(c?c.innerText:'').replace(/\\n+/g,' | ').slice(0,160)}})()"""
async def main():
    fails = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        for unit, seg in (('md', 'פנאי-יוקרה בינוני'), ('imp', 'ספורט'), ('br', 'טנדר')):
            pg = await b.new_page(viewport={'width': 1440, 'height': 1000})
            await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
            await pg.goto(URL); await pg.wait_for_timeout(2000)
            await pg.click('[data-tab="ir"]'); await pg.wait_for_timeout(4500)
            btn = await pg.query_selector(f'#ir-utabs button[data-u="{unit}"]')
            if not btn: continue
            await btn.click(); await pg.wait_for_timeout(2000)
            await pg.click('#ir-v-sg'); await pg.wait_for_timeout(400)
            await (await pg.query_selector(f"#ir-f-sg label:has-text('{seg}')")).click(); await pg.wait_for_timeout(2500)
            r = await pg.evaluate(JS)
            import re as _re
            nums = [int(x.replace(',', '')) for x in _re.findall(r'\| ([\d,]+) \|', '| ' + r['card'] + ' |')]
            ok = bool(r['shown']) and r['card'].startswith(r['shown']) and bool(nums) and nums[0] > 0
            print(('PASS' if ok else 'FAIL'), unit, seg, '· picker:', r['shown'], '· card:', r['card'])
            if not ok: fails.append(unit)
            await pg.close()
        await b.close()
    print('GATE ir-cut', 'FAIL' if fails else 'PASS'); sys.exit(1 if fails else 0)
asyncio.run(main())
