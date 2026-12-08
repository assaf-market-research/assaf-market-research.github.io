"""Build the site search index: every KPI card, section heading and table row of the given dashboards.
Usage: python3 scripts/build_search_index.py SITE_DIR OUT.json page.html [page.html ...]
Renders each page in Chromium (terms pre-accepted, motion off), walks every tab and records items with a
content-based locator that scripts/golink.js resolves on the target page."""
import sys, json, threading, http.server, functools
from playwright.sync_api import sync_playwright

site, out, pages = sys.argv[1], sys.argv[2], sys.argv[3:]
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=site); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8771), H); threading.Thread(target=srv.serve_forever, daemon=True).start()

GRAB = r'''([tabId, ctl]) => {
 const N=s=>(s||'').replace(/\s+/g,' ').trim();
 const LT=el=>{const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);const a=[];let n;while(n=w.nextNode()){const x=N(n.nodeValue);if(x)a.push(x)}return N(a.join(' '))};
 const SKIP=/^(מקורות|בדיקת נאותות|בקרת נתונים|פער|מילון|הערות)/;
 const panelOf=e=>{const p=e.closest('[role=tabpanel]');return p?p.id:''};
 const tabFor=id=>{if(!id)return '';const t=document.querySelector('[role=tab][aria-controls="'+id+'"]');return t?t.id:''};
 const want=e=>{if(!tabId)return true;if(ctl)return tabFor(panelOf(e))===tabId;const hp=e.closest('[role=tabpanel]');if(hp&&hp.hidden)return false;return !!(e.offsetParent||e.getClientRects().length)};
 const TAB=tabId;
 const items=[];let sec='';const title=N(document.title.replace(/Assaf Market Research/g,'').replace(/^\s*[·|—-]\s*|\s*[·|—-]\s*$/g,''));
 const nodes=document.querySelectorAll('h2, h3, h4, .kpi, .famc, table');
 const seen=new Set();
 nodes.forEach(e=>{ if(seen.has(e))return; seen.add(e);
  if(/^H[234]$/.test(e.tagName)){sec=N(e.textContent).replace(/^\d+\s*/,'');if(want(e)&&e.tagName!=='H4')items.push({k:'h',t:sec,v:'',c:'',tab:(ctl?tabFor(panelOf(e)):TAB)});return}
  if(!want(e)||SKIP.test(sec))return;
  const tab=ctl?tabFor(panelOf(e)):TAB;
  if(e.classList.contains('kpi')){const ls=e.innerText.split('\n').map(N).filter(Boolean);if(!ls.length)return;
    const vi=ls.findIndex((l,i)=>i>0&&/\d/.test(l));const v=vi>0?ls[vi]:'';const rest=ls.filter((l,i)=>i>0&&i!==vi).join(' · ');
    items.push({k:'k',t:ls[0],v:v,c:rest.slice(0,160),s:sec,tab});return}
  if(e.classList.contains('famc')){const h=e.querySelector('.fh b');if(!h)return;const fk=e.querySelector('.fk');
    items.push({k:'f',t:N(h.textContent),v:fk?[...fk.children].map(LT).join(' · '):'',c:'',s:sec,tab});return}
  if(e.tagName==='TABLE'){const hs=e.tHead&&e.tHead.rows.length?[...e.tHead.rows[e.tHead.rows.length-1].cells].map(c=>N(c.textContent)):[];
    const cap=N((e.caption||{}).textContent||'');const ti=[...document.querySelectorAll('table')].indexOf(e);
    [...e.querySelectorAll('tbody tr, tfoot tr')].forEach(tr=>{const cs=[...tr.cells].map(LT);if(cs.length<2||!cs[0])return;
      if(/^סה"?״?כ|^סך/.test(cs[0])){const tp=[];for(let i=1;i<cs.length;i++){if(cs[i])tp.push((hs[i]?hs[i]+': ':'')+cs[i])}items.push({k:'T',t:cs[0],v:tp.join(' · '),c:'',s:sec,tab,ti});return}
      const pairs=[];for(let i=1;i<cs.length&&pairs.length<4;i++){if(!cs[i])continue;pairs.push((hs[i]?hs[i]+': ':'')+cs[i])}
      for(let i=1;i<cs.length;i++){if(cs[i]&&/^(סה"?״?כ|סך|total)/i.test(hs[i]||'')&&!pairs.some(x=>x.startsWith(hs[i]+':'))){pairs.unshift(hs[i]+': '+cs[i]);if(pairs.length>5)pairs.pop()}}
      items.push({k:'r',t:cs[0],v:pairs.join(' · '),c:cap,s:sec,tab,ti,h:hs.slice(1).filter(Boolean).join(' · ')})})}
 });
 return {title,items};}'''

index = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    c = b.new_context(viewport={'width': 1440, 'height': 900}); c.add_init_script("sessionStorage.setItem('amr-terms','v2')")
    c.route('**/*', lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1') else r.abort())
    for name in pages:
        pg = c.new_page(); pg.goto(f'http://127.0.0.1:8771/{name}?motion=off'); pg.wait_for_timeout(2500)
        tabs = pg.evaluate("[...document.querySelectorAll('[role=tab]')].map((t,i)=>[t.id||('i:'+i),!!t.getAttribute('aria-controls'),!!t.offsetParent]).filter(x=>x[2]).map(x=>[x[0],x[1]])") or [['', False]]
        got, ptitle = [], ''
        for t, ctl in tabs:
            if t: pg.evaluate("t=>{const e=t.startsWith('i:')?document.querySelectorAll('[role=tab]')[+t.slice(2)]:document.getElementById(t);e&&e.click()}", t); pg.wait_for_timeout(1500)
            r = pg.evaluate(GRAB, [t, ctl]); ptitle = r['title']; got += r['items']
        keys = set()
        for it in got:
            key = (it['k'], it['t'], it['v'], it.get('s', ''))
            if key in keys or len(it['t']) < 2: continue
            keys.add(key); it['p'] = name; index.append(it)
        index.append({'k': 'p', 'p': name, 't': ptitle or 'דף הבית', 'v': '', 'c': '', 'tab': ''})
        print(name, len(got), 'raw,', sum(1 for i in index if i['p'] == name), 'kept')
        pg.close()
    b.close()
srv.shutdown()
json.dump(index, open(out, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('total', len(index))
