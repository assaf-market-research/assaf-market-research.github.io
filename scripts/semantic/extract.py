"""Semantic audit, step 1: render every page and tab and dump what a reader sees into gen/semantic/corpus.json.
Per block: page, tab, section id, section heading, kind (kpi | table | text), and the text or table cells."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'gen', 'semantic', 'corpus.json')
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
SKIP = {'enter.html'}
JS = r"""()=>{
 document.querySelectorAll('details').forEach(d=>d.open=true);
 const vis=e=>!!(e.offsetParent||e.getClientRects().length);
 const secOf=e=>{let s=e.closest('section[id],[data-sec],div.sec[id],article[id]');
   let h=null,id='';if(s){id=s.id||s.dataset.sec||'';h=s.querySelector('h2,h3')}
   if(!h){let p=e;while(p&&!h){let q=p.previousElementSibling;while(q&&!h){if(/^H[23]$/.test(q.tagName))h=q;else h=q.querySelector&&[...q.querySelectorAll('h2,h3')].pop()||null;q=q.previousElementSibling}p=p.parentElement}}
   return [id,h?h.innerText.trim().slice(0,160):'']};
 const out=[];const seen=new Set();
 out.push({kind:'meta',sec:'',h:'',t:[...document.querySelectorAll('.eyebrow,header .pill,.lead .eyebrow,#perbar,.perbar,.per-bar,[data-asof]')].filter(vis).map(e=>e.innerText.trim()).join(' · ').slice(0,400)});
 document.querySelectorAll('.kpi,.k,.stat,.tile').forEach(e=>{if(!vis(e)||seen.has(e))return;seen.add(e);const [id,h]=secOf(e);out.push({kind:'kpi',sec:id,h,t:e.innerText.trim().slice(0,400)})});
 document.querySelectorAll('table').forEach(tb=>{if(!vis(tb))return;const [id,h]=secOf(tb);
   const cap=(tb.closest('figure,section,div')||tb).querySelector('figcaption,.cap,.sub,p.note');
   const row=r=>[...r.cells].map(c=>c.innerText.trim().replace(/\s+/g,' '));
   const ss=tb.closest('section');const sub=ss?[...ss.querySelectorAll('p.sub,.u,.eyebrow')].map(x=>x.innerText).join(' ').slice(0,400):'';
   out.push({kind:'table',sec:id,h,sub,cap:cap?cap.innerText.trim().slice(0,400):'',
     head:[...tb.querySelectorAll('thead tr')].map(row),rows:[...tb.querySelectorAll('tbody tr')].map(row),foot:[...tb.querySelectorAll('tfoot tr')].map(row)})});
 document.querySelectorAll('p,li,.read,.rd,figcaption,.cap,.sub,.note,.lead,h1,h2,h3,blockquote,.concl div').forEach(e=>{if(!vis(e)||e.closest('table,nav,.kpi,.tile,header nav'))return;
   const t=e.innerText.trim();if(t.length<12||!/\d/.test(t))return;if(seen.has(t))return;seen.add(t);const [id,h]=secOf(e);
   out.push({kind:'text',cls:(e.className||e.tagName).toString().slice(0,40),sec:id,h,t:t.slice(0,900)})});
 return out}"""
async def main():
    pages = sorted(f for f in os.listdir(ROOT) if f.endswith('.html') and f not in SKIP)
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1400, 'height': 900}, service_workers='block')
        await ctx.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
        for f in pages:
            pg = await ctx.new_page()
            await pg.goto('file://' + os.path.join(ROOT, f) + '?motion=off', wait_until='load'); await pg.wait_for_timeout(1200)
            tabs = await pg.evaluate("()=>[...document.querySelectorAll('[role=tab]')].map(t=>[t.id,t.innerText.trim()]).filter(x=>x[0])") or [['_', '']]
            res[f] = []
            for tid, tname in tabs:
                if tid != '_':
                    try: await pg.click('#' + tid, timeout=3000)
                    except Exception: pass
                    await pg.wait_for_timeout(700)
                await pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=900){scrollTo(0,y);await new Promise(r=>setTimeout(r,25))}}")
                await pg.wait_for_timeout(900)
                for blk in await pg.evaluate(JS):
                    blk['tab'] = tname or tid; res[f].append(blk)
            print(f, len(res[f]), flush=True); await pg.close()
        await b.close()
    json.dump(res, open(OUT, 'w'), ensure_ascii=False)
asyncio.run(main())
