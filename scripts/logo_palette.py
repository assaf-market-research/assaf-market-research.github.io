#!/usr/bin/env python3
"""The site's colours, taken from the logo (Assaf, 23.12.2026): one table of old colour -> new colour, gen/logo_palette.json.
python3 scripts/logo_palette.py --make          computes the table from the pages (once; the file is then the source)
python3 scripts/logo_palette.py SITE_DIR        applies it to every page and adds the interface layer; a second run changes nothing
python3 scripts/logo_palette.py SITE_DIR --check  exit 1 if a page is not in the logo graphics
Kept as they are: green/red for better/worse, the confidence marks, and the turquoise ramp of the district map."""
import collections, colorsys, glob, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..')); F = os.path.join(ROOT, 'gen', 'logo_palette.json')
SOURCES = {'gov': '#2459C4', 'oecd': '#4AA8DE', 'co': '#14224F', 'res': '#E0A634', 'med': '#1F8F86'}   # copper is not a source colour (Assaf, 23.12.2026)
SERIES = ['#2459C4', '#E0A634', '#1F8F86', '#4AA8DE', '#14224F', '#7B4B94', '#8E9B2C', '#C2547A', '#8795AD', '#4FA04A', '#7A1F3D', '#7C72E0', '#6B4A14', '#84D3C2', '#F09A7E', '#C79BDD', '#3F5266', '#B5532A']   # copper last (Assaf, 23.12.2026)
KEEP = set('#0E8A5F #C93A20 #0B7A54 #C23A1F #23803A #C44024 #0E9F6E #D9472B #F5A524 #36CAB6 #3CCBB6 #2FB59A #277CC7 #8A5700 #1D4A9E #B98939 #0C1A33 #1E7A35 #B23A1E #7A5300 #5A3E00 #9A3118 #1E6B30 #A07842 #FFE9A8'.split())
OLD = [  # the shared lists of the pages and the engine, in their own order
 '#2F67B2 #E0457B #2BA59A #7A4FD1 #E37B12 #3FA34D #C93A2E #0FA3C7 #B5338A #5B6B2F #D4A017 #1F3F8F #8C5A2B #4D8F2C #A43FBF #0B7A75 #E06A4F #6C7FD8'.split(),
 '#1F5FBF #E8590C #2B9E44 #C92A2A #7048E8 #0FA3C7 #B5338A #D4A017 #5B6B2F #8C5A2B #1F3F8F #E0457B #2BA59A #7A4FD1'.split(),
 '#1F5FBF #E8590C #2B9E44 #C92A2A #7048E8 #C2DD3C #3CDDDD #DD3CA7 #571D63 #63571D #6BBB1B #3CDD8C #1D5763 #361BBB #A11BBB #1D631D'.split()]
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
dist = lambda a, b: math.dist(rgb(a), rgb(b))
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
gam = lambda c: 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055


