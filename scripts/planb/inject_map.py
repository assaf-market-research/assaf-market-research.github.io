"""Plan B: give an engine page the district-map renderer and turn a district table addition into the real map.
Copies rMap from the rt engine shell (live general-retail.html is the reference), applies the approved
district-vs-country card (page_patches.json), adds the map dispatch and the card CSS, swaps the section's G object
and body HTML. Proves the page outside these edits is unchanged.
Usage: inject_map.py SITE_DIR PAGE SECTION_ID OUT_DIR
"""
import json, os, re, sys, html as H
SITE, PAGE, SID, OUT = sys.argv[1:5]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(SITE, PAGE), encoding='utf8').read()
ref = open(os.path.join(SITE, 'general-retail.html'), encoding='utf8').read()
add = json.load(open(os.path.join(ROOT, 'gen', 'additions', SID.replace('x_', '', 1) + '.json'), encoding='utf8'))['section']
assert add['type'] == 'map'

# 1. renderer: rMap verbatim from the reference page, then the approved card patches
i = ref.find('function rMap('); j = ref.find('\n/* ----------', i)
assert i > 0 and j > i
rmap = ref[i:j]
patches = json.load(open(os.path.join(ROOT, 'scripts', 'planb', 'page_patches.json'), encoding='utf8'))
css = '.rrow{display:grid;grid-template-columns:minmax(0,1fr) auto 56px;gap:8px;align-items:baseline;font-size:13px;padding:4px 0;border-bottom:1px solid var(--bd)}.rrow small{color:var(--mut);text-align:left}'
for p in patches:
    if p.get('after') is not None: css += p['new']
    else:
        assert rmap.count(p['old']) == 1, 'rMap patch anchor'; rmap = rmap.replace(p['old'], p['new'], 1)
for helper in ['function $(', 'function el(', 'function esc(', 'function F(', 'function f0(', 'function pc(', 'function sum(', 'var MV=']:
    assert helper in src, helper
assert 'function rMap(' not in src
# a metric that repeats a table column (same key) is shown once in the district card
OLD_D = "if(hd.indexOf(m.n)>=0)return;"
assert rmap.count(OLD_D) == 1
rmap = rmap.replace(OLD_D, "if(hd.indexOf(m.n)>=0||s.cols.some(function(c){return c.k===m.k;}))return;", 1)

h = src
DISP = "G.sections.forEach(function(s){if(s.type==='chart')rChart(s);"
assert h.count(DISP) == 1
h = h.replace(DISP, rmap + '\n' + "G.sections.forEach(function(s){if(s.type==='map')rMap(s);else if(s.type==='chart')rChart(s);", 1)
h = h.replace('</head>', '<style id="amr-map-card">' + css + '</style></head>', 1)

# 2. G: swap the table stand-in for the map section
m = re.search(r'var G=', h); k = m.end()
G, end = json.JSONDecoder().raw_decode(h, k)
idx = [n for n, s in enumerate(G['sections']) if s.get('id') == SID]; assert len(idx) == 1
old = G['sections'][idx[0]]
new = dict(add); new['id'] = SID; new['nav'] = old['nav']
G['sections'][idx[0]] = new
gtxt = json.dumps(G, ensure_ascii=False)
h = h[:k] + gtxt + h[end:]

# 3. body: the map section markup (same template as gen/build_gen.py)
E = lambda x: H.escape(str(x), quote=False)  # same as gen/build_gen.py
a = h.find(f'<section id="s-{SID}">'); b = h.find('</section>', a) + len('</section>')
assert a > 0
i = SID
body = (f'<section id="s-{i}"><h3>{E(new["title"])}</h3><p class="sub">{E(new["sub"])}</p>'
        f'<div class="ctl" id="mm-{i}"></div><div class="mapwrap"><div class="mapcol"><div class="mapfig mvm"><svg id="mp-{i}" viewBox="0 0 170.5 400" preserveAspectRatio="xMidYMid meet" role="img" aria-label="מפת מחוזות"></svg><div class="mlbls" id="ml-{i}"></div></div></div><div><div class="mlegend" id="mg-{i}"></div><div id="ms-{i}"></div></div></div>'
        f'<div class="box"><h4>{E(new.get("h4","המחוזות"))}</h4><div class="u">{E(new.get("u",""))}</div><div id="tb-{i}"></div><div class="cap">{E(new.get("cap",""))}</div></div>'
        + (f'<p class="read"><b>קריאה (פרשנות):</b> {E(new["read"])}</p>' if new.get('read') else '') + '</section>')
old_sec = h[a:b]
h = h[:a] + body + h[b:]

# proof: undo each edit and get the source back
back = h.replace(body, old_sec, 1)
back = back.replace('<style id="amr-map-card">' + css + '</style></head>', '</head>', 1)
back = back.replace(rmap + '\n' + "G.sections.forEach(function(s){if(s.type==='map')rMap(s);else if(s.type==='chart')rChart(s);", DISP, 1)
G['sections'][idx[0]] = old
k2 = re.search(r'var G=', back).end(); _, e2 = json.JSONDecoder().raw_decode(back, k2)
back = back[:k2] + json.dumps(G, ensure_ascii=False) + back[e2:]
k0 = re.search(r'var G=', src).end(); _, e0 = json.JSONDecoder().raw_decode(src, k0)
src_norm = src[:k0] + json.dumps(json.loads(src[k0:e0]), ensure_ascii=False) + src[e0:]
assert back == src_norm, 'rest of page changed'
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, PAGE), 'w', encoding='utf8').write(h)
print(PAGE, 'map injected; rest identical to live;', len(src), '->', len(h))
