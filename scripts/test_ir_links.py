#!/usr/bin/env python3
"""L43 (24.12.2026): in the models tab the importer filter was ignored, so a tick on קרסו still showed JAECOO 5, and options of other importers and brands vanished after a pick.
Ticks importers, brands and a fuel in both tabs and compares every total with an independent count from cars-ir.json; the lists must keep all their options.
Usage: python3 scripts/test_ir_links.py [SITE_DIR]"""
import functools, http.server, json, os, sys, threading
ROOT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=ROOT));threading.Thread(target=sv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
D=json.load(open(os.path.join(ROOT,'cars-ir.json')));I=D['dims']
with sync_playwright() as p:
    b=p.chromium.launch();er=[]
    for w in(1440,390):
        g=b.new_page(viewport={'width':w,'height':900});g.add_init_script("sessionStorage.setItem('amr-terms','v2')");g.on('pageerror',lambda e:er.append(str(e)[:200]))
        g.goto(f'http://127.0.0.1:{sv.server_port}/cars.html?motion=off',wait_until='domcontentloaded');g.wait_for_timeout(2500);g.click('#tab-ir');g.wait_for_function("window.__ir&&__ir.per",timeout=60000);g.wait_for_timeout(1500)
        A=set(g.evaluate("[...__ir.per.A]"))
        cnt=lambda f:sum(sum(v[12][i+1] for i in range(0,len(v[12]),2) if v[12][i] in A) for v in D['V'] if f(v))
        ix=lambda d,t:next(i for i,n in enumerate(I[d]) if n and t in n)
        def tick(f,t,q=None):
            g.evaluate("([f,t,q])=>{const d=document.getElementById('ir-v-'+f).closest('details');d.open=true;const Q=document.getElementById('ir-q-'+f);if(Q){Q.value=q||'';Q.dispatchEvent(new Event('input',{bubbles:true}))}const l=[...document.querySelectorAll('#ir-f-'+f+' label')].find(x=>x.querySelector('bdi').textContent.startsWith(t));if(!l)throw 'no option '+t;l.querySelector('input').click();if(Q){Q.value='';Q.dispatchEvent(new Event('input',{bubbles:true}))}}",[f,t,q]);g.wait_for_timeout(250)
        st=lambda:g.evaluate("()=>({me:document.querySelector('#ir-me option:checked')?.textContent,comp:[...document.querySelectorAll('#ir-comp .chip')].map(x=>x.textContent),sum:document.getElementById('ir-fsum').textContent,k:document.querySelector('#ir-kpis .big')?.textContent,tot:__ir.rows.reduce((s,v)=>s+v._a,0),nimp:document.querySelectorAll('#ir-f-imp label').length,nbr:document.querySelectorAll('#ir-f-br label').length,nmd:document.querySelectorAll('#ir-f-md label').length})")
        car=I['imp'][ix('imp','קרסו')];col=I['imp'][ix('imp','כלמוביל')];ci,ki=I['imp'].index(car),I['imp'].index(col)
        print(w,'IMP base',st());tick('imp',car);s=st();print(' imp +carasso',s['me'],s['comp'],s['k']);assert s['me']==car and s['comp']
        tick('imp',col);s=st();print(' +colmobil',s['me'],s['comp']);tick('imp',col);s=st();assert s['me']==car;tick('imp',car);print(' none',st()['me'])
        g.evaluate("document.querySelector('#ir-utabs [data-u=md]').click()");g.wait_for_timeout(500);s0=st();print(' MD base',s0)
        def ck(name,f):
            s=st();e=cnt(f);print('  ',name,s['me'],s['comp'][:4],s['tot'],e,'lists',s['nimp'],s['nbr'],s['nmd']);assert s['tot']==e,name;assert (s['nimp'],s['nbr'])==(s0['nimp'],s0['nbr'])
        tick('imp',car);ck('carasso',lambda v:v[1]==ci);s=st();mm=s['me'];assert any(v[1]==ci and str(I['md'][v[4]]).replace('|',' ')==mm for v in D['V']),mm
        ren=next(b for b,_ in sorted(((b,sum(v[12][1::2]) ) for b in {v[3] for v in D['V'] if v[1]==ci} for v in D['V'] if v[3]==b and v[1]==ci),key=lambda x:-x[1]));rn=I['br'][ren]
        tick('br',rn);ck('carasso+'+rn,lambda v:v[1]==ci and v[3]==ren)
        tick('imp',col);ck('+colmobil whole',lambda v:v[1]==ci and v[3]==ren or v[1]==ki)
        hy=next(i for i,n in enumerate(I['br']) if n and ('טויוטה' in n or 'TOYOTA' in n.upper()));tick('br',I['br'][hy]);ck('+toyota',lambda v:v[1]==ci and v[3]==ren or v[1]==ki or v[3]==hy)
        tick('br',I['br'][hy]);tick('imp',car);sel=lambda v:v[1]==ki or v[3]==ren;ck('-toyota -carasso',sel)
        tick('br',rn);ck('colmobil',lambda v:v[1]==ki)
        tick('fu',I['fu'][0]);ck('colmobil + '+I['fu'][0],lambda v:v[1]==ki and v[5]==0);tick('fu',I['fu'][0]);tick('imp',col);ck('empty',lambda v:True);g.close()
    assert not er,er;b.close()
print('PASS importer room links: every pick matches an independent count, and all options stay in the lists')
