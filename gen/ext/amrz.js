(function(){
function $(s,r){return (r||document).querySelector(s);}
function el(t,a,h){var e=document.createElement(t);if(a)for(var k in a){if(k==='cls')e.className=a[k];else if(k==='style')e.style.cssText=a[k];else e.setAttribute(k,a[k]);}if(h!=null)e.innerHTML=h;return e;}
function f0(v){return v==null?'—':Math.round(v).toLocaleString('en-US').replace(/^-/,'−');}
function f1(v){return v==null?'—':(Math.round(v*10)/10).toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}).replace(/^-/,'−');}
function f2(v){return v==null?'—':(Math.round(v*100)/100).toFixed(2);}
function pc(a,b){return b?f1(a/b*100)+'%':'—';}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function sum(a){var s=0,n=0;a.forEach(function(v){if(v!=null&&isFinite(v)){s+=v;n++;}});return n?s:null;}
function niceMax(v){if(v<=0)return 1;var p=Math.pow(10,Math.floor(Math.log10(v))),m=v/p;return (m<=1?1:m<=2?2:m<=2.5?2.5:m<=5?5:10)*p;}
function trendFit(vals){var xs=[],ys=[];vals.forEach(function(v,i){if(v!=null){xs.push(i);ys.push(v);}});var n=xs.length;if(n<3)return null;var mx=sum(xs)/n,my=sum(ys)/n,sxy=0,sxx=0;for(var i=0;i<n;i++){sxy+=(xs[i]-mx)*(ys[i]-my);sxx+=(xs[i]-mx)*(xs[i]-mx);}var b=sxy/sxx;return {a:my-b*mx,b:b};}

/* multi-select legend: first click = only that, click another = add, click selected = remove, empty = all */
function Sel(n,onChange){this.n=n;this.on=null;this.cb=onChange;}
Sel.prototype.click=function(i){if(this.on===null){this.on=[i];}else{var k=this.on.indexOf(i);if(k>=0)this.on.splice(k,1);else this.on.push(i);if(!this.on.length||this.on.length===this.n)this.on=null;}this.cb();};
Sel.prototype.has=function(i){return this.on===null||this.on.indexOf(i)>=0;};
Sel.prototype.reset=function(){this.on=null;this.cb();};
function legend(host,items,sel){host.innerHTML='';items.forEach(function(it,i){var b=el('button',{cls:'chip','aria-pressed':String(sel.on!==null&&sel.has(i))},'<i style="background:'+it.c+'"></i>'+esc(it.n));if(sel.on!==null&&!sel.has(i))b.classList.add('off');b.onclick=function(){sel.click(i);};host.appendChild(b);});var a=el('button',{cls:'chip','aria-pressed':String(sel.on===null)},'הכול');a.onclick=function(){sel.reset();};host.appendChild(a);}

