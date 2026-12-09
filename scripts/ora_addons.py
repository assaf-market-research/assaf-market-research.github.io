#!/usr/bin/env python3
"""Additions only (09.12.2026). Adds ONE new block before </body> of every page, between <!--ora-add--> markers.
It changes no existing rule, element, colour, layer or script; it only adds:
 1. The latest Bank of Israel representative dollar rate and its date, as a small link at the end of the existing
    home bar (.hb). Hidden on narrow screens and inside the older pages' contact row under 1300px, so the sticky bar
    keeps its height.
 2. After the web fonts finish loading, the treemaps re-measure once (nudges their width by 1px and back), so the
    page's own fit code runs again with the real fonts.
 3. When the sticky .top bar changes height (fonts, wrapping), the page gets one 'resize' event, so its own scroll
    offset (--topH) is recalculated and section links land below the bar.
Idempotent: a second run replaces only its own block. Pages without a .hb get items 2 and 3 only.
Usage: python3 ora_addons.py [site_dir]      Update FX_RATE and FX_DATE from
https://www.boi.org.il/roles/markets/exchangerates/usdollar/ before each release."""
import re, sys, glob, os
SITE = sys.argv[1] if len(sys.argv) > 1 else '.'
FX_RATE, FX_DATE = '3.2690', '08.12.2026'
SKIP = {'enter.html', 'enter-mobile.html'}
BLOCK = ('<!--ora-add--><style id="ora-add">'
         '.hb .hb-fx{font-family:"IBM Plex Mono","Heebo",ui-monospace,monospace;font-size:11.5px;color:var(--mut,#6B6860)!important;'
         'white-space:nowrap;margin-inline-start:auto;text-decoration:none}'
         '.hb .hb-fx:hover{text-decoration:underline}'
         '@media(max-width:700px){.hb .hb-fx{display:none}}'
         '@media(max-width:1300px){.hb-in .hb-fx{display:none}}'
         '</style><script id="ora-add-js">(()=>{'
         "const hb=document.querySelector('.hb');"
         "if(hb&&!hb.querySelector('.hb-fx')){const a=document.createElement('a');a.className='hb-fx';"
         "a.href='https://www.boi.org.il/roles/markets/exchangerates/usdollar/';a.target='_blank';a.rel='noopener';"
         "a.title='שער יציג של בנק ישראל';a.textContent='דולר יציג " + FX_RATE + " · " + FX_DATE + "';"
         "const br=hb.querySelector('.hb-brand');if(br)br.after(a);else hb.appendChild(a)}"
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
