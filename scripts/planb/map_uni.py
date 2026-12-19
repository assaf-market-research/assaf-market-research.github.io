"""One look for every district map (19.12.2026, Assaf: "כולם יראו זהים במראה, לא בתוכן").
The engine map (construction, retail) is the reference: teal ramp color-mix(#3CCBB6 12–92%), the rcard district card
(tinted blue box, 16px bold title, outlined round "✕ סגירה וחזרה לכל הארץ" button).
Hand-built pages keep their own card content; only colour, card frame, title and button change.
  * ramp: each page's ramp() formula -> the engine formula            (banks, cars, fashion, food, restaurants, insurance)
  * card: .box.rsel takes the rcard frame (one <style id="map-uni">)   (same six pages; payments and tourism already use rcard)
  * button text: "✕ חזרה לכל הארץ" -> "✕ סגירה וחזרה לכל הארץ"          (eight pages)
  * engine pages: gen/cn.json and gen/rt.json map sections take the engine default ramp (run with --gen)
Usage: python3 scripts/planb/map_uni.py SRC_DIR OUT_DIR      (proves that undoing the changes gives the source page back)
       python3 scripts/planb/map_uni.py --gen                 (sets the ramp in gen/cn.json, gen/rt.json and the addition file)"""
import json, os, sys, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RAMP = "color-mix(in srgb, #3CCBB6 ${Math.round(12+Math.pow(t,.85)*80)}%, var(--card3))"
OLD = {'banks.html': "color-mix(in srgb, var(--s6) ${Math.round(8+Math.pow(t,.8)*92)}%, var(--card3))",
       'cars.html': "color-mix(in srgb, var(--s6) ${Math.round(8+Math.pow(t,.8)*92)}%, var(--card3))",
       'insurance.html': "color-mix(in srgb, var(--s1) ${Math.round(8+Math.pow(t,.8)*92)}%, var(--card3))",
       'fashion.html': "color-mix(in srgb, var(--map) ${Math.round(6+Math.pow(t,.8)*94)}%, var(--card3))",
       'food.html': "color-mix(in srgb, var(--map) ${Math.round(6+Math.pow(t,.8)*94)}%, var(--card3))",
       'restaurants.html': "color-mix(in srgb, var(--map) ${Math.round(6+Math.pow(t,.8)*94)}%, var(--card3))"}
CSS = ('<style id="map-uni">/* one look for every district map card (19.12.2026) = the engine rcard */'
       '.box.rsel{background:rgba(48,108,181,.08)!important;border:1px solid rgba(48,108,181,.45)!important;border-radius:8px!important;padding:12px!important;margin:0 0 12px!important;box-shadow:none!important}'
       '.box.rsel h4{margin:0 0 6px!important;font-size:16px!important;font-weight:700!important;display:flex!important;justify-content:space-between!important;gap:8px!important;align-items:center!important;flex-wrap:nowrap!important}'
       '.box.rsel h4>span{font-size:16px!important;font-weight:700!important}'
       '.box.rsel h4 .chip{font-size:12px!important;font-weight:700!important;color:var(--ink2)!important;background:transparent!important;border:1px solid var(--bd-control)!important;border-radius:999px!important;padding:2px 10px!important;min-height:28px!important;line-height:normal!important}'
       '</style>\n')
BTN_OLD, BTN_NEW = '✕ חזרה לכל הארץ', '✕ סגירה וחזרה לכל הארץ'
PAGES = list(OLD) + ['payments.html', 'tourism.html', 'state-revenue.html', 'realestate.html']
# real estate draws the districts as tiles (a cartogram), not a geographic map: same ramp, same card frame, same button
RE_OLD = "const shade=v=>{const t=tt(v);const a=[33,66,92],b=[118,214,201];return `rgb(${a.map((x,i)=>Math.round(x+(b[i]-x)*t)).join(',')});color:${t<.55?'#201F1D':'#FFFFFF'}`};"
RE_NEW = 'const shade=v=>{const t=tt(v);return `color-mix(in srgb, #3CCBB6 ${Math.round(12+Math.pow(t,.85)*80)}%, var(--card3));color:#201F1D`};'
RE_CSS = ('<style id="map-uni">/* one look for every district map card (19.12.2026) = the engine rcard */'
          '.rc{background:rgba(48,108,181,.08)!important;border:1px solid rgba(48,108,181,.45)!important;border-radius:8px!important;padding:12px!important;margin:0 0 12px!important}'
          '.rc h5{margin:0 0 6px!important;font-size:16px!important;font-weight:700!important;display:flex!important;justify-content:space-between!important;gap:8px!important;align-items:center!important}'
          '.rc h5 .chip{font-size:12px!important;font-weight:700!important;color:var(--ink2)!important;background:transparent!important;border:1px solid var(--bd-control)!important;border-radius:999px!important;padding:2px 10px!important;min-height:28px!important;line-height:normal!important}'
          '</style>\n')
if sys.argv[1:2] == ['--gen']:
    for p in [os.path.join(ROOT, 'gen', 'cn.json'), os.path.join(ROOT, 'gen', 'rt.json')] + glob.glob(os.path.join(ROOT, 'gen', 'additions', '*map*.json')):
        raw = open(p, encoding='utf8').read(); d = json.loads(raw); n = 0
        for s in (d['sections'] if 'sections' in d else [d.get('section', {})]):
            if s.get('type') == 'map' and s.get('ramp') != '#3CCBB6': s['ramp'] = '#3CCBB6'; n += 1
        if n: open(p, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, indent=1) + ('\n' if raw.endswith('\n') else '')); print(os.path.basename(p), n, 'map ramp(s) set')
    sys.exit(0)
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for f in PAGES:
    a = open(os.path.join(src, f), encoding='utf8').read(); s = a
    assert RAMP not in a and BTN_NEW not in a, f + ': already changed'
    if f == 'realestate.html':
        assert s.count(RE_OLD) == 1 and s.count('</head>') == 1, f; s = s.replace(RE_OLD, RE_NEW).replace('</head>', RE_CSS + '</head>')
    if f in OLD:
        assert s.count(OLD[f]) == 1, f + ': ramp'; s = s.replace(OLD[f], RAMP)
        assert s.count('</head>') == 1 and 'id="map-uni"' not in s, f; s = s.replace('</head>', CSS + '</head>')
    assert s.count(BTN_OLD) == 1, f + ': button'; s = s.replace(BTN_OLD, BTN_NEW)
    back = s.replace(BTN_NEW, BTN_OLD).replace(CSS, '')
    if f in OLD: back = back.replace(RAMP, OLD[f])
    if f == 'realestate.html': back = back.replace(RE_NEW, RE_OLD).replace(RE_CSS, '')
    assert back == a, f + ': undoing the changes does not give the source back'
    open(os.path.join(out, f), 'w', encoding='utf8').write(s); print(f, 'ok', len(a), '→', len(s))
