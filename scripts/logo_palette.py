#!/usr/bin/env python3
"""The site's colours, taken from the logo (Assaf, 23.12.2026): one table of old colour -> new colour, gen/logo_palette.json.
python3 scripts/logo_palette.py --make          computes the table from the pages (once; the file is then the source)
python3 scripts/logo_palette.py SITE_DIR        applies it to every page and adds the interface layer; a second run changes nothing
Kept as they are: green/red for better/worse, the confidence marks, and the turquoise ramp of the district map."""
import collections, colorsys, glob, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..')); F = os.path.join(ROOT, 'gen', 'logo_palette.json')
SOURCES = {'gov': '#2459C4', 'oecd': '#4AA8DE', 'co': '#14224F', 'res': '#E0A634', 'med': '#1F8F86'}   # copper is not a source colour (Assaf, 23.12.2026)
SERIES = ['#2459C4', '#E0A634', '#1F8F86', '#4AA8DE', '#14224F', '#7B4B94', '#8E9B2C', '#C2547A', '#8795AD', '#4FA04A', '#7A1F3D', '#7C72E0', '#6B4A14', '#84D3C2', '#F09A7E', '#C79BDD', '#3F5266', '#B5532A']   # copper last (Assaf, 23.12.2026)
SOURCES_P = {'gov': '#7FA3EC', 'oecd': '#A5E0F7', 'co': '#6679BD', 'res': '#F5CF7B', 'med': '#7CCDB5'}
SERIES_P = ['#7FA3EC', '#F5CF7B', '#7CCDB5', '#A5E0F7', '#6679BD', '#CA7BA4', '#C7E2B2', '#FCA0AB', '#9F9D46', '#F8AFE6', '#59AC7B', '#B6AACD', '#23ADAA', '#ABB886', '#65DFEB', '#BAB3FE', '#4DB2DB', '#DD8F66']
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


