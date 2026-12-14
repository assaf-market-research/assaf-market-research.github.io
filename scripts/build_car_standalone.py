#!/usr/bin/env python3
"""Build the standalone car dashboard (car/index.html) from cars.html.

cars.html stays the only copy that is edited by hand. This script derives the
standalone page on every release, so the two never drift apart:
- the terms gate redirect is replaced by an in-page terms dialog (same consent key);
- the market picker is hidden; links to other dashboards point to the full site;
- no manifest and no service worker, so the page works as a claude.ai artifact too.
Usage: python3 scripts/build_car_standalone.py [repo_root]
"""
import os, re, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://assaf-market-research.github.io/'

src = open(os.path.join(ROOT, 'cars.html'), encoding='utf8').read()
enter = open(os.path.join(ROOT, 'enter.html'), encoding='utf8').read()

i = enter.find('<ol>', enter.find('id="terms"'))
j = enter.find('</ol>', i) + len('</ol>')
assert i > 0 and j > i, 'terms list not found in enter.html'
TERMS = enter[i:j]

s = src
n = 0

# 1. terms gate: no redirect to enter.html; the dialog below handles consent
gate = re.search(r"<script>/\* terms gate v2.*?</script><noscript>.*?</noscript>", s, re.S)
assert gate, 'terms gate not found'
s = s[:gate.start()] + "<script>/* car standalone: consent handled by the in-page dialog */</script>" + s[gate.end():]

# 2. no app install and no service worker in the standalone page
s, k = re.subn(r'<link rel="manifest" href="manifest.webmanifest">', '', s); n += k
s, k = re.subn(r"<script>if\('serviceWorker' in navigator\)\{.*?</script>", '', s, count=1, flags=re.S); n += k
assert k == 1, 'service worker script not found'

# 3. the client sees the car market only: no market picker, no link to any other page of the site
i = s.find('<nav class="sector sbd"'); j = s.find('</nav>', i) + len('</nav>')
assert i > 0 and j > i, 'market picker not found'
s = s[:i] + s[j:]
def unwrap(m):
    return '<span class="' + (m.group(1) or '') + '">' + m.group(3) + '</span>'
s, k = re.subn(r'<a(?: class="([^"]*)")? href="((?:index|[a-z0-9-]+)\.html(?:#[^"]*)?)"[^>]*>(.*?)</a>',
               lambda m: unwrap(m) if m.group(2) != 'cars.html' else m.group(0), s, flags=re.S)
s = s.replace(",[/^\\d+ הדשבורדים|^דשבורד /,'index.html']", '')
s = re.sub(r'<span class="hb-home">.*?<span>דף הבית</span></span>(<span class="hb-sep"[^>]*>[^<]*</span>)?', '', s, count=1, flags=re.S)  # no home link
s = re.sub(r'nav\.sector\.sbd a\[href="[^"]+"\] i\{[^}]*\}', '', s)  # picker swatch colours, picker is gone
for asset in ('favicon-32.png', 'apple-touch-icon.png', 'icon-192.png'):
    s = s.replace(f'href="{asset}"', f'href="{SITE}{asset}"')

# 4. hide the market picker; add the terms dialog
CSS = ('<style id="car-sa">.hb-home{pointer-events:none}'
       '#ctg{position:fixed;inset:0;z-index:9999;background:rgba(20,20,20,.55);display:flex;align-items:center;justify-content:center;padding:16px;font-family:"IBM Plex Sans Hebrew",Heebo,Arial,sans-serif}'
       '#ctg[hidden]{display:none}#ctg .bx{background:#F7F5F0;color:#141414;max-width:720px;width:100%;max-height:92vh;overflow:auto;border-radius:16px;padding:24px 26px;box-shadow:0 20px 60px rgba(0,0,0,.3);text-align:right}'
       '#ctg h2{margin:0 0 6px;font-size:22px;font-weight:600}#ctg .lg{font-size:14px;line-height:1.65;color:#3A3630;margin:0 0 10px}'
       '#ctg ol{margin:0;padding-inline-start:22px;font-size:13px;line-height:1.6;color:#3A3630}#ctg li{margin-bottom:8px}#ctg li b{color:#141414}'
       '#ctg details{margin:6px 0 12px}#ctg summary{cursor:pointer;font-weight:600;font-size:14px}'
       '#ctg label{display:flex;gap:10px;align-items:flex-start;background:#E3DFD6;border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.5;cursor:pointer}'
       '#ctg input{width:20px;height:20px;margin:1px 0 0;flex:none;accent-color:#141414}'
       '#ctg button{margin-top:12px;width:100%;height:52px;border:0;border-radius:12px;font:inherit;font-size:18px;font-weight:600;background:#141414;color:#fff;cursor:pointer}'
       '#ctg button:disabled{background:#B5B0A6;cursor:not-allowed}#ctg .ft{margin-top:10px;font-size:12px;color:#6B675F;text-align:center}</style>')
s = s.replace('</head>', CSS + '</head>', 1)
DLG = ('<div id="ctg" role="dialog" aria-modal="true" aria-labelledby="ctg-h" hidden><div class="bx">'
       '<h2 id="ctg-h">שוק הרכב בישראל · Assaf Market Research</h2>'
       '<p class="lg"><b>הבהרה משפטית.</b> האתר מציג מידע כללי בלבד ואינו נותן ייעוץ השקעות, שיווק השקעות, ייעוץ פיננסי, משפטי או מס, ואינו ממליץ לקנות, למכור או להחזיק נכס כלשהו. כל החלטה שתתקבל בעקבות עיון בנתונים היא על אחריות המשתמש בלבד.</p>'
       f'<details><summary>תנאי שימוש</summary>{TERMS}</details>'
       '<label><input type="checkbox" id="ctg-ok"><span>קראתי את ההבהרה המשפטית ואת תנאי השימוש, ואני מאשר/ת אותם.</span></label>'
       '<button type="button" id="ctg-go" disabled>כניסה לדשבורד</button>'
       '<div class="ft">Assaf Market Research · שוק הרכב בישראל</div>'
       '</div></div>'
       '<script>(function(){var d=document.getElementById("ctg"),ok=false;try{ok=sessionStorage.getItem("amr-terms")==="v2"}catch(e){}'
       'if(!ok)ok=(window.name||"").indexOf("amr-terms-v2")>-1;if(ok)return;d.hidden=false;document.documentElement.style.overflow="hidden";'
       'var c=document.getElementById("ctg-ok"),g=document.getElementById("ctg-go");c.addEventListener("change",function(){g.disabled=!c.checked});'
       'g.addEventListener("click",function(){if(!c.checked)return;try{sessionStorage.setItem("amr-terms","v2")}catch(e){}'
       'if((window.name||"").indexOf("amr-terms-v2")<0)window.name=(window.name?window.name+" ":"")+"amr-terms-v2";'
       'd.hidden=true;document.documentElement.style.overflow="";});})()</script>')
s = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + DLG, s, count=1)


assert 'enter.html?next' not in s and 'manifest.webmanifest' not in s
left = sorted(set(re.findall(r'href="((?:https://assaf-market-research\.github\.io/)?[a-z0-9-]+\.html[^"]*)"', s)))
assert not left, f'links to other pages remain: {left}'
assert "'index.html'" not in s, 'script-built link to the index remains'
os.makedirs(os.path.join(ROOT, 'car'), exist_ok=True)
open(os.path.join(ROOT, 'car', 'index.html'), 'w', encoding='utf8').write(s)
print(f'car/index.html built from cars.html · {len(s):,} bytes')
