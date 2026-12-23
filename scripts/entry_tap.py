#!/usr/bin/env python3
"""One source for the entry behaviour of every entry page (lesson L38, 22.12.2026).
Puts scripts/templates/entry_tap.html into enter.html, police/index.html and the two edition templates.
Run before the edition builders. --check only reports pages that differ."""
import os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAGES = ['gen/enter_source.html', 'police/index.html', 'scripts/templates/car_entry.html', 'scripts/templates/nadlan_entry.html']
block = '<!--entry-tap-->' + open(os.path.join(ROOT, 'scripts/templates/entry_tap.html'), encoding='utf8').read().strip() + '<!--/entry-tap-->'
RX = re.compile(r'<!--entry-tap-->.*?<!--/entry-tap-->', re.S)
bad = []
for f in PAGES:
    p = os.path.join(ROOT, f); s = open(p, encoding='utf8').read()
    if len(RX.findall(s)) != 1: sys.exit(f'entry_tap: expected one block in {f}')
    n = RX.sub(lambda m: block, s)
    if n != s:
        bad.append(f)
        if '--check' not in sys.argv: open(p, 'w', encoding='utf8').write(n)
print('entry_tap:', ('differs: ' if '--check' in sys.argv else 'updated: ') + ', '.join(bad) if bad else 'all entry pages identical to the source')
sys.exit(1 if bad and '--check' in sys.argv else 0)
