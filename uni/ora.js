/* Ora site layer v1 (19.12.2026): approved decisions from the preview, for every dashboard. One table per block, chart beside a narrow table, sharp tabs, numbered and tracked section nav, "פרשנות:" label, sort marks, in-cell bars, KPI squares. */
(function(){
 function sbsWrap(){try{if(typeof G==='undefined'||!G.sections)return;G.sections.forEach(function(x){if(x.type!=='chart'||!x.series||x.series.length>3||x.table==='none')return;var lg=document.getElementById('lg-'+x.id),ch=document.getElementById('ch-'+x.id),tb=document.getElementById('tb-'+x.id);if(!lg||!ch||!tb||lg.parentNode!==tb.parentNode||lg.closest('.osbs'))return;var g=document.createElement('div');g.className='osbs';var a=document.createElement('div');lg.parentNode.insertBefore(g,lg);a.appendChild(lg);a.appendChild(ch);g.appendChild(a);g.appendChild(tb);try{if(typeof CH!=='undefined'&&CH[x.id])CH[x.id].sel.cb()}catch(e){}})}catch(e){}}
 function labels(){[].forEach.call(document.querySelectorAll('.read>b:first-child,.tk>b:first-child'),function(b){var t=b.textContent.trim();if(/^(איך לקרוא|קריאה \(פרשנות\)|בשורה אחת \(פרשנות\)|בשורה אחת|קריאה)\s*:?$/.test(t))b.textContent='פרשנות:'})}
 function go(){
 sbsWrap();labels();
 /* one wide table: blocks with the same first column and the same rows are joined side by side */
 function colJoin(host){if(host._m)return;var ts=[].slice.call(host.querySelectorAll('table')).filter(function(t){return t.tHead&&t.tHead.rows.length===1&&t.tBodies.length&&!t.tFoot});if(ts.length<2)return;var c0=function(t){var c=t.tHead.rows[0].cells[0];return c?c.textContent.trim():''};var rk=function(t){return [].map.call(t.tBodies[0].rows,function(r){return r.cells[0]?r.cells[0].textContent.trim():''}).join('|')};var f=ts[0],k=c0(f),r0=rk(f);var grp=ts.filter(function(t){return t.parentNode===f.parentNode&&c0(t)===k&&rk(t)===r0});if(grp.length<2)return;host._m=1;var hr=f.tHead.rows[0],fr=f.tBodies[0].rows;grp.slice(1).forEach(function(t){[].slice.call(t.tHead.rows[0].cells,1).forEach(function(c){var n=c.cloneNode(true);n.classList.remove('sort','srt');n.removeAttribute('aria-sort');n.removeAttribute('data-dir');hr.appendChild(n)});[].slice.call(t.tBodies[0].rows).forEach(function(r,i){if(fr[i])[].slice.call(r.cells,1).forEach(function(c){fr[i].appendChild(c)})});t.remove()});f.classList.add('ojoin');host._m=0}
 /* one table: blocks with the same header are merged into the first, header stays frozen */
 function oneTab(host){if(host._m)return;var ts=[].slice.call(host.querySelectorAll('table'));if(ts.length<2)return;var key=function(t){var h=t.tHead;return h?h.textContent.replace(/\s+/g,' ').trim():null};var k0=key(ts[0]);if(!k0)return;var same=ts.filter(function(t){return key(t)===k0});if(same.length<2)return;host._m=1;var first=same[0],tb=first.tBodies[0]||first.appendChild(document.createElement('tbody'));same.slice(1).forEach(function(t){[].slice.call(t.tBodies).forEach(function(b){while(b.rows.length)tb.appendChild(b.rows[0])});if(t.tFoot){if(first.tFoot)first.tFoot.remove();first.appendChild(t.tFoot)}var w=t.parentNode,blk=w;while(blk.parentNode&&blk.parentNode!==host)blk=blk.parentNode;if(blk!==host&&!blk.contains(first))blk.remove();else t.remove()});var w0=first.parentNode,b0=w0;while(b0.parentNode&&b0.parentNode!==host)b0=b0.parentNode;if(b0!==w0)[].slice.call(b0.children).forEach(function(c){if(c!==w0&&!c.contains(first)&&!c.querySelector('input,button,select')&&/\d{4}/.test(c.textContent))c.remove()});first.classList.add('omerged');host._m=0}
 if(typeof G!=='undefined'&&G&&G.sections)[].forEach.call(document.querySelectorAll('[id^="tb-"]'),function(h){oneTab(h);colJoin(h);if(window.MutationObserver)new MutationObserver(function(){if(!h._m){oneTab(h);colJoin(h)}}).observe(h,{childList:true,subtree:true})});
 /* side by side: the table starts on the chart's top line and is no taller than the chart */
 function sbsFit(){[].forEach.call(document.querySelectorAll('.osbs'),function(g){var a=g.firstElementChild,t=g.lastElementChild;if(!a||!t||a===t)return;if(getComputedStyle(g).display!=='grid'){t.style.marginTop='';t.style.maxHeight='';return}var c=a.matches('.ch,.ocol,.osk')?a:(a.querySelector('.ch,.ocol,.osk')||a);var r=c.getBoundingClientRect();if(!r.height)return;t.style.marginTop=Math.max(0,Math.round(r.top-a.getBoundingClientRect().top))+'px';t.style.maxHeight=Math.round(r.height)+'px'})}
 sbsFit();requestAnimationFrame(sbsFit);addEventListener('resize',sbsFit);addEventListener('load',sbsFit);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(sbsFit);[].forEach.call(document.querySelectorAll('.tabs .tab'),function(t){t.addEventListener('click',function(){setTimeout(sbsFit,60)})});
 var hd=document.querySelector('header');function stk(){if(hd&&getComputedStyle(hd).position==='sticky')document.documentElement.style.setProperty('--stick',hd.getBoundingClientRect().height+'px');else document.documentElement.style.setProperty('--stick','0px')}stk();addEventListener('resize',stk);
 var tbs=[].slice.call(document.querySelectorAll('.tabs .tab'));tbs.forEach(function(t,i){if(!t.querySelector('.tn,.cnt,i'))t.insertAdjacentHTML('afterbegin','<span class="tn">'+String(i+1).padStart(2,'0')+'</span>')});
 // every section nav: number its links (unless the page already numbers them) and mark the section on screen
 [].forEach.call(document.querySelectorAll('nav.lk'),function(nav){var links=[].slice.call(nav.querySelectorAll('a[href^="#"]'));if(!links.length)return;
  var numbered=links.some(function(a){return a.querySelector('i,.ora-n')});
  if(!numbered)links.forEach(function(a,i){var n=String(i+1).padStart(2,'0');a.insertAdjacentHTML('afterbegin','<span class="ora-n">'+n+'</span>');var t=document.querySelector(a.getAttribute('href'));var h=t&&t.querySelector('h3');if(h&&!h.querySelector('.no,.ora-n'))h.insertAdjacentHTML('afterbegin','<span class="ora-n">'+n+'</span>')});
  if(!window.IntersectionObserver)return;var vis={};var off=function(){var hd=document.querySelector('header');return hd?hd.getBoundingClientRect().height+12:120};
  var io=new IntersectionObserver(function(es){es.forEach(function(e){vis[e.target.id]=e.isIntersecting?e.boundingClientRect.top:null});if(nav.hidden||!nav.offsetParent)return;var best=null,bt=1e9,o=off();Object.keys(vis).forEach(function(k){if(vis[k]!==null&&Math.abs(vis[k]-o)<bt){bt=Math.abs(vis[k]-o);best=k}});if(!best)return;
   links.forEach(function(a){var on=a.getAttribute('href')==='#'+best;a.setAttribute('aria-current',String(on));a.classList.toggle('on',on);if(on&&nav.scrollWidth>nav.clientWidth){var nr=nav.getBoundingClientRect(),ar=a.getBoundingClientRect();if(ar.left<nr.left+8||ar.right>nr.right-8)nav.scrollTo({left:nav.scrollLeft+(ar.left+ar.width/2)-(nr.left+nr.width/2),behavior:'smooth'})}})},{rootMargin:'-110px 0px -55% 0px',threshold:[0,.01]});
  links.forEach(function(a){var t=document.querySelector(a.getAttribute('href'));if(t)io.observe(t)})});
 }
 go();
})();

