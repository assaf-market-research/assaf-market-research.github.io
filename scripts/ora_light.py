#!/usr/bin/env python3
"""Ora light repair (09.12.2026). Replaces every dark-theme colour listed in gen/ora_palette.json with its light value.
Usage: python3 scripts/ora_light.py FILE [FILE ...]   Idempotent. Prints the files it changed.
The root fix lives in the build sources (uni/uni.css, gen/sources_census.*, gen/conclusions_digest.py, hub/extra.css);
this tool exists to repair a page or a new template that re-introduces a dark value. gate_light.py must pass afterwards."""
import json, os, sys
M = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'gen', 'ora_palette.json'), encoding='utf8'))['map']
for f in sys.argv[1:]:
    s = open(f, encoding='utf8').read(); o = s
    for dark, light in M.items(): s = s.replace(dark, light)
    if s != o: open(f, 'w', encoding='utf8').write(s); print('fixed', f)
