#!/usr/bin/env python3
"""Entry page domain map (21.12.2026): every tile's number and label stay inside the tile at 6 widths.
The site layer had enlarged the labels (section h3 24px) so they spilled out. Fails on any spill.
Usage: python3 scripts/test_enter_fit.py [site_dir]"""
import asyncio, os, sys
from playwright.async_api import async_playwright
site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
JS = """()=>[...document.querySelectorAll('.groups .c')].flatMap(c=>{const r=c.getBoundingClientRect();return [...c.querySelectorAll('h3,b,.k')].filter(e=>{const q=e.getBoundingClientRect();const x=e.getRange?0:0;
 const rg=document.createRange();rg.selectNodeContents(e);const t=rg.getBoundingClientRect();return t.width>0&&(t.left<r.left-1||t.right>r.right+1||t.top<r.top-1||t.bottom>r.bottom+1)}).map(e=>(c.dataset.g||'?')+':'+e.tagName+':'+e.textContent.trim())})"""
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in ((360, 740), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)):
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.goto('file://' + os.path.abspath(os.path.join(site, 'enter.html')) + '?motion=off'); await pg.wait_for_timeout(4500)
            r = await pg.evaluate(JS); await pg.close()
            if r: bad.append(f'{w}px: ' + ', '.join(r))
        await b.close()
    if bad: print('FAIL entry map labels spill out of their tiles · ' + ' | '.join(bad)); sys.exit(1)
    print('PASS entry map: every number and label inside its tile at 6 widths')
asyncio.run(main())
