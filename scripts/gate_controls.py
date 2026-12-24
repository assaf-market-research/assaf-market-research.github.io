#!/usr/bin/env python3
"""Every control, really operated (23.12.2026, after a preview of the car page went out with empty lists).
python3 gate_controls.py SITE_DIR PAGE [PREVIEW_FILE] [--w 1280]
On the served page: every tab; no list may be empty, no 'loading' or 'did not load' text may stay, no request for a local file may fail;
every visible button, chip and list in the tab is pointed at and operated and must change something on the page (text, drawing, state).
Of long lists of the same thing (treemap tiles, places in a table, rows of the share list, boxes in one drop-down) the first five or six are operated; gate_ir_filters.py goes over every option of the car filters.
With PREVIEW_FILE (opened from disk, without the site around it) every step must give the same text as on the served page. Exit 1 on any finding."""
import functools, glob, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
a = [x for x in sys.argv[1:] if not x.startswith('--')]; S = os.path.abspath(a[0]); PAGE = a[1]; PV = os.path.abspath(a[2]) if len(a) > 2 else None
W = int(sys.argv[sys.argv.index('--w') + 1]) if '--w' in sys.argv else 1280
if '--w' in sys.argv: a = a[:]; PV = PV if PV and PV.endswith('.html') else None
EX = os.environ.get('CHROME') or glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')[0]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *x): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=S)); threading.Thread(target=srv.serve_forever, daemon=True).start(); B = f'http://127.0.0.1:{srv.server_port}/'
HELP = r"""window.__c={P:()=>!document.querySelector('.tabs')?document.body:[...document.querySelectorAll('main .panel')].find(p=>p.offsetHeight)||document.querySelector('main')||document.body,
 L(){const f=[...document.querySelectorAll('.ir-per,.locflt,.perbar')].filter(e=>!this.P().contains(e));return [this.P(),...f].flatMap(r=>[...r.querySelectorAll('select,button,[role=button],summary,input[type=checkbox],input[type=range]')]).filter(e=>{const r=e.getBoundingClientRect();return r.width>1&&r.height>1&&!e.disabled&&e.getAttribute('aria-disabled')!=='true'&&getComputedStyle(e).visibility!=='hidden'&&!e.closest(document.querySelector('.tabs')?'.js-tip,nav,th':'.js-tip')&&!(e.type==='submit'&&e.form)&&!(/\btm\b|tile|cell/.test(e.className.baseVal??e.className)&&[...e.parentElement.children].indexOf(e)>4)&&!this.rep(e)})},
 N(e){return (e.id||'')+'|'+(e.getAttribute('aria-label')||e.innerText||'').trim().slice(0,40)},
 T(){const q=this.P().cloneNode(true);q.querySelectorAll('script,style').forEach(e=>e.remove());return q.textContent.replace(/[🟢🟡🟠🔴●]/gu,'').replace(/\s+/g,' ').trim()},
 U(){const q=this.P().cloneNode(true);q.querySelectorAll('script,style,thead,tfoot,[data-split-clone]>.note,.note[data-split-clone]').forEach(e=>e.remove());const o=[],W=document.createTreeWalker(q,4);let x;while(x=W.nextNode()){const t=x.textContent.replace(/[🟢🟡🟠🔴●]/gu,'').trim();if(t)o.push(t)}return o.sort().join('|')},
 rep(e){if(e.type==='checkbox'){const b=e.closest('details,[role=listbox],[class*=pop],[class*=menu],[class*=drop]')||e.parentElement.parentElement;return [...b.querySelectorAll('input[type=checkbox]')].indexOf(e)>5}if(e.classList.contains('ir-shr')){return [...this.P().querySelectorAll('.ir-shr')].indexOf(e)>5}if(e.classList.contains('cityln')){return [...e.closest('table,section').querySelectorAll('.cityln')].indexOf(e)>5}return false},
 one(e){const p=e.parentElement,b=[...p.querySelectorAll('button')].filter(x=>x.textContent.trim()!=='הכול');return b.length===1&&p.querySelectorAll('button').length===2},
 H(){let h=0;const s=this.P().outerHTML+[...document.querySelectorAll('.ir-per,.locflt,[class*=dlg],dialog,.sheet')].map(x=>x.outerHTML).join()+document.body.className+scrollY+[...document.querySelectorAll('canvas')].map(c=>{try{return c.toDataURL()}catch(e){return ''}}).join()+[...document.querySelectorAll('select')].map(x=>x.value).join()+[...document.querySelectorAll('details')].map(x=>x.open).join();for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))|0;return h},
 D(i){const e=this.L()[i];if(!e)return null;this.a=e.getAttribute('aria-pressed')==='true'||e.getAttribute('aria-selected')==='true'||/\b(on|sel|active)\b/.test(e.className);const n=this.N(e);const h0=this.H();for(const t of ['pointerover','pointerenter','mouseover','mouseenter','mousemove'])e.dispatchEvent(new (t[0]==='p'?PointerEvent:MouseEvent)(t,{bubbles:!/enter/.test(t),pointerType:'mouse',view:window}));if(e.focus)e.focus({preventScroll:true});this.a=this.a||this.H()!==h0||/איפוס|ניקוי/.test(n)&&this.last===n||e.parentElement.classList.contains('chips')&&e.parentElement.querySelectorAll('button').length===2&&/הכול/.test(e.parentElement.innerText)||this.one(e);this.last=n;if(e.tagName==='SELECT'){const o=[...e.options].filter(x=>!x.disabled&&x.value!==e.value);if(!o.length)return n+' !empty';e.value=o[Math.floor(o.length/2)].value;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}else if(e.type==='range'){e.value=(+e.min+ +e.max)/2;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}else if(e.click)e.click();else e.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));return n}}"""