/* ===================== MOTION ===================== */
var MV=(function(){
 var OFF=/[?&]motion=off\b/.test(location.search)||!('IntersectionObserver' in window);
 var mq=window.matchMedia?matchMedia('(prefers-reduced-motion: reduce)'):null;
 function calm(){return OFF||(mq&&mq.matches);}
 var io=null,pend=[];
 function go(e){if(e.classList.contains('in'))return;e.classList.add('in');}
 function finishAll(){document.documentElement.classList.add('mvoff');document.querySelectorAll('.mvw,.mvb,.mvs,.mvd,.mvt,.mvp,.mvr').forEach(function(e){e.classList.add('in');});}
 function seen(es){es.forEach(function(en){var e=en.target;if(e.classList.contains('in')||e._b)return;var r=e.getBoundingClientRect(),vh=innerHeight||1,vis=Math.max(0,Math.min(r.bottom,vh)-Math.max(r.top,0));
   var ok=en.isIntersecting&&r.height>0&&(vis/r.height>=0.6||vis/vh>=0.55);
   if(e.classList.contains('mvr'))ok=en.isIntersecting&&r.top<vh*0.9;
   if(ok){e._b=setTimeout(function(){e._b=0;go(e);io.unobserve(e);},150+(e._d||0));}});}
 function arm(e,delay){if(!e)return;if(calm()){e.classList.add('in');return;}if(e.classList.contains('in'))return;e._d=delay||0;
   if(!io)io=new IntersectionObserver(seen,{threshold:[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]});io.observe(e);pend.push(e);}
 function sweep(){var vh=innerHeight;pend=pend.filter(function(e){if(e.classList.contains('in'))return false;var r=e.getBoundingClientRect();if(!r.width&&!r.height)return true;if(r.bottom<0){e.classList.add('mvskip');go(e);return false;}
   if(e.classList.contains('mvr')&&r.top<vh*0.9&&!e._b){e._b=setTimeout(function(){e._b=0;go(e);},150+(e._d||0));}return true;});}
 function rows(host){if(calm())return;var groups=new Map();host.querySelectorAll('tbody tr, .kpi, .card, .tl li, .lg > *').forEach(function(r){var p=r.parentElement,g=groups.get(p)||0;groups.set(p,g+1);r.classList.add('mvr');arm(r,Math.min(g,16)*55);});}
 if(calm())document.documentElement.classList.add('mvoff');
 if(mq){var on=function(){if(mq.matches)finishAll();};mq.addEventListener?mq.addEventListener('change',on):mq.addListener(on);}
 addEventListener('beforeprint',finishAll);addEventListener('scroll',function(){requestAnimationFrame(sweep);},{passive:true});setInterval(sweep,700);
 return {arm:arm,rows:rows,finishAll:finishAll,calm:calm};
})();
/* ===================== LINE / AREA CHART ===================== */
/* cfg: {labels:[], series:[{n,c,v:[]}], stacked:bool, fmt:fn, trend:bool, events:[{i,t}], zero:bool, sel:Sel, unit:'' } */
function lineChart(host,cfg){
 var done=host.classList.contains('in')||MV.calm();
 host.innerHTML='';host.classList.add('mvw');if(done)host.classList.add('in');
 var W=host.clientWidth||600,H=host.clientHeight||260,pl=52,pr=16,pt=14,pb=26;
 var iw=W-pl-pr,ih=H-pt-pb,n=cfg.labels.length;
 var vis=cfg.series.map(function(s,i){return !cfg.sel||cfg.sel.has(i);});
 var mx=0,mn=0;
 for(var j=0;j<n;j++){var st=0;cfg.series.forEach(function(s,i){if(!vis[i]||s.v[j]==null)return;if(cfg.stacked){st+=s.v[j];mx=Math.max(mx,st);}else{mx=Math.max(mx,s.v[j]);mn=Math.min(mn,s.v[j]);}});}
 var z=cfg.stacked?0:(cfg.min||0);var span=(mx-(mn<0?mn:z))*1.05||1,stp=niceMax(span/5),bot=mn<0?Math.floor(mn*1.02/stp)*stp:z,top=bot;while(mx*1.02>top)top+=stp;top=top>bot?top:bot+stp;
 function X(i){return pl+(n<=1?iw/2:iw*i/(n-1));}
 function Y(v){return pt+ih*(1-(v-bot)/(top-bot));}
 var ns='http://www.w3.org/2000/svg';
 var bg=document.createElementNS(ns,'svg'),fg=document.createElementNS(ns,'svg');
 bg.setAttribute('viewBox','0 0 '+W+' '+H);fg.setAttribute('viewBox','0 0 '+W+' '+H);bg.setAttribute('aria-hidden','true');fg.setAttribute('aria-hidden','true');
 var gp=document.createElementNS(ns,'g');gp.setAttribute('class','plot');fg.appendChild(gp);
 var ticks=Math.round((top-bot)/stp);for(var t=0;t<=ticks;t++){var v=bot+stp*t,y=Y(v);var ln=document.createElementNS(ns,'line');ln.setAttribute('x1',pl);ln.setAttribute('x2',W-pr);ln.setAttribute('y1',y);ln.setAttribute('y2',y);ln.setAttribute('stroke',Math.abs(v)<1e-9&&bot<0?'#5E5B55':'rgba(19,18,17,.08)');ln.setAttribute('stroke-width',Math.abs(v)<1e-9&&bot<0?1.4:1);bg.appendChild(ln);
  var yl=el('div',{cls:'yl',style:'left:0;width:'+(pl-6)+'px;top:'+y+'px'},(cfg.afmt||cfg.fmt||f0)(v));host.appendChild(yl);}
 var step=Math.max(1,Math.ceil(n/(W<500?6:12)));if(cfg.every){step=cfg.every;while(iw*step/n<66)step+=cfg.every;}
 cfg.labels.forEach(function(l,i){if(i%step&&i!==n-1)return;if(i===n-1&&i%step&&(n-1)%step<step*0.6)return;host.appendChild(el('div',{cls:'xl',style:'left:'+X(i)+'px'},esc(l)));});
 (cfg.events||[]).forEach(function(ev){var x=X(ev.i);var ln=document.createElementNS(ns,'line');ln.setAttribute('x1',x);ln.setAttribute('x2',x);ln.setAttribute('y1',pt);ln.setAttribute('y2',pt+ih);ln.setAttribute('stroke','#D09129');ln.setAttribute('stroke-dasharray','3 3');ln.setAttribute('stroke-width','1');bg.appendChild(ln);host.appendChild(el('div',{cls:'ev',style:'left:'+x+'px;top:'+(pt-2)+'px'},esc(ev.t)));});
 var base=new Array(n).fill(0);
 cfg.series.forEach(function(s,si){if(!vis[si])return;
  var pts=[],lo=[];for(var i=0;i<n;i++){if(s.v[i]==null){pts.push(null);lo.push(null);continue;}var b=cfg.stacked?base[i]:0,v=s.v[i]+b;pts.push([X(i),Y(v)]);lo.push([X(i),Y(b)]);if(cfg.stacked)base[i]=v;}
  var segs=[],cur=[];pts.forEach(function(p,i){if(p){cur.push(i);}else if(cur.length){segs.push(cur);cur=[];}});if(cur.length)segs.push(cur);
  segs.forEach(function(sg){var d=sg.map(function(i,k){return (k?(cfg.step?'L'+pts[i][0].toFixed(1)+' '+pts[sg[k-1]][1].toFixed(1)+' L':'L'):'M')+pts[i][0].toFixed(1)+' '+pts[i][1].toFixed(1);}).join(' ');
   if(cfg.stacked){var a=d+' '+sg.slice().reverse().map(function(i){return 'L'+lo[i][0].toFixed(1)+' '+lo[i][1].toFixed(1);}).join(' ')+' Z';var ar=document.createElementNS(ns,'path');ar.setAttribute('d',a);ar.setAttribute('fill',s.c);ar.setAttribute('fill-opacity','.55');gp.appendChild(ar);}
   var p=document.createElementNS(ns,'path');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',s.c);p.setAttribute('stroke-width','2.4');p.setAttribute('stroke-linejoin','round');gp.appendChild(p);
   if(sg.length===1||n<=14)sg.forEach(function(i){var c=document.createElementNS(ns,'circle');c.setAttribute('cx',pts[i][0]);c.setAttribute('cy',pts[i][1]);c.setAttribute('r','3');c.setAttribute('fill',s.c);gp.appendChild(c);});});
  if(cfg.trend&&!cfg.stacked){var tv=s.v.slice();if(cfg.trendSkipLast)tv[tv.length-1]=null;var fit=trendFit(tv);if(fit){var tl=document.createElementNS(ns,'line');tl.setAttribute('x1',X(0));tl.setAttribute('x2',X(n-1));tl.setAttribute('y1',Y(fit.a));tl.setAttribute('y2',Y(fit.a+fit.b*(n-1)));tl.setAttribute('stroke',s.c);tl.setAttribute('stroke-dasharray','6 5');tl.setAttribute('stroke-width','1.3');tl.setAttribute('stroke-opacity','.8');gp.appendChild(tl);}}
 });
 if(cfg.stacked&&cfg.trend){var tot=[],cum=[];for(var i=0;i<n;i++){cum.push(0);var s0=null;cfg.series.forEach(function(s,si){if(vis[si]&&s.v[i]!=null)s0=(s0||0)+s.v[i];});tot.push(s0);}cfg.series.forEach(function(s,si){if(!vis[si])return;var cv=[];for(var i=0;n>i;i++){if(s.v[i]==null){cv.push(null);continue;}cum[i]+=s.v[i];cv.push(cum[i]);}var f=trendFit(cv);if(!f)return;var l=document.createElementNS(ns,'line');l.setAttribute('class','otr-l');l.setAttribute('x1',X(0));l.setAttribute('x2',X(n-1));l.setAttribute('y1',Y(f.a));l.setAttribute('y2',Y(f.a+f.b*(n-1)));l.setAttribute('stroke',s.c);l.setAttribute('stroke-dasharray','5 4');l.setAttribute('stroke-width','1.4');gp.appendChild(l);});var fit=trendFit(tot);if(fit){['#fff','#111110'].forEach(function(c,k){var tl=document.createElementNS(ns,'line');tl.setAttribute('class','otr-t');tl.setAttribute('x1',X(0));tl.setAttribute('x2',X(n-1));tl.setAttribute('y1',Y(fit.a));tl.setAttribute('y2',Y(fit.a+fit.b*(n-1)));tl.setAttribute('stroke',c);if(k)tl.setAttribute('stroke-dasharray','9 5');tl.setAttribute('stroke-width',k?'2.4':'4.8');tl.setAttribute('stroke-linecap','round');if(!k)tl.setAttribute('stroke-opacity','.85');gp.appendChild(tl);});}}
 host.insertBefore(bg,host.firstChild);host.appendChild(fg);
 var cur=document.createElementNS(ns,'line');cur.setAttribute('stroke','#111111');cur.setAttribute('y1',pt);cur.setAttribute('y2',pt+ih);cur.style.display='none';fg.appendChild(cur);
 var hit=el('div',{cls:'hit',tabindex:'0','aria-label':'גרף: העבירו עכבר או חיצים לקריאת ערכים'}),tip=el('div',{cls:'tip'});tip.style.display='none';host.appendChild(hit);host.appendChild(tip);
 function show(i){cur.setAttribute('x1',X(i));cur.setAttribute('x2',X(i));cur.style.display='';var tot=0,h='<b>'+esc(cfg.labels[i])+'</b>',any=false;
  cfg.series.forEach(function(s,si){if(vis[si]&&s.v[i]!=null){tot+=s.v[i];any=true;}});
  cfg.series.forEach(function(s,si){if(!vis[si])return;var v=s.v[i];h+='<div class="tr"><span><i style="background:'+s.c+'"></i>'+esc(s.n)+'</span><span class="tv">'+(v==null?'אין נתון':(cfg.fmt||f0)(v)+(cfg.stacked&&tot>0&&v>=0?' · '+pc(v,tot):''))+'</span></div>';});
  h+=cfg.noTot?'':'<div class="tr tt"><span>'+(cfg.totLabel||'סך הכול')+'</span><span class="tv">'+(any?(cfg.fmt||f0)(tot):'—')+'</span></div>';
  tip.innerHTML=h;tip.style.display='';var x=X(i),tw=tip.offsetWidth;tip.style.left=Math.max(0,Math.min(W-tw,x+(x>W/2?-tw-12:12)))+'px';tip.style.top='8px';hit._i=i;}
 function idx(cx){var r=host.getBoundingClientRect(),x=cx-r.left;return Math.max(0,Math.min(n-1,Math.round((x-pl)/(iw/(Math.max(1,n-1))))));}
 hit.addEventListener('mousemove',function(e){show(idx(e.clientX));});
 hit.addEventListener('touchstart',function(e){show(idx(e.touches[0].clientX));},{passive:true});
 hit.addEventListener('mouseleave',function(){tip.style.display='none';cur.style.display='none';});
 hit.addEventListener('keydown',function(e){var i=hit._i==null?n-1:hit._i;if(e.key==='ArrowLeft')show(Math.max(0,i-1));else if(e.key==='ArrowRight')show(Math.min(n-1,i+1));});
 hit.addEventListener('blur',function(){tip.style.display='none';cur.style.display='none';});
 if(!done)MV.arm(host);
}
var RS=[];function onResize(fn){RS.push(fn);}var rsT=0;addEventListener('resize',function(){clearTimeout(rsT);rsT=setTimeout(function(){RS.forEach(function(f){f();});},150);});

