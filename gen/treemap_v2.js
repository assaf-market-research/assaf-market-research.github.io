function treemap(host,items,opts){/* treemap v2: a label shows only when it fits whole; smaller tiles get a number keyed to a legend under the map */
 host.innerHTML='';var W=100,H=100,fmt=(opts&&opts.fmt)||f0,tot=sum(items.map(function(x){return x.v;}));var arr=items.slice().sort(function(a,b){return b.v-a.v;}),out=[];
 function worst(row,w){var s=sum(row.map(function(r){return r.a;})),mx=Math.max.apply(null,row.map(function(r){return r.a;})),mn=Math.min.apply(null,row.map(function(r){return r.a;}));return Math.max(w*w*mx/(s*s),(s*s)/(w*w*mn));}
 function lay(row,x,y,w,h){var s=sum(row.map(function(r){return r.a;}));if(w>=h){var cw=s/h,yy=y;row.forEach(function(r){var rh=r.a/cw;out.push({it:r.it,x:x,y:yy,w:cw,h:rh});yy+=rh;});return [x+cw,y,w-cw,h];}else{var ch=s/w,xx=x;row.forEach(function(r){var rw=r.a/ch;out.push({it:r.it,x:xx,y:y,w:rw,h:ch});xx+=rw;});return [x,y+ch,w,h-ch];}}
 var rects=arr.map(function(it){return {it:it,a:it.v/tot*W*H};}),x=0,y=0,w=W,h=H,row=[];
 while(rects.length){var c=rects[0],side=Math.min(w,h);if(!row.length||worst(row.concat([c]),side)<=worst(row,side)){row.push(c);rects.shift();}else{var r=lay(row,x,y,w,h);x=r[0];y=r[1];w=r[2];h=r[3];row=[];}}
 if(row.length)lay(row,x,y,w,h);
 function dark(c){var m=/^#([0-9a-f]{6})$/i.exec(String(c||'').trim());if(!m)return false;var n=parseInt(m[1],16),L=function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);};return 0.2126*L(n>>16&255)+0.7152*L(n>>8&255)+0.0722*L(n&255)<0.22;}
 var rank=arr.slice();
 out.forEach(function(o,i){var k=rank.indexOf(o.it)+1;var d=el('div',{cls:'c',style:'left:'+o.x+'%;top:'+o.y+'%;width:'+o.w+'%;height:'+o.h+'%;background:'+o.it.c+';--i:'+i+(dark(o.it.c)?';color:#fff':''),title:o.it.n+': '+fmt(o.it.v)+' · '+pc(o.it.v,tot)+(o.it.tip?' · '+o.it.tip:''),'data-k':k});
  d.innerHTML='<b>'+esc(o.it.n)+'</b><span>'+fmt(o.it.v)+' · '+pc(o.it.v,tot)+'</span><i>'+k+'</i>';host.appendChild(d);});
 var lg=host.nextElementSibling;if(!lg||!lg.classList.contains('tm-leg')){lg=el('div',{cls:'tm-leg'});host.parentNode.insertBefore(lg,host.nextSibling);}
 function fits(e){return e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1;}
 function fit(){if(!host.clientWidth)return;var small=[];
  [].forEach.call(host.querySelectorAll('.c'),function(d){var b=d.firstChild,s=b.nextSibling,n=d.lastChild;
   var L=function(c){d.classList.remove('l2','l1','l0','lx');d.classList.add(c);};
   L('l2');if(fits(d)&&fits(b)&&fits(s))return;
   L('l1');if(fits(d)&&fits(b)){small.push(d);return;}
   L('l0');if(d.clientWidth<14||d.clientHeight<13||!fits(n))L('lx');small.push(d);});
  small.sort(function(a,b){return a.getAttribute('data-k')-b.getAttribute('data-k');});
  lg.hidden=!small.length;lg.innerHTML=small.length?'<div class="tm-lh">פירוט הריבועים הקטנים במפה</div>'+small.map(function(d){var k=+d.getAttribute('data-k'),it=arr[k-1];return '<button type="button" data-k="'+k+'"><i style="background:'+esc(it.c)+'"></i><em>'+k+'</em><b>'+esc(it.n)+'</b><span>'+fmt(it.v)+' · '+pc(it.v,tot)+'</span></button>';}).join(''):'';}
 function mark(k,on){var t=host.querySelector('.c[data-k="'+k+'"]'),r=lg.querySelector('button[data-k="'+k+'"]');if(t)t.classList.toggle('hl',on);if(r)r.classList.toggle('hl',on);}
 if(!lg._wired){lg._wired=1;['mouseover','focusin'].forEach(function(ev){lg.addEventListener(ev,function(e){var b=e.target.closest('button');if(b)mark(b.getAttribute('data-k'),true);});});['mouseout','focusout'].forEach(function(ev){lg.addEventListener(ev,function(e){var b=e.target.closest('button');if(b)mark(b.getAttribute('data-k'),false);});});}
 if(!host._tmw){host._tmw=1;host.addEventListener('mouseover',function(e){var t=e.target.closest('.c');if(t)mark(t.getAttribute('data-k'),true);});host.addEventListener('mouseout',function(e){var t=e.target.closest('.c');if(t)mark(t.getAttribute('data-k'),false);});}
 fit();if(window.ResizeObserver){if(host._ro)host._ro.disconnect();var lw=-1;host._ro=new ResizeObserver(function(){if(host.clientWidth!==lw){lw=host.clientWidth;fit();}});host._ro.observe(host);}
 MV.arm(host);}
