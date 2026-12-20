import re,json,html
M=json.load(open('markets.json'))
base=open('fresh/telecom.html',encoding='utf-8').read()
hub=open('fresh/oecd.html',encoding='utf-8').read()
FLm=re.search(r'const FL=(\{.*?\});',base,re.S).group(1)
import cairosvg,base64
eu='data:image/png;base64,'+base64.b64encode(cairosvg.svg2png(url='/home/claude/flags/package/flags/4x3/eu.svg',output_width=48,output_height=36)).decode()
FL=json.loads(FLm);FL['eu']=eu
NMjs=re.search(r'const NM=(\{.*?\});',base).group(1).replace('NM={','{EU:["eu","האיחוד האירופי"],',1) if False else re.search(r'const NM=(\{.*?\});',base).group(1)
NMjs='{EU:["eu","האיחוד האירופי"],'+NMjs[1:]
# --- base CSS blocks and head
head=base[:base.index('<body>')]
head=re.sub(r'<title>.*?</title>','<title>OECD: ישראל מול המדינות החברות · טיוטה</title>',head)
head=re.sub(r'<meta name="claude:search" content="[^"]*">','<meta name="claude:search" content="Draft of a single consolidated OECD comparison dashboard for an Israeli market research site: an entry page that explains how every indicator was tested and summarises Israel against OECD members, then a market switcher that shows rankings with flags, a chart of all indicators against the OECD average and a full table for each market. Light editorial look.">',head)
styles=''.join(re.findall(r'<style>.*?</style>',base[base.index('<body>'):base.index('<script>')],re.S))
# --- hub intro, scoped
hcss=re.search(r'<style>(.*?)</style>',hub,re.S).group(1)
def scope(css):
    out=[];i=0
    def walk(s,prefix):
        res=[];i=0
        while i<len(s):
            j=s.find('{',i)
            if j<0: break
            sel=s[i:j].strip()
            if sel.startswith('@media'):
                depth=1;k=j+1
                while depth: 
                    if s[k]=='{':depth+=1
                    elif s[k]=='}':depth-=1
                    k+=1
                res.append(sel+'{'+walk(s[j+1:k-1],prefix)+'}');i=k;continue
            k=s.index('}',j);body=s[j+1:k];i=k+1
            if sel in(':root','*','body','main','a') or sel.startswith('.draft'): continue
            sels=','.join(prefix+' '+x.strip() for x in sel.split(','))
            res.append(sels+'{'+body+'}')
        return ''.join(res)
    return walk(css,'#intro')
