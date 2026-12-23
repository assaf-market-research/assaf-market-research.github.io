import asyncio, json, sys
from playwright.async_api import async_playwright
PAGE=sys.argv[1]; URL='file:///home/claude/site/'+PAGE+'.html'
VPS=[(1920,1080),(1440,900),(1280,800),(1024,768),(768,1024),(390,844)]
FAILS=[]
def fail(m): FAILS.append(m); print('FAIL',PAGE,m)
CHECK_JS = r'''() => {
 const r={}; const de=document.documentElement;
 r.hscroll = de.scrollWidth - de.clientWidth;
 r.top = document.querySelector('.top').getBoundingClientRect().height;
 {const T=document.querySelector('.top');const ps=getComputedStyle(T).position;r.sticky=(ps==='sticky'||ps==='fixed')?T.getBoundingClientRect().height+Math.min(0,parseFloat(getComputedStyle(T).top)||0):0;}
 // a bar with a negative top keeps only its lower part on screen
 // inner scroll of any table container
 r.inner = [...document.querySelectorAll('main table')].filter(t=>t.offsetParent).map(t=>t.parentElement).filter(b=>b.scrollWidth>b.clientWidth+2 || (getComputedStyle(b).overflowY!='visible' && b.scrollHeight>b.clientHeight+2)).map(b=>b.id||b.className).slice(0,5);
 // numeric header alignment vs first data cell
 r.align=[];document.querySelectorAll('main table:not([hidden])').forEach(t=>{if(!t.offsetParent||!t.tHead||getComputedStyle(t.tHead).display==='none')return;const hs=[...t.tHead.rows[0].cells];const row=t.tBodies[0]&&t.tBodies[0].rows[0];if(!row)return;hs.forEach((h,i)=>{const c=row.cells[i];if(!c)return;const num=c.classList.contains('num');if(!num)return;const ha=getComputedStyle(h).textAlign,ca=getComputedStyle(c).textAlign;if(ha!==ca)r.align.push((t.parentElement.id||'?')+':'+h.textContent.trim()+' '+ha+'/'+ca);});});
 r.align=r.align.slice(0,8);
 return r;}'''
async def run_vp(b,w,h):
    pg=await b.new_page(viewport={'width':w,'height':h}); await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'"); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:100]))
    await pg.goto(URL+'?motion=off',wait_until='load'); await pg.wait_for_timeout(1800)
    tabs=await pg.evaluate("[...document.querySelectorAll('[role=tab]')].filter(t=>t.offsetParent).map(t=>t.id).filter(Boolean)") or ['']
    for tab in tabs[:12]:
        if tab: await pg.evaluate(f"document.getElementById('{tab}').click()"); await pg.wait_for_timeout(1400)
        r=await pg.evaluate(CHECK_JS)
        if r['inner'] or r['align'] or r['hscroll']>1: await pg.wait_for_timeout(2500); r=await pg.evaluate(CHECK_JS)   # only what stays after the tables settle
        tag=f'{w}x{h}/{tab}'
        if r['hscroll']>1: fail(f'{tag} horizontal scroll {r["hscroll"]}px')
        if r['sticky']>0.25*h: fail(f'{tag} sticky {r["sticky"]:.0f}px > 25%')
        if r['inner']: fail(f'{tag} inner table scroll {r["inner"][:3]}')
        if r['align']: fail(f'{tag} header/data misalignment {r["align"][:2]}')
        links=await pg.evaluate("[...document.querySelectorAll('nav.lk a[href^=\"#\"], nav a[href^=\"#\"]')].filter(a=>{const r=a.getBoundingClientRect();return r.width>0&&r.height>0&&document.querySelector(a.getAttribute('href'))&&document.querySelector(a.getAttribute('href')).offsetParent}).map(a=>a.getAttribute('href'))")
        for href in list(dict.fromkeys(links))[:5]:
            await pg.evaluate("h=>[...document.querySelectorAll('nav a')].find(a=>a.getAttribute('href')===h&&a.offsetParent).click()",href)
            prev=-1
            for _ in range(20):
                await pg.wait_for_timeout(200); cur=await pg.evaluate('scrollY')
                if cur==prev: break
                prev=cur
            top,bar,sy,maxy=await pg.evaluate("h=>[document.querySelector(h).getBoundingClientRect().top,Math.max(0,document.querySelector('.top').getBoundingClientRect().bottom),scrollY,document.documentElement.scrollHeight-innerHeight]",href)
            if top<bar-2: fail(f'{tag} {href} lands under bar ({top:.0f}<{bar:.0f})')
            if top>h*0.6 and sy<maxy-2: fail(f'{tag} {href} not scrolled into view ({top:.0f})')
        # content that builds on entry (tables, charts) can grow the page after the jump: repeat until the height holds (18.12.2026)
        ph=-1
        for _ in range(12):
            await pg.evaluate("scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})"); await pg.wait_for_timeout(300)
            nh=await pg.evaluate('document.documentElement.scrollHeight')
            if nh==ph: break
            ph=nh
        if not await pg.evaluate('Math.abs(scrollY-(document.documentElement.scrollHeight-innerHeight))<3'): fail(f'{tag} bottom not reachable')
        await pg.evaluate("scrollTo({top:0,behavior:'instant'})")
    if errs: fail(f'{w}x{h} page errors {errs[:2]}')
    await pg.close()
async def iframe(b):
    open('/home/claude/site/_frame_'+PAGE+'.html','w').write(f'<!doctype html><html><body style="margin:0"><iframe src="{PAGE}.html" style="width:900px;height:700px;border:0"></iframe></body></html>')
    pg=await b.new_page(viewport={'width':1280,'height':800}); await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'"); await pg.goto('file:///home/claude/site/_frame_'+PAGE+'.html'); await pg.wait_for_timeout(2500)
    fr=pg.frames[1]; y0=await fr.evaluate('scrollY'); await pg.mouse.move(450,400); await pg.mouse.wheel(0,600); await pg.wait_for_timeout(400)
    if await fr.evaluate('scrollY')<=y0: fail('iframe: no scroll')
    if await fr.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth')>1: fail('iframe hscroll')
    await pg.close(); import os; os.remove('/home/claude/site/_frame_'+PAGE+'.html')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for w,h in VPS: await run_vp(b,w,h)
        await iframe(b); await b.close()
    print('GATE',PAGE,'PASS' if not FAILS else f'FAIL ({len(FAILS)})')
asyncio.run(main())
sys.exit(1 if FAILS else 0)  # L17: a failing page fails the release (until 17.12.2026 it printed FAIL and exited 0)