(function(){
function lab(th){var s=th.getAttribute('aria-sort'),d=th.getAttribute('data-dir')||(s==='ascending'?'asc':s==='descending'?'desc':'');var old=th.querySelector(':scope>.sind');if(d!=='asc'&&d!=='desc'){if(old)old.remove();return;}
 var num=th.classList.contains('num')||th.classList.contains('n');var w=num?(d==='desc'?'גדול לקטן':'קטן לגדול'):(d==='desc'?'ת–א':'א–ת');var h='<span class="sarr">'+(d==='desc'?'▼':'▲')+'</span>'+w;
 if(!old){old=document.createElement('span');old.className='sind';old.setAttribute('aria-hidden','true');th.appendChild(old);}if(old.innerHTML!==h)old.innerHTML=h;}
function all(){document.querySelectorAll('th').forEach(function(t){if(t.hasAttribute('data-dir')||t.hasAttribute('aria-sort')||t.querySelector(':scope>.sind'))lab(t);});}
var q=0;function sched(){if(!q)q=requestAnimationFrame(function(){q=0;all();});}
try{new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='attributes'&&m.target.tagName==='TH')lab(m.target);else if(m.type==='childList')sched();});}).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['data-dir','aria-sort']});}catch(e){}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);else all();})();
/* v8 (19.12.2026): tables with more than 5 columns get the cars "importers" format: a bar inside every count cell, width by the column's largest value.
   Count columns only: signed changes and percentages keep their own colours, totals rows and heat-map tables are skipped. */
