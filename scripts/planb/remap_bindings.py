"""Bindings point into G by section index. When sections are added, the indices after them shift.
This rewrites each G path from the old page (a git ref) to the same section in the current page, matched by section id
(sections without id are matched by their position among the unchanged ones).
Usage: python3 scripts/planb/remap_bindings.py OLD_REF   (e.g. origin/main)"""
import json, os, sys, glob, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ref = sys.argv[1]; dec = json.JSONDecoder()
def G(s): i = s.find('G={"id"') + 2; return dec.raw_decode(s[i:])[0] if i > 1 else None
def mapping(old, new):
    oi = [s.get('id') for s in old['sections']]; ni = [s.get('id') for s in new['sections']]
    new_rest = [k for k, s in enumerate(new['sections']) if s not in old['sections'] or True]
    m = {}; j = 0
    for k, s in enumerate(old['sections']):
        while j < len(new['sections']) and new['sections'][j] != s: j += 1
        assert j < len(new['sections']), f'old section {k} ({s.get("id")}) not found unchanged in the new page'
        m[k] = j; j += 1
    return m
n = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'bindings', '*.json'))):
    if os.path.basename(f).startswith('_'): continue
    b = json.load(open(f, encoding='utf8')); page = b['page']
    try: old_s = subprocess.run(['git', 'show', f'{ref}:{page}'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError: continue
    new_s = open(os.path.join(ROOT, page), encoding='utf8').read()
    go, gn = G(old_s), G(new_s)
    if not go or go == gn: continue
    m = mapping(go, gn); ch = 0
    for x in b['bindings']:
        for key in ('path', 'labels_from'):
            p = x.get(key)
            if x.get('block') == 'G' and isinstance(p, list) and len(p) > 1 and p[0] == 'sections' and m[p[1]] != p[1]:
                p[1] = m[p[1]]; ch += 1
    if ch:
        json.dump(b, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1); n += ch; print(page, ch, 'paths moved')
print(n, 'paths moved in all')
