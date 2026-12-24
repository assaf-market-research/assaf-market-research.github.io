#!/usr/bin/env python3
"""L44 (24.12.2026): oecd.html showed 36.0% as the average tax wedge while OECD publishes 35.1%, because Colombia (0%) had been left out.
Checks: every average we compute ourselves equals the mean of its own countries; averages OECD publishes in a report are the published ones
(PUBLISHED); and every sentence about these indicators says the same average and rank as the data. Usage: python3 scripts/test_oecd_avg.py [SITE]"""
import json, os, re, sys
S = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
s = open(os.path.join(S, 'oecd.html'), encoding='utf8').read(); bad = []; own = 0
PUBLISHED = {'tw': (35.1, 38), 'ssc_ee': (9.6, 38)}   # OECD Taxing Wages 2026, tables 1.2 and 1.3
for m in re.finditer(r'"([a-z_0-9]+)": \{"y": "[^"]*", "d": (\{[^}]*\})(?:, "lo": \{[^}]*\})?(?:, "avg": ([^}]*))?\}', s):
    k = m[1]; d = json.loads(m[2]); o = d.pop('OECD', None); v = list(d.values())
    if m[3]:
        own += 1
        if abs(sum(v) / len(v) - o) > 0.06 * max(1, abs(o) / 100): bad.append(f'{k}: ממוצע {o}, מחושב {sum(v)/len(v):.2f}')
    if k in PUBLISHED and (o, len(v)) != PUBLISHED[k]: bad.append(f'{k}: {o} ל-{len(v)} מדינות, מפורסם {PUBLISHED[k]}')
if own < 20: bad.append(f'נמצאו רק {own} ממוצעים')
C = open(os.path.join(S, 'connected.html'), encoding='utf8').read()
for name, t in (('oecd', s), ('connected', C)):
    for m in re.finditer(r'טריז המס על עבודה:? 26\.1%[^<"]{0,40}?מול ([\d.]+)%(?:[^<"]{0,4}מקום (\d+) מתוך (\d+))?', t):
        if m[1] != '35.1' or (m[2] and (m[2], m[3]) != ('32', '38')): bad.append(f'{name}: {m[0]}')
print('FAIL ' + '; '.join(bad) if bad else f'PASS oecd averages: {own} own means recomputed, {len(PUBLISHED)} equal to the published OECD average'); sys.exit(bool(bad))
