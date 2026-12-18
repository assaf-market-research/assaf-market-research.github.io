#!/usr/bin/env python3
"""Gate: what summary rows SAY, not only that they exist (lesson L18, 18.12.2026).
Renders each page in Chromium (all tabs) and fails on a total row that
  - reads a year range backwards ("2025→2015"),
  - shows −100% (a change computed from the wrong end, or from a zero),
  - shows NaN, undefined, Infinity or null.
With --shots DIR it also saves a 1280px screenshot of every added section (id s-x_*), to be looked at before a release.
Usage: python3 scripts/gate_totals.py SITE_DIR [page.html ...] [--shots DIR]"""
import glob, os, re, sys
from playwright.sync_api import sync_playwright
args = sys.argv[1:]; shots = None
if '--shots' in args: i = args.index('--shots'); shots = args[i + 1]; del args[i:i + 2]
site = os.path.abspath(args[0]); pages = args[1:] or sorted(os.path.basename(p) for p in glob.glob(os.path.join(site, '*.html')))
pages = [p for p in pages if p not in ('index.html', 'enter.html') and not p.startswith('_')]
JS = r"""() => { const out=[];
 document.querySelectorAll('tfoot tr, tr.tot, tr.amr-tot, .row.tot, .ft').forEach(tr => {
   const t=(tr.innerText||'').replace(/\s+/g,' ').trim(); if(!t) return;
   const sec=(tr.closest('section')||{}).id||'';
   const m=t.match(/((?:19|20)\d\d)\s*→\s*((?:19|20)\d\d)/); if(m && +m[1]>+m[2]) out.push([sec,'years backwards',t.slice(0,90)]);
   if(/[−-]100(\.0)?%/.test(t)) out.push([sec,'−100%',t.slice(0,90)]);
   if(/\b(NaN|undefined|Infinity|null)\b/.test(t)) out.push([sec,'bad value',t.slice(0,90)]);
 }); return out; }"""
fails = 0
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 900})
    pg.add_init_script("window.name='amr-terms-v2';try{sessionStorage.setItem('amr-terms','v2')}catch(e){}")
    pg.route(re.compile(r'^https?://(?!fonts\.)'), lambda r: r.abort())  # offline: no analytics, no CDN
    for f in pages:
        pg.goto('file://' + os.path.join(site, f)); pg.wait_for_timeout(900)
        found = pg.evaluate(JS)
        for t in pg.query_selector_all('[role=tab]')[1:]:  # other tabs render their tables on open
            try: t.click(); pg.wait_for_timeout(400); found += pg.evaluate(JS)
            except Exception: pass
        for sec, why, txt in {tuple(x) for x in found}:
            print(f'FAIL {f}#{sec}: {why} · {txt}'); fails += 1
        if shots:
            os.makedirs(shots, exist_ok=True)
            for el in pg.query_selector_all('section[id^="s-x_"]'):
                if not el.is_visible():  # in a closed tab: open the tab that holds it first (trial run 18.12.2026 timed out here)
                    pid = el.evaluate("e => (e.closest('.panel,[role=tabpanel]')||{}).id || ''")
                    tab = pg.query_selector(f'[role=tab][aria-controls="{pid}"]') if pid else None
                    if tab: tab.click(); pg.wait_for_timeout(500)
                if not el.is_visible(): print(f'NOTE {f}#{el.get_attribute("id")}: hidden, no screenshot'); continue
                el.scroll_into_view_if_needed(); pg.wait_for_timeout(2500)
                el.screenshot(path=os.path.join(shots, f[:-5] + '__' + el.get_attribute('id') + '.png'))
    b.close()
print(f'GATE totals {"FAIL (" + str(fails) + ")" if fails else "PASS"} · {len(pages)} pages')
sys.exit(1 if fails else 0)
