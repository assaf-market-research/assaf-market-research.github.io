/* tm-fit v1: custom treemaps keep a label only when it fits whole; other tiles get a number keyed to a legend under the map */
(function(){
 function fits(e){return e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1;}
 function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
 function run(host){if(!host.clientWidth)return;var tiles=[].filter.call(host.children,function(c){return c.classList.contains('tm')||c.classList.contains('tmc');});if(!tiles.length)return;
  host._busy=1;var rank=tiles.slice().sort(function(a,b){return b.offsetWidth*b.offsetHeight-a.offsetWidth*a.offsetHeight;}),small=[];
  rank.forEach(function(t,i){var k=i+1;if(t._full==null){t._full=t.innerHTML;var tip=t.getAttribute('title')||t.dataset.tip||'',nm=t.dataset.n||(tip.split(':')[0])||t.textContent.trim();t._nm=nm;var parts=[].map.call(t.children,function(c){return c.textContent.trim();}).filter(function(x){return x&&x!==nm;});t._det=(tip.indexOf(':')>0?tip.slice(tip.indexOf(':')+1):parts.join(' · ')).trim();t._c=t.style.background||getComputedStyle(t).backgroundColor;}
   t.innerHTML=t._full;t.dataset.k=k;if(t.textContent.trim()&&[t].concat([].slice.call(t.querySelectorAll('*'))).every(fits))return;
   t.innerHTML='<i class="tmk">'+k+'</i>';if(t.clientWidth<14||t.clientHeight<13||!fits(t))t.innerHTML='';small.push(t);});
  var lg=host.nextElementSibling;if(!lg||!lg.classList.contains('tm-leg')){lg=document.createElement('div');lg.className='tm-leg';host.parentNode.insertBefore(lg,host.nextSibling);}
  small.sort(function(a,b){return a.dataset.k-b.dataset.k;});lg.hidden=!small.length;
  lg.innerHTML=small.length?'<div class="tm-lh">פירוט הריבועים הקטנים במפה</div>'+small.map(function(t){return '<button type="button" data-k="'+t.dataset.k+'"><i style="background:'+esc(t._c)+'"></i><em>'+t.dataset.k+'</em><b>'+esc(t._nm)+'</b><span>'+esc(t._det)+'</span></button>';}).join(''):'';
  if(!lg._w){lg._w=1;lg.addEventListener('mouseover',function(e){var b=e.target.closest('button');[].forEach.call(host.children,function(c){c.classList.toggle('tmhl',!!b&&c.dataset.k===b.dataset.k);});});lg.addEventListener('mouseout',function(){[].forEach.call(host.children,function(c){c.classList.remove('tmhl');});});}
  host._busy=0;}
 function arm(host){if(host._tmfit)return;host._tmfit=1;var t;var go=function(){clearTimeout(t);t=setTimeout(function(){run(host);},60);};
  new MutationObserver(function(){if(!host._busy)go();}).observe(host,{childList:true});
  if(window.ResizeObserver){var lw=-1;new ResizeObserver(function(){if(host.clientWidth!==lw){lw=host.clientWidth;go();}}).observe(host);}go();}
 function scan(){[].forEach.call(document.querySelectorAll('#tree, div.tm'),function(h){if(h.id==='tree'||h.querySelector(':scope > .tmc')||!h.classList.contains('tm'))arm(h);});}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',scan);else scan();
 var sq=0;new MutationObserver(function(){if(sq)return;sq=1;requestAnimationFrame(function(){sq=0;scan();});}).observe(document.documentElement,{childList:true,subtree:true});
})();
