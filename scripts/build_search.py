"""Build amr-ask.js (engine + index + question bar + deep-link resolver) and load it on every page.
Usage: python3 scripts/build_search.py SITE_DIR INDEX.json      (idempotent; enter.html is left alone)"""
import sys, os, re, json
site, idx_path = sys.argv[1], sys.argv[2]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'search')
rd = lambda n: open(os.path.join(here, n), encoding='utf8').read()
idx = json.load(open(idx_path, encoding='utf8'))
pages = [i['t'] for i in idx if i['k'] == 'p']
import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sync_lexicon.py')], check=True)
js = (rd('amr-ask.tpl.js').replace('__ENGINE__', rd('amr-search.js'))
      .replace('__PAGES__', json.dumps(pages, ensure_ascii=False)))
open(os.path.join(site, 'amr-index.json'), 'w', encoding='utf8').write(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
open(os.path.join(site, 'amr-ask.js'), 'w', encoding='utf8').write(js)
print('amr-ask.js', len(js.encode()) // 1024, 'KB,', len(idx), 'items from', pages)
TAG = '<script src="amr-ask.js" defer></script><!--amr-ask-->'
n = 0
for name in sorted(os.listdir(site)):
    if not name.endswith('.html') or name == 'enter.html': continue
    p = os.path.join(site, name); s = open(p, encoding='utf8').read()
    s = re.sub(r'<!--amr-(search|golink)-start-->.*?<!--amr-\1-end-->\n?', '', s, flags=re.S)
    s = s.replace(TAG, '')
    i = s.rfind('</body>'); s = s[:i] + TAG + s[i:]
    open(p, 'w', encoding='utf8').write(s); n += 1
print(n, 'pages load amr-ask.js')
sw = os.path.join(site, 'sw.js'); s = open(sw, encoding='utf8').read()
if "'amr-index.json'" not in s:
    s2 = re.sub(r"(CORE\s*=\s*\[)", r"\1'amr-ask.js','amr-index.json',", s.replace("'amr-ask.js',", ''), count=1)
    if s2 != s: open(sw, 'w', encoding='utf8').write(s2); print('sw.js: amr-ask.js added to CORE')
    else: print('sw.js: CORE list not found, not changed')