def lch(h):
    r, g, b = (lin(v / 255) for v in rgb(h))
    l, m, s = (v ** (1 / 3) for v in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    L, A, B = .2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360


def hexa(L, C, h):
    while True:
        a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l, m, s = (L + .3963377774 * a + .2158037573 * b) ** 3, (L - .1055613458 * a - .0638541728 * b) ** 3, (L - .0894841775 * a - 1.291485548 * b) ** 3
        c = [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s]
        if min(c) >= -.001 and max(c) <= 1.001 or C < .005: return '#%02X%02X%02X' % tuple(round(255 * min(1, max(0, gam(max(0, v))))) for v in c)
        C *= .96


# hue of the old colour -> hue, chroma cap and lightness shift in the logo family
KNOTS = [(0, -8, .13, .02), (28, 18, .15, -.07), (50, 70, .13, -.05), (75, 82, .13, .03), (100, 94, .12, 0), (125, 118, .11, -.03), (145, 158, .11, -.05), (185, 190, .09, 0), (225, 232, .11, .01), (260, 262, .17, -.02), (290, 285, .13, .0), (320, 318, .11, -.02), (360, 352, .13, .02)]


def warp(h):
    L, C, a = lch(h)
    for p, q in zip(KNOTS, KNOTS[1:]):
        if p[0] <= a <= q[0]:
            t = (a - p[0]) / (q[0] - p[0]); H2, cap, dl = (p[i] + t * (q[i] - p[i]) for i in (1, 2, 3))
            return hexa(min(.86, max(.27, L + dl)), min(C, cap), H2 % 360)


def pages(root): return [f for f in glob.glob(os.path.join(root, '*.html')) + glob.glob(os.path.join(root, '*', '*.html')) if not re.search(r'/(gen|scripts|design|hub|xc|uni)/|/_', f)]
HEX = re.compile(r'(?<![&\w])#[0-9a-fA-F]{6}(?![0-9a-zA-Z])')


def make():
    SR = SERIES
    n = collections.Counter(h.upper() for f in pages(ROOT) for h in HEX.findall(open(f, encoding='utf8').read())); m = {}
    m.update({'#2B6CB0': '#8795AD', '#2DA78B': '#2F7F86', '#E2093C': '#D9657A', '#1D35E0': '#1B2F66', '#F5820F': '#C4801F'})   # neighbours on one chart that the hue shift brought too close
    ex = {'#0F62E6': 'gov', '#0E69E6': 'gov', '#0F9D8F': 'oecd', '#0B9C8F': 'oecd', '#33BF46': 'co', '#4A1FB8': 'res', '#4B1FBC': 'res', '#E37B12': 'med'}
    for h in n:
        r = rgb(h)
        if max(r) - min(r) < 64 or h in KEEP or h in m or h in SERIES: continue
        w = warp(h); k = 0
        while w in m.values() or w in n: k += 1; L, C, a = lch(w); w = hexa(L - .004, C, a); assert k < 40
        m[h] = w
    json.dump({'sources': SOURCES, 'series': SR, 'map': dict(sorted(m.items()))}, open(F, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(len(m), 'colours mapped'); return ex


LAYER = '''<style id="amr-logo-colours">/* the logo's navy and gold in the interface; headings stay black */
:root{--br:#14224F;--br2:#14224F;--info:#2459C4;--vio:#7B4B94;--c0:@4;--c1:@0;--c2:@1;--c3:@2;--c4:@5;--focus-ring:0 0 0 2px #2459C4}
html body .tabs,html body .hb{border-color:#14224F!important}
html body .tabs .tab{border-inline-start-color:#14224F!important}
html body .tabs .tab[aria-selected="true"],html body nav.lk a[aria-current="true"]:not(#_a),html body .osrt button[aria-pressed="true"]:not(#_a#_b){background:#14224F!important;border-color:#14224F!important;color:#fff!important}
html body .tabs .tab[aria-selected="true"]{box-shadow:inset 0 -3px 0 #E0A634}
html body :is(.chip,.seg button)[aria-pressed="true"]:not(#_a#_b),html body :is(.chip,.seg button).on:not(#_a#_b){background:#14224F!important;border-color:#14224F!important;color:#fff!important}
html body table tfoot td,html body table tfoot th{border-top-color:#14224F!important}
html body p.read,html body .read,html body p.tk,html body .tk{background:#EEF3FB!important;border-color:#CBD9F0!important;border-inline-start-color:#E0A634!important}
html body main h2{border-color:#E0A634}
/* sort arrows: black and bold, no light-blue chip (Assaf, 23.12.2026) */
html body th:is(.sth,.sort):not(#_a#_b#_c)::after,html body th :is(.sar,.sarr,u):not(#_a#_b#_c){color:#111110!important;-webkit-text-fill-color:#111110!important;background:none!important;opacity:1!important;font-weight:700!important}
/* treemap tiles, pies and area fills: a pastel tint of the series' own colour; lines, dots, thin bars and legends stay full. Column charts are in full live colour (Assaf, 23.12.2026, evening) */
html body :is(.tm>.c,.tm>.tmc,.tmw>.tm,.tree>.tm,.ir-tm>.c){background-image:linear-gradient(rgba(255,255,255,.48),rgba(255,255,255,.48))!important}
html body :is(.tm>.c,.tm>.tmc,.tmw>.tm,.tree>.tm,.ir-tm>.c),html body :is(.tm>.c,.tm>.tmc,.tmw>.tm,.tree>.tm,.ir-tm>.c) *{-webkit-text-fill-color:#14224F;text-shadow:none!important}
html body :is(svg.pie path,.dnc svg path){fill-opacity:.56}html body .lc svg rect.cb{fill-opacity:1}
/* the legal line at the end of a page is never under the floating period bar */
html body .amr-legal:not(.card *){margin-bottom:calc(84px + env(safe-area-inset-bottom,0px))!important}@media(max-width:700px){html body .amr-legal:not(.card *){margin-bottom:calc(128px + env(safe-area-inset-bottom,0px))!important}}
html body .lc svg path.ar[fill-opacity]{fill-opacity:.5}
/* filter strip: one thin line instead of a tall framed box (Assaf, 23.12.2026) */
html body .perbar:not(#_a#_b){flex-direction:row!important;flex-wrap:wrap!important;align-items:center!important;gap:2px 12px!important;margin:6px 0 12px!important;padding:5px 0!important;border:0!important;border-block:1px solid #DCD8CD!important;border-radius:0!important}
html body .perbar:not(.pin):not(#_a#_b){background:none!important;box-shadow:none!important}
html body .perbar .mlab:not(#_a){width:auto!important;min-width:0!important;font-weight:600;color:#14224F}
html body .perbar .lgh:not(#_a){display:none!important}
html body .perbar :is(.lg2,.chips):not(#_a){display:inline-flex!important;flex-wrap:wrap;align-items:center;gap:4px!important;margin:0!important;padding:0!important;width:auto!important}
html body .perbar .lgb:not(#_a){padding:2px 6px!important;min-height:28px!important;margin:0!important}
html body .perbar .chip:not(#_a){padding:1px 9px!important;min-height:26px!important}
html body .perbar .psep:not(#_a){height:16px!important;margin:0 2px!important}
html body .perbar .pgrid:not(#_a){display:flex!important;flex-wrap:wrap;gap:4px 14px!important;width:100%}
html body .perbar .pcat:not(#_a){display:inline-flex!important;flex-wrap:wrap;gap:4px!important;padding:0!important;border:0!important;background:none!important}
html body .perbar .prow:not(#_a){gap:4px!important;margin:0!important}
html body .perbar:has(.chip.rst[aria-pressed="true"]) .fchip:not(#_a#_b#_c),html body .perbar:has(.chip.rst.on) .fchip:not(#_a#_b#_c){background:transparent!important;color:#33312C!important;border-color:#8B8778!important}
/* legend marks are dots, not squares (Assaf, 23.12.2026) */
html body :is(.lgb,.lgi,.chip,.amrx-chip,.cd-hd,.dleg,.fh,.lg,.lg2,.legend,.leg,.treelg,button)>i:empty:not(.trd):not([class*="ln"]),html body :is(.lg,.lg2,.legend,.leg,.treelg,.amrz .lg,.cap)>span>i:empty:not(.trd):not([class*="ln"]),html body .sw:empty{border-radius:50%!important}
/* tabs in the middle of the screen, in every dashboard */
@media(min-width:701px){html body .amr-c:not(#_a){display:grid!important;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr)!important;align-items:center!important;gap:6px 8px!important}
html body .amr-c>.amr-l{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;justify-self:start;min-width:0}
html body .amr-c>.amr-r{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;justify-self:end;min-width:0}
html body .amr-c>.tabs:not(#_a){grid-column:2;justify-self:center;margin:0!important;max-width:100%}
html body .amr-c.amr-two>.tabs:not(#_a){grid-column:1/-1;grid-row:2}
html body .amr-c.amr-two>.amr-l{grid-column:1/3}
html body .amr-c.amr-tight>.amr-l>.pill:not(#_a),html body .amr-c.amr-tight>.amr-r>.mlab:not(#_a){display:none!important}}
@media(max-width:700px){html body .amr-c>:is(.amr-l,.amr-r){display:contents}html body .amr-c>.tabs:not(#_a){margin-inline:auto!important;max-width:100%}}
/* district matrix */
.dmx{display:grid;grid-template-columns:minmax(74px,1.5fr) repeat(var(--n),minmax(0,1fr)) minmax(0,1.1fr);gap:2px;margin:6px 0 8px;font-variant-numeric:tabular-nums}
html body .dmx>*{display:block;padding:4px 3px;font-size:12px;line-height:1.25;text-align:center;min-width:0;margin:0}
html body .dmx .dmh{border:0;background:none!important;color:#4E4C47;font:600 11.5px/1.2 inherit;font-family:inherit;font-size:11.5px;font-weight:600;align-self:end;white-space:normal}
html body .dmx button.dmh{cursor:pointer;text-decoration:underline;text-decoration-color:#CBD9F0;text-underline-offset:3px;min-height:0!important;display:block!important;grid-template-columns:none!important}
html body .dmx button.dmh.sel{background:#14224F!important;color:#fff!important;border-radius:6px;text-decoration:none}
html body .dmx .dml{display:flex!important;align-items:center;gap:6px;text-align:start;font-size:12.5px;align-self:center;white-space:normal;line-height:1.15}
html body .amr-r .mlab:not(#_a){min-width:0!important;width:auto!important}
html body .dmx .dml .sw{width:9px;height:9px;display:block;flex:none;margin:0}
html body .dmx .dmc{background:rgba(36,89,196,var(--a,0));border-radius:5px;color:#111110}
html body .dmx .dmc.sel{outline:1.5px solid #14224F}
html body .dmx small{display:block;font-size:10.5px;color:#4E4C47}
html body .dmx .dmt{font-weight:600}
html body .tabs:has(.cnt) .tn:not(#_a){display:none!important}@media(max-width:700px){html body .tabs:has(.tab:nth-child(4)) .tn:not(#_a){display:none!important}}
@media(max-width:700px){html{overflow-x:clip}}
html body main :is(.plg,.vleg,.cap)>i:not(#_a),html body main :is(.plg,.vleg)>span>i:not(#_a){border-radius:50%!important}
@media(max-width:700px){html body main table tr.tot td[colspan]:not([colspan='1']):not(#_a#_b){white-space:normal!important}}
@media(max-width:600px){html body main .ctl .seg:not(#_a){display:flex!important;flex-wrap:wrap!important;border-radius:16px!important;overflow:visible!important}html body main .ctl .seg:not(#_a)>button{white-space:nowrap;flex:0 0 auto}}
@media(max-width:600px){html body main table.stack tr:not(.tot) td[data-l]:not(#_a#_b#_c){padding-inline-start:8.5em!important}}
html body .dmx .dml.dmf{align-self:stretch;align-items:center}
html body .dmx .dmf{background:none;border-top:2px solid #14224F;border-radius:0;font-weight:700}
@media(min-width:1001px){html body .mapw{grid-template-columns:min(281px,33.3vh) minmax(0,1fr)!important;gap:30px}
html body .mapw .dmx{gap:3px;grid-template-columns:minmax(96px,1.25fr) repeat(var(--n),minmax(0,1fr)) minmax(0,1.05fr);grid-template-rows:auto;grid-auto-rows:1fr;min-height:calc(min(660px,78vh) - 92px)}
html body .mapw .dmx .dmc,html body .mapw .dmx .dmt{display:flex;flex-direction:column;justify-content:center;font-size:14.5px;padding:3px}
html body .mapw .dmx small{font-size:11.5px}html body .mapw .dmx .dmh{font-size:13px}html body .mapw .dmx .dml{font-size:14px}html body .mapw .dmx .dmf{align-self:stretch}}
.mbl>:is(h4,h5){grid-column:1/-1}.mbelow{margin-top:14px}.mbelow h5{margin:0 0 6px}.mbl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:4px 30px;align-items:start}
html body .mctl.mthin{display:flex;flex-wrap:wrap;gap:4px 22px;padding:5px 0;background:none!important;border:0;border-block:1px solid var(--bd);border-radius:0}html body .mthin .mlab{min-width:0;width:auto}html body .mthin .chip{min-height:26px;padding:1px 10px;font-size:12.5px}html body .mthin .mgrp:last-child .mlab{display:none}
@media(max-width:600px){html body .dmx{grid-template-columns:minmax(62px,1.4fr) repeat(var(--n),minmax(0,1fr)) minmax(0,1.1fr);gap:1px}html body .dmx>*{padding:3px 0;font-size:9.5px;letter-spacing:-.4px}html body .dmx .dmh,html body .dmx small{font-size:9px}html body .dmx .dml{font-size:11px}}
/* flow table beside a sankey */
.fltb{width:100%;border-collapse:collapse;font-size:13px;margin:2px 0 6px;font-variant-numeric:tabular-nums}
.fltb th,.fltb td{padding:6px 4px;border-bottom:1px solid var(--bd);vertical-align:top;text-align:right;font-weight:400}
.fltb thead th{font-size:12px;color:var(--ink2);border-bottom:1px solid var(--br);vertical-align:bottom;line-height:1.25}
.fltb .num{text-align:left;white-space:nowrap}.fltb thead .num{white-space:normal}
.fltb tbody th small{display:block;color:var(--ink2);font-size:12px;padding-inline-start:16px}
html body main table.fltb :is(th,td):not(#_a#_b){background:none!important;color:#1A1A1A!important}html body main table.fltb th:first-child:not(#_a#_b){width:36%}html body main table.fltb :is(th,td):not(#_a#_b){padding-inline:3px!important}.fltb .nw{white-space:nowrap}
.fltb .tot>*{font-weight:700;border-top:1px solid var(--br);border-bottom:0}
/* sankey filter */
html body .sk .skb{cursor:pointer;pointer-events:auto!important;border-radius:6px}
html body .sk .skb:hover{text-decoration:underline}
html body .sk .skb[aria-pressed="true"]{color:#14224F;text-decoration:underline;text-decoration-thickness:2px;text-decoration-color:#E0A634;text-underline-offset:3px}
html body .sk .off{opacity:.32}
html body .sk rect.skn{cursor:pointer}
html body .skflt{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin:0 0 8px;font-size:13px}
/* country ranking bars: pastel bronze (Assaf, 23.12.2026) */
html body .amrz .rk li:not(.il):not(.av) .b i{background:#D9BC8F!important}
/* the section links stay in sight in every tab and at every width */
html body nav.amr-nav:not(#_a){display:flex;flex-wrap:nowrap;gap:4px;overflow-x:auto;scrollbar-width:none;margin:6px auto 0;padding:0 0 2px;position:static;border:0;background:none;max-width:1500px;width:100%}
html body nav.amr-nav:not(#_a)[hidden]{display:none!important}
html body nav.amr-nav a:not(#_a){flex:none;margin:0;font-size:12px!important;line-height:1.55!important;padding:3px 9px!important;min-height:28px;display:inline-flex;align-items:center;gap:4px;border:1px solid #8B8778!important;border-radius:999px!important;background:transparent;color:#33312C;text-decoration:none;white-space:nowrap}
html body nav.amr-nav a[aria-current="true"]:not(#_a#_b){background:#14224F!important;border-color:#14224F!important;color:#fff!important}
</style><script id="amr-nav-freeze">(function(){
var X=document.querySelector('nav.xcnav'),P=X&&X.parentElement,N0=document.querySelector('nav.lk'),H=(N0&&N0.closest('header'))||[].filter.call(document.querySelectorAll('header'),function(h){return h.querySelector('.tabs')})[0],R=document.documentElement;
[].forEach.call(document.querySelectorAll('.perbar .lg2'),function(e){e.title='לחיצה מציגה רק את הפריט. לחיצה על פריט נוסף מוסיפה, לחיצה חוזרת מסירה'});
if(!H)return;
/* tabs: what comes before them stays at the start, what comes after goes to the end, the tabs sit in the middle */
(function(){var T=H.querySelector('.tabs'),C=T&&T.parentElement;if(!C||C===H)return;var L=document.createElement('div'),E=document.createElement('div'),a=true;L.className='amr-l';E.className='amr-r';
 [].slice.call(C.childNodes).forEach(function(n){if(n===T){a=false;return}(a?L:E).appendChild(n)});C.insertBefore(L,T);C.appendChild(E);C.classList.add('amr-c');
 var ro=function(){C.classList.remove('amr-two','amr-tight');var b=document.getElementById('tab-xc');if(b&&/^מסקנות$/.test(b.textContent.trim())&&innerWidth>700)b.textContent='מסקנות ותחזית';var w=C.clientWidth,t=T.scrollWidth,m=0;[L,E].forEach(function(x){var s=0;[].forEach.call(x.children,function(c){if(c.offsetParent)s+=c.offsetWidth+12});m=Math.max(m,s-12)});C.classList.toggle('amr-tight',t+2*m+17>w);if(t+2*m+17>w){m=0;[L,E].forEach(function(x){var s=0;[].forEach.call(x.children,function(c){if(c.offsetParent)s+=c.offsetWidth+12});m=Math.max(m,s-12)});if(t+2*m+17>w)C.classList.add('amr-two')}};ro();addEventListener('resize',function(){setTimeout(ro,260)});addEventListener('load',ro);setTimeout(ro,600);setTimeout(ro,1600);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(ro)})();
function off(e){return !e||e.hidden||getComputedStyle(e).display==='none'}
if(X&&P&&!H.contains(X)){X.classList.add('amr-nav');var L=H.querySelectorAll('nav.lk'),T=H.querySelector('.tabs');if(L.length)L[L.length-1].after(X);else if(T)(T.closest('header>*')||T).after(X);else H.appendChild(X)}
var FL=X&&P&&H.querySelector(':scope>.filt');if(X&&X.classList.contains('amr-nav')&&parseFloat(getComputedStyle(H).paddingRight)===0)X.style.setProperty('padding-inline','16px','important');
function show(){if(X&&P&&X.classList.contains('amr-nav')){X.hidden=off(P);if(FL)FL.style.setProperty('display',X.hidden?'':'none',X.hidden?'':'important')}}
var own=null,jump=0;
function fz(){show();H.style.removeProperty('position');H.style.removeProperty('top');var st=getComputedStyle(H).position==='sticky'||getComputedStyle(H).position==='fixed',h=H.offsetHeight,cut=0;
 if(!st){var n=[].filter.call(H.querySelectorAll('nav'),function(e){return e.offsetParent&&e.offsetHeight&&!e.classList.contains('tabs')}).pop();if(!n)n=H.querySelector('.tabs');if(!n)return;cut=Math.max(0,Math.round(n.getBoundingClientRect().top-H.getBoundingClientRect().top)-5);
  H.style.setProperty('position','sticky','important');H.style.setProperty('top',-cut+'px','important');if(getComputedStyle(H).zIndex==='auto')H.style.zIndex=20}
 var v=h-cut;if(own!==v||!st){own=v;R.style.setProperty('--stick',v+'px');R.style.setProperty('--topH',v+8+'px');R.style.setProperty('--dockSM',v+8+'px')}}
function spy(){if(!X||X.hidden)return;var b=H.getBoundingClientRect().bottom+30,c=null;[].forEach.call(X.querySelectorAll('a[href^="#"]'),function(a){var e=document.getElementById(a.getAttribute('href').slice(1));if(e&&e.getBoundingClientRect().top<=b)c=a});
 [].forEach.call(X.querySelectorAll('a'),function(a){if(a===c){if(a.getAttribute('aria-current')!=='true'){a.setAttribute('aria-current','true');X.scrollTo({left:a.offsetLeft-X.clientWidth/2+a.offsetWidth/2,behavior:'auto'})}}else a.removeAttribute('aria-current')})}
/* the page closes this tab on a click outside its panel, so the links that now sit in the head are handled first, here */
addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('nav a[href^="#"]');if(!a||!H.contains(a)||a.closest('.tabs')||e.ctrlKey||e.metaKey)return;var d=document.getElementById(a.getAttribute('href').slice(1)),n=0,k=++jump,y0=null;if(!d||!d.offsetHeight)return;e.preventDefault();e.stopImmediatePropagation();fz();
 (function go(){if(k!==jump||(y0!==null&&Math.abs(scrollY-y0)>2))return;var y=d.getBoundingClientRect().top-own-8;if(Math.abs(y)>2)scrollTo({top:Math.max(0,scrollY+y),behavior:'auto'});y0=scrollY;spy();if(++n<8)setTimeout(go,140)})()},true);
var t=0;function later(){show();clearTimeout(t);t=setTimeout(function(){fz();spy()},180)}
if(P)new MutationObserver(later).observe(P,{attributes:true,attributeFilter:['hidden','class','style']});
document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.tabs'))later()});
addEventListener('resize',later);addEventListener('load',later);addEventListener('scroll',spy,{passive:true});fz();setTimeout(fz,900)})();
/* at the end of the page the floating home button moves up, off the legal line */
(function(){var l=[].filter.call(document.querySelectorAll('.amr-legal'),function(x){return !x.closest('.card')}).pop(),h=document.querySelector('.hfab'),y=0,t=0;if(!l||!h)return;function f(){t=0;var a=l.getBoundingClientRect(),b=h.getBoundingClientRect(),n=0,B=b.bottom+y;if(b.height&&B>a.top-8&&b.top+y<a.bottom+4)n=Math.ceil(B-a.top+10);if(n!==y){y=n;h.style.translate=n?'0 '+(-n)+'px':''}}function q(){if(!t)t=requestAnimationFrame(f)}addEventListener('scroll',q,{passive:true});addEventListener('resize',q);document.addEventListener('click',function(){setTimeout(q,400)});setInterval(q,700);q()})();
/* a link to another page of the site stays in this window: a new window opened the installed app (24.12.2026) */
;(function(){function own(a){var h=a.getAttribute('href');return h&&/^(?!https?:|mailto:|tel:|#|javascript:)[^:]*\\.html/.test(h)||a.host===location.host&&/^https?:/.test(h||'')}function f(){document.querySelectorAll('a[target]').forEach(function(a){if(!own(a))return;a.removeAttribute('target');if(/^(\\.\\/)?index\\.html/.test(a.getAttribute('href'))&&a.textContent.trim()==='אתר המפרסם ↗')a.textContent='דף הבית'})}f();var t=0;new MutationObserver(function(){if(!t)t=setTimeout(function(){t=0;f()},150)}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['target','href']});document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[target]');if(a&&own(a))a.removeAttribute('target')},true)})();</script>'''


EDITS = [("vals.forEach(function(x){var w=Math.max(2,Math.round(Math.abs(x[1])/mx*100));x[0].classList.add('ocb');x[0].style.setProperty('--w',w+'%')})}", "vals.forEach(function(x){var e=x[0];if(!x[1]){e.classList.remove('ocb');return}var w=Math.max(2,Math.round(Math.abs(x[1])/mx*100));e.classList.add('ocb');e.style.setProperty('--w',w+'%');e.style.setProperty('--k',w/100)})}\n  geo(tb);if(ro&&!tb._ocbR){tb._ocbR=1;ro.observe(tb)}"), (" function run(){[].forEach.call(document.querySelectorAll('main table'),bars)}\n var st=", " /* frame geometry: starts at the cell's own padding and is never shorter than the number inside it; none in phone cards, where columns are not compared */\n function geo(tb){var c=[].slice.call(tb.querySelectorAll('td.ocb'));if(!c.length||!c[0].offsetParent)return;var s=getComputedStyle(c[0]),card=getComputedStyle(c[0],'::before').content;tb.classList.toggle('ocb-card',!!card&&card!=='none'&&card!=='normal');\n  var r=document.createRange(),m=c.map(function(e){r.selectNodeContents(e.firstChild||e);return Math.ceil(r.getBoundingClientRect().width)+10});\n  tb.style.setProperty('--pl',s.paddingLeft);tb.style.setProperty('--pr',s.paddingRight);tb.style.setProperty('--pt',s.paddingTop);c.forEach(function(e,i){e.style.setProperty('--m',m[i]+'px')})}\n var ro=window.ResizeObserver?new ResizeObserver(function(es){es.forEach(function(e){geo(e.target)})}):null;\n function run(){[].forEach.call(document.querySelectorAll('main table'),bars)}\n var st="), ('table.ocb-on td.ocb{background-image:linear-gradient(to right,rgba(64,96,170,.17) var(--w),transparent var(--w));background-repeat:no-repeat;background-origin:content-box;background-size:100% 1.15em;background-position:0 .2em;background-position:0 calc((1lh - 1.15em) / 2)}', 'table.ocb-on td.ocb{position:relative;z-index:0}table.ocb-on:not(.ocb-card) td.ocb::after{content:"";position:absolute;z-index:-1;box-sizing:border-box;left:calc(var(--pl,12px) - 5px);top:calc(var(--pt,8px) + (1lh - 1.5em) / 2);height:1.5em;width:max(var(--m,0px),calc((100% - var(--pl,12px) - var(--pr,12px)) * var(--k,0) + 5px));border:1px dashed rgba(36,89,196,.42);border-radius:6px;background:rgba(36,89,196,.055)}'), ('trOn=!trOn;draw();return', 'trOn=!trOn;draw(1);return'), ('const draw=()=>{const S=series.map', 'const draw=trOnly=>{const S=series.map'), ('const avg=o.sumRows===false;', "if(trOnly===1&&tb.querySelector('table'))return;const avg=o.sumRows===false;"), ("trTxt=parts.slice(0,3).join(' · ')}", "trTxt=parts.slice(0,3).join(' · ')}if(trTxt)host._trT=trTxt;"), ('</button>${trOn&&trTxt?`<span class="lgh">${trTxt} · חישוב</span>`:\'\'}`', '</button>${trOn?(trTxt?`<span class="lgh">${trTxt} · חישוב</span>`:\'\'):(host._trT?`<span class="lgh" style="visibility:hidden" aria-hidden="true">${host._trT} · חישוב</span>`:\'\')}`'), (" fit();addEventListener('load',fit);addEventListener('resize',function(){clearTimeout(fit._t);fit._t=setTimeout(fit,150)});setTimeout(fit,800)})();", " fit();addEventListener('load',fit);addEventListener('resize',function(){clearTimeout(fit._t);fit._t=setTimeout(fit,150)});setTimeout(fit,800);\n /* a table rebuilt by a click gets its width before the next paint */\n try{new MutationObserver(function(m){if(m.some(function(x){return [].some.call(x.addedNodes,function(n){return n.nodeType===1&&(n.tagName==='TABLE'||n.querySelector&&n.querySelector('table'))})}))fit()}).observe(document.body,{childList:true,subtree:true})}catch(e){}})();")]   # in-cell frames; the trend button leaves the table alone; rebuilt tables keep their width (Assaf, 23.12.2026)
FOOT = ('<a class="fhome" href="index.html" aria-label="חזרה לדף הבית" style="display:inline-flex;align-items:center;gap:10px;color:#14224F;text-decoration:none;font-weight:500">'
        '<img class="amr-logo" src="logo-horizontal.png?v=2026-12-21b" alt="Assaf Market Research" width="87" height="24" style="height:24px;width:auto;display:block"><span>חזרה לדף הבית</span></a>')
NEG = ('const NEG=/^\\s*[−\\-–]\\s?\\d[\\d.,]*\\s?%\\s*$/,POS=/^\\s*\\+\\s?\\d[\\d.,]*\\s?%\\s*$/',
       'const NEG=/^[\\s\\u200e\\u200f\\u2066-\\u2069]*[−\\-–]\\s?[₪$€]?\\d[\\d.,]*\\s?%?[\\s\\u200e\\u200f\\u2066-\\u2069]*$/,POS=/^[\\s\\u200e\\u200f\\u2066-\\u2069]*\\+\\s?\\d[\\d.,]*\\s?%[\\s\\u200e\\u200f\\u2066-\\u2069]*$/')   # a hidden direction mark before the minus kept falls black


def apply(root, check=False):
    d = json.load(open(F, encoding='utf8')); m = d['map']; k = 0; bad = []; SR = d['series']; NAVY = '#14224F'; LY = re.sub(r'@(\d)', lambda x: SR[int(x.group(1))], LAYER)
    S = {'gov': 'רשמי', 'oecd': 'בין-לאומי', 'co': 'חברות', 'res': 'מחקר', 'med': 'משני'}
    for f in pages(root):
        s0 = open(f, encoding='utf8').read(); s = re.sub(r'<style id="amr-logo-colours">.*?</style>(<script id="amr-nav-freeze">.*?</script>)?', '', s0, flags=re.S)
        # sources: colour by category, not by shade
        def head(x):
            t = x.group(0)
            for old, c in (('#0F62E6', 'gov'), ('#0F9D8F', 'oecd'), ('#33BF46', 'co'), ('#4A1FB8', 'res'), ('#E37B12', 'med')): t = t.replace(old, d['sources'][c])
            return t
        s = re.sub(r'<!--amr-head-->.*?<!--/amr-head-->', head, s, flags=re.S)
        s = s.replace("women:'br',men:'info',kids:'ok',foot:'warn',under:'bad'", "women:'c0',men:'c1',kids:'c3',foot:'c4',under:'c2'")   # categories are not good / bad
        s = s.replace("mut:'var(--bd-control)'", "mut:'var(--bd-control)',c0:'var(--c0)',c1:'var(--c1)',c2:'var(--c2)',c3:'var(--c3)',c4:'var(--c4)'") if "kids:'c3'" in s and "c2:'var(" not in s else s
        for lst in OLD:   # a shared list is replaced whole, so its order stays the order of the logo palette
            for q in ("','", '","'): s = s.replace(q.join(lst), q.join(SR[:len(lst)]))
        s = re.sub(r'''(['"])#11111[01]\1''', r'\g<1>' + NAVY + r'\1', s)   # black as a data colour
        # the colour guard deleted an element's own inline colour when it undid a remap: slices turned black, legend dots vanished
        s = s.replace("{e.style.removeProperty(css);delete e.dataset[dk]}", "{const o=e.dataset[dk+'0'];e.style.removeProperty(css);if(o)e.style.setProperty(css==='background-color'?'background':css,o);delete e.dataset[dk];delete e.dataset[dk+'0']}")
        if "dk+'0']=(css" not in s: s = s.replace("e.dataset[dk]=k;e.style.setProperty(css,t,'important')", "if(!e.dataset[dk])e.dataset[dk+'0']=(css==='background-color'&&e.style.getPropertyValue('background'))||e.style.getPropertyValue(css);e.dataset[dk]=k;e.style.setProperty(css,t,'important')")
        # over 12 series no palette keeps a distance of 60: a name keeps one colour across the page instead
        s = s.replace("if(items.length<2){GM.delete(g);return}", "if(items.length<2||items.length>12){GM.delete(g);return}")
        # the key of a treemap's small tiles is a part of the chart: recolouring it alone gave two tiles one colour
        s = s.replace("function legends(){const gs=new Set();", "function legends(){const gs=new Set(),tk=p=>/tm-leg|treelg|tleg|tmleg|tmk/.test(p.className)||p.querySelector(':scope>.tm-lh');") if "tk=p=>" not in s else s
        s = s.replace("if(p)gs.add(p)});return gs}", "if(p&&!tk(p))gs.add(p)});return gs}")
        # % label on a full-colour column: ink or white, whichever reads better on that colour, in a size that stays inside the column (23.12.2026)
        s = s.replace("/H).toFixed(4)})\">${o.pct?f0(v)+'%':''}</div>`", "/H).toFixed(4)});color:${blk(s.c)};font-size:${bfs}px\">${o.pct&&bfs>=8.5?f0(v)+'%':''}</div>`")
        s = s.replace("if(o.bars){const bw=W/n*0.64,acc=", "if(o.bars){const bw=W/n*0.64,bfs=Math.min(12,+(((host.clientWidth||600)-48)*.64/n/2.6).toFixed(1)),blk=c=>{const v=/^var\\((--[\\w-]+)/.exec(c||'');if(v)c=getComputedStyle(document.documentElement).getPropertyValue(v[1]).trim();const p=/^#(..)(..)(..)$/.exec(c||'');if(!p)return'#14224F';const f=h=>{const v=parseInt(h,16)/255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4},l=.2126*f(p[1])+.7152*f(p[2])+.0722*f(p[3]);return 1.05/(l+.05)>(l+.05)/.067?'#FFFFFF':'#14224F'},acc=")
        # a treemap keeps the colours it was given: the guard of another legend in the same section gave two tiles one colour
        s = s.replace("sc.querySelectorAll('*').forEach(e=>{if(e.closest('.ir-nofix'))return;", "sc.querySelectorAll('*').forEach(e=>{if(e.closest('.ir-nofix,.mvt,.tmw,#tree,.tm,:has(>.tm-lh)'))return;")
        for o, n in EDITS + [NEG]:
            if n not in s: s = s.replace(o, n)
        s = re.sub(r'(<footer class="foot">(?:<div class="fcontact">)?)<span[^>]*>Made for Assaf Shachar<sup>™</sup></span>', lambda x: x.group(1) + FOOT, s)
        s = HEX.sub(lambda x: m.get(x.group(0).upper(), x.group(0)), s)
        i = s.rfind('</body>'); s = s[:i] + LY + s[i:] if i > 0 and os.path.basename(f) not in ('index.html', '404.html') else s
        if s != s0:
            k += 1; bad.append(os.path.relpath(f, root))
            if not check: open(f, 'w', encoding='utf8').write(s)
    print('logo colours:', k, 'pages ' + ('are not in the logo graphics: ' + ', '.join(bad[:6]) if check else 'changed')); return k


if __name__ == '__main__': make() if '--make' in sys.argv else sys.exit(1 if apply(sys.argv[1], '--check' in sys.argv) and '--check' in sys.argv else 0)
