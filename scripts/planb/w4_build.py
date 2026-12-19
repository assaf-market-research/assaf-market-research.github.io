"""Plan B wave 4 (19.12.2026): build the wave-4 additions from their series files, so a monthly or yearly update is
"edit the series file, run this, run update_additions.py". Every number on the page comes from data/series/manual.*.json.
Sources (all manual, no API): Shva monthly press release, Bank of Israel monthly activity-index release (table 1 only,
never values read off a chart), Accountant General financial statements (part C ch. 6 and note 19, yearly in September).
Usage: python3 scripts/planb/w4_build.py [--check]   (--check: exit 1 if the built files differ from gen/additions)"""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD, AD = os.path.join(ROOT, 'data', 'series'), os.path.join(ROOT, 'gen', 'additions')
L = lambda i: json.load(open(os.path.join(SD, i + '.json'), encoding='utf8'))
OUT = {}
HE_M = ['ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר']
HE_S = ['ינו', 'פבר', 'מרץ', 'אפר', 'מאי', 'יוני', 'יולי', 'אוג', 'ספט', 'אוק', 'נוב', 'דצמ']
def keep(i):  # wording and fields that are not data stay as they are in the current file
    p = os.path.join(AD, i + '.json'); return json.load(open(p, encoding='utf8')) if os.path.exists(p) else None
def put(i, sec_updates):
    a = keep(i); assert a, i + ': base file missing'
    a['section'].update(sec_updates); OUT[i] = a
# --- Shva
sh = L('manual.shva.card_spend_m'); pts = sh['points']; last = pts[-1][0]; ly, lm = int(last[:4]), int(last[5:])
labs = [f'{HE_S[int(p[5:]) - 1]} {p[2:4]}' for p, _ in pts]
pk = max(pts, key=lambda x: x[1])
put('w4_payments_shva', {'labels': labs, 'series': [{'n': 'הוצאה חודשית בכרטיסי חיוב', 'c': '#2675D8', 'v': [v for _, v in pts]}]})
yrs = sorted({p[:4] for p, _ in pts}); by = {(p[:4], int(p[5:])): v for p, v in pts}
rows = [dict([('n', HE_M[m - 1])] + [(y, by.get((y, m))) for y in yrs]) for m in range(1, 13)]
ytd = lambda y: sum(by[(y, m)] for m in range(1, lm + 1))
tot = {'n': f'סה"כ שנה ({ly}: ינו׳–{HE_S[lm - 1]}׳)' if lm < 12 else 'סה"כ שנה', '_isT': True}
for y in yrs: tot[y] = round(sum(v for (yy, m), v in by.items() if yy == y), 1)
a = keep('w4_payments_shva_years'); a['section']['cols'] = [{'h': 'חודש', 'k': 'n'}] + [{'h': y, 'k': y, 'num': True, 'dec': 1} for y in yrs]
a['section'].update({'rows': rows, 'total': tot, 'read': f'ינואר–{HE_M[lm - 1]} {ly}: ₪{ytd(str(ly)):,.1f} מיליארד, +{(ytd(str(ly)) / ytd(str(ly - 1)) - 1) * 100:.1f}% מול ינואר–{HE_M[lm - 1]} {ly - 1} (חישוב).'})
OUT['w4_payments_shva_years'] = a
# --- BoI monthly activity index
mi = L('manual.boi.mai_m'); p2 = mi['points']
months = [p for p, _ in p2]
for a_, b_ in zip(months, months[1:]):  # rule of 19.12.2026: complete, no gap
    y, m = int(a_[:4]), int(a_[5:]); assert (f'{y + (m == 12)}-{(m % 12) + 1:02d}') == b_, 'gap in the activity index: ' + a_ + ' → ' + b_
put('w4_connected_index', {'labels': [f'{p[5:]}.{p[2:4]}' for p in months], 'series': [{'n': 'המדד החודשי לפעילות המשק', 'c': '#2675D8', 'v': [v for _, v in p2]}]})
avg = round(sum(v for _, v in p2) / len(p2), 3)
put('w4_connected_index_table', {'rows': [{'n': f'{p[5:]}.{p[:4]}', 'v': v, 'd': mi['release_of'][p]} for p, v in p2],
                                 'total': {'n': f'ממוצע חודשי {months[0][5:]}.{months[0][:4]}–{months[-1][5:]}.{months[-1][:4]}', 'v': avg, 'd': 'מגמה ארוכת טווח: ~0.3%', '_isT': True}})