(function(){
 function num(t){t=String(t).replace(/[\u200e\u200f]/g,'').trim();if(!t||/^[—–-]$/.test(t))return null;if(/%/.test(t)||/^[+−-]/.test(t))return NaN;var m=t.replace(/,/g,'').match(/^-?\d+(\.\d+)?/);return m?parseFloat(m[0]):NaN}
 function bars(tb){if(tb.classList.contains('ocar')||tb.closest('.omx,.ogap,#ora-sum,.ocarw,#tb-p_map_teal')||!tb.tBodies[0])return;var hr=tb.tHead&&tb.tHead.rows[tb.tHead.rows.length-1];var nc=hr?hr.cells.length:0;if(nc<=5)return;
  /* count only data columns: skip the description column, text columns and summary columns (total) */
  var rws=[].slice.call(tb.tBodies[0].rows),nd=0;for(var cc=1;cc<nc;cc++){var hh=(hr.cells[cc].textContent||'').replace(/\s+/g,' ');if(/סה"כ|סה״כ|סך|סיכום|total|%|אחוז|שיעור|חלק|שינוי/i.test(hh))continue;var dn=0,tn=0,pn=0;rws.forEach(function(r){var td=r.cells[cc];if(!td)return;var s=String(td.textContent).replace(/[\u200e\u200f]/g,'').trim();if(!s||/^[—–-]$/.test(s))return;tn++;if(/^[+−-]?[₪$]?\d/.test(s.replace(/,/g,'')))dn++;if(/%\s*$/.test(s))pn++});if(tn&&pn/tn>=.5)continue;if(tn&&dn/tn>=.5)nd++}
  if(nd<=5)return;
  var rows=[].slice.call(tb.tBodies[0].rows);for(var c=1;c<nc;c++){var vals=[],ok=true,any=0;rows.forEach(function(r){var td=r.cells[c];if(!td)return;var t=td.childNodes.length?(td.firstChild.textContent||''):td.textContent;var v=num(t);if(v===null)return;if(isNaN(v)){ok=false;return}vals.push([td,v]);any++});
   if(!ok||any<2)continue;var mx=Math.max.apply(null,vals.map(function(x){return Math.abs(x[1])}));if(!mx)continue;
   vals.forEach(function(x){var w=Math.max(2,Math.round(Math.abs(x[1])/mx*100));x[0].classList.add('ocb');x[0].style.setProperty('--w',w+'%')})}
  tb.classList.add('ocb-on')}
 function run(){[].forEach.call(document.querySelectorAll('main table'),bars)}
 var st=document.createElement('style');st.textContent='table.ocb-on td.ocb{background-image:linear-gradient(to right,rgba(64,96,170,.17) var(--w),transparent var(--w));background-repeat:no-repeat;background-origin:content-box;background-size:100% 1.15em;background-position:0 .2em;background-position:0 calc((1lh - 1.15em) / 2)}table.ocb-on>tbody>tr>td{vertical-align:top}';document.head.appendChild(st);
 var t=0;function soon(){clearTimeout(t);t=setTimeout(run,350)}
 if(document.readyState!=='loading')soon();else addEventListener('DOMContentLoaded',soon);addEventListener('load',soon);
 try{new MutationObserver(function(m){if(m.some(function(x){return x.type==='childList'&&x.target.closest&&x.target.closest('main')&&!(x.target.closest('table')&&x.target.closest('table').classList.contains('ocb-on')&&x.addedNodes.length===0)}))soon()}).observe(document.body,{childList:true,subtree:true})}catch(e){}
})();
/* site v1.1 safety net: a chart that was re-drawn after its entrance observer was armed still builds when it comes into view */
(function(){if(!('IntersectionObserver' in window))return;var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&e.intersectionRatio>=.35){e.target.classList.add('go');io.unobserve(e.target)}})},{threshold:[.35]});
 function scan(){[].forEach.call(document.querySelectorAll('svg.pie:not(.go):not(.done)'),function(s){if(!s._oraWatch){s._oraWatch=1;io.observe(s)}})}
 scan();addEventListener('load',scan);setInterval(scan,1200)})();