def make(pastel=False):
    SR = SERIES_P if pastel else SERIES
    n = collections.Counter(h.upper() for f in pages(ROOT) for h in HEX.findall(open(f, encoding='utf8').read())); m = {}
    m.update({'#2B6CB0': '#8795AD', '#2DA78B': '#2F7F86', '#E2093C': '#D9657A', '#1D35E0': '#1B2F66', '#F5820F': '#C4801F'})   # neighbours on one chart that the hue shift brought too close
    ex = {'#0F62E6': 'gov', '#0E69E6': 'gov', '#0F9D8F': 'oecd', '#0B9C8F': 'oecd', '#33BF46': 'co', '#4A1FB8': 'res', '#4B1FBC': 'res', '#E37B12': 'med'}
    for h in n:
        r = rgb(h)
        if max(r) - min(r) < 64 or h in KEEP or h in m or h in SERIES: continue
        w = warp(h); k = 0
        if pastel: L, C, a = lch(w); w = hexa(.68 + .20 * (L - .27) / .59, min(C, .10), a)
        while w in m.values() or w in n: k += 1; L, C, a = lch(w); w = hexa(L - .004, C, a); assert k < 40
        m[h] = w
    json.dump({'sources': SOURCES_P if pastel else SOURCES, 'series': SR, 'map': dict(sorted(m.items()))}, open(F.replace('.json', '_pastel.json') if pastel else F, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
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
/* large surfaces (treemap tiles, pies, wide columns, area fills): a pastel tint of the series' own colour; lines, dots, thin bars and legends stay full (Assaf, 23.12.2026) */
html body :is(.tm>.c,.tm>.tmc,.tmw>.tm,.tree>.tm,.col>.bar>.sg){background-image:linear-gradient(rgba(255,255,255,.48),rgba(255,255,255,.48))!important}
html body :is(.tm>.c,.tm>.tmc,.tmw>.tm,.tree>.tm,.col>.bar>.sg),html body :is(.tm>.c,.tm>.tmc,.tmw>.tm,.tree>.tm,.col>.bar>.sg) *{-webkit-text-fill-color:#14224F;text-shadow:none!important}
html body :is(svg.pie path,.dnc svg path,.lc svg rect.cb){fill-opacity:.56}
html body .lc svg path.ar[fill-opacity]{fill-opacity:.5}
</style>'''


EDITS = [("vals.forEach(function(x){var w=Math.max(2,Math.round(Math.abs(x[1])/mx*100));x[0].classList.add('ocb');x[0].style.setProperty('--w',w+'%')})}", "vals.forEach(function(x){var e=x[0];if(!x[1]){e.classList.remove('ocb');return}var w=Math.max(2,Math.round(Math.abs(x[1])/mx*100));e.classList.add('ocb');e.style.setProperty('--w',w+'%');e.style.setProperty('--k',w/100)})}\n  geo(tb);if(ro&&!tb._ocbR){tb._ocbR=1;ro.observe(tb)}"), (" function run(){[].forEach.call(document.querySelectorAll('main table'),bars)}\n var st=", " /* frame geometry: starts at the cell's own padding and is never shorter than the number inside it; none in phone cards, where columns are not compared */\n function geo(tb){var c=[].slice.call(tb.querySelectorAll('td.ocb'));if(!c.length||!c[0].offsetParent)return;var s=getComputedStyle(c[0]),card=getComputedStyle(c[0],'::before').content;tb.classList.toggle('ocb-card',!!card&&card!=='none'&&card!=='normal');\n  var r=document.createRange(),m=c.map(function(e){r.selectNodeContents(e.firstChild||e);return Math.ceil(r.getBoundingClientRect().width)+10});\n  tb.style.setProperty('--pl',s.paddingLeft);tb.style.setProperty('--pr',s.paddingRight);tb.style.setProperty('--pt',s.paddingTop);c.forEach(function(e,i){e.style.setProperty('--m',m[i]+'px')})}\n var ro=window.ResizeObserver?new ResizeObserver(function(es){es.forEach(function(e){geo(e.target)})}):null;\n function run(){[].forEach.call(document.querySelectorAll('main table'),bars)}\n var st="), ('table.ocb-on td.ocb{background-image:linear-gradient(to right,rgba(64,96,170,.17) var(--w),transparent var(--w));background-repeat:no-repeat;background-origin:content-box;background-size:100% 1.15em;background-position:0 .2em;background-position:0 calc((1lh - 1.15em) / 2)}', 'table.ocb-on td.ocb{position:relative;z-index:0}table.ocb-on:not(.ocb-card) td.ocb::after{content:"";position:absolute;z-index:-1;box-sizing:border-box;left:calc(var(--pl,12px) - 5px);top:calc(var(--pt,8px) + (1lh - 1.5em) / 2);height:1.5em;width:max(var(--m,0px),calc((100% - var(--pl,12px) - var(--pr,12px)) * var(--k,0) + 5px));border:1px dashed rgba(36,89,196,.42);border-radius:6px;background:rgba(36,89,196,.055)}'), ('trOn=!trOn;draw();return', 'trOn=!trOn;draw(1);return'), ('const draw=()=>{const S=series.map', 'const draw=trOnly=>{const S=series.map'), ('const avg=o.sumRows===false;', "if(trOnly===1&&tb.querySelector('table'))return;const avg=o.sumRows===false;"), ("trTxt=parts.slice(0,3).join(' · ')}", "trTxt=parts.slice(0,3).join(' · ')}if(trTxt)host._trT=trTxt;"), ('</button>${trOn&&trTxt?`<span class="lgh">${trTxt} · חישוב</span>`:\'\'}`', '</button>${trOn?(trTxt?`<span class="lgh">${trTxt} · חישוב</span>`:\'\'):(host._trT?`<span class="lgh" style="visibility:hidden" aria-hidden="true">${host._trT} · חישוב</span>`:\'\')}`'), (" fit();addEventListener('load',fit);addEventListener('resize',function(){clearTimeout(fit._t);fit._t=setTimeout(fit,150)});setTimeout(fit,800)})();", " fit();addEventListener('load',fit);addEventListener('resize',function(){clearTimeout(fit._t);fit._t=setTimeout(fit,150)});setTimeout(fit,800);\n /* a table rebuilt by a click gets its width before the next paint */\n try{new MutationObserver(function(m){if(m.some(function(x){return [].some.call(x.addedNodes,function(n){return n.nodeType===1&&(n.tagName==='TABLE'||n.querySelector&&n.querySelector('table'))})}))fit()}).observe(document.body,{childList:true,subtree:true})}catch(e){}})();")]   # in-cell frames; the trend button leaves the table alone; rebuilt tables keep their width (Assaf, 23.12.2026)
FOOT = ('<a class="fhome" href="index.html" aria-label="חזרה לדף הבית" style="display:inline-flex;align-items:center;gap:10px;color:#14224F;text-decoration:none;font-weight:500">'
        '<img class="amr-logo" src="logo-horizontal.png?v=2026-12-21b" alt="Assaf Market Research" width="87" height="24" style="height:24px;width:auto;display:block"><span>חזרה לדף הבית</span></a>')
NEG = ('const NEG=/^\\s*[−\\-–]\\s?\\d[\\d.,]*\\s?%\\s*$/,POS=/^\\s*\\+\\s?\\d[\\d.,]*\\s?%\\s*$/',
       'const NEG=/^[\\s\\u200e\\u200f\\u2066-\\u2069]*[−\\-–]\\s?[₪$€]?\\d[\\d.,]*\\s?%?[\\s\\u200e\\u200f\\u2066-\\u2069]*$/,POS=/^[\\s\\u200e\\u200f\\u2066-\\u2069]*\\+\\s?\\d[\\d.,]*\\s?%[\\s\\u200e\\u200f\\u2066-\\u2069]*$/')   # a hidden direction mark before the minus kept falls black


def apply(root, pastel=False):
    d = json.load(open(F.replace('.json', '_pastel.json') if pastel else F, encoding='utf8')); m = d['map']; k = 0; SR = d['series']; NAVY = '#14224F'; LY = re.sub(r'@(\d)', lambda x: SR[int(x.group(1))], LAYER)
    S = {'gov': 'רשמי', 'oecd': 'בין-לאומי', 'co': 'חברות', 'res': 'מחקר', 'med': 'משני'}
    for f in pages(root):
        s0 = open(f, encoding='utf8').read(); s = re.sub(r'<style id="amr-logo-colours">.*?</style>', '', s0, flags=re.S)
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
        for o, n in EDITS + [NEG]:
            if n not in s: s = s.replace(o, n)
        s = re.sub(r'(<footer class="foot">(?:<div class="fcontact">)?)<span[^>]*>Made for Assaf Shachar<sup>™</sup></span>', lambda x: x.group(1) + FOOT, s)
        s = HEX.sub(lambda x: m.get(x.group(0).upper(), x.group(0)), s)
        i = s.rfind('</body>'); s = s[:i] + LY + s[i:] if i > 0 and os.path.basename(f) not in ('index.html', 'enter.html') else s
        if s != s0: open(f, 'w', encoding='utf8').write(s); k += 1
    print('logo colours:', k, 'pages changed')


if __name__ == '__main__': make('--pastel' in sys.argv) if '--make' in sys.argv else apply(sys.argv[1], '--pastel' in sys.argv)
