/* Ora site layer v1 (19.12.2026): approved decisions from the preview, for every dashboard. One table per block, chart beside a narrow table, sharp tabs, numbered and tracked section nav, "פרשנות:" label, sort marks, in-cell bars, KPI squares. */
/* table groups: classes on the parent of tables, instead of div:has(>table…) in the css (23.12.2026) */
(function(){var K={'tg-m':function(t){return t.length>1&&t.some(function(x){var p=x.previousElementSibling;return p&&p.tagName==='TABLE'})},'tg-s':function(t){return t.some(sp)},'tg-o':function(t){return t.length===1&&sp(t[0])},'tg-j':function(t){return t.some(function(x){return x.classList.contains('ojoin')})},'tg-g':function(t){return t.some(function(x){return x.classList.contains('omerged')})}};
 function sp(x){return x.classList.contains('ot')&&x.classList.contains('split')}
 function mark(e){if(!e||e.tagName!=='DIV')return;var t=[].filter.call(e.children,function(c){return c.tagName==='TABLE'});for(var k in K){var on=K[k](t);if(e.classList.contains(k)!==on)e.classList.toggle(k,on)}}
 function under(n){if(n.nodeType!==1)return;if(n.tagName==='TABLE')mark(n.parentElement);else [].forEach.call(n.getElementsByTagName('table'),function(t){mark(t.parentElement)})}
 window.amrTg=mark;under(document.documentElement);
 new MutationObserver(function(ms){var S=new Set();ms.forEach(function(m){if(m.type==='attributes'){if(m.target.tagName==='TABLE')S.add(m.target.parentElement);return}var a=m.addedNodes,r=m.removedNodes,i;for(i=0;i!==a.length;i++){if(a[i].nodeType!==1)continue;S.add(m.target);if(a[i].tagName!=='TABLE'&&a[i].firstElementChild)under(a[i])}for(i=0;i!==r.length;i++)if(r[i].nodeType===1)S.add(m.target)});S.forEach(mark)}).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['class']})})();