/* ===================== TABLE ===================== */
/* cols:[{h,num,fmt,key,pct:true}] rows:[{...}] tot:{...} opts:{search:true,sort:true,cardify} */
function table(host,cols,rows,tot,opts){opts=opts||{};host.innerHTML='';
 var t=el('table',{cls:'cardify'}),th=el('thead'),tr=el('tr');
 cols.forEach(function(c,ci){var h=el('th',{cls:(c.num?'num ':'')+(opts.sort!==false?'sort':''),scope:'col'},esc(c.h));if(opts.sort!==false){h.onclick=function(){var d=h.getAttribute('data-dir')==='desc'?'asc':'desc';t.querySelectorAll('th').forEach(function(x){x.removeAttribute('data-dir');});h.setAttribute('data-dir',d);
   var bodyRows=[].slice.call(tb.querySelectorAll('tr'));bodyRows.sort(function(a,b){var x=a._r[c.key],y=b._r[c.key];if(x==null)return 1;if(y==null)return -1;if(typeof x==='string')return d==='asc'?x.localeCompare(y,'he'):y.localeCompare(x,'he');return d==='asc'?x-y:y-x;});bodyRows.forEach(function(r){tb.appendChild(r);});};}
  tr.appendChild(h);});th.appendChild(tr);t.appendChild(th);
 var tb=el('tbody');
 function cell(c,r,isTot){var v=r[c.key],td=el('td',{cls:c.num?'num':''});if(c.udc){var u=c.udc(v);if(u)td.classList.add(u);}if(c.num)td.setAttribute('data-l',c.h);
  var txt=c.fmt?c.fmt(v,r):(v==null?'—':esc(v));if(c.pct&&v!=null&&r!==tot&&c.base!=null){txt+='<small>'+pc(v,c.base)+'</small>';}if(c.pct&&r===tot&&v!=null)txt+='<small>100%</small>';td.innerHTML=txt;return td;}
 rows.forEach(function(r){var row=el('tr');row._r=r;cols.forEach(function(c){row.appendChild(cell(c,r));});tb.appendChild(row);});t.appendChild(tb);
 if(tot){var tf=el('tfoot'),rr=el('tr',{cls:'tot'});cols.forEach(function(c){rr.appendChild(cell(c,tot,true));});tf.appendChild(rr);t.appendChild(tf);}
 host.appendChild(t);if(opts.search){var inp=$(opts.search);inp.oninput=function(){var q=inp.value.trim();[].forEach.call(tb.rows,function(r){var s=(r.cells[0].textContent+' '+(r.cells[1]?r.cells[1].textContent:''));r.hidden=q&&s.indexOf(q)<0;});};}
 MV.rows(host);return t;}

