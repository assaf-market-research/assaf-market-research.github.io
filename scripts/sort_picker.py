#!/usr/bin/env python3
"""Sort the market picker (nav.sbd) on every page Hebrew A-Z: domains and the sectors inside each.
Usage: python3 scripts/sort_picker.py [--check]   (--check: exit 1 if any page is unsorted)"""
import glob, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FIN = str.maketrans('ךםןףץ', 'כמנפצ')
def key(t):
    t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'[^א-ת ]', '', t.translate(FIN)).strip()
NAV = re.compile(r'(<nav class="sector sbd"[^>]*>.*?<div class="sbd-g">)(.*?)(</div>\s*</nav>|</div><div class="sbd-|</div></nav>)', re.S)
DET = re.compile(r'<details class="sbd-c[^"]*"[^>]*>.*?</details>', re.S)
def fix_group(g):
    m = re.match(r'(<details[^>]*><summary>.*?</summary>)(.*)(</details>)', g, re.S)
    head, body, tail = m.groups()
    links = re.findall(r'<a class="sx[^"]*"[^>]*>.*?</a>', body, re.S)
    assert ''.join(links) == body, 'unexpected markup inside a domain'
    links.sort(key=lambda l: ('sx-tool' in l, key(l)))  # tools (maps) always last in their domain
    return head + ''.join(links) + tail
def title(g): return key(re.search(r'<span class="t">(.*?)</span>', g).group(1))
def fix(s):
    m = NAV.search(s)
    if not m: return s, None
    groups = DET.findall(m.group(2))
    assert ''.join(groups) == m.group(2), 'unexpected markup between domains'
    groups = sorted((fix_group(g) for g in groups), key=title)
    groups = [re.sub(r'<span class="k">\d+</span>', '<span class="k">%02d</span>' % (i + 1), g, count=1) for i, g in enumerate(groups)]
    return s[:m.start(2)] + ''.join(groups) + s[m.end(2):], [title(g) for g in groups]
check = '--check' in sys.argv; bad = []
for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    s = open(f, encoding='utf8').read(); n, order = fix(s)
    if order is None: continue
    if n != s:
        if check: bad.append(os.path.basename(f))
        else: open(f, 'w', encoding='utf8').write(n)
print(('UNSORTED ' + ','.join(bad)) if bad else 'picker sorted: ' + ' · '.join(order or []))
sys.exit(1 if bad else 0)
