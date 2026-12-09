#!/usr/bin/env python3
"""Ora light repair (09.12.2026). Replaces every dark-theme colour listed in gen/ora_palette.json with its light value.
Usage: python3 scripts/ora_light.py FILE [FILE ...]   Idempotent. Prints the files it changed.
The root fix lives in the build sources (uni/uni.css, gen/sources_census.*, gen/conclusions_digest.py, hub/extra.css);
this tool exists to repair a page or a new template that re-introduces a dark value. gate_light.py must pass afterwards."""
import json, os, sys
def _palette():
    here = os.path.dirname(os.path.abspath(__file__))
    for c in (os.path.join(here, '..', 'gen', 'ora_palette.json'), os.path.join(here, 'ora_palette.json')):
        if os.path.exists(c): return json.load(open(c, encoding='utf8'))['map']
    sys.exit('ora_palette.json not found (repo gen/ or next to this script)')
M = _palette()
for f in sys.argv[1:]:
    s = open(f, encoding='utf8').read(); o = s
    for dark, light in M.items(): s = s.replace(dark, light)
    if s != o: open(f, 'w', encoding='utf8').write(s); print('fixed', f)
