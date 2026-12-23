#!/usr/bin/env python3
"""The home page is the entry of the site (Assaf, 23.12.2026): the approval of the terms sits at the bottom of index.html
(scripts/templates/home.html). Every market page without an approval sends there, and enter.html only forwards old links.
python3 scripts/home_gate.py [SITE_DIR]   Idempotent. Run before share_tags.py."""
import glob, os, re, sys
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
n = 0
for f in glob.glob(os.path.join(ROOT, '*.html')) + [os.path.join(ROOT, 'gen', 'home', 'source.html')]:
    if os.path.basename(f) in ('enter.html', 'index.html') or os.path.basename(f).startswith('_'): continue
    s = open(f, encoding='utf8').read()
    t = s.replace("location.replace('enter.html?to='", "location.replace('index.html?to='").replace('content="0;url=enter.html"', 'content="0;url=index.html"')
    if t != s: open(f, 'w', encoding='utf8').write(t); n += 1
src = open(os.path.join(ROOT, 'gen', 'enter_source.html'), encoding='utf8').read()
icons = ''.join(re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', src)); d = re.search(r'<meta name="description" content="[^"]*">', src).group(0)
p = os.path.join(ROOT, 'enter.html')
new = ('<!DOCTYPE html>\n<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + icons + d
       + '<title>Assaf Market Research</title><script>location.replace(\'index.html\'+location.search+location.hash)</script><noscript><meta http-equiv="refresh" content="0;url=index.html"></noscript></head>'
       '<body style="background:#F4F2EC;color:#0C1A33;font:16px Arial,sans-serif;padding:40px"><a href="index.html" style="color:#1D4A9E">לדף הבית של Assaf Market Research</a>'
       + re.search(r'<script data-goatcounter[^>]*></script>', src).group(0) + '</body></html>')
old = open(p, encoding='utf8').read() if os.path.exists(p) else ''
if re.sub(r'<!--share-->.*?<!--/share-->', '', old, flags=re.S) != new: open(p, 'w', encoding='utf8').write(new); n += 1
print('home gate:', n, 'files changed')
