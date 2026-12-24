#!/usr/bin/env python3
"""The home page is the entry of the site (Assaf, 23.12.2026): the approval of the terms sits at the bottom of index.html
(scripts/templates/home.html). Every market page without an approval sends there. There is no enter.html any more (Assaf, 24.12.2026):
404.html takes an old link to it straight to the home page. The old page itself is kept only as gen/enter_source.html.
python3 scripts/home_gate.py [SITE_DIR]   Idempotent. Run before share_tags.py."""
import glob, os, re, sys
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
n = 0
for f in glob.glob(os.path.join(ROOT, '*.html')) + [os.path.join(ROOT, 'gen', 'home', 'source.html')]:
    if os.path.basename(f) in ('404.html', 'index.html') or os.path.basename(f).startswith('_'): continue
    s = open(f, encoding='utf8').read()
    t = s.replace("location.replace('enter.html?to='", "location.replace('index.html?to='").replace('content="0;url=enter.html"', 'content="0;url=index.html"')
    if t != s: open(f, 'w', encoding='utf8').write(t); n += 1
src = open(os.path.join(ROOT, 'gen', 'enter_source.html'), encoding='utf8').read()
icons = ''.join(re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', src)); d = re.search(r'<meta name="description" content="[^"]*">', src).group(0)
q = os.path.join(ROOT, 'enter.html')
if os.path.exists(q): os.remove(q); n += 1
p = os.path.join(ROOT, '404.html')   # the server shows it for any address that does not exist, at any depth: addresses in it start with /
new = ('<!DOCTYPE html>\n<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">' + icons.replace('href="', 'href="/') + d
       + "<title>Assaf Market Research</title><script>if(/^\\/enter(\\.html)?$/.test(location.pathname))location.replace('/index.html'+location.search+location.hash)</script></head>"
       '<body style="margin:0;background:#F4F2EC;color:#0C1A33;font:18px/1.6 \'IBM Plex Sans Hebrew\',Arial,sans-serif;display:grid;place-content:center;min-height:100vh;text-align:center;padding:0 20px;box-sizing:border-box">'
       '<img src="/logo-horizontal-lg.png" alt="Assaf Market Research" style="width:min(340px,80vw);margin:0 auto 18px"><p style="margin:0 0 18px">הדף הזה לא נמצא.</p>'
       '<p style="margin:0"><a href="/index.html" style="display:inline-block;background:#14224F;color:#fff;text-decoration:none;padding:11px 26px;border-radius:6px">לדף הבית</a></p>'
       + re.search(r'<script data-goatcounter[^>]*></script>', src).group(0) + '</body></html>')
old = open(p, encoding='utf8').read() if os.path.exists(p) else ''
if re.sub(r'<!--share-->.*?<!--/share-->', '', old, flags=re.S) != new: open(p, 'w', encoding='utf8').write(new); n += 1
print('home gate:', n, 'files changed')
