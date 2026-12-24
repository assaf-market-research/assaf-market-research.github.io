#!/usr/bin/env python3
"""24.12.2026: Taxing Wages averages in oecd.html left Colombia out (36.0, 9.9, 17.1). OECD counts it at 0%, because its pension and
health contributions are non-tax compulsory payments, and publishes 35.1% (wedge) and 9.6% (employee contributions, % of gross wage).
The employer share as % of gross wage has no published average in the report, so it stays our simple mean, now over 38 countries.
    python3 scripts/patches/oecd_wedge_2026_12_24.py [ROOT]     exact strings, safe to run again"""
import re, sys, os
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
P = {'tw': (35.1, 0), 'ssc_ee': (9.6, 0), 'ssc_er': (16.6, 1)}
T = [('מול 36.0%. מקום 32 מתוך 37', 'מול 35.1%. מקום 32 מתוך 38'),
     ('(6.3% מהשכר מול 17.1%)', '(6.3% מהשכר מול 16.6%)'),
     ('ביטוח לאומי של המעסיק וטריז המס על עבודה (32 מתוך 37)', 'ביטוח לאומי של המעסיק וטריז המס על עבודה (32 מתוך 38)'),
     ('ממוצע 17.1%</span></span><b class="xr dn">מקום 32/37</b>', 'ממוצע 16.6%</span></span><b class="xr dn">מקום 32/38</b>'),
     ('מול 9.9% בממוצע המדינות. בישראל זה כולל', 'מול 9.6% בממוצע OECD. בישראל זה כולל'),
     ('6.3% מול 17.1% בממוצע: המעסיק', '6.3% מול 16.6% בממוצע: המעסיק'),
     ('26.1% מול 36% בממוצע המדינות.', '26.1% מול 35.1% בממוצע OECD, מקום 32 מתוך 38.'),
     ('מול 9.9% ו-17.1% בממוצע המדינות. טריז המס על עבודה 26.1% מול 36%.', 'מול 9.6% ו-16.6% בממוצע המדינות. טריז המס על עבודה 26.1% מול 35.1%.'),
     ('השיעור העליון של לטביה (0%), ונתוני הביטוח הלאומי וטריז המס של קולומביה (0%). ממוצעי המס והביטוח הלאומי בכרטיסים האלה הם ממוצע פשוט שלנו, כי ה-API לא מחזיר ממוצע רשמי.',
      'והשיעור העליון של לטביה (0%). קולומביה נכללת בטריז המס ובביטוח הלאומי עם 0%, כמו אצל OECD: דמי הפנסיה והבריאות שם אינם נחשבים מס. ממוצע טריז המס (35.1%) וממוצע חלק העובד (9.6%) הם הממוצעים הרשמיים של OECD ל-38 מדינות (Taxing Wages 2026). בחלק המעסיק ובשיעורי המס הממוצע הוא ממוצע פשוט שלנו.')]
hits = {}
for f in ('oecd.html', 'connected.html', 'gen/conclusions.json', 'gen/oecd/concl.html', 'gen/oecd/hub.tpl.html', 'gen/oecd/markets.json'):
    p = os.path.join(ROOT, f); s0 = s = open(p, encoding='utf8').read()
    for a, b in T:
        n = s.count(a); s = s.replace(a, b)
        if n: hits[a[:40]] = hits.get(a[:40], 0) + n
    for k, (avg, own) in P.items():
        def fix(m):
            o = m[0]
            if '"COL"' not in o: o = o.replace('"OECD":', '"COL": 0, "OECD":')
            o = re.sub(r'"OECD": [\d.]+', f'"OECD": {avg}', o)
            return o if own else re.sub(r', "avg": (1|"simple")', '', o)
        s = re.sub(r'"%s": \{"y": "2025", "d": \{[^}]*\}(, "avg": (1|"simple"))?\}' % k, fix, s)
    if s != s0: open(p, 'w', encoding='utf8').write(s); print('written', f)
print(hits)