/* ===================== DONUT ===================== */
function donut(host,items,opts){opts=opts||{};host.innerHTML='';host.classList.add('mvd');var tot=sum(items.map(function(x){return x.v;}));
 var ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 120 120');svg.setAttribute('role','img');svg.setAttribute('aria-label',opts.label||'תרשים עוגה');
 var a0=-Math.PI/2,R=46,r=28;
 var sel=host._sel;
 items.forEach(function(x,i){var f=x.v/tot,a1=a0+f*2*Math.PI,large=f>0.5?1:0;
  var p=document.createElementNS(ns,'path');var cx=60,cy=60,rm=(R+r)/2;
  var d='M'+(cx+rm*Math.cos(a0))+' '+(cy+rm*Math.sin(a0))+' A'+rm+' '+rm+' 0 '+large+' 1 '+(cx+rm*Math.cos(a1-0.0001))+' '+(cy+rm*Math.sin(a1-0.0001));
  p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',x.c);p.setAttribute('stroke-width',R-r);p.setAttribute('pathLength','100');p.setAttribute('stroke-dasharray','100 100');p.setAttribute('class','arc');p.style.setProperty('--i',i);
  if(sel&&!sel.has(i))p.setAttribute('stroke-opacity','.18');
  var ttl=document.createElementNS(ns,'title');ttl.textContent=x.n+': '+(opts.fmt||f1)(x.v)+' · '+pc(x.v,tot)+' מסך '+(opts.fmt||f1)(tot);p.appendChild(ttl);
  p.style.cursor='pointer';p.addEventListener('click',function(){if(sel)sel.click(i);});svg.appendChild(p);a0=a1;});
 host.appendChild(svg);
 var lg=el('div',{cls:'lg'});items.forEach(function(x,i){var b=el('button',{'aria-label':x.n},'<i style="background:'+x.c+'"></i>');b.onclick=function(){if(sel)sel.click(i);};lg.appendChild(b);lg.appendChild(el('span',null,esc(x.n)+(x.calc?' <span class="na">*</span>':'')));lg.appendChild(el('span',{cls:'v tv'},(opts.fmt||f1)(x.v)));lg.appendChild(el('span',{cls:'p tv'},pc(x.v,tot)));});
 lg.appendChild(el('span',{cls:'t'},''));lg.appendChild(el('span',{cls:'t'},'סך הכול'));lg.appendChild(el('span',{cls:'t v tv'},(opts.fmt||f1)(tot)));lg.appendChild(el('span',{cls:'t p tv'},'100%'));
 host.appendChild(lg);MV.arm(host);}