hcss=scope(hcss).replace('.bar','.mbar')
hcss=('#intro{--card:#fff;--up:#0E8A5F;--dn:#C93A20;--hub:#E6EEF8}'+hcss).replace('#intro',':is(#intro,#mcards)')
hb=hub[hub.index('<span class="badge">'):hub.index('<div class="legal">')]
hb=hb.replace('class="bar"','class="mbar"').replace('<div class="top">','<div class="itop">')
hcss=re.sub(r'(?<![\w-])\.top(?![\w-])','.itop',hcss)
hb=re.sub(r'href="([a-z-]+)\.html"',lambda m:f'href="#market" data-m="{m.group(1)}"',hb)
hb=hb.replace('<h2>בחר שוק</h2>','<h2>בחר שוק להשוואה המלאה</h2>')
hb=hb.replace('כל שוק נפתח עם הדירוג של 38 המדינות בכל מדד, ההסבר לפער ורשימת המדדים שנפסלו.','לחיצה על שוק פותחת מתחת את הדירוג של 38 המדינות בכל מדד, ההסבר לפער ורשימת המדדים שנפסלו.')
hb=hb.replace('למעלה מופיעות הבדיקות, ומתחתן הסיכום של ישראל. אחריהם יש קישור לכל שוק, עם הדירוג המלא של כל המדינות.','למעלה מופיעות הבדיקות, ומתחתן הסיכום של ישראל. אחריהם בוחרים שוק, וההשוואה המלאה שלו נפתחת בהמשך הדף.')
# --- 20.12.2026: market table sort (comment f084d084)
SORTJS=r"""
(()=>{const t=document.getElementById('mtab');if(!t)return;const tb=t.tBodies[0];const orig=[...tb.rows];
const val=(tr,c,a)=>{const x=tr.cells[c].textContent.trim();return a?x:parseFloat(x.replace(/,/g,''))};
t.querySelectorAll('.srt').forEach(b=>b.addEventListener('click',()=>{const th=b.parentElement,c=+b.dataset.c,a=b.dataset.t==='a';
 const st=th.getAttribute('aria-sort'),nx=st==='ascending'?'descending':st==='descending'?'none':'ascending';
 t.querySelectorAll('thead th').forEach(h=>{h.setAttribute('aria-sort','none');h.querySelector('.sa').textContent='⇅'});
 let rows=orig.slice();
 if(nx!=='none'){const col=new Intl.Collator('he');rows.sort((p,q)=>{const r=a?col.compare(val(p,c,1),val(q,c,1)):val(p,c)-val(q,c);return nx==='ascending'?r:-r});
  th.setAttribute('aria-sort',nx);b.title=nx==='ascending'?(a?'מ-א עד ת':'מהקטן לגדול'):(a?'מ-ת עד א':'מהגדול לקטן');b.querySelector('.sa').textContent=a?(nx==='ascending'?'א-ת':'ת-א'):(nx==='ascending'?'↑':'↓')}
 const y=scrollY;rows.forEach(r=>tb.appendChild(r));scrollTo(0,y)}))})();
"""
# --- 20.12.2026: market cards move to the bottom of the page (comment 5cfdf661)
ci=hb.index('<div class="mk-h">')
mcards=hb[ci:]
hb=hb[:ci]
mcards=mcards.replace('<h2>בחר שוק להשוואה המלאה</h2>','<h2>סיכום לפי שוק</h2>').replace('לחיצה על שוק פותחת מתחת את הדירוג של 38 המדינות בכל מדד, ההסבר לפער ורשימת המדדים שנפסלו.','לחיצה על ריבוע מעלה להשוואה המלאה של אותו שוק: הדירוג של 38 המדינות בכל מדד, ההסבר לפער ורשימת המדדים שנפסלו.')
assert 'סיכום לפי שוק' in mcards and 'לחיצה על ריבוע' in mcards
hb=hb.replace('למעלה מופיעות הבדיקות, ומתחתן הסיכום של ישראל. אחריהם בוחרים שוק, וההשוואה המלאה שלו נפתחת בהמשך הדף.','למעלה מופיעות הבדיקות, ומתחתן הסיכום של ישראל. אחריהם ההשוואה המלאה לפי שוק, ובתחתית הדף יש ריבוע לכל שוק.')
assert 'ובתחתית הדף' in hb
SRCALL=open('srcall.html',encoding='utf8').read()
CONCL=open('concl.html',encoding='utf8').read();CONCLCSS=open('concl.css',encoding='utf8').read()
ANCH=('<p class="sub anch" style="margin:6px 0 0">להמחשת סדר הגודל: הוצאות הממשלה של ישראל ב-2025 היו ₪650.4 מיליארד (משרד האוצר, נטו, '
 '<a href="government.html">דשבורד ממשלה והכנסת</a>). המדדים בדף מחושבים לפי ההגדרות של ה-OECD, ולא מהסכום הזה.</p>')