(function(){
 function sbsWrap(){try{if(typeof G==='undefined'||!G.sections)return;G.sections.forEach(function(x){if(x.type!=='chart'||!x.series||x.series.length>3||x.table==='none')return;var lg=document.getElementById('lg-'+x.id),ch=document.getElementById('ch-'+x.id),tb=document.getElementById('tb-'+x.id);if(!lg||!ch||!tb||lg.parentNode!==tb.parentNode||lg.closest('.osbs'))return;var g=document.createElement('div');g.className='osbs';var a=document.createElement('div');lg.parentNode.insertBefore(g,lg);a.appendChild(lg);a.appendChild(ch);g.appendChild(a);g.appendChild(tb);try{if(typeof CH!=='undefined'&&CH[x.id])CH[x.id].sel.cb()}catch(e){}})}catch(e){}}
 function labels(){[].forEach.call(document.querySelectorAll('.read>b:first-child,.tk>b:first-child'),function(b){var t=b.textContent.trim();if(/^(איך לקרוא|קריאה \(פרשנות\)|בשורה אחת \(פרשנות\)|בשורה אחת|קריאה)\s*:?$/.test(t))b.textContent='פרשנות:'})}
 function go(){
 sbsWrap();labels();document.querySelectorAll('main').forEach(function(m){var q=0;new MutationObserver(function(){if(!q){q=1;requestAnimationFrame(function(){q=0;labels()})}}).observe(m,{childList:true,subtree:true})});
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
/* wave 3, widened 20.12.2026: business-ties network on every dashboard. Data: window.ORA_TIES (uni/ora-ties.js, built by
   scripts/build_ties.py from the connected.html LINKS registry + each engine page's links section). Three columns: this market
   → kind of link → the other market (one node per market). Line colour = kind; hover or click a kind lights its lines; a market
   node opens that dashboard. Engine pages: inside the "קשרים לשווקים אחרים" section. Hand-built pages: a numbered section of its
   own at the end of the market tab (before sources), with a chip in that tab's nav. Labels are HTML. */
(function(){
 var T=window.ORA_TIES;if(!T||!T.sectors)return;
 var file=(location.pathname.split('/').pop()||'').split('?')[0];var me=T.sectors[file];if(!me)return;
 var items=[];T.links.forEach(function(l){var o=l.a===me.id?l.b:(l.b===me.id?l.a:null);if(!o)return;var os=null;for(var k in T.sectors)if(T.sectors[k].id===o)os=T.sectors[k];if(!os)return;items.push({o:os,t:l.t||'קשר',g:l.g||'',d:l.d||''})});
 if(items.length<2)return;
 var PAL=['#1F5FBF','#E8590C','#2B9E44','#C92A2A','#7048E8','#0FA3C7','#B5338A','#D4A017','#5B6B2F','#8C5A2B','#1F3F8F','#E0457B','#2BA59A','#7A4FD1','#4E4C47'];
 var esc=function(t){return String(t).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
 var types=[];items.forEach(function(x){if(types.indexOf(x.t)<0)types.push(x.t)});types.sort(function(a,b){return items.filter(function(x){return x.t===b}).length-items.filter(function(x){return x.t===a}).length});
 var col={};types.forEach(function(t,i){col[t]=PAL[i%PAL.length]});
 var mk=[];types.forEach(function(t){items.forEach(function(x){if(x.t===t&&mk.indexOf(x.o.href)<0)mk.push(x.o.href)})});
 var mN={};items.forEach(function(x){mN[x.o.href]=x.o.n});
 function draw(box){var W=box.clientWidth;if(!W)return;if(W<560){box.hidden=true;return}box.hidden=false;
  var rows=Math.max(mk.length,types.length),RH=36,H=rows*RH+8,nw=Math.min(240,W*.26),tw=Math.min(150,W*.18);
  var xr=W-nw,xm=(W-tw)/2,xl=0,ym=function(i,n){return 4+(H-8)*(i+.5)/n},hubY=H/2,html='',svg='<svg class="onet-s" width="'+W+'" height="'+H+'" aria-hidden="true">';
  types.forEach(function(t,i){var n=items.filter(function(x){return x.t===t}).length,y=ym(i,types.length);
   svg+='<path data-t="'+esc(t)+'" d="M'+xr+' '+hubY+' C'+(xr-80)+' '+hubY+' '+(xm+tw+80)+' '+y+' '+(xm+tw)+' '+y+'" stroke="'+col[t]+'" stroke-width="'+Math.min(14,2+n*1.4)+'" fill="none" stroke-opacity=".55"/>';
   html+='<button type="button" class="onet-n onet-t" data-t="'+esc(t)+'" style="left:'+xm+'px;top:'+(y-15)+'px;width:'+tw+'px;border-color:'+col[t]+'"><i style="background:'+col[t]+'"></i>'+esc(t)+' · '+n+'</button>'});
  items.forEach(function(x){var y=ym(mk.indexOf(x.o.href),mk.length),yt=ym(types.indexOf(x.t),types.length);
   svg+='<path data-t="'+esc(x.t)+'" data-m="'+esc(x.o.href)+'" d="M'+xm+' '+yt+' C'+(xm-70)+' '+yt+' '+(xl+nw+70)+' '+y+' '+(xl+nw)+' '+y+'" stroke="'+col[x.t]+'" stroke-width="2.2" fill="none" stroke-opacity=".75"><title>'+esc(x.o.n+' · '+x.t+(x.g?' · '+x.g:'')+(x.d?': '+x.d:''))+'</title></path>'});
  mk.forEach(function(h,i){var y=ym(i,mk.length),tips=items.filter(function(x){return x.o.href===h}).map(function(x){return x.t+(x.g?' · '+x.g:'')+(x.d?': '+x.d:'')}).join(' | ');
   html+='<a class="onet-n onet-m" data-m="'+esc(h)+'" href="'+esc(h)+'" title="'+esc(tips)+'" style="left:'+xl+'px;top:'+(y-15)+'px;width:'+nw+'px">'+esc(mN[h])+'</a>'});
  html+='<div class="onet-n onet-h" style="left:'+xr+'px;top:'+(hubY-18)+'px;width:'+nw+'px">'+esc(me.n)+'</div>';
  box.innerHTML=svg+'</svg>'+html;box.style.height=H+'px';
  function lit(t,m){[].forEach.call(box.querySelectorAll('path'),function(p){var on=(t==null||p.getAttribute('data-t')===t)&&(m==null||p.getAttribute('data-m')===m||(p.getAttribute('data-m')==null&&items.some(function(x){return x.o.href===m&&x.t===p.getAttribute('data-t')})));p.style.opacity=on?1:.1});
   [].forEach.call(box.querySelectorAll('.onet-t'),function(n){var tt=n.getAttribute('data-t');n.style.opacity=(t==null||tt===t)&&(m==null||items.some(function(x){return x.o.href===m&&x.t===tt}))?1:.35});
   [].forEach.call(box.querySelectorAll('.onet-m'),function(n){var mm=n.getAttribute('data-m');n.style.opacity=(m==null||mm===m)&&(t==null||items.some(function(x){return x.o.href===mm&&x.t===t}))?1:.35})}
  var pin=null;
  [].forEach.call(box.querySelectorAll('.onet-t'),function(n){var t=n.getAttribute('data-t');n.addEventListener('mouseenter',function(){if(!pin)lit(t,null)});n.addEventListener('mouseleave',function(){if(!pin)lit(null,null)});n.addEventListener('click',function(){pin=pin===t?null:t;lit(pin,null)})});
  [].forEach.call(box.querySelectorAll('.onet-m'),function(n){var m=n.getAttribute('data-m');n.addEventListener('mouseenter',function(){if(!pin)lit(null,m)});n.addEventListener('mouseleave',function(){if(!pin)lit(null,null)})})}
 var head='<h4>מפת הקשרים: '+esc(me.n)+' ← סוג הקשר ← השוק השני</h4><div class="u">'+items.length+' קשרים עם '+mk.length+' שווקים · צבע הקו = סוג הקשר · ריחוף על סוג או שוק מדגיש את הקווים שלו · לחיצה על שוק פותחת את הדשבורד שלו · מקור: רשימת הקשרים בתמונה המחוברת ובדשבורדים</div>';
 var host=null;
 if(typeof G!=='undefined'&&G&&G.sections){G.sections.forEach(function(sc){if(host||sc.type!=='links')return;var a=document.getElementById('fl-'+sc.id)||document.getElementById('tb-'+sc.id);if(!a)return;var w=document.createElement('div');w.className='onet-w';w.innerHTML=head+'<div class="onet"></div>';a.parentNode.insertBefore(w,a);host=w.querySelector('.onet')})}
 if(!host){
  var cand=[].filter.call(document.querySelectorAll('main > .panel, main > [role=tabpanel]'),function(x){return !x.hidden});
  var panel=cand[0]||document.querySelector('main');
  var secs=[].slice.call(panel.querySelectorAll(':scope > section'));
  /* a page with its own "קשרים" section gets the map there */
  var own=secs.filter(function(x){var h=x.querySelector('h2,h3');return h&&/קשרים לשווקים|^\s*\d*\s*ה?קשרים(\s*$|:)/.test(h.textContent)})[0];
  if(own){var w=document.createElement('div');w.className='box onet-w';w.innerHTML=head+'<div class="onet"></div>';var hh=own.querySelector('.sub')||own.querySelector('h2,h3');hh.insertAdjacentElement('afterend',w);host=w.querySelector('.onet')}
  else if(!document.getElementById('s-ties')){
   var before=null;for(var i=Math.max(0,secs.length-3);i<secs.length;i++){var h=secs[i].querySelector('h2,h3');if(h&&/מקורות|בקרת|בקרה|נאותות|פערים/.test(h.textContent)){before=secs[i];break}}
   var sec=document.createElement('section');sec.id='s-ties';sec.className='oties';
   sec.innerHTML='<h3><span class="no">0</span>קשרים לשווקים אחרים</h3><p class="sub">מי מחזיק במי, מי מממן את מי, ומי הלקוח של מי: כל הקשרים המתועדים של '+esc(me.n)+' עם שווקים אחרים באתר.</p><div class="box onet-w">'+head+'<div class="onet"></div></div>';
   if(before)panel.insertBefore(sec,before);else panel.appendChild(sec);host=sec.querySelector('.onet');
   /* renumber whole-number section badges in order (keeps "8ב"-style sub-numbers) */
   var others=[].filter.call(panel.querySelectorAll('h3 .no, h2 .no'),function(x){return !sec.contains(x)}).length;
   if(!others){var b0=sec.querySelector('.no');b0.parentNode.removeChild(b0)}
   var k=0,num={};[].forEach.call(panel.querySelectorAll(':scope > section'),function(x){var no=x.querySelector('h3 .no, h2 .no');if(!no)return;if(/^\d+$/.test(no.textContent.trim())||x===sec){k++;no.textContent=String(k)}num[x.id]=no.textContent.trim()});
   var nav=[].filter.call(document.querySelectorAll('nav.lk'),function(x){return !x.hidden})[0];
   if(nav&&!nav.querySelector('a[href="#s-ties"]')){var a2=document.createElement('a');a2.href='#s-ties';var sample=nav.querySelector('a i, a .ora-n');
    a2.innerHTML=(sample?(sample.tagName==='I'?'<i></i>':'<span class="ora-n"></span>'):'')+'קשרים';
    var bl=before&&before.id?nav.querySelector('a[href="#'+before.id+'"]'):null;if(bl)nav.insertBefore(a2,bl);else nav.appendChild(a2);
    var idx=0;[].forEach.call(nav.querySelectorAll('a'),function(x){var id=(x.getAttribute('href')||'').slice(1),b=x.querySelector('i, .ora-n');idx++;if(!b)return;
     if(b.classList.contains('ora-n')){b.textContent=(idx<10?'0':'')+idx;return}/* ora-n numbers follow the nav order */
     if(id in num)b.textContent=num[id];else if(x===a2)b.textContent=String(idx)})}}}
 if(!host)return;
 var go=function(){draw(host)};go();requestAnimationFrame(go);var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(go,150)});addEventListener('load',go);
 [].forEach.call(document.querySelectorAll('.tabs .tab, nav.tabs button'),function(t){t.addEventListener('click',function(){setTimeout(go,60)})});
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