function FM(d){return function(v){return v==null?'—':Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d}).replace(/^/,v<0&&Math.abs(v)>=Math.pow(10,-d)/2?'−':'');};}
function line(host,lg,c){var sel=new Sel(c.s.length,draw),mx=0,mn=1e12;c.s.forEach(function(s){s.v.forEach(function(v){if(v!=null){mx=Math.max(mx,Math.abs(v));mn=Math.min(mn,v);}});});
 var ax=mx>=20?0:mx>=5?1:Math.min(2,Math.max(1,c.d)),tf=FM(c.d),af=FM(ax),area=c.type==='area';
 function draw(){if(!host.clientWidth)return;if(c.s.length>1)legend(lg,c.s,sel);lineChart(host,{labels:c.x,series:c.s,stacked:area,sel:sel,trend:!!c.trend||area,fmt:tf,afmt:af,noTot:!area,every:c.every,min:c.min,step:c.step});}
 draw();var w=host.clientWidth;function chk(){if(host.clientWidth&&host.clientWidth!==w){w=host.clientWidth;draw();}}
 if(window.ResizeObserver)new ResizeObserver(chk).observe(host);else addEventListener('resize',chk);}
function pie(host,c){host._sel=new Sel(c.items.length,draw);function draw(){donut(host,c.items,{fmt:FM(c.d),label:c.h4});}draw();}
function rank(host,c){var R=c.rows.slice(),A=['','ממוצע',c.avg,false,1],i=0;while(R.length>i&&R[i][2]>=c.avg)i++;R.forEach(function(r){r[0]=1+R.filter(function(q){return q[2]>r[2];}).length;});R.splice(i,0,A);
 var hi=0,lo=0;R.forEach(function(r){hi=Math.max(hi,r[2]);lo=Math.min(lo,r[2]);});var sp=hi-lo||1,z=-lo/sp*100,f=FM(c.d),p=c.u.charAt(0)==='%'?'%':'';
 host.innerHTML='<ol class="rk">'+R.map(function(r){var w=Math.abs(r[2])/sp*100;return '<li class="'+(r[4]?'av':r[3]?'il':'')+'"><span class="n">'+(r[0]||'–')+'</span><span class="c">'+esc(r[1])+'</span><span class="b"><i style="width:'+w.toFixed(2)+'%;right:'+(r[2]>=0?z:z-w).toFixed(2)+'%"></i></span><span class="v'+(0>r[2]?' neg':'')+'"><bdi dir="ltr">'+f(r[2])+p+'</bdi></span></li>';}).join('')+'</ol>';}
