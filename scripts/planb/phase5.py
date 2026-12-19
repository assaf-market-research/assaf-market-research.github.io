"""Plan B, phase 5 (19.12.2026): the preview improvements that ran as page scripts at the end of a page become engine options.
  * up/down colours  — table column "ud": "sign" (green above 0, red below) or "text" (עולה / יורד)   [was vac-ud-js, business-services]
  * change by sector — table section "diverge": sorted bars of a % column, total row last             [was vxc-ind-js, business-services]
  * index chart      — table section "xchart": a line chart in a box above the table                   [was hh-chart-js, energy]
  * district card    — rMap with the district-vs-country card, now in every engine page                [was in the construction shell only;
                       retail and electricity carried an older copy]
Run on the expanded shells (shells.py expand), then shells.py build makes the new core and the patches.
Usage: python3 scripts/planb/phase5.py   (rewrites gen/shells/<id>.html in place; asserts every change it makes)"""
import glob, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.environ.get('P5_SRC', os.path.join(ROOT, 'gen', 'shells'))  # the pre-phase-5 shells (constants are taken from them)
SH = sorted(p for p in glob.glob(os.path.join(SRC, '*.html')) if not p.endswith('.frozen-body.html'))
src = {os.path.basename(p)[:-5]: open(p, encoding='utf8').read() for p in SH}
cn = src['cn']
# the newest rMap (construction) becomes the engine's
RMAP = re.search(r'function rMap\(s\)\{.*?\n(?=G\.sections\.forEach)', cn, re.S).group(0)
assert 'כל הארץ' in RMAP and 'rrow' not in RMAP
# a column that is not a sum of the districts (per capita, average, index) gets the gap to the country, not a share of it (19.12.2026:
# retail showed "119.4%" as the Center's share of the per-capita figure)
for a, b in ((r"function shr(a,b,isP){if(typeof a!=='number'||typeof b!=='number')return '';if(isP){var d=a-b;return (d>0?'+':d<0?'−':'')+F(1)(Math.abs(d))+' נק׳';}return b?pc(a,b):'';}",
              r"function shr(a,b,isP,ad){if(typeof a!=='number'||typeof b!=='number')return '';if(isP){var d=a-b;return (d>0?'+':d<0?'−':'')+F(1)(Math.abs(d))+' נק׳';}if(ad===false){if(!b)return '';var r=(a/b-1)*100;return (r>0?'+':r<0?'−':'')+F(1)(Math.abs(r))+'%';}return b?pc(a,b):'';}"
              r"function AD(v,tv){v=v.filter(function(x){return typeof x==='number';});if(typeof tv!=='number'||v.length<K.length)return true;return Math.abs(sum(v)-tv)<=Math.abs(tv)*0.005;}"),
             (r"var sh=shr(dv,tv,c.post==='%'||/%/.test(c.h));", r"var sh=shr(dv,tv,c.post==='%'||/%/.test(c.h),AD(s.rows.map(function(x){return x[c.k];}),tv));"),
             (r"shr(val(k,m.k),tv,m.post==='%'||/%/.test(m.n))", r"shr(val(k,m.k),tv,m.post==='%'||/%/.test(m.n),AD(K.map(function(kk){return val(kk,m.k);}),tv))")):
    assert RMAP.count(a) == 1, a[:40]; RMAP = RMAP.replace(a, b)
MAPCSS = re.search(r'</style><style id="amr-map-card">(.*?)(?=</style>)', cn, re.S).group(1)
MAPCSS = re.sub(r'^\.rrow\{[^}]*\}\.rrow small\{[^}]*\}', '', MAPCSS).strip()
VXCCSS = re.search(r'<style id="vxc-ind-css">(.*?)</style>', src['bs'], re.S).group(1)
CSS = ('<style id="eng-p5">/* engine options, phase 5: district card, change bars, up/down colours */' + MAPCSS + VXCCSS +
       'td.vx-up,td.vx-up *{color:#23803A!important;font-weight:600}td.vx-dn,td.vx-dn *{color:#C44024!important;font-weight:600}</style>\n')
