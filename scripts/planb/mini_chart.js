(function(){
/* amr mini line chart v1 (18.12.2026): self-contained, for additions on hand-built pages whose engine is scoped inside a closure.
   Each <div class="amrx" data-cfg="..."> gets a legend (click to isolate), an SVG line chart, a hover readout and a data table. */
var NS='http://www.w3.org/2000/svg';
function fmt(v,d){if(v==null)return '—';var s=Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});return (v<0?'−':'')+s;}
function mk(t,a){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);return e;}
function build(box){
 var c=JSON.parse(box.getAttribute('data-cfg')),L=c.labels,S=c.series,d=c.dec==null?1:c.dec,on=null;
 var lg=box.querySelector('.amrx-lg'),ch=box.querySelector('.amrx-ch'),tb=box.querySelector('.amrx-tb'),rd=box.querySelector('.amrx-rd');
 function vis(i){return on===null||on===i;}
 function legend(){lg.innerHTML='';S.forEach(function(s,i){var b=document.createElement('button');b.type='button';b.className='amrx-chip'+(vis(i)?'':' off');
   b.innerHTML='<i style="background:'+s.c+'"></i>';b.appendChild(document.createTextNode(s.n));b.onclick=function(){on=on===i?null:i;draw();};lg.appendChild(b);});}
 function draw(){
  legend();var W=ch.clientWidth;if(!W)return;var H=W<500?230:280,pl=W<500?40:52,pr=14,pt=14,pb=28;
  var vals=[];S.forEach(function(s,i){if(vis(i))s.v.forEach(function(v){if(v!=null)vals.push(v);});});
  var lo=Math.min.apply(null,vals),hi=Math.max.apply(null,vals);if(c.zero!==false)lo=Math.min(0,lo);var pad=(hi-lo)*0.08||1;hi+=pad;if(lo<0||c.zero===false)lo-=pad;
  var X=function(i){return pl+(W-pl-pr)*(L.length<2?0.5:i/(L.length-1));},Y=function(v){return pt+(H-pt-pb)*(1-(v-lo)/(hi-lo));};
  var svg=mk('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img'});svg.style.display='block';svg.style.overflow='visible';
  var step=Math.pow(10,Math.floor(Math.log10((hi-lo)/4)));[1,2,5,10].some(function(m){if((hi-lo)/(step*m)<=5){step*=m;return true;}});
  for(var t=Math.ceil(lo/step)*step;t<=hi;t+=step){var y=Y(t);svg.appendChild(mk('line',{x1:pl,x2:W-pr,y1:y,y2:y,stroke:Math.abs(t)<1e-9?'#B9B4A8':'#ECE9E1','stroke-width':1}));
   var tx=mk('text',{x:pl-6,y:y+4,'text-anchor':'end','font-size':11,fill:'#77736A'});tx.textContent=fmt(t,c.axdec==null?0:c.axdec);svg.appendChild(tx);}
  var every=Math.max(1,Math.ceil(L.length/(W<500?5:10)));L.forEach(function(l,i){if(i%every&&i!==L.length-1)return;var tx=mk('text',{x:X(i),y:H-8,'text-anchor':'middle','font-size':11,fill:'#77736A'});tx.textContent=l;svg.appendChild(tx);});
  S.forEach(function(s,i){if(!vis(i))return;var dd='';s.v.forEach(function(v,j){if(v==null)return;dd+=(dd?'L':'M')+X(j).toFixed(1)+' '+Y(v).toFixed(1);});
   svg.appendChild(mk('path',{d:dd,fill:'none',stroke:s.c,'stroke-width':2.2,'stroke-linejoin':'round'}));
   s.v.forEach(function(v,j){if(v!=null)svg.appendChild(mk('circle',{cx:X(j),cy:Y(v),r:2.6,fill:s.c}));});});
  var vl=mk('line',{y1:pt,y2:H-pb,stroke:'#77736A','stroke-dasharray':'3 3',visibility:'hidden'});svg.appendChild(vl);
  svg.addEventListener('mousemove',function(e){var r=svg.getBoundingClientRect(),x=e.clientX-r.left,j=Math.round((x-pl)/((W-pl-pr)/Math.max(1,L.length-1)));j=Math.max(0,Math.min(L.length-1,j));
   vl.setAttribute('x1',X(j));vl.setAttribute('x2',X(j));vl.setAttribute('visibility','visible');
   rd.innerHTML='<b>'+L[j]+'</b> · '+S.map(function(s,i){return vis(i)?'<span style="color:'+s.c+'">●</span> '+s.n+': '+fmt(s.v[j],d):'';}).filter(Boolean).join(' · ');});
  svg.addEventListener('mouseleave',function(){vl.setAttribute('visibility','hidden');rd.textContent='העבירו עכבר על הגרף לקריאת ערכים.';});
  ch.innerHTML='';ch.appendChild(svg);}
 var h='<table class="amrx-t"><thead><tr><th>'+(c.xlab||'שנה')+'</th>'+S.map(function(s){return '<th class="num">'+s.n+'</th>';}).join('')+'</tr></thead><tbody>';
 L.forEach(function(l,j){h+='<tr><td>'+l+'</td>'+S.map(function(s){return '<td class="num">'+fmt(s.v[j],d)+'</td>';}).join('')+'</tr>';});
 var j0=0,j1=L.length-1;h+='</tbody><tfoot><tr><td>'+(c.footLab||('שינוי '+L[j0]+' → '+L[j1]))+'</td>'+S.map(function(s){var a=s.v[j0],b=s.v[j1];if(a==null||b==null||!a)return '<td></td>';var g=(b/a-1)*100;return '<td class="num">'+(g>0?'+':g<0?'−':'')+Math.abs(g).toFixed(1)+'%</td>';}).join('')+'</tr></tfoot></table>';
 tb.innerHTML=h;rd.textContent='העבירו עכבר על הגרף לקריאת ערכים.';
 var w=0;function chk(){if(ch.clientWidth&&ch.clientWidth!==w){w=ch.clientWidth;draw();}}
 if(window.ResizeObserver)new ResizeObserver(chk).observe(ch);addEventListener('resize',chk);chk();
}
function go(){document.querySelectorAll('.amrx[data-cfg]').forEach(function(b){if(!b.dataset.done){b.dataset.done=1;try{build(b);}catch(e){b.querySelector('.amrx-rd').textContent='הגרף לא נטען.';}}});}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go();
})();