/* site v1.1: compact tables only where there is room; inside a narrow box (a chart card, a half-width column) the table fills its box */
(function(){function fit(){[].forEach.call(document.querySelectorAll('main table'),function(t){var p=t.parentElement;if(!p)return;var w=p.clientWidth;t.classList.toggle('ofull',w>0&&w<760);t.classList.remove('owrap');if(t.offsetParent&&t.scrollWidth>p.clientWidth+1)t.classList.add('owrap')})}
 fit();addEventListener('load',fit);addEventListener('resize',function(){clearTimeout(fit._t);fit._t=setTimeout(fit,150)});setTimeout(fit,800)})();
/* wave 2 (20.12.2026): colour by meaning, not by sign. Green = better, red = worse, black = a change with no good or bad side.
   Each signed % cell takes the metric it belongs to from (1) data-pol on the cell, row, column or table (up|down|none),
   else (2) a known exception by heading (OVR), else (3) the words of its column header, row label and heading, in that order:
   the first that names a known metric decides (in one text: worse-when-up, then prices, then better-when-up, then neutral). Unknown metrics keep the sign colours (up = green). Sets data-op="i" (rise is bad) or "n" (neutral). */
(function(){
 var BAD=/נרצח|רצח|הרוג|נפגע|פצוע|תאונ|עביר|פשיע|אלימות|אבטל|מובטל|דורשי עבודה|נטישה|churn|פיגור|חדלות|נשיר|תמותה|פטיר|המתנה|תלונ|פליט|זיהום|נסגר/i;
 var NEP=/שכר דירה|מחיר|מדד כללי|מדד המחירים|תשומ/;
 var NEU=/הוצא|תקציב|יבוא|ייבוא|אוכלוסי|תלמיד|משקי בית \(|חוב|גירעון|הפסד|תשלום|התחייבות|גמלא|מחזיקים|מס בריאות|פער|תיקים/;
 var OVR=[[/השינוי לפי תוכנית/,'n']];
 var GOOD=/הכנס|רווח|מכיר|צמיח|יצוא|ייצוא|תייר|פענוח|אמון|תשוא|פריון|ייצור|תפוק|מנוי|EBITDA|ARPU|מועסק|תעסוקה|פדיון|שכר|כתב אישום/;
 var T=function(e){return e?(e.textContent||'').replace(/\s+/g,' ').trim():''};
 function head(t){var e=t;for(var k=0;k<8&&e&&e.tagName!=='MAIN';k++){var s=e.previousElementSibling;while(s){if(/^(H2|H3|H4|SUMMARY)$/.test(s.tagName))return T(s);var q=s.querySelector&&s.querySelector('h2,h3,h4');if(q&&!s.querySelector('table'))return T(q);s=s.previousElementSibling}e=e.parentElement;if(e&&/^(SECTION|DETAILS)$/.test(e.tagName)){var h=e.querySelector('h2,h3,h4,summary');if(h)return T(h)}}return ''}
 function cls(x){if(!x)return '';if(BAD.test(x))return 'i';if(NEP.test(x))return 'n';if(GOOD.test(x))return 'g';if(NEU.test(x))return 'n';return ''}
 var EX={up:'g',down:'i',none:'n'};
 function run(){[].forEach.call(document.querySelectorAll('main table'),function(tb){
   var cells=tb.querySelectorAll('td.pc-pos,td.pc-neg,td .pc-pos,td .pc-neg');if(!cells.length)return;
   var hd=tb._oraHd;if(hd==null)hd=tb._oraHd=head(tb);
   var hr=tb.tHead&&tb.tHead.rows[tb.tHead.rows.length-1];
   [].forEach.call(cells,function(x){var td=x.closest('td'),tr=td.parentElement,ci=[].indexOf.call(tr.children,td);
     var d=td.closest('[data-pol]')||(hr&&hr.children[ci]&&hr.children[ci].getAttribute('data-pol')?hr.children[ci]:null),r='';
     if(d)r=EX[d.getAttribute('data-pol')]||'';
     else{var th=hr&&hr.children[ci]?T(hr.children[ci]):'',rl=ci>0?T(tr.children[0]):'';
       for(var o=0;o<OVR.length&&!r;o++)if(OVR[o][0].test(hd))r=OVR[o][1];var ss=[th,rl,hd];for(var k=0;k<3&&!r;k++)r=cls(ss[k])}
     if(r==='i'||r==='n')td.setAttribute('data-op',r);else td.removeAttribute('data-op')})})}
 var h=0;function soon(){clearTimeout(h);h=setTimeout(run,450)}
 soon();addEventListener('load',soon);
 try{new MutationObserver(function(m){if(m.some(function(x){return x.type==='childList'}))soon()}).observe(document.body,{childList:true,subtree:true})}catch(e){}
})();
/* wave 3 (20.12.2026): 100-square waffle, ported from the police "trust" chart. Any <div class="owaf" data-cfg='{...}'>:
   {"years":["2020/21",...],"rows":[{"n":"ממלכתי","c":"#196CD2","v":[83.9,...]}],"pol":"up"|"down","unit":"%"}.
   Each square = one percent; a row per group, a grid per year, value + what is missing + change vs the year before
   (green when better, by pol). Builds square by square when it comes into view. */
(function(){
 function f1(v){return (Math.round(v*10)/10).toLocaleString('he-IL')}
 function grid(v,c){var o='<div class="owf">';for(var r=9;r>=0;r--)for(var k=0;k<10;k++){var n=r*10+k+1,f=n<=Math.floor(v)?1:(n===Math.ceil(v)&&v%1?.5:0);o+='<i style="background:'+(f===1?c:f?'linear-gradient(90deg,'+c+' 50%,rgba(19,18,17,.07) 50%)':'rgba(19,18,17,.07)')+';transition-delay:'+((9-r)*40)+'ms"></i>'}return o+'</div>'}
 function build(w){var c;try{c=JSON.parse(w.getAttribute('data-cfg'))}catch(e){return}var Y=c.years,up=c.pol!=='down';
  var h='<div class="owr owh" style="--n:'+Y.length+'"><div></div>'+Y.map(function(y){return '<div>'+y+'</div>'}).join('')+'</div>';
  c.rows.forEach(function(r){h+='<div class="owr" style="--n:'+Y.length+'"><div class="owl"><i style="background:'+r.c+'"></i>'+r.n+'</div>'+r.v.map(function(v,i){if(v==null)return '<div class="owc"><div class="owv">—</div></div>';var p=i?r.v[i-1]:null,d=p==null?null:v-p,g=d==null?'':((d>0)===up?'pc-pos':'pc-neg');
   return '<div class="owc" title="'+r.n+' · '+Y[i]+': '+f1(v)+'%">'+grid(v,r.c)+'<div class="owv">'+f1(v)+'%</div><div class="ows">חסר '+f1(100-v)+'% · '+(d==null?'בסיס':'<span class="'+g+'">'+(d>0?'▲ +':'▼ ')+f1(Math.abs(d))+" נק'</span>")+'</div></div>'}).join('')+'</div>'});
  w.innerHTML=h;
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){w.classList.add('go');io.disconnect()}})},{threshold:.15});io.observe(w)}else w.classList.add('go')}
 function all(){[].forEach.call(document.querySelectorAll('.owaf[data-cfg]:not([data-done])'),function(w){w.setAttribute('data-done','1');build(w)})}
 all();addEventListener('load',all);
})();
/* wave 3 (20.12.2026): business-ties network, after the cars "קבוצה ← פעילות" view. On every engine page the section
   "קשרים לשווקים אחרים" (G.sections type links) gets a three-column map: this market → kind of link → the other market.
   Line colour = kind of link; hover or click a node to light its lines; market nodes open that dashboard. Labels are HTML. */