JS = r'''/* ---------- district map with the district-vs-country card ---------- */
''' + RMAP + r'''/* ---------- table options (phase 5): up/down colours, sorted change bars, a chart above the table ---------- */
var UD={sign:function(v){return typeof v!=='number'?'':v>0?'vx-up':v<0?'vx-dn':'';},text:function(v){v=v==null?'':String(v);return /עולה/.test(v)?'vx-up':/יורד/.test(v)?'vx-dn':'';}};
function rPre(s){var tb=$('#tb-'+s.id);if(!tb)return;if(s.diverge&&!document.getElementById('dv-'+s.id))rDiverge(s,tb);if(s.xchart&&!document.getElementById('ch-'+s.id))rXChart(s,tb);}
function rDiverge(s,tb){var D=s.diverge,k=D.col,bk=D.base,k0=s.cols[0].k,up=D.up==null?2:D.up,dn=D.dn==null?-2:D.dn;
 var FP=function(v){return (v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(1)+'%';},N=function(v){return Math.round(v).toLocaleString('en-US');},C=function(g){return g>up?'#23803A':g<dn?'#C44024':'#9A968C';};
 var R=s.rows.filter(function(r){return typeof r[k]==='number';}).map(function(r){return {n:r[k0],g:r[k],b:r[bk]};});if(!R.length)return;R.sort(function(x,y){return y.g-x.g;});
 var T=s.total&&typeof s.total[k]==='number'?{n:s.total[k0],g:s.total[k],b:s.total[bk]}:null,all=R.concat(T?[T]:[]);
 var lo=Math.min.apply(null,[0].concat(all.map(function(o){return o.g;}))),hi=Math.max.apply(null,[0].concat(all.map(function(o){return o.g;})));var pad=(hi-lo)*.04;lo-=pad;hi+=pad;
 var X=function(v){return (v-lo)/(hi-lo)*100;},z=X(0);
 function row(o,tot){return '<div class="vr'+(tot?' tot':'')+'"><div class="vn">'+esc(o.n)+(typeof o.b!=='number'?'':'<small>'+N(o.b)+' '+esc(D.baseN||'')+'</small>')+'</div><div class="vt" style="--z:'+z+'%"><i class="vb" style="left:'+X(Math.min(0,o.g))+'%;width:'+(Math.abs(o.g)/(hi-lo)*100)+'%;background:'+C(o.g)+'"></i></div><div class="vp" style="color:'+C(o.g)+'">'+FP(o.g)+'</div></div>';}
 var step=Math.abs(lo)>10||hi>10?5:2,ticks=[];for(var v=Math.ceil(lo/step)*step;v<=hi;v+=step)ticks.push(v);
 var w=el('div',{cls:'box vxc'});w.id='dv-'+s.id;tb.parentNode.insertBefore(w,tb);
 w.innerHTML='<h4>'+esc(D.h4)+'</h4><div class="u">'+esc(D.u||'')+'</div><div class="vleg">'+[['#23803A',D.legUp],['#9A968C',D.legMid],['#C44024',D.legDn]].map(function(x){return '<span><i style="background:'+x[0]+'"></i>'+esc(x[1]||'')+'</span>';}).join('')+'</div>'+R.map(function(o){return row(o,false);}).join('')+(T?row(T,true):'')+'<div class="vax"><span></span><div>'+ticks.map(function(v){return '<span style="left:'+X(v)+'%">'+(v>0?'+':v<0?'−':'')+Math.abs(v)+'%</span>';}).join('')+'</div><span></span></div>';}
function rXChart(s,tb){var X=s.xchart,b=el('div',{cls:'box'});b.style.marginBottom='14px';
 b.innerHTML='<h4>'+esc(X.h4)+'</h4><div class="u">'+esc(X.u||'')+'</div><div class="ctl" id="lg-'+s.id+'"></div><div class="ch" id="ch-'+s.id+'"></div>'+(X.read?'<p class="read"><b>איך לקרוא:</b> '+esc(X.read)+'</p>':'')+(X.cap?'<div class="cap">'+esc(X.cap)+'</div>':'');
 tb.parentNode.insertBefore(b,tb);var host=b.querySelector('.ch'),lg=b.querySelector('.ctl'),sel,fm=X.dec==null?f0:F(X.dec);
 function draw(){var o={labels:X.labels,series:X.series,fmt:fm,sel:sel};if(X.events)o.events=X.events;if(X.trend!=null)o.trend=X.trend;lineChart(host,o);legend(lg,X.series,sel);}
 sel=new Sel(X.series.length,draw);draw();if(window.MV&&MV.arm)MV.arm(host);
 var w=host.clientWidth;addEventListener('resize',function(){if(host.clientWidth!==w){w=host.clientWidth;draw();}});}
'''
def p5(s, g=''):
    o = s
    # 1. drop the page copies: map css and old rMap, the old card css, the end-of-page scripts
    s = re.sub(r'</style><style id="amr-map-card">.*?(?=</style>)', '', s, count=1, flags=re.S)
    s = s.replace('.rcard .rrow{display:grid;grid-template-columns:minmax(0,1fr) auto 56px;gap:8px;align-items:baseline;font-size:13px;padding:4px 0;border-bottom:1px solid var(--bd)}.rcard .rrow small{color:var(--mut);text-align:left}\n', '')
    s = re.sub(r'(?:/\* ---------- district map \(CBS districts, BoI card data by sub-district\) ---------- \*/\n)?function rMap\(s\)\{.*?\n(?=G\.sections\.forEach|/\* ---------- family cards)', '', s, count=1, flags=re.S)
    s = s.replace("else if(s.type==='map')rMap(s);", '').replace("if(s.type==='map')rMap(s);else ", '')
    s = re.sub(r'<style id="vxc-ind-css">.*?<script id="vac-ud-js-occ">.*?</script>\n', '', s, count=1, flags=re.S)
    s = re.sub(r'<script id="hh-chart-js">.*?</script>\n', '', s, count=1, flags=re.S)
    if s != o: s = s.replace('<!--uni-end-->\n</body>', '<!--uni-end--></body>')  # the removed scripts sat on their own line
    assert ('function rFam(' in s) == ('function rFam(' in o), g
    assert 'function rMap(' not in s and 'vxc-ind' not in s and 'hh-chart-js' not in s and 'amr-map-card' not in s, g
    # 2. one engine copy of each
    i = s.index('\nG.sections.forEach(function(s){') + 1
    s = s[:i] + JS + s[i:]
    s = s.replace('G.sections.forEach(function(s){', "G.sections.forEach(function(s){if(s.type==='map')rMap(s);else ", 1)
    assert s.count('function rTable(s){') == 1, g; s = s.replace('function rTable(s){', 'function rTable(s){rPre(s);')
    a = 'var cols=s.cols.map(function(c){var o={h:c.h,key:c.k,num:!!c.num};'
    assert s.count(a) == 1, g; s = s.replace(a, a + 'if(c.ud)o.udc=UD[c.ud];')
    a = "function cell(c,r,isTot){var v=r[c.key],td=el('td',{cls:c.num?'num':''});"
    assert s.count(a) == 1, g; s = s.replace(a, a + "if(c.udc){var u=c.udc(v);if(u)td.classList.add(u);}")
    assert s.count('</head>') == 1, g; s = s.replace('</head>', CSS + '</head>')
    return s
if __name__ == '__main__':
    for g, s0 in src.items():
        s = p5(s0, g)
        open(os.path.join(ROOT, 'gen', 'shells', g + '.html'), 'w', encoding='utf8').write(s); print(g, len(s0), '→', len(s))
