"""Replace every treemap() in the site's pages with gen/treemap_v2.js and add gen/treemap_v2.css once.
Usage: python3 scripts/patch_treemap.py [repo_root]"""
import glob, os, re, sys
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
js = open(os.path.join(R, 'gen/treemap_v2.js'), encoding='utf8').read().strip()
css = open(os.path.join(R, 'gen/treemap_v2.css'), encoding='utf8').read().strip()
OLD = re.compile(r'function treemap\(host,items,opts\)\{.*?\n MV\.arm\(host\);\}', re.S)
CSS = re.compile(r'/\* treemap v2 \*/[^\n<]*')
for f in sorted(glob.glob(os.path.join(R, '*.html'))):
    t = open(f, encoding='utf8').read()
    if 'function treemap(' not in t: continue
    t, n = OLD.subn(lambda m: js, t)
    assert n == t.count('function treemap('), f
    if CSS.search(t): t = CSS.sub(lambda m: css, t)
    else:
        i = t.find('</style>'); assert i > 0, f; t = t[:i] + css + t[i:]
    open(f, 'w', encoding='utf8').write(t); print(os.path.basename(f), n)
