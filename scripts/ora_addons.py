#!/usr/bin/env python3
"""Additions only (09.12.2026). Adds ONE new block before </body> of every page, between <!--ora-add--> markers.
It changes no existing rule, element, colour, layer or script; it only adds:
 1. After the web fonts finish loading, the treemaps re-measure once (nudges their width by 1px and back), so the
    page's own fit code runs again with the real fonts.
 2. When the sticky .top bar changes height (fonts, wrapping), the page gets one 'resize' event, so its own scroll
    offset (--topH) is recalculated and section links land below the bar.
Idempotent: a second run replaces only its own block.
No dollar rate or date in the bar (removed 21.12.2026 at Assaf's request, L34): a rate in the chrome goes stale.
Usage: python3 ora_addons.py [site_dir]"""
import re, sys, glob, os
SITE = sys.argv[1] if len(sys.argv) > 1 else '.'
SKIP = {'enter.html', 'enter-mobile.html'}
BLOCK = ('<!--ora-add--><style id="ora-add">'
         '</style><script id="ora-add-js">(()=>{'
         "const refit=()=>document.querySelectorAll('#tree,.tm').forEach(h=>{if(h.id!=='tree'&&!h.querySelector(':scope>.c'))return;"
         "h.style.width='calc(100% - 1px)';requestAnimationFrame(()=>{h.style.width=''})});"
         "if(document.fonts&&document.fonts.ready)document.fonts.ready.then(()=>setTimeout(refit,50));"
         "const tp=document.querySelector('.top');if(tp&&window.ResizeObserver){let th=tp.offsetHeight,tt=0;"
         "new ResizeObserver(()=>{if(tp.offsetHeight!==th){th=tp.offsetHeight;clearTimeout(tt);"
         "tt=setTimeout(()=>dispatchEvent(new Event('resize')),30)}}).observe(tp)}"
         '})();</script><!--/ora-add-->')
n = 0
for f in sorted(glob.glob(os.path.join(SITE, '*.html'))):
    b = os.path.basename(f)
    if b in SKIP or b.startswith('_'):
        continue
    s = open(f, encoding='utf8').read()
    s = re.sub(r'<!--ora-add-->.*?<!--/ora-add-->', '', s, flags=re.S)
    i = s.rfind('</body>')
    if i < 0:
        continue
    open(f, 'w', encoding='utf8').write(s[:i] + BLOCK + s[i:])
    n += 1
print('ora additions on', n, 'pages')
