#!/usr/bin/env python3
"""Gate of the logo graphics (23.12.2026). python3 gate_graphics.py SITE_DIR [page ...]   exit 1 on any finding.
Every page and every tab, at 1280 and 390 px, in real Chromium. CHROME = path of the browser."""
import glob, os, sys
from playwright.sync_api import sync_playwright
S = os.path.abspath(sys.argv[1]); want = sys.argv[2:]
EX = os.environ.get('CHROME') or (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome') + [None])[0]
PG = [p for p in sorted(os.path.basename(f)[:-5] for f in glob.glob(S + '/*.html')) if p not in ('index', 'enter') and not p.startswith('_')]
SW = "()=>{const h=document.documentElement;h.style.overflowX='visible';const w=h.scrollWidth;h.style.overflowX='';return w}"   # the page hides sideways overflow on phones, so measure without that
JS = r"""(vw)=>{const sw=()=>{const h=document.documentElement;h.style.overflowX='visible';const w=h.scrollWidth;h.style.overflowX='';return w};const bad=[],vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0},R=e=>e.getBoundingClientRect(),cs=(e,p)=>getComputedStyle(e,p);
if((sw())>vw+1)bad.push('sideways scroll '+(sw()));
const blk=[...document.querySelectorAll('main svg path')].filter(e=>vis(e)&&cs(e).fill==='rgb(0, 0, 0)'&&!e.closest('a,button')).length;if(blk)bad.push(blk+' black slices');
const neg=[...document.querySelectorAll('main td')].filter(e=>vis(e)&&!e.querySelector('td')&&/^[\s\u200e\u200f\u2066]*[-\u2212]\s?\d[\d.,]*\s?%?[\s\u2069\u200e]*$/.test(e.textContent)&&/^rgb\((0, 0, 0|17, 17, 1[67])\)$/.test(cs(e.querySelector('bdi')||e).color)&&!e.dataset.op&&!e.classList.contains('pc-neg')).length;if(neg)bad.push(neg+' black negatives');
const T=document.querySelector('header .tabs');if(T&&vis(T)&&vw>1000){const r=R(T),c=r.left+r.width/2;if(Math.abs(c-document.documentElement.clientWidth/2)>3)bad.push('tabs off centre '+Math.round(c))}
document.querySelectorAll('.dmx').forEach(d=>{if(!vis(d))return;const n=+d.style.getPropertyValue('--n')+2,c=[...d.children];for(let i=n;i<c.length;i+=n){const r=c.slice(i,i+n).map(R),m=x=>x.top+x.height/2;if(r.some(x=>Math.abs(m(x)-m(r[1]))>1.5)){bad.push('matrix row '+(i/n)+' out of line');break}}const o=c.filter(x=>x.scrollWidth>x.clientWidth+1).length;if(o)bad.push(o+' matrix cells overflow')});
if(vw<600){const l=[...document.querySelectorAll('main table.stack tr:not(.tot) td[data-l]')].filter(e=>vis(e)&&cs(e,'::before').content!=='none'&&parseFloat(cs(e).paddingInlineStart)<60).length;if(l)bad.push(l+' card labels hidden')}
if(/Made for Assaf Shachar/.test((document.querySelector('footer')||{}).innerText||''))bad.push('old footer line');
return bad}"""
NAV = r"""()=>{const n=[...document.querySelectorAll('header nav,nav.lk,nav.xcnav')].filter(e=>e.offsetParent&&!e.classList.contains('tabs')&&!e.classList.contains('sector')&&e.querySelectorAll('a[href^="#"]').length>2);if(!n.length)return '';const r=n.map(e=>e.getBoundingClientRect());return r.some(x=>x.top>=-1&&x.bottom<=innerHeight&&x.top<innerHeight*.35)?'':'section links scroll away'}"""
fail = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EX)
    for f in (want or PG):
        for vw in (1280, 390):
            c = b.new_context(viewport={'width': vw, 'height': 900}); c.add_init_script("try{sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'}catch(e){}")
            g = c.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e)[:90])); g.route('**/*', lambda r: r.abort() if r.request.url.startswith('http') else r.continue_())
            g.goto(f'file://{S}/{f}.html?motion=off'); g.wait_for_timeout(1500); n = g.evaluate("document.querySelectorAll('.tabs .tab').length"); out = []
            for i in range(max(n, 1)):
                if n: g.evaluate(f"scrollTo(0,0);document.querySelectorAll('.tabs .tab')[{i}]?.click()"); g.wait_for_timeout(1500)
                x = g.evaluate(JS, vw)
                if x: g.wait_for_timeout(2500); x = g.evaluate(JS, vw)   # only what stays after the page settles is a fault
                g.evaluate("scrollTo(0,Math.min(2500,document.documentElement.scrollHeight/2))"); g.wait_for_timeout(350); v = g.evaluate(NAV); out += [f'tab {i}: {y}' for y in x + ([v] if v else [])]
            if vw == 390:   # as a reader opens it, with the entrance motion: a total row once pushed a page 202 px sideways only this way
                g.goto(f'file://{S}/{f}.html')
                for i in range(max(n, 1)):
                    g.wait_for_timeout(900 if i else 2500); w = g.evaluate(SW)
                    if w > vw + 1: g.wait_for_timeout(1500); w = g.evaluate(SW)   # a table that is still being laid out settles; only what stays is a fault
                    if w > vw + 1: out.append(f'tab {i}: with motion, sideways scroll {w}')
                    if i + 1 < n: g.evaluate(f"document.querySelectorAll('.tabs .tab')[{i + 1}]?.click()")
            out += ['JS ' + e for e in er]; fail += len(out); print(('FAIL' if out else 'ok  '), f, vw, '; '.join(out[:6]), flush=True); c.close()
print('GRAPHICS', 'FAIL' if fail else 'PASS', fail); sys.exit(1 if fail else 0)
