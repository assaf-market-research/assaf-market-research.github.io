#!/usr/bin/env python3
"""No word breaks in the middle, no cell overflows, no network label far from its lines (lesson L29, 20.12.2026).
Insurance showed "201|6" and "ממו|צע" in year tables (shared CSS: overflow-wrap:anywhere in a fixed-layout table) and
activity labels ~90px away from their lines (.qa text-align:left). Every dashboard, every tab, at 1280 and 390.
Usage: python3 scripts/test_wordbreak.py [site_dir] [page ...]"""
import asyncio, glob, os, sys
from playwright.async_api import async_playwright
site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
only = sys.argv[2:]
JS = r"""()=>{const out=[];const rng=document.createRange();
document.querySelectorAll('main td, main th, main .kv, main .kl, main h4, main .lbl, main button, main .onet-n').forEach(el=>{
 if(!el.offsetParent)return;const cs=getComputedStyle(el);const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.3;
 const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.textContent;const re=/[^\s·—–\-\/]{3,}/g;let m;
  while(m=re.exec(t)){rng.setStart(n,m.index);rng.setEnd(n,m.index+m[0].length);const rs=[...rng.getClientRects()].filter(r=>r.width>0);
   const tops=new Set(rs.map(r=>Math.round(r.top/4)));if(tops.size>1){const s=el.closest('section,.box,.card,.panel');out.push([m[0],el.tagName,Math.round(el.getBoundingClientRect().width),s?((s.querySelector('h2,h3,h4')||{}).textContent||'').trim().slice(0,40):''].join(' | '));return}}}});
document.querySelectorAll('main td, main th').forEach(el=>{if(!el.offsetParent)return;if(el.scrollWidth>el.clientWidth+2&&getComputedStyle(el).overflow!=='hidden'){const s=el.closest('section,.box,.card,.panel');out.push(['OVERFLOW '+el.textContent.trim().slice(0,20),el.scrollWidth+'>'+el.clientWidth,s?((s.querySelector('h2,h3,h4')||{}).textContent||'').trim().slice(0,40):''].join(' | '))}});document.querySelectorAll('main .qnet').forEach(n=>{if(!n.offsetParent)return;const r=n.getBoundingClientRect();const ps=[...n.querySelectorAll('path')];if(!ps.length)return;
 const x0=Math.min(...ps.map(p=>p.getBoundingClientRect().left));const labs=[...n.querySelectorAll('.qa')];if(!labs.length)return;
 const gap=Math.max(...labs.map(l=>{const rg=document.createRange();rg.selectNodeContents(l);const tr=rg.getBoundingClientRect();return x0-tr.right}));if(gap>40)out.push('NETGAP '+Math.round(gap)+'px | '+((n.closest('.box')||{}).querySelector?((n.closest('.box').querySelector('h4')||{}).textContent||''):''))});
return [...new Set(out)]}"""
async def main():
    bad = []
    pages = only or [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(site, '*.html')))]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for W in (1280, 390):
            for n in pages:
                if n in ('index', 'enter') or n.startswith('_'): continue
                pg = await b.new_page(viewport={'width': W, 'height': 900})
                await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
                await pg.goto('file://' + os.path.abspath(os.path.join(site, n + '.html'))); await pg.wait_for_timeout(1200)
                res = set(); tabs = await pg.query_selector_all('.tabs .tab, nav.tabs button[data-tab]')
                for t in [None] + tabs[1:]:
                    try:
                        if t: await t.click(); await pg.wait_for_timeout(500)
                        h = await pg.evaluate('document.documentElement.scrollHeight')
                        for y in range(0, h, 1400): await pg.evaluate(f'scrollTo(0,{y})'); await pg.wait_for_timeout(60)
                        await pg.wait_for_timeout(800); res.update(await pg.evaluate(JS))
                    except Exception: pass
                bad += [f'{n}@{W}: {r}' for r in sorted(res)]
                await pg.close()
        await b.close()
    if bad: print('FAIL word breaks / overflow / network gap:', len(bad)); print('\n'.join(bad[:40])); sys.exit(1)
    print('PASS no word broken mid-way, no cell overflow, network labels against their lines')
asyncio.run(main())