hb=hb.replace('<span>ב-5 המקומות הראשונים</span></div></div>','<span>ב-5 המקומות הראשונים</span></div></div>'+ANCH,1)
assert '₪650.4' in hb
hscript=re.search(r'<script>(.*?)</script>',hub,re.S).group(1)
# --- market switcher order by categories (from hub CAT)
CAT=[('מדינה וחברה',['health','state-revenue','education','government','police']),('נדל״ן ובנייה',['realestate']),('פיננסים',['banks','insurance','capital-markets']),('צרכנות ומסחר',['food','tourism','entertainment']),('תחבורה, אנרגיה ומים',['cars','water','logistics-imports']),('תעשייה וייצור',['hitech','defense','food-producers']),('תקשורת ושירותים עסקיים',['telecom'])]
order=[k for _,ks in CAT for k in ks]
assert set(order)==set(M),set(M)^set(order)
MSEL='<label class="msl"><span class="lab">שוק:</span><select id="msel" aria-label="בחירת שוק">'+''.join(f'<optgroup label="{html.escape(c)}">'+''.join(f'<option value="{k}">{html.escape(M[k]["title"])}</option>' for k in ks)+'</optgroup>' for c,ks in CAT)+'</select></label>'
sw=''.join(f'<div class="swg"><span class="swl">{html.escape(c)}</span>'+''.join(f'<button class="chip" data-m="{k}">{html.escape(M[k]["title"])}</button>' for k in ks)+'</div>' for c,ks in CAT)
# --- market view markup from base (rk..src) with ids
mv=base[base.index('<div class="rk" id="rk"></div>'):base.index('<div class="legal">')]
mv=re.sub(r'<ol>.*?</ol>','<ol id="con"></ol>',mv,flags=re.S)
mv=re.sub(r'(<section class="src">\s*<h2[^>]*>[^<]*</h2>\s*)<ul>.*?</ul>',r'\1<ul id="src"></ul>',mv,flags=re.S)
mv=mv.replace('<section class="src">','<div id="cov"></div>\n<section class="src">')
mv=re.sub(r'<style>.*?</style>','',mv,flags=re.S)
legal=base[base.index('<div class="legal">'):base.index('</main>')]
extra_css='''
#msel{width:100%;min-height:38px;font:inherit;font-size:14.5px;font-weight:600;color:var(--ink);background:#fff;border:1.5px solid var(--ink);border-radius:8px;padding:4px 10px}
.msl{display:flex;flex-direction:column;gap:4px;width:100%;margin-bottom:6px;padding-bottom:10px;border-bottom:1px solid var(--bd)}
.swwrap{position:sticky;top:0;z-index:5;background:rgba(241,239,232,.96);backdrop-filter:blur(4px);border-bottom:1px solid var(--bd);margin:28px -20px 0;padding:10px 20px}
.swwrap .t{font-size:13px;color:var(--mut);margin-bottom:6px}
.sw{display:flex;flex-wrap:wrap;gap:6px 14px}
.swg{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.swl{font-size:12px;color:var(--mut);font-weight:600}
.sw .chip{min-height:32px;font-size:13px;padding:2px 12px}
.sw .chip.on{background:#1E1D1B;color:#fff;border-color:#1E1D1B}
@media(max-width:899px){.swwrap{display:none}}@media(max-width:760px){.swl{width:100%}}
@media(min-width:900px){
.msl{display:none!important}
.mlay{display:grid;grid-template-columns:200px minmax(0,1fr);gap:22px;align-items:start;margin-top:28px}
.mlay .swwrap{position:sticky;top:12px;margin:0;padding:10px 12px;border:1px solid var(--bd);border-radius:12px;background:#F9F8F6;max-height:calc(100vh - 24px);overflow:auto;backdrop-filter:none}
.mlay .swwrap .t{display:block;font-weight:700;color:var(--ink);font-size:14px;margin-bottom:8px}
.mlay .sw{flex-direction:column;flex-wrap:nowrap;gap:5px}
.mlay .swg{flex-direction:column;align-items:stretch;gap:2px}
.mlay .swl{padding-bottom:2px;border-bottom:1px solid var(--bd);margin-bottom:2px}
.mlay .sw .chip{justify-content:flex-start;text-align:right;min-height:23px;padding:0 10px;font-size:12.5px;width:100%;border-radius:7px}
.mlay #market{margin-top:0}
}@media(min-width:900px) and (max-width:1199px){.mlay{grid-template-columns:176px minmax(0,1fr);gap:16px}
}
#market{scroll-margin-top:120px;margin-top:18px}
.mk-hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 16px;border-top:3px solid var(--ink);padding-top:14px}
.mk-hd .kt{font-size:13px;color:var(--mut)}
#mtitle{font-size:clamp(24px,3.2vw,34px);margin:0}
#mclaim{font-size:19px;font-weight:600;color:var(--ink);margin:8px 0 4px;max-width:80ch}
@media(min-width:1200px){#rsel,#cats{top:12px}}
'''
JS=r'''
{
const MSEL=__MSEL__;
const FL=__FL__;
const NM=__NM__;
const MK=__MK__;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const f1=v=>v.toLocaleString("he-IL",{minimumFractionDigits:1,maximumFractionDigits:1});
const fv=(v,p)=>f1(v)+(p?"%":"");
const fl=c=>NM[c]?`<img class="flag" src="${FL[NM[c][0]]}" alt="" loading="lazy">`:`<span class="flag" style="display:inline-grid;place-items:center;background:#8E36C9;color:#fff;font-size:9px;font-weight:700">OE</span>`;
const nm=c=>c==="OECD"?"ממוצע OECD":NM[c][1];
let R={},IND=[],EX=[],cur="",KEY="",sel=new Set(),selM=null,sk="",sd=-1,D=[];
const ranked=k=>Object.entries(R[k].d).filter(([c])=>c!=="OECD").sort((a,b)=>b[1]-a[1]);
const rankOf=(k,c)=>{const r=ranked(k),v=R[k].d[c];return [1+r.filter(x=>x[1]>v).length,r.length,r.filter(x=>x[1]===v&&x[0]!==c).map(x=>nm(x[0]))]};
const OLBL=k=>R[k].avg?"ממוצע המדינות (חישוב שלנו)":"ממוצע OECD";
const LO=(k,c)=>R[k].lo&&c in R[k].lo?R[k].lo[c]:null;
const $=id=>document.getElementById(id);
function fixLbl(){const rk=$("rank");if(!rk)return;const z=+rk.dataset.z;rk.querySelectorAll(".rr").forEach(r=>{const e=r.querySelector("em"),b=r.querySelector(".b");if(!e||!b)return;e.classList.remove("in");b.style.overflow="";const B=b.getBoundingClientRect(),Q=e.getBoundingClientRect();if(Q.left<B.left-1){if(e.dataset.neg==="1"){e.style.right="auto";e.style.left=`calc(${z}% + 6px)`}else{e.style.left="auto";e.style.right=`calc(${100-e.dataset.e}% + 4px)`;e.classList.add("in")}}else if(Q.right>B.right+1){e.style.left="auto";e.style.right=`calc(${100-e.dataset.e}% + 4px)`;e.classList.add("in")}const Q2=e.getBoundingClientRect();b.style.overflow=(Q2.left<B.left-1||Q2.right>B.right+1)?"visible":""})}
addEventListener("resize",()=>{clearTimeout(window._fl);window._fl=setTimeout(fixLbl,200)});
function drawRank(anim){
 const i=IND.find(x=>x.k===cur);document.querySelectorAll("#rk button,#rsel button").forEach(b=>{const on=b.dataset.k===cur;b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)});
 const rows=[...ranked(cur)];const o=R[cur].d.OECD;let ins=rows.findIndex(x=>x[1]<o);if(ins<0)ins=rows.length;rows.splice(ins,0,["OECD",o]);
 const vs=rows.map(x=>x[1]),lo=Math.min(0,...vs),hi=Math.max(0,...vs),sp=(hi-lo)*(R[cur].lo||innerWidth<800?1.3:1.12)||1,z=-lo/sp*100;const [p,n]=rankOf(cur,"ISR");
 $("rt").textContent=`${i.t} · ${i.u} · ${R[cur].y}`;
 const tie=rankOf(cur,"ISR")[2];$("rs").textContent=`ישראל: מקום ${p} מתוך ${n} מדינות שדיווחו${tie.length?" (בתיקו עם "+tie.join(", ")+")":""} · 1 = הערך הגבוה ביותר`;
 $("rdir").textContent=i.dir||"";$("rwhy").innerHTML=`<b>למה הפער:</b> ${esc(i.w)}`;{const v=R[cur].d.ISR,g=$("rgap");g.className=v>o?"up":v<o?"dn":"";g.textContent=`ישראל מול הממוצע: ${v>o?"+":v<o?"−":""}${f1(Math.abs(v-o))}${i.pct?" נ״א":""}`;}
 $("rank").dataset.z=z;$("rank").innerHTML=rows.map(([c,v])=>{const L=LO(cur,c);const w=L!=null?(v-L)/sp*100:Math.abs(v)/sp*100,s=L!=null?z+L/sp*100:(v<0?z-w:z);const r=c==="OECD"?0:rankOf(cur,c)[0];const cl=c==="ISR"?"isr":c==="OECD"?"avg":"";
  return `<div class="rr ${cl}"><span class="n">${c==="OECD"?"–":r}</span><span class="c">${fl(c)}${esc(c==="OECD"?OLBL(cur):nm(c))}</span><span class="b"><i data-w="${w}" data-s="${s}" style="left:${anim?z:s}%;width:${anim?0:w}%"></i><em data-e="${v<0?s:s+w}" data-neg="${v<0?1:0}" style="${v<0?`right:calc(${100-(anim?z:s)}% + 6px)`:`left:calc(${anim?z:s+w}% + 6px)`}">${L!=null?fv(L,i.pct)+"–":""}${fv(v,i.pct)}</em></span></div>`}).join("");
 if(anim)requestAnimationFrame(()=>requestAnimationFrame(()=>document.querySelectorAll("#rank i,#rank em").forEach(e=>{if(e.tagName==="I"){e.style.left=e.dataset.s+"%";e.style.width=e.dataset.w+"%"}else if(e.dataset.neg==="1")e.style.right=`calc(${100-e.dataset.e}% + 6px)`;else e.style.left=`calc(${e.dataset.e}% + 6px)`})));
 setTimeout(fixLbl,anim?1150:30);
}
const kOf=d=>d.k||null;
const topOf=d=>{const k=kOf(d);return k&&R[k]?ranked(k)[0]:null};
const topCells=d=>{const k=kOf(d);if(!k||!R[k])return `<div class="tp"><span class="na">אין דירוג לפי מדינה</span></div><div class="g" style="color:var(--mut)">–</div>`;const [c,v]=ranked(k)[0];const g=Math.round((d.i-v)*10)/10;const one=d.i>=v;return `<div class="tp">${fl(c)}<span>${esc(nm(c))}<b><bdi dir="ltr">${fv(v,d.p)}</bdi></b></span></div><div class="g ${one?"":"dn"}">${one?"מקום 1":"−"+f1(Math.abs(g))}<small>${one?"ישראל מובילה":d.p?"נ״א":""}</small><span class="ir">${fl("ISR")}מקום ${rankOf(k,"ISR")[0]}/${rankOf(k,"ISR")[1]}</span></div>`};
function drawDots(anim){
 const dots=$("dots");const r=D.filter((d,j)=>selM!=null?j===selM:(!sel.size||sel.has(d.c)));
 dots.innerHTML=r.map(d=>{const T=topOf(d),tv=T?T[1]:d.i,lo=Math.min(0,d.i,d.o,tv),hi=Math.max(0,d.i,d.o,tv),sp=(hi-lo)||1,p=v=>8+84*(v-lo)/sp,a=Math.min(p(d.i),p(d.o)),w=Math.abs(p(d.i)-p(d.o)),s=x=>anim?p(lo):x;
  return `<div class="row"><div class="nm">${esc(d.n)}<small>${esc(d.c)} · ${esc(d.y)}</small></div><div class="tr" aria-label="${esc(d.n)}: ישראל ${fv(d.i,d.p)}, ממוצע ${fv(d.o,d.p)}"><div class="ax"></div>${T&&d.i<tv?`<div class="d t1" data-x="${p(tv)}" style="left:${s(p(tv))}%" title="${esc(nm(T[0]))}: ${fv(tv,d.p)}">1</div>`:""}<div class="gap ${d.g>0?"up":d.g<0?"dn":""}" data-l="${a}" data-w="${w}" style="left:${s(a)}%;width:${anim?0:w}%"></div><div class="d o" data-x="${p(d.o)}" style="left:${s(p(d.o))}%"></div><div class="d i" data-x="${p(d.i)}" style="left:${s(p(d.i))}%"></div><span class="t i" data-x="${p(d.i)}" style="left:${s(p(d.i))}%">${fv(d.i,d.p)}</span><span class="t o" data-x="${p(d.o)}" style="left:${s(p(d.o))}%">${fv(d.o,d.p)}</span></div><div class="g ${d.g>0?"up":d.g<0?"dn":""}">${d.g>0?"+":d.g<0?"−":""}${f1(Math.abs(d.g))}<small>${d.p?"נ״א":esc(d.u||"")}</small></div>${topCells(d)}${d.w?`<div class="wy"><b>למה:</b> ${esc(d.w)}</div>`:""}</div>`}).join("");
 if(anim)requestAnimationFrame(()=>requestAnimationFrame(()=>{dots.querySelectorAll(".d,.t").forEach(e=>e.style.left=e.dataset.x+"%");dots.querySelectorAll(".gap").forEach(e=>{e.style.left=e.dataset.l+"%";e.style.width=e.dataset.w+"%"})}));
}
function drawTable(){
 const tb=$("tbl");const cs=Object.keys(NM).filter(c=>c!=="EU"||IND.some(i=>R[i.k].d[c]!=null));const val=(c,k)=>R[k].d[c];
 const rows=[...cs].sort((a,b)=>{if(sk==="name")return sd*nm(a).localeCompare(nm(b),"he");const x=val(a,sk),y=val(b,sk);if(x==null)return 1;if(y==null)return -1;return sd*(x-y)});
 tb.tHead.innerHTML=`<tr><th><button data-s="name">מדינה<u>${sk==="name"?(sd>0?"א–ת":"ת–א"):"↕"}</u></button></th>${IND.map(i=>`<th class="n"><button data-s="${i.k}">${esc(i.t)}<br><span style="font-weight:400">${esc(i.u)} · ${R[i.k].y}</span><u>${sk===i.k?(sd<0?"↓":"↑"):"↕"}</u></button></th>`).join("")}</tr>`;
 tb.tBodies[0].innerHTML=rows.map(c=>`<tr class="${c==="ISR"?"isr":""}"><td>${fl(c)} <span class="cn">${esc(nm(c))}</span></td>${IND.map(i=>{const v=val(c,i.k);const L=esc(i.t+' · '+i.u);if(v==null)return `<td class="n" data-l="${L}">–</td>`;const [p]=rankOf(i.k,c);const o=R[i.k].d.OECD,lo=LO(i.k,c),gg=c==="ISR"?`<span class="${v>o?"up":v<o?"dn":""}" style="display:block;font-size:11.5px"><bdi dir="ltr">${v>o?"+":v<o?"−":""}${f1(Math.abs(v-o))}</bdi> מהממוצע</span>`:"";return `<td class="n" data-l="${L}"><bdi dir="ltr">${lo!=null?fv(lo,i.pct)+"–":""}${fv(v,i.pct)}</bdi><small>מקום ${p}</small>${gg}</td>`}).join("")}</tr>`).join("");
 tb.tFoot.innerHTML=`<tr class="avg"><td>ממוצע OECD<br><span style="font-weight:400;color:var(--mut)">הממוצע שה-OECD מפרסם. במדד בלי ממוצע רשמי: ממוצע פשוט של המדינות שדיווחו</span></td>${IND.map(i=>`<td class="n" data-l="${esc(i.t+' · '+i.u)}"><bdi dir="ltr">${LO(i.k,"OECD")!=null?fv(LO(i.k,"OECD"),i.pct)+"–":""}${fv(R[i.k].d.OECD,i.pct)}</bdi></td>`).join("")}</tr>`;
}
function mount(key,anim){
 const m=MK[key];if(!m)return;KEY=key;R=m.R;IND=m.IND;EX=m.EX||[];cur=IND[0].k;sel=new Set();selM=null;sk=IND[0].k;sd=-1;
 
 $("mtitle").textContent=m.title;$("mclaim").innerHTML=m.h1;$("mlede").innerHTML=m.lede;
 $("rk").innerHTML=IND.filter(i=>!i.x).map(i=>{const v=R[i.k].d.ISR,o=R[i.k].d.OECD,[p,n]=rankOf(i.k,"ISR"),lo=LO(i.k,"ISR");return `<button data-k="${i.k}" aria-pressed="false"><div class="l">${esc(i.t)} · ${esc(i.u)} · ${R[i.k].y}</div><div class="v"><bdi dir="ltr">${lo!=null?fv(lo,i.pct)+"–":""}${fv(v,i.pct)}</bdi></div><div class="s">${OLBL(i.k)}: <bdi dir="ltr">${fv(o,i.pct)}</bdi> · <b class="${v>o?"up":v<o?"dn":""}"><bdi dir="ltr">${v>o?"+":v<o?"−":""}${f1(Math.abs(v-o))}</bdi> ${i.pct?"נ״א":""}</b></div><span class="p">ישראל במקום ${p} מתוך ${n}</span></button>`}).join("");
 $("rsel").innerHTML=MSEL+'<span class="lab">דירוג לפי:</span>'+IND.map(i=>`<button class="chip" data-k="${i.k}" aria-pressed="false">${esc(i.t)}</button>`).join("");
 $("msel").value=key;document.querySelectorAll(".sw .chip").forEach(b=>{const on=b.dataset.m===key;b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)});
 D=IND.map(i=>({k:i.k,c:i.c,n:i.t+(i.pct?"":" ("+i.u+")"),i:R[i.k].d.ISR,o:R[i.k].d.OECD,y:R[i.k].y,p:i.pct,u:i.u,w:i.w,g:Math.round((R[i.k].d.ISR-R[i.k].d.OECD)*10)/10})).concat(EX.map(e=>({c:e.c,n:e.n,i:e.i,o:e.o,y:e.y,p:e.p,w:e.w,g:Math.round((e.i-e.o)*10)/10})));
 const C=[...new Set(D.map(d=>d.c))];
 $("cats").innerHTML='<span class="lab">תחום:</span><button class="chip on" data-c="*" aria-pressed="true">הכול</button>'+C.map(c=>`<button class="chip" data-c="${esc(c)}" aria-pressed="false">${esc(c)}</button>`).join("")+'<span class="lab" style="margin-top:6px">מדד:</span>'+D.map((d,j)=>`<button class="chip" data-m="${j}" aria-pressed="false">${esc(d.n)}</button>`).join("");
 $("con").innerHTML=m.con;$("cov").innerHTML=m.cov||"";$("src").innerHTML=m.src;
 drawRank(anim);drawDots(anim);drawTable();
 const mt=$("mt");if(mt)setTimeout(()=>mt.style.width="88%",300);
}
$("rk").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;cur=b.dataset.k;drawRank(true)});
document.addEventListener("change",e=>{if(e.target.id!=="msel")return;const k=e.target.value;if(!MK[k])return;history.replaceState(null,"","#m="+k);go(k,true)});
$("rsel").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;cur=b.dataset.k;drawRank(true)});
$("cats").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;sel.clear();selM=null;if(b.dataset.m!=null)selM=+b.dataset.m;else if(b.dataset.c!=="*")sel.add(b.dataset.c);$("cats").querySelectorAll("button").forEach(x=>{const on=x.dataset.m!=null?selM===+x.dataset.m:x.dataset.c==="*"?(sel.size===0&&selM==null):sel.has(x.dataset.c);x.classList.toggle("on",on);x.setAttribute("aria-pressed",on)});drawDots(true)});
$("tbl").addEventListener("click",e=>{const b=e.target.closest("button[data-s]");if(!b)return;const k=b.dataset.s;if(k===sk)sd=-sd;else{sk=k;sd=k==="name"?1:-1}drawTable()});
const go=(key,scroll)=>{if(!MK[key])return;mount(key,true);if(scroll){const el=$("market");const y=el.getBoundingClientRect().top+scrollY-8;const far=Math.abs(y-scrollY)>2500;scrollTo({top:y,behavior:(far||matchMedia('(prefers-reduced-motion: reduce)').matches)?'auto':'smooth'});const fix=()=>{const t=el.getBoundingClientRect().top;if(Math.abs(t-8)>4)scrollTo({top:t+scrollY-8,behavior:'auto'})};setTimeout(fix,far?60:900)}};
document.addEventListener("click",e=>{const a=e.target.closest("[data-m]");if(!a||a.closest("#cats"))return;const k=a.dataset.m;if(!MK[k])return;e.preventDefault();history.replaceState(null,"","#m="+k);go(k,true)});
const h=(location.hash.match(/m=([a-z-]+)/)||[])[1];
mount(h&&MK[h]?h:"__FIRST__",false);
let seen=false;new IntersectionObserver((es,ob)=>es.forEach(e=>{if(e.isIntersecting&&!seen){seen=true;drawRank(true);drawDots(true);ob.disconnect()}})).observe($("rankp"));
if(h&&MK[h])setTimeout(()=>go(h,true),50);
}
'''
MK={k:M[k] for k in order}
JS=JS.replace('__MSEL__',json.dumps(MSEL,ensure_ascii=False)).replace('__FL__',json.dumps(FL)).replace('__NM__',NMjs).replace('__MK__',json.dumps(MK,ensure_ascii=False)).replace('__FIRST__',order[0])
body=f'''<body>
<main>
{styles}
<style>{hcss}{extra_css}{CONCLCSS}.srcall{{margin-top:36px}}.srcall h2{{font-size:22px;margin:0 0 4px}}.srcall .sub{{color:var(--mut);font-size:14px;margin:0 0 8px}}.srcall ol{{margin:0;padding-inline-start:22px;font-size:13.5px;line-height:1.6}}.srcall li{{margin-bottom:4px}}.srcall code{{font-size:12px}}#mcards{{margin-top:40px;border-top:3px solid var(--ink);padding-top:4px}}</style>
<div class="draft"><b>טיוטה לבדיקה · לא באתר</b><span>דשבורד OECD אחד, תחת "מדינה וחברה" · נתונים מה-API של OECD, נמשכו 20.12.2026</span></div>
<div id="intro">{hb}</div>

{CONCL}<div class="mlay"><div class="swwrap" id="swwrap"><div class="t">בחירת שוק</div><div class="sw" role="group" aria-label="בחירת שוק">{sw}</div></div>
<section id="market" aria-labelledby="mtitle">
<div class="mk-hd"><h2 id="mtitle"></h2><span class="kt">השוואה מלאה מול מדינות ה-OECD</span></div>
<p id="mclaim"></p><p id="mlede"></p>
{mv}
</section></div>
<div id="mcards">{mcards}</div>
{SRCALL}
{legal}
</main>
<script>{hscript}</script>
<script>{JS}</script>
</body>
</html>'''
out=head+body
open('fresh/oecd-full.html','w',encoding='utf-8').write(out)
print('size',len(out))
