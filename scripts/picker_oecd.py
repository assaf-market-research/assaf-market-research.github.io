#!/usr/bin/env python3
"""The OECD comparison dashboard in the market picker of every page (20.12.2026): a counted entry in "מדינה וחברה",
dashed border on a light-blue background, first in its domain. Idempotent.
Usage: python3 scripts/picker_oecd.py [--check]"""
import glob, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LINK = '<a class="sx sx-oecd" href="oecd.html"><i aria-hidden="true"></i>OECD</a>'
CSS = ('<style id="sx-oecd">nav.sector.sbd a.sx-oecd{border:1.5px dashed #111111;border-radius:999px;background:#E6EEF8;font-weight:600;letter-spacing:.03em}'
       'nav.sector.sbd a.sx-oecd i{display:none}nav.sector.sbd a.sx-oecd[aria-current="page"]{background:#111111;color:#fff}</style>')
GRP = re.compile(r'(<details class="sbd-c[^"]*"[^>]*><summary><span class="k">\d+</span><b class="n">)(\d+)(</b><span class="t">מדינה וחברה</span></summary>)', re.S)
check = '--check' in sys.argv; bad = []
for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    s = open(f, encoding='utf8').read()
    m = re.search(r'<nav class="sector sbd".*?</nav>', s, re.S)
    if not m: continue
    nav = m.group(0); new = nav
    if 'href="oecd.html"' not in new:
        g = GRP.search(new)
        if not g: bad.append(os.path.basename(f) + ':no domain'); continue
        new = new[:g.start()] + g.group(1) + str(int(g.group(2)) + 1) + g.group(3) + LINK + new[g.end():]
    if os.path.basename(f) == 'oecd.html':
        new = new.replace('class="sx sx-oecd" href="oecd.html">', 'class="sx sx-oecd" href="oecd.html" aria-current="page">')
    out = s.replace(nav, new, 1)
    if 'id="sx-oecd"' not in out: out = out.replace('</head>', CSS + '</head>', 1)
    if out != s:
        if check: bad.append(os.path.basename(f))
        else: open(f, 'w', encoding='utf8').write(out)
print(('MISSING ' + ','.join(bad)) if bad else 'OECD in the picker of every page')
sys.exit(1 if bad else 0)