BAD = r"""()=>{const o=[];const P=__c.P();for(const s of P.querySelectorAll('select'))if(s.offsetWidth&&!s.options.length)o.push('empty list '+s.id);const t=P.innerText.match(/(לא נטענו|טוען נתונים|undefined|NaN|\[object)[^\n]{0,60}/);if(t)o.push('text: '+t[0]);return o}"""
bad = []; ops = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=EX)
    def op(url, tag):
        c = b.new_context(viewport={'width': W, 'height': 900}); c.add_init_script("try{sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'}catch(e){}window.open=()=>null;window.print=()=>{};")
        g = c.new_page(); g.set_default_navigation_timeout(120000); g.on('pageerror', lambda e: bad.append(f'{tag} JS {str(e)[:120]}')); g.on('dialog', lambda d: d.dismiss())
        g.on('requestfailed', lambda r: bad.append(f'{tag} missing file {r.url[-60:]}') if not r.url.startswith('http') or r.url.startswith(B) else None)
        g.on('response', lambda r: bad.append(f'{tag} {r.status} {r.url[-60:]}') if r.url.startswith(B) and r.status >= 400 else None)
        g.route(lambda u: u.startswith('http') and not u.startswith(B), lambda r: r.abort())
        g.goto(url + '?motion=off'); g.wait_for_timeout(1500); g.evaluate(HELP); return g
    G = [(op(B + PAGE, 'site'), 'site')] + ([(op('file://' + PV, 'preview'), 'preview')] if PV else [])
    A = G[0][0]; nt = max(1, A.evaluate("document.querySelectorAll('.tabs .tab').length"))
    for i in ([int(sys.argv[sys.argv.index('--tab') + 1])] if '--tab' in sys.argv else range(nt)):   # --tab N: one tab per run, for a page too heavy for the memory at hand
        if A.evaluate(f"/\\.html/.test(document.querySelectorAll('.tabs .tab')[{i}]?.getAttribute('href')||'')"): continue   # a tab that is a link to another page
        def tab(g): g.evaluate(f"document.querySelectorAll('.tabs .tab')[{i}]?.click()"); g.wait_for_timeout(500)
        for g, _ in G: tab(g)
        A.wait_for_timeout(1800)
        for g, tag in G: bad += [f'{tag} tab {i}: {x}' for x in g.evaluate(BAD)]
        dv = []; k = 0; n = A.evaluate('__c.L().length'); m = G[-1][0].evaluate('__c.L().length')
        if n != m: bad.append(f'tab {i}: {n} controls on the site, {m} in the preview')
        while k < n and k < 900:
            h = A.evaluate('__c.H()'); nm = [g.evaluate('k=>__c.D(k)', k) for g, _ in G]; A.wait_for_timeout(60); ops += 1
            if A.evaluate('__c.H()') == h:
                A.wait_for_timeout(500)
                dead = A.evaluate('__c.H()') == h and nm[0] and not A.evaluate("__c.a")
                if dead and any(q in nm[0] for q in ('איפוס', 'ניקוי')):   # nothing to reset right now: change a list first, then the reset must do something
                    for g, _ in G:   # the option beside this reset, or else the last list of the page
                        g.evaluate("""k=>{const r=__c.L()[k];if(!r)return;const b=r.closest('details,[class*=pop],[class*=dd]');const o=b&&[...b.querySelectorAll('input[type=checkbox],input[type=radio]')].find(x=>!x.checked&&!x.disabled);if(o){o.click();return}const e=__c.L().filter(e=>e.tagName==='SELECT'&&e.options.length>1).pop();if(e)__c.D(__c.L().indexOf(e))}""", k); g.wait_for_timeout(500)
                    h2 = A.evaluate("__c.P().innerText+[...document.querySelectorAll('input')].map(x=>+x.checked).join('')")
                    for g, _ in G: g.evaluate("k=>__c.D(k)", k); g.wait_for_timeout(600)
                    dead = A.evaluate("__c.P().innerText+[...document.querySelectorAll('input')].map(x=>+x.checked).join('')") == h2; n = A.evaluate('__c.L().length')
                if dead and A.evaluate("k=>{const e=__c.L()[k];return !!e&&/amrx-chip/.test(e.className)&&e.parentElement.querySelectorAll('.amrx-chip').length===1}", k): dead = False   # the legend of a chart with one series: nothing to isolate
                if dead: bad.append(f'tab {i}: no effect: {nm[0]}')
            if PV:
                t = [g.evaluate('__c.T()') for g, _ in G]
                if t[0] != t[1]:
                    for _ in range(5):   # a long list settles its columns after the render
                        A.wait_for_timeout(700); t = [g.evaluate('__c.T()') for g, _ in G]
                        if t[0] == t[1]: break
                    if t[0] != t[1] and len({g.evaluate('__c.U()') for g, _ in G}) > 1:   # the same rows in two columns or in three are the same content
                        q = next((j for j, (x, y) in enumerate(zip(*t)) if x != y), min(map(len, t))); dv.append(f'tab {i}: after {nm[0]} the preview differs: site "{t[0][q:q+50]}" preview "{t[1][q:q+50]}"')
            if not A.url.startswith(B + PAGE): bad.append(f'tab {i}: {nm[0]} left the page'); break
            k += 1; n = A.evaluate('__c.L().length')
        bad += dv[:4] + ([f'tab {i}: {len(dv)} steps differ'] if dv else [])
        if k >= 900: bad.append(f'tab {i}: more than 900 controls, the rest were not operated')
        for g, tag in G: bad += [f'{tag} tab {i} after use: {x}' for x in g.evaluate(BAD)]
        for g, _ in G: g.reload(); g.wait_for_timeout(1500); g.evaluate(HELP)
        print(f'  tab {i}: {k} controls', flush=True)
u = list(dict.fromkeys(bad)); print('\n'.join('FAIL ' + x for x in u[:40])); print(f'CONTROLS {PAGE} {W} {"FAIL" if u else "PASS"} · {ops} operated · {len(u)} findings'); sys.exit(bool(u))
