#!/usr/bin/env python3
"""Tools (maps, not financial dashboards) in the market picker: a dashed pill with a map icon and a "מפה" tag,
placed last inside its domain, not counted in the domain's number. Idempotent.
Usage: python3 scripts/picker_tools.py [--check]"""
import glob, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TOOLS = [  # (after link href, tool href, label)
    ('realestate.html', 'plans-map.html', 'מפת תכניות בנייה'),
]
ICON = '<svg class="mapi" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/></svg>'
CSS = '<style id="sx-tool">nav.sector.sbd a.sx-tool{border:1px dashed #111111;border-radius:999px;background:transparent;display:inline-flex;align-items:center;gap:6px}nav.sector.sbd a.sx-tool .mapi{width:15px;height:15px;flex:none}nav.sector.sbd a.sx-tool .tg-map{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:10.5px;letter-spacing:.04em;border:1px solid #111111;border-radius:3px;padding:0 4px;line-height:1.5}</style>'
def link(href, label): return f'<a class="sx sx-tool" href="{href}" title="כלי מיפוי, לא דשבורד פיננסי">{ICON}{label}<span class="tg-map">מפה</span></a>'
check = '--check' in sys.argv; bad = []
for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    s = open(f, encoding='utf8').read()
    m = re.search(r'<nav class="sector sbd".*?</nav>', s, re.S)
    if not m: continue
    nav = m.group(0); new = nav
    for after, href, label in TOOLS:
        if f'class="sx sx-tool" href="{href}"' in new: continue
        g = re.search(r'(<details class="sbd-c[^"]*"[^>]*>(?:(?!</details>).)*?href="' + re.escape(after) + r'"(?:(?!</details>).)*?)(</details>)', new, re.S)
        if not g: bad.append(os.path.basename(f) + ':no ' + after); continue
        new = new[:g.start(2)] + link(href, label) + new[g.start(2):]
    out = s.replace(nav, new, 1)
    if 'id="sx-tool"' not in out: out = out.replace('</head>', CSS + '</head>', 1)
    if out != s:
        if check: bad.append(os.path.basename(f))
        else: open(f, 'w', encoding='utf8').write(out)
print(('MISSING ' + ','.join(bad)) if bad else 'picker tools in place')
sys.exit(1 if bad else 0)