co = L('manual.boi.mai_contrib_m'); ms = co['months']; lab = [f'{HE_M[int(m[5:]) - 1]} {m[:4]}' for m in ms]
pal = ['#2675D8', '#E97811', '#2FB59A', '#6F2BC8', '#D9213B', '#0F8B8D', '#A23B72', '#7A9E1F', '#C77D0A', '#3D5A80']
comp = [(k, v) for k, v in co['components'].items() if k != 'מגמה ארוכת טווח']
put('w4_connected_contrib', {'labels': lab, 'series': [{'n': k, 'c': pal[i], 'v': v} for i, (k, v) in enumerate(comp)]})
a = keep('w4_connected_contrib_table'); a['section']['cols'] = [{'h': 'קבוצת רכיבים', 'k': 'n'}] + [{'h': l, 'k': 'abc'[j], 'num': True, 'dec': 3} for j, l in enumerate(lab)]
a['section']['rows'] = [dict([('n', k)] + [('abc'[j], x) for j, x in enumerate(v)]) for k, v in co['components'].items()]
a['section']['total'] = dict([('n', 'סך הכל (האומדן)'), ('_isT', True)] + [('abc'[j], round(sum(v[j] for v in co['components'].values()), 3)) for j in range(len(ms))])
OUT['w4_connected_contrib_table'] = a
# --- Accountant General pension
li = L('manual.ag.pension_liab_a')['points']
put('w4_gov_pension_liab', {'labels': [y for y, _ in li], 'series': [{'n': 'התחייבות לפנסיה תקציבית, נטו', 'c': '#2675D8', 'v': [round(v / 1000, 1) for _, v in li]}]})
fl = L('manual.ag.pension_flow_a')
put('w4_gov_pension_flow', {'labels': fl['years'], 'series': [{'n': 'סה"כ תשלום שנתי', 'c': '#131211', 'v': fl['total']}, {'n': 'לגמלאים של היום', 'c': '#2675D8', 'v': fl['pensioners']},
                                                               {'n': 'לעובדים שעוד יפרשו', 'c': '#E97811', 'v': fl['actives']}], 'events': [{'i': fl['total'].index(max(fl['total'])), 't': 'שיא ' + fl['years'][fl['total'].index(max(fl['total']))]}]})
cum = lambda k, n: round(sum(fl[k][:n]), 1)
y0 = int(fl['years'][0])
hr = [{'n': f'שנה אחת ({y0})', 'a': cum('pensioners', 1), 'b': cum('actives', 1), 't': cum('total', 1)}] + \
     [{'n': f'{n} שנים (עד {y0 + n - 1})' if n == 10 else f'{n} שנה (עד {y0 + n - 1})', 'a': cum('pensioners', n), 'b': cum('actives', n), 't': cum('total', n)} for n in (10, 20)]
for r in hr: r['p'] = round(r['a'] / r['t'] * 100)
t30 = {'n': f'30 שנה (עד {y0 + 29})', 'a': cum('pensioners', 30), 'b': cum('actives', 30), 't': cum('total', 30), '_isT': True}; t30['p'] = round(t30['a'] / t30['t'] * 100)
put('w4_gov_pension_horizon', {'rows': hr, 'total': t30})
rc = L('manual.ag.pension_recipients_a'); pal4 = ['#2675D8', '#E97811', '#2FB59A', '#6F2BC8']
put('w4_gov_pension_recipients', {'labels': rc['years'], 'series': [{'n': k, 'c': pal4[i], 'v': v} for i, (k, v) in enumerate(rc['groups'].items())]})
# groups / retired tables keep their hand-checked rows; they are yearly and are rebuilt by hand from manual.ag.pension_groups_a in September
for i in ('w4_gov_pension_groups', 'w4_gov_pension_retired'): OUT[i] = keep(i)
for a in OUT.values():  # same key order as the hand-built files: _isT last in every total row
    t = a['section'].get('total')
    if isinstance(t, dict) and '_isT' in t: t['_isT'] = t.pop('_isT')
bad = 0
for i, a in OUT.items():
    p = os.path.join(AD, i + '.json'); cur = open(p, encoding='utf8').read(); txt = json.dumps(a, ensure_ascii=False, indent=1) + ('\n' if cur.endswith('\n') else '')
    if '--check' in sys.argv:
        if cur != txt: print('DIFF', i); bad += 1
    else: open(p, 'w', encoding='utf8').write(txt); print('built', i)
if '--check' in sys.argv: print('w4_build --check:', 'identical' if not bad else f'{bad} differ'); sys.exit(1 if bad else 0)