(function(){
 if(typeof G==='undefined'||!G||!G.sections)return;
 var PAL=['#1F5FBF','#E8590C','#2B9E44','#C92A2A','#7048E8','#0FA3C7','#B5338A','#D4A017','#5B6B2F','#8C5A2B','#1F3F8F','#E0457B','#2BA59A','#7A4FD1','#4E4C47'];
 var esc=function(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
 function draw(sc,box){var it=sc.items,types=[];it.forEach(function(x){if(types.indexOf(x.t)<0)types.push(x.t)});
  var col={};types.forEach(function(t,i){col[t]=PAL[i%PAL.length]});
  var W=box.clientWidth;if(W<560){box.hidden=true;return}box.hidden=false;
  var rows=Math.max(it.length,types.length),RH=40,H=rows*RH+8,nw=Math.min(190,W*.26),tw=Math.min(150,W*.2);
  var xr=W-nw,xm=(W-tw)/2,xl=0;var ym=function(i,n){return 4+(H-8)*(i+.5)/n};
  var hubY=H/2,html='',svg='<svg class="onet-s" width="'+W+'" height="'+H+'" aria-hidden="true">';
  types.forEach(function(t,i){var n=it.filter(function(x){return x.t===t}).length,y=ym(i,types.length);
   svg+='<path data-t="'+esc(t)+'" d="M'+xr+' '+hubY+' C'+(xr-80)+' '+hubY+' '+(xm+tw+80)+' '+y+' '+(xm+tw)+' '+y+'" stroke="'+col[t]+'" stroke-width="'+(2+n*1.6)+'" fill="none" stroke-opacity=".55"/>';
   html+='<button type="button" class="onet-n onet-t" data-t="'+esc(t)+'" style="left:'+xm+'px;top:'+(y-15)+'px;width:'+tw+'px;border-color:'+col[t]+'"><i style="background:'+col[t]+'"></i>'+esc(t)+' · '+n+'</button>'});
  it.forEach(function(x,i){var y=ym(i,it.length),yt=ym(types.indexOf(x.t),types.length);
   svg+='<path data-t="'+esc(x.t)+'" data-m="'+i+'" d="M'+xm+' '+yt+' C'+(xm-70)+' '+yt+' '+(xl+nw+70)+' '+y+' '+(xl+nw)+' '+y+'" stroke="'+col[x.t]+'" stroke-width="2.2" fill="none" stroke-opacity=".75"><title>'+esc(x.s+' · '+x.t+': '+(x.d||''))+'</title></path>';
   html+='<a class="onet-n onet-m" data-t="'+esc(x.t)+'" data-m="'+i+'" href="'+esc(x.href||'#')+'" title="'+esc((x.w||'')+' · '+(x.d||''))+'" style="left:'+xl+'px;top:'+(y-15)+'px;width:'+nw+'px">'+esc(x.s)+'</a>'});
  html+='<div class="onet-n onet-h" style="left:'+xr+'px;top:'+(hubY-18)+'px;width:'+nw+'px">'+esc(G.navLabel||G.h1||'השוק')+'</div>';
  box.innerHTML=svg+'</svg>'+html;box.style.height=H+'px';
  function lit(t,m){[].forEach.call(box.querySelectorAll('path'),function(p){var on=(t==null||p.getAttribute('data-t')===t)&&(m==null||p.getAttribute('data-m')==null||p.getAttribute('data-m')===m);p.style.opacity=on?1:.12});
   [].forEach.call(box.querySelectorAll('.onet-t,.onet-m'),function(n){var on=(t==null||n.getAttribute('data-t')===t)&&(m==null||!n.hasAttribute('data-m')||n.getAttribute('data-m')===m);n.style.opacity=on?1:.35})}
  var pin=null;
  [].forEach.call(box.querySelectorAll('.onet-t,.onet-m'),function(n){var t=n.getAttribute('data-t'),m=n.getAttribute('data-m');
   n.addEventListener('mouseenter',function(){if(!pin)lit(t,m)});n.addEventListener('mouseleave',function(){if(!pin)lit(null,null)});
   if(n.tagName==='BUTTON')n.addEventListener('click',function(){pin=pin===t?null:t;lit(pin,null)})})}
 G.sections.forEach(function(sc){if(sc.type!=='links'||!sc.items||sc.items.length<3)return;
  var a=document.getElementById('fl-'+sc.id)||document.getElementById('tb-'+sc.id);if(!a||document.getElementById('onet-'+sc.id))return;
  var w=document.createElement('div');w.className='onet-w';w.innerHTML='<h4>מפת הקשרים: השוק ← סוג הקשר ← השוק השני</h4><div class="u">צבע הקו = סוג הקשר · עובי הקו = מספר הקשרים · ריחוף או לחיצה על סוג מדגישים את הקווים שלו · לחיצה על שוק פותחת את הדשבורד שלו</div><div class="onet" id="onet-'+sc.id+'"></div>';
  a.parentNode.insertBefore(w,a);var box=w.querySelector('.onet');
  var go=function(){draw(sc,box)};go();var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(go,150)});
  [].forEach.call(document.querySelectorAll('.tabs .tab'),function(t){t.addEventListener('click',function(){setTimeout(go,60)})})});
})();
/* 20.12.2026: a word never breaks and never spills into the next column. A fixed-layout table where a cell's whole word is
   wider than its column switches to auto layout, so each column is at least as wide as its longest word. */
