#!/usr/bin/env python3
"""L41 (23.12.2026): colour rules of the approval round. Every page and tab, 1280 and 390:
- column charts are in full colour (no pastel, no transparency); a label on a column is readable (3:1) and stays inside it;
- treemaps are pastel only, and no two tiles share a colour unless the map is coloured by a stated group (GROUPED);
- the crimson that marked Tel Aviv is not used for data;
- the name of a tab does not sit on its number;
- at the very end of the page the legal line is whole and nothing floats over it.
python3 scripts/gate_colours.py SITE [page ...]"""
import functools, glob, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
S = os.path.abspath(sys.argv[1]); want = [a.replace('.html', '') for a in sys.argv[2:]]
GROUPED = {'insurance:tree': 'lines of business, legend', 'payments:tm-cat': 'super-branch', 'health:tm-prvb': 'colour = owner', 'connected:tm-wallet': 'colour = the dashboard that covers it'}
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=S)); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f'http://localhost:{srv.server_port}/'
J = r"""()=>{const P=[...document.querySelectorAll('main .panel')].find(p=>p.offsetHeight)||document.querySelector('main')||document.body,bad=[],maps=[],n={col:0,tm:0,lab:0};
const V=e=>{const r=e.getBoundingClientRect();return r.width>3&&r.height>3},id=e=>{let x=e;while(x&&!x.id)x=x.parentElement;return x?x.id:''},rgb=c=>(c.match(/[\d.]+/g)||[]).map(Number);
const L=c=>{const m=rgb(c).slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*m[0]+.7152*m[1]+.0722*m[2]},R=(a,b)=>{a=L(a);b=L(b);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
const crimson=c=>{const a=rgb(c);return a.length>2&&(a[3]===undefined||a[3]>.3)&&Math.hypot(a[0]-169,a[1]-56,a[2]-60)<14};
for(const e of P.querySelectorAll('div')){if(!V(e)||e.closest('.leaflet-container,.mapbox'))continue;const k=[...e.children].filter(c=>V(c)&&getComputedStyle(c).position==='absolute'&&getComputedStyle(c).backgroundColor!=='rgba(0, 0, 0, 0)');if(k.length<3)continue;const A=e.offsetWidth*e.offsetHeight,s=k.reduce((a,c)=>a+c.offsetWidth*c.offsetHeight,0);if(s<A*.75||s>A*1.15)continue;n.tm++;
 const m={};k.forEach(c=>{const q=getComputedStyle(c);(m[q.backgroundColor]=m[q.backgroundColor]||[]).push((c.title||c.getAttribute('aria-label')||c.textContent).trim().slice(0,22));if(!q.backgroundImage.includes('gradient'))bad.push('treemap '+id(e)+': a tile that is not pastel')});
 const d=Object.values(m).filter(x=>x.length>1);if(d.length)maps.push([id(e),d.map(x=>x.join(' = ')).join(' ; ')])}
const cols=[...P.querySelectorAll('rect.cb,.stk .col>.bar>.sg,.col>.bar>.sg')].filter(V);cols.forEach(r=>{n.col++;const s=getComputedStyle(r);if(r.tagName==='rect'?(+s.fillOpacity<.99||+s.opacity<.99):(s.backgroundImage!=='none'||+s.opacity<.99))bad.push('column chart '+id(r)+' is pastel')});
const lab=(t,c,w)=>{n.lab++;const q=R(getComputedStyle(t).color,c);if(q<3)bad.push('column label '+id(t)+' "'+t.textContent+'" contrast '+q.toFixed(1));if(t.getBoundingClientRect().width>w+1)bad.push('column label '+id(t)+' "'+t.textContent+'" wider than its column')};
cols.filter(r=>r.tagName!=='rect').forEach(g=>{const s=g.querySelector('span');if(s&&s.offsetWidth)lab(s,getComputedStyle(g).backgroundColor,g.getBoundingClientRect().width)});
P.querySelectorAll('.bl').forEach(t=>{if(!t.offsetWidth||!t.textContent)return;const b=t.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,h=cols.find(r=>{const q=r.getBoundingClientRect();return q.left<=x&&q.right>=x&&q.top<=y&&q.bottom>=y});if(h)lab(t,getComputedStyle(h).fill,h.getBoundingClientRect().width)});
P.querySelectorAll('*').forEach(e=>{if(!V(e))return;const s=getComputedStyle(e);if(e instanceof SVGElement?((e.tagName!=='text'&&e.tagName!=='tspan')&&(crimson(s.fill)||(s.stroke!=='none'&&crimson(s.stroke)))):crimson(s.backgroundColor))bad.push('crimson data colour in '+id(e))});
document.querySelectorAll('.tabs .tab').forEach(t=>{if(!t.offsetWidth)return;const q=[],W=document.createTreeWalker(t,4);let x;while(x=W.nextNode()){if(!x.textContent.trim())continue;const g=document.createRange();g.selectNodeContents(x);const r=g.getBoundingClientRect();if(r.width)q.push(r)}
for(let i=0;i<q.length;i++)for(let j=0;j<i;j++)if(q[i].left<q[j].right-1&&q[j].left<q[i].right-1&&q[i].top<q[j].bottom-3&&q[j].top<q[i].bottom-3)bad.push('tab name on its number: '+t.innerText.replace(/\s+/g,' '))});
return {bad:[...new Set(bad)],maps,n}}"""
LEGAL = r"""()=>{const e=[...document.querySelectorAll('.amr-legal')].filter(x=>x.offsetHeight&&!x.closest('.card')).pop();if(!e)return null;const r=e.getBoundingClientRect(),o=[];if(r.bottom>innerHeight+1)o.push('ends below the screen');
for(let y=r.top+4;y<r.bottom;y+=8)for(const x of [.1,.3,.5,.7,.9]){const h=document.elementFromPoint(r.left+r.width*x,Math.min(y,innerHeight-1));if(h&&h!==e&&!e.contains(h)&&!h.contains(e)){o.push('covered by '+(h.className||h.tagName));y=1e9;break}}return o}"""
bad = []; T = {'col': 0, 'tm': 0, 'lab': 0}; seen = set(); legal = 0
with sync_playwright() as p:
    x = os.environ.get('CHROME') or (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome') or [None])[0]; b = p.chromium.launch(executable_path=x)
    for w, h in ((1280, 900), (390, 844)):
        for f in sorted(glob.glob(S + '/*.html')):
            n = os.path.basename(f)[:-5]
            if n in ('index', 'enter') or n[0] == '_' or want and n not in want: continue
            c = b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 500, service_workers='block'); c.add_init_script("try{sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'}catch(e){}")
            c.route(lambda u: 'localhost' not in u, lambda r: r.abort()); g = c.new_page(); g.goto(B + n + '.html?motion=off'); g.wait_for_timeout(1300)
            for i in range(max(1, g.evaluate("document.querySelectorAll('.tabs .tab').length"))):
                if g.evaluate(f"/\\.html/.test(document.querySelectorAll('.tabs .tab')[{i}]?.getAttribute('href')||'')"): continue
                g.evaluate(f"document.querySelectorAll('.tabs .tab')[{i}]?.click()"); g.wait_for_timeout(700); r = g.evaluate(J); at = f'{n} tab {i + 1} @{w}: '
                bad += [at + q for q in r['bad']]
                for k, d in r['maps']:
                    if f'{n}:{k}' in GROUPED: seen.add(f'{n}:{k}')
                    else: bad.append(at + f'treemap {k}: one colour for two: {d[:160]}')
                for k in T: T[k] += r['n'][k]
                for _ in range(8):
                    a = g.evaluate("()=>{scrollTo({top:1e7,behavior:'instant'});return document.documentElement.scrollHeight}"); g.wait_for_timeout(250)
                    if a == g.evaluate("document.documentElement.scrollHeight"): break
                q = g.evaluate(LEGAL)
                for _ in range(8):   # the floating bars and button settle after the jump
                    if not q: break
                    g.wait_for_timeout(300); q = g.evaluate(LEGAL)
                if q is None: bad.append(at + 'no legal line')
                else: legal += 1; bad += [at + 'legal line ' + z for z in q[:1]]
            c.close()
    b.close()
bad = sorted(set(bad))
if not want:
    for k in GROUPED:
        if k not in seen: bad.append(f'{k}: listed as grouped but no two tiles share a colour, take it off the list')
print((f'FAIL colours ({len(bad)})\n  ' + '\n  '.join(bad[:40])) if bad else f"PASS colours: {T['col']} columns in full colour, {T['lab']} column labels readable, {T['tm']} treemaps pastel and one colour per tile, legal line clear on {legal} tab views")
sys.exit(1 if bad else 0)