function tab(host,t){var F=t.cols.map(function(c){return c.t==='n'?FM(c.d):c.t==='p'?function(v){return v==null?'—':'<span class="'+(0>v?'neg':'')+'"><bdi dir="ltr">'+(v>0?'+':'')+FM(1)(v)+'%</bdi></span>';}:function(v){return esc(v==null||v===''?(v===''?'':'—'):v);};});
 var cols=t.cols.map(function(c,i){return {h:c.h,key:'k'+i,num:c.t!=='s',fmt:F[i]};});
 function row(r){var o={};r.forEach(function(v,i){o['k'+i]=v;});return o;}
 table(host,cols,t.rows.map(row),t.foot?row(t.foot):null,{sort:true});
 var T=host.querySelector('table');T.setAttribute('data-pol','up');if(t.fn&&!t.foot){var f=el('tfoot');f.innerHTML='<tr class="nf"><td colspan="'+cols.length+'">'+esc(t.fn)+'</td></tr>';T.appendChild(f);}else if(t.fn)host.appendChild(el('div',{cls:'note'},esc(t.fn)));}
function build(b){var d=JSON.parse(b.querySelector('script').textContent);
 d.charts.forEach(function(c,i){var h=b.querySelector('[data-c="'+i+'"]');if(c.type==='pie')pie(h,c);else if(c.type==='rank')rank(h,c);else line(h,b.querySelector('[data-l="'+i+'"]'),c);});
 d.tables.forEach(function(t,i){tab(b.querySelector('[data-t="'+i+'"]'),t);});}
/* a block inside a closed tab is built when its tab opens */
function go(){[].forEach.call(document.querySelectorAll('.amrz'),function(b){if(b._d||!b.offsetParent)return;b._d=1;build(b);});}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go();
addEventListener('load',go);document.addEventListener('click',function(){setTimeout(go,30);setTimeout(go,300);});
})();