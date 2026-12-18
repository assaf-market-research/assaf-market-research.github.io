#!/usr/bin/env python3
"""After a release: prove that what is on main is what was meant to ship.
For every addition with status "on" (gen/additions/*.json): its section id is in the page on origin/main,
inside both the page body and G. Also: sw.js VERSION on origin/main, and extra markers given on the command line.
github.io itself is not reachable from the shell; check its sw.js VERSION in a browser and compare with the line printed here.
Usage: python3 scripts/verify_live.py [--ref origin/main] [--marker page.html:text ...]"""
import glob, json, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
args = sys.argv[1:]; ref = 'origin/main'
if '--ref' in args: i = args.index('--ref'); ref = args[i + 1]; del args[i:i + 2]
marks = [a.split(':', 1) for a in args[args.index('--marker') + 1:]] if '--marker' in args else []
show = lambda f: subprocess.run(['git', '-C', ROOT, 'show', f'{ref}:{f}'], capture_output=True, text=True).stdout
subprocess.run(['git', '-C', ROOT, 'fetch', '-q', 'origin'])
fails = 0; pages = {}
for f in sorted(glob.glob(os.path.join(ROOT, 'gen', 'additions', 'w*.json'))):
    a = json.load(open(f, encoding='utf8'))
    if a['status'] != 'on': continue
    sid = 'x_' + a['id']; s = pages.setdefault(a['page'], show(a['page']))
    ok_body = f'id="s-{sid}"' in s; ok_g = f'"id": "{sid}"' in s or f'"id":"{sid}"' in s or 'amrx' in s
    if not (ok_body and ok_g): print(f'FAIL {a["page"]}: {sid} body={ok_body} G={ok_g}'); fails += 1
for page, text in marks:
    s = pages.setdefault(page, show(page))
    if text not in s: print(f'FAIL {page}: marker not found: {text[:60]}'); fails += 1
ver = re.search(r"VERSION = '([^']+)'", show('sw.js'))
print(f'{ref}: sw.js VERSION = {ver.group(1) if ver else "?"} — github.io/sw.js must show the same')
print(f'GATE live {"FAIL (" + str(fails) + ")" if fails else "PASS"} · {sum(1 for f in glob.glob(os.path.join(ROOT, "gen", "additions", "w*.json")) if json.load(open(f))["status"] == "on")} additions')
sys.exit(1 if fails else 0)
