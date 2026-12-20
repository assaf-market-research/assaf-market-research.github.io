#!/usr/bin/env python3
"""Regression test for colour by meaning (Ora wave 2, 20.12.2026; lesson L26).
Old behaviour: every +% was green and every −% red, so a rise in road deaths showed green and a price rise showed green.
Builds a test page from a real built page's colouring scripts (num-colors + the Ora site layer) and checks, in Chromium:
  rise in a worse-when-up metric (הרוגים, נטישה) -> red; fall -> green
  rise in a neutral metric (מחירים, הוצאה, תקציב) -> ink
  rise in a better-when-up or unknown metric -> green (unchanged)
  data-pol on a table overrides the words.
Also fails if any page lacks the layer, or if a page still carries the old single thin stacked trend (lesson L27).
Usage: python3 scripts/test_polarity.py [site_dir]"""
import asyncio, glob, os, re, sys, tempfile
from playwright.async_api import async_playwright
site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OLD_TREND = "tl.setAttribute('stroke','#201F1D');tl.setAttribute('stroke-dasharray','6 5');tl.setAttribute('stroke-width','1.3')"
bad = []
pages = [f for f in glob.glob(os.path.join(site, '*.html')) if os.path.basename(f) not in ('index.html', 'enter.html') and not os.path.basename(f).startswith('_')]
for f in pages:
    s = open(f, encoding='utf8').read()
    if 'id="ora-site-js"' not in s or 'data-op' not in s: bad.append('no colour-by-meaning layer: ' + os.path.basename(f))
    if OLD_TREND in s: bad.append('old stacked trend line (L27): ' + os.path.basename(f))
src = open(os.path.join(site, 'energy.html'), encoding='utf8').read()
def take(rx):
    m = re.search(rx, src, re.S)
    if not m: print('FAIL colour by meaning: energy.html lacks', rx[:30]); sys.exit(1)
    return m.group(0)
scripts = take(r'<style id="num-colors">.*?</style>') + take(r'<script id="num-colors-js">.*?</script>') + take(r'<style id="ora-site-css">.*?</style>') + take(r'<script id="ora-site-js">.*?</script>')
def table(title, head, rows, pol=''):
    tr = ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows)
    return f'<section><h3>{title}</h3><table{pol}><thead><tr><th>מדד</th><th>{head}</th></tr></thead><tbody>{tr}</tbody></table></section>'
body = (table('נפגעים בתאונות', 'שינוי', [('הרוגים', '+12.0%'), ('פצועים קשה', '−4.0%')], ) +
        table('מדדים', 'שינוי', [('נטישה (%)', '+0.4%'), ('מדד כללי', '+3.1%'), ('הוצאה לאומית', '−2.0%'), ('הכנסות', '+5.0%'), ('לא ידוע', '+1.0%'), ('לא ידוע ירידה', '−1.0%')]) +
        table('תקציב', 'שינוי', [('תוכנית א', '+6.0%')]) +
        table('הכנסות', 'שינוי', [('סה"כ', '+9.0%')], ' data-pol="down"'))
page = '<!doctype html><html dir="rtl"><body><main>' + body + '</main>' + scripts + '</body></html>'
RED, GREEN, INK = 'rgb(196, 64, 36)', 'rgb(35, 128, 58)', 'rgb(17, 17, 16)'
want = {'הרוגים': RED, 'פצועים קשה': GREEN, 'נטישה (%)': RED, 'מדד כללי': INK, 'הוצאה לאומית': INK, 'הכנסות': GREEN,
        'לא ידוע': GREEN, 'לא ידוע ירידה': RED, 'תוכנית א': INK, 'סה"כ': RED}
async def main():
    d = tempfile.mkdtemp(); p = os.path.join(d, 't.html'); open(p, 'w', encoding='utf8').write(page)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); pg = await b.new_page(); await pg.goto('file://' + p); await pg.wait_for_timeout(1500)
        got = await pg.evaluate("()=>[...document.querySelectorAll('tbody tr')].map(r=>[r.children[0].textContent,getComputedStyle(r.children[1]).color])")
        await b.close()
    for k, c in got:
        if want.get(k) != c: bad.append(f'{k}: {c}, expected {want.get(k)}')
asyncio.run(main())
if bad: print('FAIL colour by meaning:', '; '.join(bad[:8])); sys.exit(1)
print(f'PASS colour by meaning · {len(want)} cases · {len(pages)} pages carry the layer and the new stacked trend')
