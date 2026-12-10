"""Inject gen/he.json into site/health.html without build_gen.py (its payments.html nav anchor is gone since the 09.12 picker).
Rewrites: the embedded var G JSON, the market-tab sections (between #kpiM and the companies panel), #nav-m links, h1.
Section markup comes from build_gen.section(), so existing sections render byte-identical."""
import json, re, html, sys
SITE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
cfg = json.load(open('/home/claude/gen/he.json', encoding='utf8'))
E = lambda s: html.escape(str(s), quote=False)
src = open('/home/claude/gen/build_gen.py', encoding='utf8').read()
ns = {'E': E, 'html': html}
exec(src[src.index('def section(s):'):src.index('secs = [')], ns)
section = ns['section']
p = f'{SITE}/health.html'
s = open(p, encoding='utf8').read()

# 1. embedded config
i = s.index('var G=') + len('var G=')
old, end = json.JSONDecoder().raw_decode(s, i)
s = s[:i] + json.dumps(cfg, ensure_ascii=False) + s[end:]

# 2. market-tab sections
a = s.index('<div class="band" id="kpiM"></div>') + len('<div class="band" id="kpiM"></div>')
b = s.index('</div><div class="panel" id="p-p"')
olds = s[a:b]
s = s[:a] + ''.join(section(x) for x in cfg['sections']) + s[b:]

# 3. market nav
navm = ''.join(f'<a href="#s-{x["id"]}">{E(x["nav"])}</a>' for x in cfg['sections'] if x.get('nav'))
s = re.sub(r'(<nav class="lk" id="nav-m"[^>]*>).*?(</nav>)', lambda m: m.group(1) + navm + m.group(2), s, count=1, flags=re.S)

# 4. h1, title and lead
s = re.sub(r'<title>Assaf Market Research · [^<]*</title>', f'<title>Assaf Market Research · {E(cfg["navLabel"])}</title>', s, count=1)
s = re.sub(r'<h1>[^<]*</h1>', f'<h1>{E(cfg["h1"])}</h1>', s, count=1)
L = cfg['lead']
s = re.sub(r'(<div class="panel" id="p-m"[^>]*><div class="lead"><h2>)[^<]*(</h2><p>)[^<]*(</p><div class="eyebrow"[^>]*>)[^<]*', lambda m: m.group(1) + E(L['h']) + m.group(2) + E(L['p']) + m.group(3) + E(L['eyebrow']), s, count=1)

# L13: treemap containers stay in flow (the page now has tm-* maps)
TMBOX = '<style id="tm-box">/* L13: a treemap container (id tm-*) stays in flow even where .tm tiles are absolute */.tm[id^="tm-"]{position:relative!important;width:100%}</style>'
if 'id="tm-box"' not in s: s = s.replace('</head>', TMBOX + '\n</head>', 1)

# guard: every old section id still present
for sid in re.findall(r'<section id="(s-[\w-]+)"', olds):
    assert f'<section id="{sid}"' in s, sid
open(p, 'w', encoding='utf8').write(s)
print('patched', p, len(s), 'sections', len(re.findall(r'<section id="s-', s[:s.index('id="p-p"')])))
