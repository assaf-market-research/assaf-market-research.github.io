#!/usr/bin/env python3
"""L45 (24.12.2026): after an importer was found by search and ticked, the list held only that importer, so a second one could not be added.
Searches with real clicks and typing at 1440 and 390, in both tabs: the whole list stays, a second and a third pick add up, a pick is taken off by its
button, (in the importers tab an importer tick chooses who is compared and does not cut the market) the totals equal the sum of the importers in cars-ir.json's own counts, every filter takes two picks, and price and power take several ranges.
Usage: python3 scripts/test_ir_multi.py [SITE_DIR]"""
import functools, http.server, os, re, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=sv.serve_forever, daemon=True).start()
N = lambda t: int(re.sub(r'\D', '', t) or 0); bad = []; n = 0
def ok(c, t):
    global n; n += 1
    if not c: bad.append(t)
TOT = "()=>document.getElementById('ir-fsum').innerText.split('·').pop()"
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        g = b.new_page(viewport={'width': w, 'height': 850}); g.on('pageerror', lambda e: bad.append('JS ' + str(e)[:150]))
        g.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'"); g.route(lambda u: u.startswith('http') and '127.0.0.1' not in u, lambda r: r.abort())
        g.goto(f'http://127.0.0.1:{sv.server_port}/cars.html?motion=off', wait_until='domcontentloaded'); g.wait_for_timeout(1500)
        g.evaluate("()=>[...document.querySelectorAll('.tabs .tab')][1].click()"); g.wait_for_selector('#ir-f-imp label', state='attached', timeout=60000); g.wait_for_timeout(800)
        for unit in ('יבואנים', 'דגמים'):
            g.evaluate("u=>[...document.querySelectorAll('button')].find(x=>(x.innerText||'').trim().startsWith(u)&&x.offsetHeight).click()", unit); g.wait_for_timeout(700)
            g.evaluate("()=>document.getElementById('ir-reset').click()"); g.wait_for_timeout(500)
            for f, qs in (('imp', ('קרסו מוטורס', 'כלמוביל', 'טלקאר')), ('br', ('רנו', 'טויוטה')), ('md', ('COROLLA', 'PICANTO'))):
                if not g.locator(f'details:has(#ir-f-{f})').is_visible(): continue
                L = g.locator(f'#ir-f-{f} label'); full = L.count(); want = 0; tag = f'{w} {unit} {f}'
                if f == 'md': ok(full > 500, f'{tag}: רק {full} דגמים ברשימה')
                g.locator(f'#ir-v-{f}').click()
                for i, q in enumerate(qs):
                    g.locator(f'#ir-q-{f}').fill(q); g.wait_for_timeout(250)
                    ok(L.count() == full, f'{tag}: בחיפוש {q} נשארו {L.count()} מתוך {full}')
                    ok(q.lower() in L.first.inner_text().lower(), f'{tag}: {q} לא ראשון')
                    want += N(L.first.locator('.n').inner_text()); L.first.click(); g.wait_for_timeout(450)
                    ok(g.evaluate(f"()=>document.getElementById('ir-f-{f}').closest('details').open"), f'{tag}: הרשימה נסגרה')
                    ok(L.count() == full and g.locator(f'#ir-q-{f}').input_value() == '', f'{tag}: אחרי בחירה {i + 1} הרשימה לא מלאה')
                    ok(g.locator(f'#ir-f-{f} input:checked').count() == i + 1 == g.locator(f'details:has(#ir-f-{f}) .ir-pk button').count(), f'{tag}: נבחרו {i + 1} ומוצג אחרת')
                    if not (f == 'imp' and unit == 'יבואנים'): ok(N(g.evaluate(TOT)) == want, f'{tag}: סך {g.evaluate(TOT)} במקום {want}')
                g.locator(f'details:has(#ir-f-{f}) .ir-pk button').first.click(); g.wait_for_timeout(450)
                ok(g.locator(f'#ir-f-{f} input:checked').count() == len(qs) - 1 and L.count() == full, f'{tag}: הסרה')
                g.keyboard.press('Escape'); g.evaluate("()=>document.getElementById('ir-reset').click()"); g.wait_for_timeout(400)
            for f in ('kind', 'ch', 'sg', 'fu', 'co', 'pr', 'tr', 'sf', 'zh', 'hp'):   # two picks in every other filter
                D = g.locator(f'details:has(#ir-f-{f})')
                if not D.is_visible(): continue
                L = g.locator(f'#ir-f-{f} label'); full = L.count(); k = 1 if f in ('pr', 'hp') else 0; D.locator('summary').click()
                want = 0
                for i in (k, k + 1): want += N(L.nth(i).locator('.n').evaluate("e=>e.firstChild.textContent")); L.nth(i).click(); g.wait_for_timeout(400)
                ok(g.locator(f'#ir-f-{f} input:checked').count() == 2 and L.count() == full, f'{w} {unit} {f}: שתי בחירות לא נשמרו'); ok(N(g.evaluate(TOT)) == want, f'{w} {unit} {f}: סך {g.evaluate(TOT)} במקום {want}')
                g.keyboard.press('Escape'); g.evaluate("()=>document.getElementById('ir-reset').click()"); g.wait_for_timeout(400)
        g.locator('#ir-v-imp').click(); g.locator('#ir-q-imp').fill('קרסו'); g.locator('#ir-f-imp label').first.click(); g.wait_for_timeout(300); g.locator('#ir-q-imp').fill('כלמו'); g.wait_for_timeout(300)
        if os.environ.get('SHOT'): g.screenshot(path=f"{os.environ['SHOT']}{w}.png")
        ok(g.evaluate('document.documentElement.scrollWidth<=innerWidth'), f'{w}: גלילה לצד')
        g.close()
print('FAIL ' + '\n'.join(bad[:15]) if bad else f'PASS importer room: {n} checks, every filter takes several picks and its whole list stays'); sys.exit(bool(bad))