(function(){
 function fix(){[].forEach.call(document.querySelectorAll('main table'),function(t){if(!t.offsetParent)return;if(t.classList.contains('oauto')){var bx=t.parentElement;if(t.scrollWidth>bx.clientWidth+1){t.classList.add('ocomp');if(t.scrollWidth>bx.clientWidth+1)t.classList.add('ocomp2')}return}if(getComputedStyle(t).tableLayout!=='fixed')return;
  var over=[].some.call(t.querySelectorAll('td,th'),function(c){return c.offsetParent&&c.scrollWidth>c.clientWidth+2&&getComputedStyle(c).overflow!=='hidden'});if(!over)return;t.classList.add('oauto');
  /* auto layout may make it wider than its box: tighten in two steps rather than break a word */
  var box=t.parentElement,wide=function(){return t.scrollWidth>box.clientWidth+1};if(wide())t.classList.add('ocomp');if(wide())t.classList.add('ocomp2')})}
 var h;function soon(){clearTimeout(h);h=setTimeout(fix,60)}
 fix();requestAnimationFrame(fix);addEventListener('load',fix);addEventListener('resize',soon);
 try{new MutationObserver(function(ms){for(var i=0;i<ms.length;i++){var a=ms[i].addedNodes;for(var k=0;k<a.length;k++){var n=a[k];if(n.nodeType===1&&(n.tagName==='TABLE'||n.tagName==='TR'||n.querySelector&&n.querySelector('table'))){soon();return}}}}).observe(document.body,{childList:true,subtree:true})}catch(e){}
 [].forEach.call(document.querySelectorAll('.tabs .tab, nav.tabs button'),function(b){b.addEventListener('click',function(){fix();setTimeout(fix,120)})});
})();
