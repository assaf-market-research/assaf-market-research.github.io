#!/usr/bin/env python3
"""House frame on every dashboard (lesson L28, 20.12.2026). education.html had kept its own class names, so none of the
site layers reached it: no statement headline, plain KPI text, pill tabs, no numbered nav. This fails if any dashboard
lacks: a statement headline (.lead h2, ≥26px), at least 3 KPI squares (.band .kpi with a border and rounded corners),
a numbered section nav (nav.lk, ≥3 links) and sharp tabs (.tabs .tab, ≥2; police has none by design).
Usage: python3 scripts/test_frame.py [site_dir]"""
import asyncio, glob, os, sys
from playwright.async_api import async_playwright
site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NO_TABS = {'police.html', 'oecd.html', 'world.html'}  # oecd: one consolidated view with a market selector, by Assaf's decision 20.12.2026
SKIP = {'index.html', '404.html', 'plans-map.html'}
JS = r"""()=>{const l=document.querySelector('main .lead h2');const k=[...document.querySelectorAll('main .band .kpi, main .okpis .kpi')];
 const kb=k.filter(x=>{const c=getComputedStyle(x);return parseFloat(c.borderTopWidth)>=1&&parseFloat(c.borderRadius)>=8}).length;
 return {lead:l?parseFloat(getComputedStyle(l).fontSize):0,kpi:kb,nav:document.querySelectorAll('nav.lk a').length,tabs:document.querySelectorAll('.tabs .tab').length}}"""
async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for f in sorted(glob.glob(os.path.join(site, '*.html'))):
            n = os.path.basename(f)
            if n in SKIP or n.startswith('_'): continue
            pg = await b.new_page(viewport={'width': 1280, 'height': 900})
            await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
            await pg.goto('file://' + os.path.abspath(f)); await pg.wait_for_timeout(1200)
            r = await pg.evaluate(JS); await pg.close()
            miss = [k for k, c in (('headline', r['lead'] < 26), ('KPI squares', r['kpi'] < 3), ('numbered nav', r['nav'] < 3), ('tabs', r['tabs'] < 2 and n not in NO_TABS)) if c]
            if miss: bad.append(f'{n}: {", ".join(miss)}')
        await b.close()
    if bad: print('FAIL house frame:', '; '.join(bad)); sys.exit(1)
    print('PASS house frame · every dashboard has the headline, KPI squares, numbered nav and tabs')
asyncio.run(main())
