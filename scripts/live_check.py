#!/usr/bin/env python3
"""The public site serves exactly the files of this commit (html, js, css, webmanifest, png). Exit 1 on any difference.
python3 scripts/live_check.py [base url]. Waits up to 4 minutes, because the CDN keeps an old copy for a while."""
import hashlib, os, subprocess, sys, time, urllib.parse, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://assaf-market-research.github.io').rstrip('/') + '/'
EXT = ('.html', '.js', '.css', '.webmanifest', '.png', '.json')
files = subprocess.run(['git', '-C', ROOT, 'ls-files', '-z'], capture_output=True, text=True, check=True).stdout.split('\0')
files = [f for f in files if f.endswith(EXT) and not f.startswith(('gen/', 'scripts/', '.', '_')) and f != '404.html']
assert len(files) > 30, 'too few files to be the site'
md5 = lambda b: hashlib.md5(b).hexdigest()


def bad(f):
    try:
        u = BASE + urllib.parse.quote(f) + '?check=' + str(int(time.time()))
        with urllib.request.urlopen(urllib.request.Request(u, headers={'Cache-Control': 'no-cache'}), timeout=30) as r: b = r.read()
        return None if md5(b) == md5(open(os.path.join(ROOT, f), 'rb').read()) else 'שונה מהגרסה בריפו'
    except Exception as e: return str(e)


left = {f: 1 for f in files}
for k in range(9):
    left = {f: w for f in left for w in [bad(f)] if w}
    if not left: break
    time.sleep(30)
for f, w in left.items(): print('FAIL', f, w)
print(f'live files identical to main: {len(files) - len(left)}/{len(files)}')
sys.exit(1 if left else 0)
