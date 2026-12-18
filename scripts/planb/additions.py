"""Plan B phase 3: build the proposed additions (waves 1 and 2 of the data-expansion plan).
Each addition = one engine chart section for an existing dashboard, built from official series.
Writes gen/additions/<id>.json (status: proposed | on | off), data/series for new series, and
gen/_preview_additions.json (the preview page config). Nothing here changes a live page.
Usage: python3 scripts/planb/additions.py --cbs-series DIR --cbs-price FILE"""
import json, os, sys, glob, re, argparse, collections
ap = argparse.ArgumentParser(); ap.add_argument('--cbs-series'); ap.add_argument('--cbs-price'); A = ap.parse_args()
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PRICE = json.load(open(A.cbs_price, encoding='utf8'))
NEED = {'574067', '674361', '574069', '574361', '574064', '271314', '643922', '84371', '84384', '90510', '90522',
        '58998', '59001', '59016', '63289', '63311', '63299', '63305', '650256', '650265', '650267', '650268', '650388', '650453', '650390', '650389', '650425', '650435', '650411', '650400', '650680', '650831', '650774', '650777', '650778', '238413',
        '800533', '622042', '71338', '71345', '71402', '731874', '731876', '733074', '733076'}
SER, META = {}, {}
cache = '/tmp/cbs/needed.json'
if os.path.exists(cache): SER, META = json.load(open(cache))
else:
    for f in glob.glob(os.path.join(A.cbs_series, '*.json')):
        for s in json.load(open(f, encoding='utf8')):
            k = str(s['id'])
            if k not in NEED or k in SER: continue
            fr = (s.get('time') or {}).get('name'); d = {}
            for o in s.get('obs') or []:
                m = re.match(r'(\d{4})-(\d{2})', o['TimePeriod'])
                if not m or o.get('Value') is None or m[1] > '2030': continue
                p = m[1] if fr == 'שנה' else (f'{m[1]}-Q{(int(m[2]) + 2) // 3}' if fr == 'רבע' else f'{m[1]}-{m[2]}')
                d[p] = float(o['Value'])
            pth = s.get('path') or {}
            SER[k] = d; META[k] = {'name': ' / '.join(x['name'] for kk in ('level1', 'level2', 'level3', 'level4', 'name_id') for x in [pth.get(kk)] if x),
                                    'unit': (s.get('unit') or {}).get('name') or '', 'freq': fr, 'kind': (s.get('data') or {}).get('name'), 'update': s.get('update') or ''}
    json.dump([SER, META], open(cache, 'w'), ensure_ascii=False)
miss = NEED - set(SER)
if miss: sys.exit(f'missing series {sorted(miss)}')
def pr(code): return {p[0]: p[1] for p in PRICE[code]['points']}
def months(d, y): return [d[f'{y}-{m:02d}'] for m in range(1, 13) if f'{y}-{m:02d}' in d]
def last_month(d): return max(p for p in d if len(p) == 7)
YEARS = list(range(2015, 2026))
def annual(d, how, years, partial=True):
    """yearly avg or sum of a monthly series; the running year as 'YYYY*' over the months published"""
    out, lab = [], []
    for y in years:
        v = months(d, y)
        if len(v) == 12: out.append(sum(v) / 12 if how == 'avg' else sum(v)); lab.append(str(y))
    lm = last_month(d); ly = int(lm[:4])
    if partial and ly > years[-1] and how == 'avg':
        v = months(d, ly); out.append(sum(v) / len(v)); lab.append(f'{ly}*')
    return lab, out
def rebase(lab, vals, base):
    b = vals[lab.index(base)]; return [round(v / b * 100, 1) for v in vals]
def ytd(d, y):
    lm = last_month(d); n = int(lm[5:]); cur = sum(d[f'{y}-{m:02d}'] for m in range(1, n + 1)); prev = sum(d[f'{y - 1}-{m:02d}'] for m in range(1, n + 1))
    return n, cur, prev
def pc(a, b): return (a / b - 1) * 100
def f1(x): return f'{x:,.1f}'
def f0(x): return f'{x:,.0f}'
C = {'a': '#2675D8', 'b': '#E97811', 'c': '#2FB59A', 'd': '#6F2BC8', 'e': '#D9213B', 'gen': '#7D7A71'}
ADD = []
def add(**k): ADD.append(k)
SRC_P = lambda codes: 'הלמ"ס, מדדי מחירים, קודים ' + ', '.join(codes) + ' 🟢; ממוצע שנתי ובסיס 2015 = 100 (חישוב)'
gen_lab, gen_v = annual(pr('120010'), 'avg', YEARS)
def price_vs(code, base='2015'):
    lab, v = annual(pr(code), 'avg', YEARS); return lab, rebase(lab, v, base)
lmP = PRICE['120010']['points'][-1][0]; LMP = f'{lmP[5:]}.{lmP[:4]}'

# ---------- wave 1 ----------
lab, tel = price_vs('121410'); _, gen = price_vs('120010'); _, tv_ = price_vs('140635'); _, net_ = price_vs('140637')
add(id='w1_telecom_prices', wave=1, page='telecom.html', page_label='תקשורת וסלולר', where='בפרק "הג׳יגה כמעט חינם", אחרי טבלת המחירונים',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחירי התקשורת לצרכן לפי שירות: טלוויזיה, אינטרנט וכל התקשורת',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}). "כל התקשורת" = טלפון, אינטרנט, טלוויזיה ומוצרי תקשורת. שירותי הטלפון (נייד וקווי) לא מתפרסמים בנפרד בממשק הפתוח, ומכשירי טלפון ותיקונים רק מ-2023.', 'labels': lab, 'unit': 'מדד',
             'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'כל התקשורת', 'c': C['a'], 'v': tel}, {'n': 'טלוויזיה רב-ערוצית', 'c': C['b'], 'v': tv_}, {'n': 'אינטרנט ביתי', 'c': C['c'], 'v': net_}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['121410', '140635', '140637', '120010']),
             'read': f'מאז 2015: כל התקשורת {"+" if tel[-1] >= 100 else "−"}{f1(abs(tel[-1] - 100))}%, טלוויזיה רב-ערוצית {"+" if tv_[-1] >= 100 else "−"}{f1(abs(tv_[-1] - 100))}%, אינטרנט ביתי {"+" if net_[-1] >= 100 else "−"}{f1(abs(net_[-1] - 100))}%, מול +{f1(gen[-1] - 100)}% במדד הכללי (חישוב).'},
    series=[('cbs.price.121410', 'avg'), ('cbs.price.140635', 'avg'), ('cbs.price.140637', 'avg'), ('cbs.price.120010', 'avg')])
lab, bus = price_vs('140665', '2021'); _, pt = price_vs('121335', '2021'); _, g21 = price_vs('120010', '2021'); rl_, rail_ = price_vs('140680', '2021'); al_, abroad_ = price_vs('140685', '2021')
inp_d = pr('451010'); ilab, iv = annual(inp_d, 'avg', list(range(2021, 2026))); inp = rebase(ilab, iv, '2021')
lab21 = [l for l in lab if l[:4] >= '2021']; k0 = lab.index('2021')
rail = [None] * k0 + [dict(zip(rl_, rail_))[l] for l in lab21]; abroad = [None] * k0 + [dict(zip(al_, abroad_))[l] for l in lab21]
add(id='w1_transport_cost', wave=1, page='transport.html', page_label='תחבורה ציבורית', where='בפרק "מחיר הנסיעה מול עלות ההפעלה", במקום ההשוואה השנתית',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחירי הנסיעה בתחבורה הציבורית: אוטובוס, רכבת וטיסות לחו"ל מול עלות ההפעלה',
             'sub': f'מדד, 2021 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}). מדד התשומה מתחיל ב-2020.', 'labels': lab21, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'נסיעה באוטובוס', 'c': C['a'], 'v': bus[k0:]}, {'n': 'תחבורה ציבורית, סך', 'c': C['c'], 'v': pt[k0:]}, {'n': 'נסיעה ברכבת', 'c': C['d'], 'v': rail[k0:]}, {'n': 'נסיעה לחו"ל (טיסות וחבילות)', 'c': C['e'], 'v': abroad[k0:]},
                        {'n': 'תשומות אוטובוס בקו קבוע', 'c': C['b'], 'v': inp}, {'n': 'מדד כללי', 'c': C['gen'], 'v': g21[k0:]}],
             'cap': 'הלמ"ס, מדד המחירים לצרכן (140665 אוטובוס, 140680 רכבת, 121335 תחבורה ציבורית, 140685 נסיעה לחו"ל, 120010) ומדד מחירי תשומה באוטובוסים בקווים קבועים (451010) 🟢; בסיס 2021 = 100 (חישוב)',
             'read': f'מאז 2021 עלות ההפעלה של אוטובוס עלתה ב-{f1(inp[-1] - 100)}%, והנסיעה לנוסע עלתה ב-{f1(bus[k0:][-1] - 100)}%, כמעט פי שניים מהמדד הכללי (+{f1(g21[k0:][-1] - 100)}%): עלייה ריאלית של כ-{f0(pc(bus[k0:][-1], g21[k0:][-1]))}% במחיר הנסיעה ({f1(bus[k0:][-1])} ÷ {f1(g21[k0:][-1])}, חישוב). רוב הקפיצה הגיעה ב-2025 (+{f1(pc(bus[lab.index("2025")], bus[lab.index("2024")]))}% בשנה אחת). את הפער מול עלות ההפעלה סוגר הסבסוד של המדינה (פרשנות 🟠). הרכבת עלתה ב-{f1(rail[k0:][-1] - 100)}% והנסיעה לחו"ל ב-{f1(abroad[k0:][-1] - 100)}% באותה תקופה (חישוב).'},
    series=[('cbs.price.140665', 'avg'), ('cbs.price.140680', 'avg'), ('cbs.price.140685', 'avg'), ('cbs.price.121335', 'avg'), ('cbs.price.451010', 'avg'), ('cbs.price.120010', 'avg')])
lab, wat = price_vs('120620'); _, wag = price_vs('260280')
add(id='w1_water_price', wave=1, page='water.html', page_label='מים וסביבה', where='בפרק "תעריף המים הביתי", מעל טבלת התעריפים',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר המים לבית ולחקלאות מול המדד הכללי',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}).', 'labels': lab, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'מים וביוב לבית', 'c': C['a'], 'v': wat}, {'n': 'מים לחקלאות', 'c': C['c'], 'v': wag}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['120620', '260280', '120010']) + '. מים לחקלאות = רכיב המים במדד מחירי התשומה בחקלאות. מדד מחירים למים לתעשייה הלמ"ס לא מפרסמת.',
             'read': f'מאז 2015 המים לבית {"עלו" if wat[-1] >= 100 else "ירדו"} ב-{f1(abs(wat[-1] - 100))}%, המים לחקלאות {"עלו" if wag[-1] >= 100 else "ירדו"} ב-{f1(abs(wag[-1] - 100))}%, והמדד הכללי עלה ב-{f1(gen[-1] - 100)}% (חישוב). שני התעריפים נקבעים ברגולציה, ולכן הם זזים במדרגות ולא כל חודש.'},
    series=[('cbs.price.120620', 'avg'), ('cbs.price.260280', 'avg'), ('cbs.price.120010', 'avg')])
lab, clo = price_vs('120850'); _, ppa = price_vs('180370')
add(id='w1_fashion_margin', wave=1, page='fashion.html', page_label='אופנה', where='בפרק "האופנה תמשיך לגדול בכמות ולא במחיר"',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר ההלבשה בחנות מול המחיר במפעל',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}). לצרכן: הלבשה והנעלה. במפעל: מחירי התפוקה בייצור מוצרי הלבשה.', 'labels': lab, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'לצרכן', 'c': C['a'], 'v': clo}, {'n': 'במפעל', 'c': C['b'], 'v': ppa}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['120850', '180370', '120010']),
             'read': f'בחנות ההלבשה {"זולה" if clo[-1] < 100 else "יקרה"} ב-{f1(abs(100 - clo[-1]))}% מ-2015, ובמפעל {"זולה" if ppa[-1] < 100 else "יקרה"} ב-{f1(abs(ppa[-1] - 100))}% (חישוב). מחיר בחנות שיורד מול מחיר במפעל שעולה מרמז שהמרווח של הרשתות נשחק (פרשנות 🟠).'},
    series=[('cbs.price.120850', 'avg'), ('cbs.price.180370', 'avg'), ('cbs.price.120010', 'avg')])
lab, fd = price_vs('120050'); _, ppf = price_vs('180070')
add(id='w1_food_margin', wave=1, page='food.html', page_label='מזון', where='בפרק "שוק המזון יגדל במחיר ולא בכמות"',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר המזון ברשת מול המחיר במפעל',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}). לצרכן: מזון בלי פירות וירקות. במפעל: מחירי התפוקה בייצור מוצרי מזון.', 'labels': lab, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'ברשת', 'c': C['a'], 'v': fd}, {'n': 'במפעל', 'c': C['b'], 'v': ppf}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['120050', '180070', '120010']),
             'read': f'מאז 2015 המזון ברשת עלה ב-{f1(fd[-1] - 100)}% והמחיר במפעל עלה ב-{f1(ppf[-1] - 100)}% (חישוב). קו הרשת מעל קו המפעל מרמז שהמרווח בדרך למדף גדל (פרשנות 🟠: המדדים לא מכסים בדיוק אותם מוצרים).'},
    series=[('cbs.price.120050', 'avg'), ('cbs.price.180070', 'avg'), ('cbs.price.120010', 'avg')])
fl, fv = annual(SER['90510'], 'sum', YEARS, False); vl, vv = annual(SER['90522'], 'sum', YEARS, False)
n, c1, p1 = ytd(SER['90522'], 2026)
add(id='w1_agri_marketing', wave=1, page='food-producers.html', page_label='יצרני מזון וחקלאות', where='אחרי "עלויות החקלאות ותפוקת התעשייה"',
    section={'type': 'chart', 'kind': 'line', 'title': 'שיווק תוצרת חקלאית מקומית: ירקות וגידולי שדה',
             'sub': f'מיליוני ₪ בשנה, מחירים שוטפים. 2026 חלקית (ינואר–{n:02d}) ולכן לא בגרף: ירקות {f0(c1 / 1000)} מול {f0(p1 / 1000)} בתקופה המקבילה.', 'labels': fl, 'unit': 'מיליוני ₪', 'dec': 0, 'table': 'flow', 'sumable': False, 'trend': True,
             'series': [{'n': 'ירקות, תפוחי אדמה ומקשה', 'c': C['c'], 'v': [round(x / 1000) for x in vv]}, {'n': 'גידולי שדה', 'c': C['b'], 'v': [round(x / 1000) for x in fv]}],
             'cap': 'הלמ"ס, שיווק תוצרת חקלאית מקומית (סדרות 90522, 90510, חודשי) 🟢; סכום שנתי (חישוב)',
             'read': f'שיווק הירקות עבר מ-₪{f0(vv[0] / 1000)} מיליון ב-{fl[0]} ל-₪{f0(vv[-1] / 1000)} מיליון ב-{fl[-1]} (חישוב). זה הכסף שהחקלאי מקבל, לפני הסיטונאי והרשת.'},
    series=[('cbs.series.90522', 'yearsum'), ('cbs.series.90510', 'yearsum')])
lab, ad = price_vs('190900')
def qavg(code, years):
    d = pr(code); out = []
    for y in years:
        v = [d[f'{y}-Q{q}'] for q in range(1, 5) if f'{y}-Q{q}' in d]
        out.append(sum(v) / len(v) if len(v) == 4 else None)
    return out
adv = qavg('194270', [int(l[:4]) for l in lab[:-1]]); adv = [round(v / adv[0] * 100, 1) for v in adv]
d270 = pr('194270'); q26 = [d270[k] for k in d270 if k.startswith('2026')]; a15 = sum(d270[f'2015-Q{q}'] for q in range(1, 5)) / 4
adv.append(round(sum(q26) / len(q26) / a15 * 100, 1))
add(id='w1_media_adprice', wave=1, page='media.html', page_label='מדיה ופרסום', where='בפרק "מי הרוויח ומי הפסיד"',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר מודעה בעיתונות מול מחיר הפרסום בכלל',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]} לצרכן, Q1–Q3 לפרסום). שירותי פרסום = מחירי היצרן של משרדי הפרסום והמדיה, כל הערוצים.', 'labels': lab, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'מודעות בעיתונים ובכתבי עת', 'c': C['d'], 'v': ad}, {'n': 'שירותי פרסום, כל הערוצים', 'c': C['b'], 'v': adv}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': 'הלמ"ס, מדד המחירים לצרכן (190900, 120010) ומדד מחירי שירותים: פרסום (194270, רבעוני) 🟢; ממוצע שנתי ובסיס 2015 = 100 (חישוב)',
             'read': f'מאז 2015 מחיר המודעה המודפסת ירד ב-{f1(100 - ad[-1])}%, ומחיר הפרסום בכל הערוצים {"עלה" if adv[-1] >= 100 else "ירד"} ב-{f1(abs(adv[-1] - 100))}% (חישוב). הכסף לא עזב את הפרסום, הוא עזב את הנייר.'},
    series=[('cbs.price.190900', 'avg'), ('cbs.price.194270', 'avg'), ('cbs.price.120010', 'avg')])
chq = [k for k in pr('194275')]; chq.sort()
CH = [('194285', 'אינטרנט', C['a']), ('194275', 'טלוויזיה', C['b']), ('194290', 'רדיו', C['c']), ('194295', 'שילוט חוצות', '#D3B11C'), ('194280', 'עיתונות', C['d'])]
vals = {c: [round(pr(c)[q], 1) for q in chq] for c, _, _ in CH}
add(id='w1_media_by_channel', wave=1, page='media.html', page_label='מדיה ופרסום', where='מתחת לגרף מחיר המודעה, אותו פרק',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר הפרסום לפי ערוץ: אינטרנט, טלוויזיה, רדיו, חוצות ועיתונות',
             'sub': f'מדד מחירי שירותים, ממוצע 2024 = 100, רבעוני, {ql(chq[0]) if False else "Q" + chq[0][-1] + " " + chq[0][:4]}–{"Q" + chq[-1][-1] + " " + chq[-1][:4]}. הלמ"ס מפרסמת את הפירוק לערוצים רק מ-2025.', 'labels': ['Q' + q[-1] + ' ' + q[:4] for q in chq], 'unit': 'מדד', 'axdec': 0, 'table': 'stock',
             'series': [{'n': n_, 'c': c_, 'v': vals[k]} for k, n_, c_ in CH],
             'cap': 'הלמ"ס, מדד מחירי שירותים: פרסום לפי ערוץ (194275, 194280, 194285, 194290, 194295) 🟢',
             'read': f'מול ממוצע 2024: אינטרנט {vals["194285"][-1]}, טלוויזיה {vals["194275"][-1]}, עיתונות {vals["194280"][-1]} ברבעון האחרון. הפרסום באינטרנט מתייקר, בעיתונות הוא היחיד מתחת ל-100.'},
    series=[('cbs.price.194285', 'raw'), ('cbs.price.194275', 'raw'), ('cbs.price.194290', 'raw'), ('cbs.price.194295', 'raw'), ('cbs.price.194280', 'raw')])
ny = [str(y) for y in YEARS]; new = SER['674361']; sec = SER['574069']
n, cN, pN = ytd(SER['574361'], 2026); _, cS, pS = ytd(SER['574064'], 2026)
DMO = {k: v['points'] for k, v in json.load(open(os.path.join(ROOT, 'gen', 'additions', '_district_sales_monthly_source.json'), encoding='utf8')).items()}
MMAP = {'M': ('574370', '574073'), 'T': ('574371', '574074'), 'S': ('574372', '574075'), 'H': ('574369', '574072'), 'N': ('574368', '574071'), 'J': ('574367', '574070'), 'JS': ('574373', '574076')}
dlm = max(DMO['574361']); dn_ = int(dlm[5:]); DLM = f'{dlm[5:]}.{dlm[:4]}'
def dytd(k, y): return sum(DMO[k].get(f'{y}-{m:02d}', 0) for m in range(1, dn_ + 1))
US = {k: v['points'] for k, v in json.load(open(os.path.join(ROOT, 'gen', 'additions', '_unsold_source.json'), encoding='utf8')).items()}
_lm = max(US['574362'])
uk = [f'{y}-12' for y in range(2019, int(_lm[:4])) if f'{y}-12' in US['574362']] + [_lm]
ul = [k[:4] if k.endswith('-12') else f'{k[5:]}.{k[2:4]}*' for k in uk]
uv = [round(US['574362'][k] / 1000, 1) for k in uk]
_y0 = int(_lm[:4]); _m0 = int(_lm[5:])
_t12 = [f'{_y0 - 1}-{m:02d}' for m in range(_m0 + 1, 13)] + [f'{_y0}-{m:02d}' for m in range(1, _m0 + 1)]
assert all(p in DMO['574361'] for p in _t12), 'trailing-12 months missing'
sold12 = sum(DMO['574361'][p] for p in _t12)
sv = [round(SER['674361'][k[:4]] / 1000, 1) for k in uk[:-1]] + [round(sold12 / 1000, 1)]
sec12 = sum(DMO['574064'][p] for p in _t12) if all(p in DMO['574064'] for p in _t12) else None
assert sec12, 'second-hand trailing months missing'
scv = [round(SER['574069'][k[:4]] / 1000, 1) for k in uk[:-1]] + [round(sec12 / 1000, 1)]
add(id='w1_construction_sales', wave=1, page='construction.html', page_label='בנייה ותשתיות', where='פרק חדש ליד "התחלות בנייה לפי מחוז"',
    section={'type': 'chart', 'kind': 'line', 'title': 'היצע מול ביקוש: דירות שנמכרו, חדשות ויד שנייה, מול דירות חדשות שנותרו למכירה',
             'sub': f'אלפי דירות. ביקוש = דירות שנמכרו בשנה, חדשות ויד שנייה. היצע = דירות חדשות שנותרו למכירה בסוף השנה (כולל גמורות, בבנייה ולפני בנייה). בנקודה האחרונה ({_lm[5:]}.{_lm[:4]}) המכירות הן 12 החודשים שהסתיימו באותו חודש. ליד שנייה אין נתון היצע. ינואר–{n:02d} 2026 מול 2025: חדשות {f0(cN)} מול {f0(pN)}, יד שנייה {f0(cS)} מול {f0(pS)}.', 'labels': ul, 'unit': 'אלפי דירות', 'dec': 1, 'axdec': 0, 'partialLast': True, 'table': 'stock', 'trend': False,
             'series': [{'n': 'היצע: דירות חדשות שנותרו למכירה', 'c': C['e'], 'v': uv}, {'n': 'ביקוש: חדשות שנמכרו', 'c': C['a'], 'v': sv}, {'n': 'ביקוש: יד שנייה שנמכרו', 'c': C['c'], 'v': scv}],
             'cap': 'הלמ"ס, דירות בעסקאות נדל"ן: דירות חדשות שנותרו למכירה בסוף התקופה (574362), דירות שנמכרו, חדשות ויד שנייה, שנתי (674361, 574069) וחודשי (574361, 574064), חודשי היצע (574500), נמשך מה-API ב-18.12.2026 🟢; 12 חודשים אחרונים (חישוב). החלוקה לפי שלב בנייה, ובה דירות גמורות שלא נמכרו, לא מתפרסמת בסדרות הפתוחות של הלמ"ס.',
             'read': f'הפער הולך וגדל: בסוף 2021 ההיצע היה {f0(US["574362"]["2021-12"])} דירות חדשות מול {f0(SER["674361"]["2021"])} חדשות שנמכרו באותה שנה, פחות משנה של מכירות. ב-{_lm[5:]}.{_lm[:4]} נותרו {f0(US["574362"][_lm])} דירות מול {f0(sold12)} חדשות שנמכרו ב-12 החודשים האחרונים, פי {f1(US["574362"][_lm] / sold12)} (חישוב), ולפי הלמ"ס {f1(US["574500"][_lm])} חודשי היצע מול {f1(US["574500"]["2021-12"])} ב-2021. מכירות היד השנייה חזרו לרמה של 2019 אחרי שיא ב-2021 ({f0(SER["574069"]["2019"])} ב-2019, {f0(sec12)} ב-12 החודשים האחרונים), אבל להן אין היצע מצטבר: העודף נערם בדירות החדשות. כמה מהן כבר גמורות: הלמ"ס לא מפרסמת; גורמים במשרד הבינוי והשיכון העריכו 15–16 אלף דירות מוכנות למגורים (אומדן שדווח ב-ice.co.il ב-2026, לא נתון רשמי, 🟠).'},
    series=[('cbs.series.574362', 'raw'), ('cbs.series.574500', 'raw'), ('cbs.series.674361', 'raw'), ('cbs.series.574069', 'raw'), ('cbs.series.574361', 'raw'), ('cbs.series.574064', 'raw')])
DS = json.load(open(os.path.join(ROOT, 'gen', 'additions', '_district_sales_source.json'), encoding='utf8'))
RT = json.load(open(os.path.join(ROOT, 'gen', 'rt.json'), encoding='utf8')); GEO = [x for x in RT['sections'] if x.get('type') == 'map'][0]
DMAP = [('M', 'המרכז', '674370', '574403'), ('T', 'תל אביב', '674371', '574404'), ('S', 'הדרום', '674372', '574405'), ('H', 'חיפה', '674369', '574402'),
        ('N', 'הצפון', '674368', '574401'), ('J', 'ירושלים', '674367', '574078'), ('JS', 'יהודה ושומרון', '674373', '574406')]
def dv(k, y): return DS[k]['points'][y]
dist, rows = {}, []
for key, nm, kn, ks in DMAP:
    n25, s25, n24, s24 = dv(kn, '2025'), dv(ks, '2025'), dv(kn, '2024'), dv(ks, '2024')
    mn, ms = MMAP[key]; a26, a25 = dytd(mn, 2026) + dytd(ms, 2026), dytd(mn, 2025) + dytd(ms, 2025)
    v = {'v': n25 + s25, 'nw': n25, 'sh': s25, 'pn': round(n25 / (n25 + s25) * 100, 1), 'g': round(pc(n25 + s25, n24 + s24), 1),
         'v26': a26, 'n26': dytd(mn, 2026), 'g26': round(pc(a26, a25), 1)}
    dist[key] = {'n': nm, 'lab': GEO['dist'][key]['lab'], 'vals': v, 'parts': [{'n': 'חדשות', 'v': n25, 'c': C['a']}, {'n': 'יד שנייה', 'v': s25, 'c': C['c']}]}
    rows.append({'k': key, 'n': nm, **v})
rows.sort(key=lambda r: -r['v'])
T = {k: sum(r[k] for r in rows) for k in ('v', 'nw', 'sh')}; T24 = sum(dv(kn, '2024') + dv(ks, '2024') for _, _, kn, ks in DMAP)
T26 = sum(r['v26'] for r in rows); T26n = sum(r['n26'] for r in rows); T25p = sum(dytd(a, 2025) + dytd(b, 2025) for a, b in MMAP.values())
top2 = rows[0]['v'] + rows[1]['v']
add(id='w1_construction_sales_map', wave=1, page='construction.html', page_label='בנייה ותשתיות', where='מתחת לגרף הדירות שנמכרו, אותו פרק',
    section={'type': 'map', 'title': f'דירות שנמכרו לפי מחוז: 2025, ו-2026 עד {DLM}', 'sub': f'2025 = שנה מלאה. 2026 = ינואר–{DLM}, הנתון האחרון שפרסמה הלמ"ס, מול אותם חודשים ב-2025. מפת מחוזות הלמ"ס. לחיצה על מחוז, במפה או בטבלה, פותחת לצד המפה טבלה של המחוז מול כל הארץ, עם החלוקה לחדשות ויד שנייה.',
             'h4': 'המחוזות: מכירות, חדשות מול יד שנייה, שינוי', 'u': f'דירות · 2025 מלאה ו-2026 עד {DLM} · ממוין מהגדול לקטן', 'ramp': C['a'], 'pre': '',
             'geo': GEO['geo'], 'dist': dist,
             'metrics': [{'k': 'v', 'n': 'סך דירות שנמכרו', 'dec': 0}, {'k': 'pn', 'n': 'חלק החדשות %', 'dec': 1, 'post': '%'}, {'k': 'g', 'n': 'שינוי מול 2024 %', 'dec': 1, 'post': '%'},
                         {'k': 'v26', 'n': f'סך 2026 (ינואר–{DLM})', 'dec': 0}, {'k': 'g26', 'n': '2026 מול אותם חודשים ב-2025 %', 'dec': 1, 'post': '%'}],
             'cols': [{'h': 'מחוז', 'k': 'n'}, {'h': 'סך 2025', 'k': 'v', 'num': True, 'dec': 0, 'pct': True}, {'h': 'חדשות', 'k': 'nw', 'num': True, 'dec': 0},
                      {'h': 'יד שנייה', 'k': 'sh', 'num': True, 'dec': 0}, {'h': 'חלק החדשות %', 'k': 'pn', 'num': True, 'dec': 1}, {'h': 'מול 2024 %', 'k': 'g', 'num': True, 'dec': 1},
                      {'h': f'2026 עד {DLM}', 'k': 'v26', 'num': True, 'dec': 0}, {'h': '2026 מול 2025 %', 'k': 'g26', 'num': True, 'dec': 1}],
             'rows': rows, 'total': {'n': 'סך 7 המחוזות', 'v': T['v'], 'nw': T['nw'], 'sh': T['sh'], 'pn': round(T['nw'] / T['v'] * 100, 1), 'g': round(pc(T['v'], T24), 1), 'v26': T26, 'g26': round(pc(T26, T25p), 1)},
             'cap': 'הלמ"ס, דירות בעסקאות נדל"ן לפי מחוז: חדשות (674367–674373) ויד שנייה (574078, 574401–574406), שנתי; 2026 מהסדרות החודשיות (574367–574373, 574070–574076), סכום ינואר עד החודש האחרון שפורסם, נמשך מהמקור ב-18.12.2026 🟢; חלקים ושינויים (חישוב). כל ערכי המפה והטבלה הושוו מחדש מול ה-API ב-18.12.2026 ותואמים. שורת הסיכום היא סכום 7 המחוזות: 33,708 חדשות ו-56,119 יד שנייה, מול סך ארצי של 33,711 ו-56,123 (674361, 574069). הפער של 7 דירות לא שויך למחוז במקור.',
             'read': f'{rows[0]["n"]} ו{rows[1]["n"]} הם {f0(top2 / T["v"] * 100)}% מהדירות שנמכרו ב-2025 (חישוב). המכירות ירדו ב-{f1(abs(pc(T["v"], T24)))}% מול 2024, והירידה כולה בחדשות: יד שנייה כמעט לא זזה. ב-2026 עד {DLM} נמכרו {f0(T26)} דירות, {"+" if T26 >= T25p else "−"}{f1(abs(pc(T26, T25p)))}% מול אותם חודשים ב-2025; העלייה הגדולה ב{max(rows, key=lambda r: r["g26"])["n"]} ({"+" if max(r["g26"] for r in rows) >= 0 else ""}{f1(max(r["g26"] for r in rows))}%) (חישוב).'},
    series=[('cbs.series.' + kn, 'raw') for _, _, kn, _ in DMAP] + [('cbs.series.' + ks, 'raw') for _, _, _, ks in DMAP] + [('cbs.series.' + x, 'raw') for p in MMAP.values() for x in p])
yl = [str(y) for y in range(2019, 2026)]
def ysum(k, ys): return [round(sum(months(SER[k], int(y))) / 1000, 1) for y in ys]
CI = json.load(open(os.path.join(ROOT, 'gen', 'additions', '_consumer_imports_source.json'), encoding='utf8'))
def cis(k, ys): return [round(sum(v for p, v in CI[k]['points'].items() if p[:4] == y) / 1000, 1) for y in ys]
for k in ('271301', '271302', '271304', '271307', '271309', '271311', '271314', '271316'):
    assert all(sum(1 for p in CI[k]['points'] if p[:4] == y) == 12 for y in yl), k
veh, frn, dot, hh, clo2, cot, ctot = cis('271302', yl), cis('271304', yl), cis('271301', yl), cis('271309', yl), cis('271311', yl), cis('271307', yl), cis('271314', yl)
rest = [round(t - a1 - b1 - c1, 1) for t, a1, b1, c1 in zip(ctot, hh, clo2, cot)]
tot_ = [round(sum(x), 1) for x in zip(veh, frn, dot, hh, clo2, cot, rest)]
assert all(abs(t - u) <= 0.3 for t, u in zip(tot_, cis('271316', yl))), (tot_, cis('271316', yl))
lm_ = max(CI['271316']['points']); n = int(lm_[5:])
c26 = sum(v for p, v in CI['271316']['points'].items() if p[:4] == '2026'); p25 = sum(v for p, v in CI['271316']['points'].items() if p[:4] == '2025' and int(p[5:]) <= n)
add(id='w1_logistics_use', wave=1, page='logistics-imports.html', page_label='לוגיסטיקה ויבוא', where='אחרי "יבוא ויצוא של סחורות ושירותים"',
    section={'type': 'chart', 'kind': 'stack', 'title': 'מה עובר בנמלים בדרך לחנויות: יבוא מוצרי צריכה לפי קטגוריה',
             'sub': f'מיליארדי ₪ בשנה, מחירים שוטפים. 2026 חלקית (ינואר–{n:02d}): ₪{f1(c26 / 1000)} מול ₪{f1(p25 / 1000)} מיליארד בתקופה המקבילה. "שוטפת, לא מפורט" = הסך פחות הקטגוריות (חישוב), בעיקר מזון ותרופות שהלמ"ס לא מפרסמת בנפרד.', 'labels': yl, 'unit': 'מיליארדי ₪', 'dec': 1, 'table': 'flow', 'totName': 'סך מוצרי צריכה',
             'series': [{'n': 'כלי תחבורה', 'c': C['a'], 'v': veh}, {'n': 'ריהוט וחשמל ביתי', 'c': C['b'], 'v': frn}, {'n': 'בני-קיימא, אחר', 'c': '#D3B11C', 'v': dot},
                        {'n': 'הלבשה והנעלה', 'c': C['d'], 'v': clo2}, {'n': 'כלי בית', 'c': C['c'], 'v': hh}, {'n': 'שוטפת, אחר', 'c': '#7FC933', 'v': cot}, {'n': 'שוטפת, לא מפורט', 'c': '#7D7A71', 'v': rest}],
             'cap': 'הלמ"ס, יבוא סחורות: מוצרי צריכה לפי קבוצות (271301, 271302, 271304, 271307, 271309, 271311, 271314; סך 271316), חודשי, נתונים מקוריים 🟢; סכום שנתי (חישוב)',
             'read': f'הקטגוריה שזזה הכי חזק היא כלי התחבורה: ₪{f1(max(veh))} מיליארד בשיא של {yl[veh.index(max(veh))]} ו-₪{f1(veh[-1])} מיליארד ב-2025 (חישוב). ריהוט וחשמל ביתי יציבים סביב ₪{f0(sum(frn[-3:]) / 3)} מיליארד, והלבשה עלתה מ-₪{f1(clo2[0])} ל-₪{f1(clo2[-1])} מיליארד.'},
    series=[('cbs.series.271302', 'yearsum'), ('cbs.series.271304', 'yearsum'), ('cbs.series.271301', 'yearsum'), ('cbs.series.271311', 'yearsum'), ('cbs.series.271309', 'yearsum'), ('cbs.series.271307', 'yearsum'), ('cbs.series.271314', 'yearsum')])
cl = [str(y) for y in range(2019, 2026)]; cv = cis('271314', cl)
m = sorted(CI['271314']['points'])[-24:]
for k in ('271307', '271309', '271311'): assert all(p in CI[k]['points'] for p in m), k
def mv(k): return [round(CI[k]['points'][p]) for p in m]
hhm, clm, otm, tm = mv('271309'), mv('271311'), mv('271307'), mv('271314')
rsm = [t - a1 - b1 - c1 for t, a1, b1, c1 in zip(tm, hhm, clm, otm)]
add(id='w1_wholesale_monthly', wave=1, page='wholesale.html', page_label='סיטונאות והפצה', where='בפרק "יבוא סחורות לפי שימוש", כקו חודשי מתחת לצילום של 2025',
    section={'type': 'chart', 'kind': 'stack', 'title': 'יבוא מוצרים לצריכה שוטפת לפי קטגוריה, חודש אחרי חודש',
             'sub': f'מיליוני ₪ בחודש, נתונים מקוריים, 24 החודשים האחרונים (עד {m[-1][5:]}.{m[-1][:4]}). "לא מפורט" = הסך פחות הקטגוריות (חישוב), בעיקר מזון ותרופות שהלמ"ס לא מפרסמת בנפרד.', 'labels': [f'{p[5:]}.{p[2:4]}' for p in m], 'unit': 'מיליוני ₪', 'dec': 0, 'axdec': 0, 'table': 'none', 'totName': 'סך צריכה שוטפת',
             'series': [{'n': 'הלבשה והנעלה', 'c': C['d'], 'v': clm}, {'n': 'כלי בית', 'c': C['c'], 'v': hhm}, {'n': 'אחר', 'c': '#7FC933', 'v': otm}, {'n': 'לא מפורט', 'c': '#7D7A71', 'v': rsm}],
             'cap': 'הלמ"ס, יבוא סחורות: מוצרים לצריכה שוטפת לפי קבוצות (271307, 271309, 271311; סך 271314), חודשי 🟢',
             'read': f'בשנה מלאה זה ₪{f1(cv[-1])} מיליארד ב-2025 מול ₪{f1(cv[0])} מיליארד ב-2019 (חישוב). בהלבשה והנעלה יש שני שיאים בשנה, בפברואר–מרץ וביולי–ספטמבר, לפני פסח ולפני החגים והחזרה ללימודים. השפל הוא במאי–יוני ובנובמבר–דצמבר.'},
    series=[('cbs.series.271309', 'raw'), ('cbs.series.271311', 'raw'), ('cbs.series.271307', 'raw'), ('cbs.series.271314', 'raw')])
vl2 = [str(y) for y in range(2019, 2026)]
vac = [round(sum(months(SER['643922'], int(y))) / len(months(SER['643922'], int(y)))) for y in vl2]
lm = last_month(SER['643922']); vac26 = months(SER['643922'], 2026)
add(id='w1_bs_vacancies', wave=1, page='business-services.html', page_label='שירותים עסקיים', where='אחרי "משרות שכיר לפי ענף"',
    section={'type': 'chart', 'kind': 'line', 'title': 'משרות פנויות בשירותים עסקיים',
             'sub': f'ממוצע חודשי בשנה, ענפים L+M+N (נדל"ן, שירותים מקצועיים, מדעיים, טכניים ותמיכה). 2026 (ינואר–{lm[5:]}): {f0(sum(vac26) / len(vac26))} בממוצע.', 'labels': vl2, 'unit': 'משרות פנויות', 'dec': 0, 'axdec': 0, 'table': 'avg', 'avgWhy': 'מלאי חודשי, לא מצטבר', 'trend': True,
             'series': [{'n': 'משרות פנויות', 'c': C['d'], 'v': vac}],
             'cap': 'הלמ"ס, סקר משרות פנויות (643922, חודשי, אומדן מנופח) 🟢; ממוצע שנתי (חישוב)',
             'read': f'ב-2025 חיפשו בענף {f0(vac[-1])} עובדים בממוצע בחודש, מול {f0(max(vac))} בשיא של {vl2[vac.index(max(vac))]} (חישוב). זה מדד מקדים: הביקוש לעובדים זז לפני השכר ולפני מספר המשרות.'},
    series=[('cbs.series.643922', 'yearavg')])
VS = json.load(open(os.path.join(ROOT, 'gen', 'additions', '_vacancies_source.json'), encoding='utf8'))
IND = [('664788', 'תעשייה, כרייה, חשמל ומים'), ('643916', 'בינוי'), ('643917', 'מסחר סיטוני וקמעוני'), ('643918', 'תחבורה, אחסנה ודואר'), ('643919', 'אירוח ואוכל'),
       ('643920', 'מידע ותקשורת'), ('643921', 'פיננסים וביטוח'), ('643922', 'נדל"ן ושירותים מקצועיים ותמיכה'), ('643923', 'חינוך'), ('643924', 'בריאות ורווחה'), ('643925', 'אמנויות, בידור ושירותים אחרים')]
lmv = max(VS['91018']['points']); nv = int(lmv[5:])
def vavg(k, y): v = [VS[k]['points'][f'{y}-{m:02d}'] for m in range(1, nv + 1) if f'{y}-{m:02d}' in VS[k]['points'] and f'{2025 if y == 2026 else 2026}-{m:02d}' in VS[k]['points']]; return sum(v) / len(v)
vrows = []
for k, nm in IND:
    a25, a26 = vavg(k, 2025), vavg(k, 2026); g = pc(a26, a25)
    vrows.append({'n': nm, 'a': round(a25), 'b': round(a26), 'g': round(g, 1), 't': 'ביקוש עולה' if g > 2 else ('ביקוש יורד' if g < -2 else 'יציב')})
vrows.sort(key=lambda r: -r['g'])
t25, t26 = vavg('91018', 2025), vavg('91018', 2026)
up = [r['n'] for r in vrows if r['t'] == 'ביקוש עולה']; dn = [r['n'] for r in vrows if r['t'] == 'ביקוש יורד']
add(id='w1_bs_vacancies_by_industry', wave=1, page='business-services.html', page_label='שירותים עסקיים', where='מתחת לגרף המשרות הפנויות, אותו פרק',
    section={'type': 'table', 'title': f'איפה הביקוש לעובדים עולה ואיפה יורד: משרות פנויות לפי ענף',
             'sub': f'ממוצע חודשי של משרות פנויות, ינואר–{nv:02d} 2026 מול אותם חודשים ב-2025. "ביקוש עולה" = יותר מ-2%, "יורד" = פחות מ-2%−. ממוין מהעלייה הגדולה לירידה הגדולה.',
             'filt': 't', 'filtL': 'מגמה',
             'cols': [{'h': 'ענף', 'k': 'n'}, {'h': f'2025 (I–{nv})', 'k': 'a', 'num': True, 'dec': 0}, {'h': f'2026 (I–{nv})', 'k': 'b', 'num': True, 'dec': 0}, {'h': 'שינוי %', 'k': 'g', 'num': True, 'dec': 1}, {'h': 'מגמה', 'k': 't'}],
             'rows': vrows, 'total': {'n': 'כלל המשק', 'a': round(t25), 'b': round(t26), 'g': round(pc(t26, t25), 1), 't': '', '_isT': True},
             'cap': 'הלמ"ס, סקר משרות פנויות לפי ענף (643916–643925, 664788; כלל המשק 91018), חודשי, אומדן מנופח, נמשך מהמקור ב-18.12.2026 🟢; ממוצעים ושינויים (חישוב). שורת "כלל המשק" היא הסדרה הרשמית ולא סכום הענפים (חסרים חקלאות ומינהל ציבורי).',
             'read': f'בכלל המשק המשרות הפנויות {"עלו" if t26 >= t25 else "ירדו"} ב-{f1(abs(pc(t26, t25)))}% (חישוב). ביקוש עולה: {", ".join(up) if up else "אין"}. ביקוש יורד: {", ".join(dn) if dn else "אין"}.'},
    series=[('cbs.series.' + k, 'raw') for k, _ in IND] + [('cbs.series.91018', 'raw')])
VO = json.load(open(os.path.join(ROOT, 'gen', 'additions', '_vacancies_occ_source.json'), encoding='utf8'))
orows = []; oskip = []
for k, d in VO.items():
    P_ = d['points']; mm = [m for m in range(1, nv + 1) if f'2025-{m:02d}' in P_ and f'2026-{m:02d}' in P_]
    if len(mm) < nv - 2: oskip.append(d['name']); continue
    a25 = sum(P_[f'2025-{m:02d}'] for m in mm) / len(mm); a26 = sum(P_[f'2026-{m:02d}'] for m in mm) / len(mm)
    g = round(pc(a26, a25), 1) if a25 else 0
    orows.append({'n': d['name'].replace('מקצויים', 'מקצועיים'), 'a': round(a25), 'b': round(a26), 'sh': 0, 'g': round(g, 1), 't': 'ביקוש עולה' if g > 2 else ('ביקוש יורד' if g < -2 else 'יציב')})
ot26 = vavg('643922', 2026)
for r in orows: r['sh'] = round(r['b'] / ot26 * 100, 1)
orows.sort(key=lambda r: -r['b'])
oup = [r['n'] for r in orows if r['t'] == 'ביקוש עולה']; odn = [r['n'] for r in orows if r['t'] == 'ביקוש יורד']
add(id='w1_bs_vacancies_by_occupation', wave=1, page='business-services.html', page_label='שירותים עסקיים', where='מתחת לגרף המשרות הפנויות, לפני הטבלה לפי ענף',
    section={'type': 'table', 'title': 'אילו עובדים מחפשים בשירותים העסקיים: משרות פנויות לפי סוג משרה',
             'sub': f'ממוצע חודשי של משרות פנויות בענף (נדל"ן, שירותים מקצועיים ושירותי ניהול ותמיכה), לפי קבוצת משלח יד, ינואר–{nv:02d} 2026 מול אותם חודשים ב-2025. ממוין מהקבוצה הגדולה לקטנה.',
             'filt': 't', 'filtL': 'מגמה',
             'cols': [{'h': 'סוג משרה', 'k': 'n'}, {'h': f'2025 (I–{nv})', 'k': 'a', 'num': True, 'dec': 0}, {'h': f'2026 (I–{nv})', 'k': 'b', 'num': True, 'dec': 0}, {'h': '% מהענף', 'k': 'sh', 'num': True, 'dec': 1}, {'h': 'שינוי %', 'k': 'g', 'num': True, 'dec': 1}, {'h': 'מגמה', 'k': 't'}],
             'rows': orows, 'total': {'n': 'כל הענף', 'a': round(vavg('643922', 2025)), 'b': round(ot26), 'sh': 100.0, 'g': round(pc(ot26, vavg('643922', 2025)), 1), 't': '', '_isT': True},
             'cap': 'הלמ"ס, סקר משרות פנויות, מספר משרות פנויות לפי משלח יד וענף, ענף L+M+N (631626, 631641, 631656, 631671, 631701, 631716, 631731; סך הענף 643922), אומדן מנופח, נמשך מה-API ב-18.12.2026 🟢; ממוצעים ושינויים (חישוב). שורת "כל הענף" היא הסדרה הרשמית; ההפרש מסכום הקבוצות הוא מנהלים ומשלח יד לא ידוע' + (f' (לא מוצגים בגלל חודשים חסרים: {", ".join(oskip)})' if oskip else '') + '.',
             'read': f'הקבוצה הגדולה: {orows[0]["n"]}, {f0(orows[0]["sh"])}% מהמשרות הפנויות בענף (חישוב). ביקוש עולה: {", ".join(oup) if oup else "אין"}. ביקוש יורד: {", ".join(odn) if odn else "אין"}.'},
    series=[('cbs.series.' + k, 'raw') for k in VO] + [('cbs.series.643922', 'raw')])
import csv as _csv
UE = {}
for r in _csv.DictReader(open('/tmp/boi/LBM.csv', encoding='utf8')):
    if r['SERIES_CODE'] in ('UE_M_SA', 'UE_R_M_SA') and r['OBS_VALUE']: UE.setdefault(r['SERIES_CODE'], {})[r['TIME_PERIOD']] = float(r['OBS_VALUE'])
um = sorted(p for p in UE['UE_M_SA'] if p >= '2019-01' and p in VS['91018']['points'])
UEV = [('2020-03', 'קורונה'), ('2022-04', 'העלאות ריבית'), ('2023-10', '7.10'), ('2025-06', 'עם כלביא')]
add(id='w1_bs_unemployed_vs_vacancies', wave=1, page='business-services.html', page_label='שירותים עסקיים', where='בראש פרק המשרות, לפני גרף המשרות הפנויות',
    section={'type': 'chart', 'kind': 'line', 'title': 'מובטלים מול משרות פנויות בכל המשק',
             'sub': f'אלפים, חודשי, {um[0][5:]}.{um[0][:4]}–{um[-1][5:]}.{um[-1][:4]}. מובטלים: סקר כוח אדם, מנוכה עונתיות. משרות פנויות: אומדן מנופח, נתונים מקוריים. חודש בלי נתון באחת הסדרות לא מוצג.', 'labels': [f'{p[5:]}.{p[2:4]}' for p in um], 'unit': 'אלפים', 'dec': 1, 'axdec': 0, 'table': 'none', 'trend': True,
             'events': [{'i': um.index(p), 't': t} for p, t in UEV if p in um],
             'series': [{'n': 'מובטלים', 'c': C['e'], 'v': [round(UE['UE_M_SA'][p], 1) for p in um]}, {'n': 'משרות פנויות', 'c': C['a'], 'v': [round(VS['91018']['points'][p] / 1000, 1) for p in um]}],
             'cap': 'בנק ישראל, שוק העבודה (UE_M_SA, UE_R_M_SA) והלמ"ס, סקר משרות פנויות (91018) 🟢. מקבלי דמי אבטלה (ביטוח לאומי) ודורשי עבודה (שירות התעסוקה) אין בסדרות הפתוחות שיש לנו; הקובץ של שירות התעסוקה ב-data.gov.il עודכן לאחרונה ב-2023.',
             'read': f'ב-{um[-1][5:]}.{um[-1][:4]} היו {f1(UE["UE_M_SA"][um[-1]])} אלף מובטלים ו-{f1(VS["91018"]["points"][um[-1]] / 1000)} אלף משרות פנויות, ושיעור האבטלה {f1(UE["UE_R_M_SA"][um[-1]])}% (חישוב). כשהמשרות הפנויות מתקרבות למספר המובטלים, השוק צפוף והשכר נלחץ למעלה. בקורונה המובטלים זינקו ל-{f0(max(UE["UE_M_SA"][p] for p in um if p[:4] == "2020"))} אלף והמשרות הפנויות צנחו ל-{f1(min(VS["91018"]["points"][p] for p in um if p[:4] == "2020") / 1000)} אלף; אחרי 7.10 המשרות הפנויות ירדו ל-{f1(min(VS["91018"]["points"][p] for p in um if "2023-10" <= p <= "2024-03") / 1000)} אלף (חישוב).'},
    series=[('boi.lbm.ue_m_sa', 'raw'), ('cbs.series.91018', 'raw')])
SX = {k: v['points'] for k, v in json.load(open('gen/additions/_services_exports_source.json')).items()}
hm = sorted(set.intersection(*[set(v) for v in SX.values()]))
c_ht = [round(SX['84383'][p]) for p in hm]; c_bo = [round(SX['84378'][p] - SX['84383'][p]) for p in hm]; c_tr = [round(SX['84386'][p]) for p in hm]
c_ot = [round(SX['84373'][p] - SX['84378'][p] - SX['84386'][p]) for p in hm]; c_st = [round(SX['84371'][p] - SX['84373'][p]) for p in hm]
assert min(c_bo + c_ot + c_st) >= 0, 'negative residual'
sh = lambda v: v[-1] / SX['84371'][hm[-1]] * 100
add(id='w1_hitech_monthly', wave=1, page='hitech.html', page_label='הייטק ויצוא', where='בפרק "יצוא ענפי ההייטק", כמבט חודשי מתחת לגרף השנתי',
    section={'type': 'chart', 'kind': 'stack', 'title': 'יצוא השירותים, חודש אחרי חודש, לפי סוג שירות',
             'sub': f'מיליוני $ בחודש, מנוכה עונתיות, {hm[0][5:]}.{hm[0][:4]}–{hm[-1][5:]}.{hm[-1][:4]}. "שירותים עסקיים אחרים", "תחבורה ואחר" ו"חברות הזנק" מחושבים כהפרש בין סדרות הלמ"ס (חישוב).', 'labels': [f'{p[5:]}.{p[2:4]}' for p in hm], 'unit': 'מיליוני $', 'dec': 0, 'axdec': 0, 'table': 'none', 'totName': 'יצוא שירותים, סך',
             'series': [{'n': 'הייטק', 'c': C['a'], 'v': c_ht}, {'n': 'שירותים עסקיים אחרים', 'c': C['d'], 'v': c_bo}, {'n': 'חברות הזנק', 'c': C['c'], 'v': c_st},
                        {'n': 'תיירות', 'c': C['b'], 'v': c_tr}, {'n': 'תחבורה ואחר', 'c': '#7D7A71', 'v': c_ot}],
             'cap': 'הלמ"ס, יצוא שירותים, לוח 1, מנוכה עונתיות: סך (84371), סך ללא חברות הזנק (84373), שירותים עסקיים (84378), מזה הייטק (84383), תיירות (84386) 🟢; הפרשים (חישוב). הסכום בכל חודש = הסך הרשמי.',
             'read': f'ב-{hm[-1][5:]}.{hm[-1][:4]}: הייטק {f0(sh(c_ht))}% מיצוא השירותים, שירותים עסקיים אחרים {f0(sh(c_bo))}%, חברות הזנק {f0(sh(c_st))}%, תיירות {f0(sh(c_tr))}% (חישוב). התיירות ירדה מ-${f0(c_tr[0])} מיליון ב-{hm[0][5:]}.{hm[0][:4]} ל-${f0(c_tr[-1])} מיליון.'},
    series=[('cbs.series.84371', 'raw'), ('cbs.series.84383', 'raw'), ('cbs.series.84386', 'raw')])

# ---------- wave 2 ----------
q = sorted(p for p in SER['58998'] if p >= '2019')
def ql(p): return f'Q{p[-1]} {p[:4]}'
add(id='w2_gov_debt', wave=2, page='government.html', page_label='ממשלה והכנסת', where='בפרק "ביצוע התקציב והחוב", רבעוני במקום שנתי',
    section={'type': 'chart', 'kind': 'stack', 'title': 'חוב הממשלה לפי מחזיק: מקומי וזר',
             'sub': f'מיליארדי ₪, סוף רבעון, {ql(q[0])}–{ql(q[-1])}. הסכום בכל רבעון = החוב הממשלתי.', 'labels': [ql(p) for p in q], 'unit': 'מיליארדי ₪', 'dec': 0, 'axdec': 0, 'table': 'stock', 'totName': 'חוב ממשלתי',
             'series': [{'n': 'מחזיקים מקומיים', 'c': C['a'], 'v': [round(SER['59001'][p] / 1000) for p in q]}, {'n': 'מחזיקים זרים', 'c': C['b'], 'v': [round(SER['59016'][p] / 1000) for p in q]}],
             'cap': 'הלמ"ס, SDDS PLUS: חוב ממשלתי (58998, 59001, 59016, רבעוני) 🟢',
             'events': [{'i': [ql(p) for p in q].index(l), 't': t} for l, t in (('Q1 2020', 'קורונה'), ('Q2 2022', 'העלאות ריבית'), ('Q4 2023', '7.10'), ('Q2 2025', 'עם כלביא')) if l in [ql(p) for p in q]],
             'read': f'החוב עלה מ-₪{f0(SER["58998"][q[0]] / 1000)} מיליארד ל-₪{f0(SER["58998"][q[-1]] / 1000)} מיליארד ({"+" if SER["58998"][q[-1]] > SER["58998"][q[0]] else "−"}{f1(abs(pc(SER["58998"][q[-1]], SER["58998"][q[0]])))}%, חישוב). חלק הזרים: {f1(SER["59016"][q[-1]] / SER["58998"][q[-1]] * 100)}% ברבעון האחרון.'},
    series=[('cbs.series.59001', 'raw'), ('cbs.series.59016', 'raw')])
import csv as _csv2
DA = {}
BD = json.load(open(os.path.join(ROOT, 'gen', 'additions', '_business_debt_source.json'), encoding='utf8'))['series']
for c in ('CRA_OUT_0186', 'CRA_OUT_0204'): DA[c] = BD[c]['points']
FL = 'CRA_OUT_0659'
def brsum(br, p): return sum(v['points'].get(p, 0) for v in BD.values() if v['branch'] == br)
qn = [p for p in q if p in DA['CRA_OUT_0186'] and p in DA['CRA_OUT_0204'] and p in BD[FL]['points']]
for p in BD[FL]['points']: assert abs(brsum('F', p) + brsum('L', p) - BD[FL]['points'][p]) < 0.5, p
gq, bq, hq = [round(SER['58998'][p] / 1000) for p in qn], [round(DA['CRA_OUT_0186'][p]) for p in qn], [round(DA['CRA_OUT_0204'][p]) for p in qn]
add(id='w2_nonbank_govdebt', wave=2, page='nonbank-credit.html', page_label='אשראי חוץ-בנקאי', where='בפרק "האשראי שאינו מבנק", כרקע',
    section={'type': 'chart', 'kind': 'line', 'title': 'החוב הממשלתי מול האשראי לעסקים ולמשקי הבית',
             'sub': f'מיליארדי ₪, סוף רבעון, {ql(qn[0])}–{ql(qn[-1])}. שלושת הלווים הגדולים במשק: הממשלה, המגזר העסקי ומשקי הבית.', 'labels': [ql(p) for p in qn], 'unit': 'מיליארדי ₪', 'dec': 0, 'axdec': 0, 'table': 'avg', 'avgWhy': 'יתרות, לא מצטברות', 'trend': True,
             'series': [{'n': 'חוב ממשלתי', 'c': C['e'], 'v': gq}, {'n': 'אשראי למגזר העסקי', 'c': C['a'], 'v': bq}, {'n': 'אשראי למשקי בית', 'c': C['c'], 'v': hq}, {'n': 'מזה בעסקי: בינוי ונדל"ן', 'c': C['b'], 'v': [round(BD[FL]['points'][p]) for p in qn]}],
             'cap': 'הלמ"ס, SDDS PLUS: חוב ממשלתי (58998) ובנק ישראל, חוב לא סחיר וסחיר של המגזר הפרטי (CRA_OUT_0186 עסקי, CRA_OUT_0204 משקי בית, CRA_OUT_0659 בינוי ונדל"ן) 🟢. הפירוק לענפים מתפרסם עד Q1 2026, ולכן הגרף נגמר שם.',
             'read': f'מאז {ql(qn[0])}: החוב הממשלתי +{f0(pc(gq[-1], gq[0]))}%, האשראי לעסקים +{f0(pc(bq[-1], bq[0]))}%, האשראי למשקי בית +{f0(pc(hq[-1], hq[0]))}% (חישוב). כשהממשלה לווה מהר יותר מהעסקים, היא לוקחת חלק גדל מהכסף של המוסדיים, וזה הכסף שהאשראי החוץ-בנקאי מתחרה עליו.'},
    series=[('cbs.series.58998', 'raw'), ('boi.debt_agg.cra_out_0186', 'raw'), ('boi.debt_agg.cra_out_0204', 'raw'), ('boi.debt_agg.cra_out_0659', 'raw')])
_fl0, _fl1 = BD[FL]['points'][qn[0]], BD[FL]['points'][qn[-1]]
ADD[-1]['section']['read'] += f' בתוך האשראי העסקי, בינוי ונדל"ן עלו מ-₪{f0(_fl0)} ל-₪{f0(_fl1)} מיליארד (+{f0(pc(_fl1, _fl0))}%), ועכשיו הם {f0(_fl1 / DA["CRA_OUT_0186"][qn[-1]] * 100)}% מכל האשראי לעסקים (חישוב).'
bq4 = sorted(p for p in BD[FL]['points'] if p.endswith('Q4')) + [max(BD[FL]['points'])]
BR = [('FL', 'נדל"ן', C['b']), ('CRA_OUT_0664', 'פיננסים וביטוח', C['d']), ('CRA_OUT_0660', 'מסחר', C['a']), ('CRA_OUT_0656', 'תעשייה', C['c']),
      ('CRA_OUT_0665', 'שירותים עסקיים ואחרים', '#D3B11C'), ('CRA_OUT_0657', 'חשמל ומים', C['e'])]
def brv(k, p): return BD[FL]['points'][p] if k == 'FL' else (brsum(k, p) if k in ('F', 'L') else BD[k]['points'][p])
ALLB = [f'CRA_OUT_0{n}' for n in range(654, 668)]
def ballt(p): return sum(BD[c]['points'][p] for c in ALLB)
bser = [{'n': n_, 'c': c_, 'v': [round(brv(k, p), 1) for p in bq4]} for k, n_, c_ in BR]
bser.append({'n': 'אחר', 'c': '#7D7A71', 'v': [round(ballt(p) - sum(brv(k, p) for k, _, _ in BR), 1) for p in bq4]})
assert min(bser[-1]['v']) > 0
_g = lambda k: pc(brv(k, bq4[-1]), brv(k, bq4[0]))
add(id='w2_business_debt_by_industry', wave=2, page='nonbank-credit.html', page_label='אשראי חוץ-בנקאי', where='מתחת לגרף החוב הממשלתי מול האשראי, אותו פרק',
    section={'type': 'chart', 'kind': 'stack', 'title': 'לאן הולך החוב העסקי: אשראי לעסקים לפי ענף',
             'sub': f'מיליארדי ₪, יתרה בסוף כל שנה (Q4); הנקודה האחרונה {ql(bq4[-1])}. כל מקורות האשראי: בנקים, מוסדיים, אג"ח, כרטיסי אשראי וחו"ל. נדל"ן = בינוי ונדל"ן יחד. "אחר" = תחבורה, תקשורת, אירוח, חקלאות, כרייה, מים, שירותים ציבוריים וענף לא ידוע.', 'labels': [p[:4] if p.endswith('Q4') else ql(p) + '*' for p in bq4], 'unit': 'מיליארדי ₪', 'dec': 0, 'axdec': 0, 'partialLast': True, 'table': 'stock', 'totName': 'סך אשראי לעסקים',
             'series': bser,
             'cap': 'בנק ישראל, DEBT_AGG: חוב המגזר העסקי לפי ענף (CRA_OUT_0654–0667; בינוי ונדל"ן מסכום הסדרות לפי מלווה של ענפי F ו-L, תואם ל-CRA_OUT_0659), הורד ב-18.12.2026 🟢; "אחר" = הסך פחות הענפים המוצגים (חישוב).',
             'read': f'מ-{bq4[0][:4]} עד {ql(bq4[-1])}: נדל"ן (כולל בינוי) +{f0(_g("FL"))}%, פיננסים +{f0(_g("CRA_OUT_0664"))}%, תעשייה +{f0(_g("CRA_OUT_0656"))}% (חישוב). בינוי ונדל"ן יחד הם {f0((brv("F", bq4[-1]) + brv("L", bq4[-1])) / ballt(bq4[-1]) * 100)}% מהחוב העסקי, מול {f0((brv("F", bq4[0]) + brv("L", bq4[0])) / ballt(bq4[0]) * 100)}% ב-{bq4[0][:4]}. מתוך הגידול של ₪{f0(ballt(bq4[-1]) - ballt(bq4[0]))} מיליארד בחוב העסקי, ₪{f0(brv("F", bq4[-1]) + brv("L", bq4[-1]) - brv("F", bq4[0]) - brv("L", bq4[0]))} מיליארד, {f0((brv("F", bq4[-1]) + brv("L", bq4[-1]) - brv("F", bq4[0]) - brv("L", bq4[0])) / (ballt(bq4[-1]) - ballt(bq4[0])) * 100)}%, הלכו לבנייה ולנדל"ן (חישוב).'},
    series=[('boi.debt_agg.' + c.lower(), 'raw') for c in ALLB])
el = [str(y) for y in range(2015, 2026) if str(y) in SER['650256']]
oth = [round(SER['650256'][y] - SER['650267'][y] - SER['650265'][y] - SER['650388'][y] - SER['650268'][y]) for y in el]
add(id='w2_energy_final', wave=2, page='energy.html', page_label='אנרגיה, דלק וחשמל', where='פרק חדש ליד "ממה מייצרים חשמל"',
    section={'type': 'chart', 'kind': 'stack', 'title': 'כל האנרגיה שהמשק צורך, לפי סוג',
             'sub': 'אלפי טון שווה ערך נפט (שעט"ן) בשנה, צריכה סופית. "אחר" = פחם, פסולת וחימום סולרי (חישוב: סך פחות הרכיבים).', 'labels': el, 'unit': 'אלפי שעט"ן', 'dec': 0, 'axdec': 0, 'table': 'flow', 'totName': 'צריכה סופית',
             'series': [{'n': 'מוצרי נפט', 'c': C['b'], 'v': [round(SER['650388'][y]) for y in el]}, {'n': 'חשמל', 'c': C['a'], 'v': [round(SER['650267'][y]) for y in el]},
                        {'n': 'גז טבעי', 'c': C['c'], 'v': [round(SER['650265'][y]) for y in el]}, {'n': 'מתחדשת', 'c': '#7FC933', 'v': [round(SER['650268'][y]) for y in el]}, {'n': 'אחר', 'c': '#7D7A71', 'v': oth}],
             'cap': 'הלמ"ס, מאזן האנרגיה של ישראל (650256, 650388, 650267, 650265, 650268) 🟢',
             'read': f'ב-{el[-1]} מוצרי הנפט היו {f0(SER["650388"][el[-1]] / SER["650256"][el[-1]] * 100)}% מהאנרגיה שהמשק צרך, והחשמל {f0(SER["650267"][el[-1]] / SER["650256"][el[-1]] * 100)}% (חישוב). אנרגיה מתחדשת בשימוש ישיר הייתה רק {f1(SER["650268"][el[-1]] / SER["650256"][el[-1]] * 100)}% ({int(SER["650268"][el[-1]])} ÷ {f0(int(SER["650256"][el[-1]]))} אלף שעט״ן), מול {f1(SER["650268"][el[0]] / SER["650256"][el[0]] * 100)}% ב-{el[0]} (חישוב). במדינה שמשית כמו ישראל זה נמוך מאוד ביחס לפוטנציאל. החשמל מפאנלים סולאריים נספר בתוך החשמל, ולכן החלק הסולארי בפועל גבוה יותר, אבל עדיין רחוק מהפוטנציאל (פרשנות 🟠). הדשבורד מדבר על חשמל, אבל רוב האנרגיה עדיין נשרפת בכבישים.'},
    series=[('cbs.series.650388', 'raw'), ('cbs.series.650267', 'raw'), ('cbs.series.650265', 'raw'), ('cbs.series.650268', 'raw')])
sec_tr = [round(SER['650390'][y]) for y in el]
sec_in = [round(SER['650389'][y] + SER['650425'][y] + SER['650435'][y] + SER['650411'][y] + SER['650680'][y] + SER['650831'][y]) for y in el]
sec_hh = [round(SER['650774'][y] + SER['650777'][y] + SER['650778'][y]) for y in el]
sec_ot = [round(SER['650256'][y]) - a1 - b1 - c1 for y, a1, b1, c1 in zip(el, sec_tr, sec_in, sec_hh)]
assert all(x > 0 for x in sec_ot), sec_ot
add(id='w2_energy_by_sector', wave=2, page='energy.html', page_label='אנרגיה, דלק וחשמל', where='מתחת לגרף האנרגיה לפי סוג, אותו פרק',
    section={'type': 'chart', 'kind': 'stack', 'title': 'מי צורך את האנרגיה: תחבורה, תעשייה, משקי בית ומסחר',
             'sub': 'אלפי שעט"ן בשנה, צריכה סופית לפי מגזר. "מסחר, שירותים ואחר" = הסך פחות שלושת המגזרים (חישוב), וכולל חקלאות ואת הגז הטבעי, שהמאזן לא משייך בו למגזר.', 'labels': el, 'unit': 'אלפי שעט"ן', 'dec': 0, 'axdec': 0, 'table': 'flow', 'totName': 'צריכה סופית',
             'series': [{'n': 'תחבורה', 'c': C['b'], 'v': sec_tr}, {'n': 'תעשייה', 'c': C['d'], 'v': sec_in}, {'n': 'משקי בית', 'c': C['a'], 'v': sec_hh}, {'n': 'מסחר, שירותים ואחר', 'c': C['c'], 'v': sec_ot}],
             'cap': 'הלמ"ס, מאזן האנרגיה: צריכה סופית לפי מגזר (תחבורה 650390; תעשייה 650389, 650425, 650435, 650411, 650680, 650831; משקי בית 650774, 650777, 650778; סך 650256) 🟢; סכומים ושארית (חישוב)',
             'read': f'ב-{el[-1]}: תחבורה {f0(sec_tr[-1] / SER["650256"][el[-1]] * 100)}%, משקי בית {f0(sec_hh[-1] / SER["650256"][el[-1]] * 100)}%, תעשייה {f0(sec_in[-1] / SER["650256"][el[-1]] * 100)}% מהאנרגיה (חישוב). צריכת משקי הבית עלתה מאז {el[0]} ב-{f1(pc(sec_hh[-1], sec_hh[0]))}%, מ-{f0(sec_hh[0])} ל-{f0(sec_hh[-1])} אלף שעט״ן ({f0(sec_hh[-1])} ÷ {f0(sec_hh[0])} = {sec_hh[-1] / sec_hh[0]:.3f}), הקצב המהיר מכל המגזרים: תחבורה {"+" if sec_tr[-1] >= sec_tr[0] else "−"}{f1(abs(pc(sec_tr[-1], sec_tr[0])))}%, תעשייה {"+" if sec_in[-1] >= sec_in[0] else "−"}{f1(abs(pc(sec_in[-1], sec_in[0])))}%, כלל הצריכה {"+" if SER["650256"][el[-1]] >= SER["650256"][el[0]] else "−"}{f1(abs(pc(SER["650256"][el[-1]], SER["650256"][el[0]])))}%. חלקם בצריכה עלה מ-{f1(sec_hh[0] / round(SER["650256"][el[0]]) * 100)}% ל-{f0(sec_hh[-1] / round(SER["650256"][el[-1]]) * 100)}% (חישוב). מספר העסקים לא נמצא בסדרות הפתוחות, ולכן אין כאן צריכה לעסק.'},
    series=[('cbs.series.650390', 'raw'), ('cbs.series.650389', 'raw'), ('cbs.series.650774', 'raw'), ('cbs.series.650777', 'raw'), ('cbs.series.650256', 'raw')])
HH = {y: float(v) for y, v in json.load(open('gen/additions/_households_source.json'))['924476']['points'].items()}
hy = [y for y in el if y in HH]
hrows = []
for i, y in enumerate(hy):
    e = SER['650774'][y] + SER['650777'][y] + SER['650778'][y]; per = e / HH[y] * 11.63
    hrows.append({'y': y, 'h': round(HH[y]), 'e': round(e), 'p': round(per, 2), 'g': round(pc(per, (SER['650774'][hy[0]] + SER['650777'][hy[0]] + SER['650778'][hy[0]]) / HH[hy[0]] * 11.63), 1)})
hrows.reverse()
add(id='w2_energy_per_household', wave=2, page='energy.html', page_label='אנרגיה, דלק וחשמל', where='מתחת לגרף "מי צורך את האנרגיה", אותו פרק',
    section={'type': 'table', 'title': 'כמה אנרגיה צורך משק בית: מספר משקי הבית מול הצריכה',
             'sub': f'משקי בית באלפים; צריכה סופית של משקי הבית באלפי שעט"ן; צריכה למשק בית במגה-וואט-שעה שווה ערך (1 שעט"ן = 11.63 מגוו"ש, חישוב). שינוי % מול {hy[0]}.',
             'cols': [{'h': 'שנה', 'k': 'y'}, {'h': 'משקי בית (אלפים)', 'k': 'h', 'num': True, 'dec': 0}, {'h': 'צריכת משקי הבית (אלפי שעט"ן)', 'k': 'e', 'num': True, 'dec': 0}, {'h': 'למשק בית (מגוו"ש)', 'k': 'p', 'num': True, 'dec': 2}, {'h': f'שינוי למשק בית מ-{hy[0]} %', 'k': 'g', 'num': True, 'dec': 1}],
             'rows': hrows,
             # explicit summary row, oldest to newest: the site-wide auto row assumes ascending years and read this newest-first table backwards (18.12.2026)
             'total': {'y': f'שינוי {hy[0]}→{hy[-1]}', 'h': ('+' if hrows[0]['h'] >= hrows[-1]['h'] else '−') + f1(abs(pc(hrows[0]['h'], hrows[-1]['h']))) + '%', 'e': ('+' if hrows[0]['e'] >= hrows[-1]['e'] else '−') + f1(abs(pc(hrows[0]['e'], hrows[-1]['e']))) + '%', 'p': ('+' if hrows[0]['p'] >= hrows[-1]['p'] else '−') + f1(abs(pc(hrows[0]['p'], hrows[-1]['p']))) + '%', 'g': '—'},
             'cap': 'הלמ"ס: משקי בית, סך הכל (924476); מאזן האנרגיה, צריכה סופית במשקי בית (650774, 650777, 650778) 🟢; צריכה למשק בית והמרה למגוו"ש (חישוב). מספר העסקים במסחר, בשירותים ובתעשייה לא מתפרסם כסדרה פתוחה במאגר הסדרות של הלמ"ס, ולכן אין כאן השוואה לעסק.',
             'read': f'ב-{hy[-1]}: {f0(HH[hy[-1]])} אלף משקי בית צרכו {f0(hrows[0]["e"])} אלף שעט"ן, כ-{f1(hrows[0]["p"])} מגוו"ש למשק בית, {"+" if hrows[0]["g"] >= 0 else ""}{f1(hrows[0]["g"])}% מול {hy[0]} (חישוב). מספר משקי הבית עלה ב-{f0(pc(HH[hy[-1]], HH[hy[0]]))}%; כלומר הצריכה גדלה גם בגלל יותר בתים וגם בגלל יותר צריכה לבית.'},
    series=[('cbs.series.924476', 'raw'), ('cbs.series.650774', 'raw'), ('cbs.series.650777', 'raw'), ('cbs.series.650778', 'raw')])
tl = [str(y) for y in range(2015, 2025) if str(y) in SER['800533']]
WG = {k: {y: float(v) for y, v in d['points'].items()} for k, d in json.load(open('gen/additions/_wages_source.json')).items()}
tw = [y for y in tl if y in WG['616046'] and y in WG['616874']]
ky = [y for y in WG['616046'] if y in WG['616874'] and y >= tw[0]]
ky.sort()
add(id='w2_edu_teachers', wave=2, page='education.html', page_label='חינוך', where='פרק חדש "מי מלמד ובכמה", אחרי "צפיפות ושעות הוראה"',
    section={'type': 'chart', 'kind': 'line', 'title': 'שכר המורים והגננות מול השכר הממוצע במשק',
             'sub': 'ש"ח בחודש, מחירים שוטפים. מורים: ממוצע למשרה מלאה. גני ילדים ושכר ממוצע במשק: ממוצע למשרת שכיר (כולל חלקיות), לפי ביטוח לאומי.', 'labels': ky, 'unit': '₪ בחודש', 'dec': 0, 'axdec': 0, 'table': 'avg', 'avgWhy': 'שכר, לא מצטבר', 'trend': True,
             'series': [{'n': 'מורה, משרה מלאה', 'c': C['a'], 'v': [round(SER['800533'][y]) if y in SER['800533'] else None for y in ky]},
                        {'n': 'שכר ממוצע במשק', 'c': '#7D7A71', 'v': [round(WG['616046'][y]) for y in ky]},
                        {'n': 'גני ילדים (ענף 850)', 'c': C['c'], 'v': [round(WG['616874'][y]) for y in ky]}],
             'cap': 'הלמ"ס: עובדי הוראה, שכר חודשי ממוצע ברוטו למשרה מלאה (800533); הסכם השכר: משרד האוצר, משרד החינוך והסתדרות המורים, נחתם 20.10.2022; תעסוקה ושכר לפי ביטוח לאומי, שכר למשרת שכיר: כלל המשק (616046), חינוך קדם-יסודי (616874) 🟢. שכר הגננות לבדן אינו מתפרסם; ענף גני הילדים כולל גם סייעות וצוות, ולכן הוא נמוך משכר גננת במשרה מלאה.',
             'read': f'ב-{ky[-1]}: משרה בענף גני הילדים ₪{f0(WG["616874"][ky[-1]])}, {f0(WG["616874"][ky[-1]] / WG["616046"][ky[-1]] * 100)}% מהשכר הממוצע במשק (₪{f0(WG["616046"][ky[-1]])}). מורה במשרה מלאה ב-{tl[-1]}: ₪{f0(SER["800533"][tl[-1]])}, {f0(SER["800533"][tl[-1]] / WG["616046"][tl[-1]] * 100)}% מהממוצע (חישוב). הבסיסים שונים: משרה מלאה מול משרת שכיר. איך לקרוא את שכר המורים: ₪{f0(SER["800533"][tl[-1]])} הוא שכר ברוטו שהומר למשרה מלאה, כולל ותק, גמולים ותוספות. מורה שעובד במשרה חלקית מקבל בפועל פחות מהמספר הזה. הקפיצה של {f1(pc(SER["800533"]["2023"], SER["800533"]["2022"]))}% ב-2023 מתאימה להסכם השכר שנחתם באוקטובר 2022: פעימה ראשונה בינואר 2023 (רטרואקטיבית מספטמבר 2022) ופעימה שנייה בספטמבר 2023.'},
    series=[('cbs.series.800533', 'raw'), ('cbs.series.616046', 'raw'), ('cbs.series.616874', 'raw')])
RD = {k: {y: float(v) for y, v in d['points'].items()} for k, d in json.load(open('gen/additions/_rnd_source.json')).items()}
rl = sorted(y for y in RD['622434'] if y >= '2015')
rg, rx = [round(RD['622436'][y] / 1000, 1) for y in rl], [round(RD['622435'][y] / 1000, 1) for y in rl]
rab, rdo = [round(RD['622439'][y] / 1000, 1) for y in rl], [round(RD['622440'][y] / 1000, 1) for y in rl]
rio = [round((RD['622438'][y] - RD['622439'][y] - RD['622440'][y]) / 1000, 1) for y in rl]
assert min(rio) >= 0
Y = rl[-1]; T = RD['622434'][Y]
add(id='w2_hitech_rnd', wave=2, page='hitech.html', page_label='הייטק ויצוא', where='בפרק "זוויות נסתרות"',
    section={'type': 'chart', 'kind': 'stack', 'title': 'מי מממן את המו"פ: המדינה, החברות והכסף מחו"ל',
             'sub': 'מיליארדי ₪ בשנה, מחירים שוטפים, מו"פ במגזר העסקי לפי מקור המימון. "מקורות עצמיים בארץ" כוללים גם הון שהחברות גייסו ממשקיעים, ובהם קרנות הון סיכון זרות, כי הלמ"ס סופרת כסף כזה כמימון עצמי של החברה. "פנימי, לא מפורט" = הסך הפנימי פחות שני הרכיבים (חישוב).', 'labels': rl, 'unit': 'מיליארדי ₪', 'dec': 1, 'table': 'flow', 'totName': 'סך מו"פ עסקי',
             'series': [{'n': 'מחברת האם בחו"ל', 'c': C['b'], 'v': rab}, {'n': 'מקורות עצמיים בארץ (כולל גיוסי הון)', 'c': C['d'], 'v': rdo}, {'n': 'פנימי, לא מפורט', 'c': '#7D7A71', 'v': rio},
                        {'n': 'גורמים חיצוניים לא ממשלתיים', 'c': C['a'], 'v': rx}, {'n': 'מימון ממשלתי', 'c': C['e'], 'v': rg}],
             'cap': 'הלמ"ס, מחקר ופיתוח עסקי לפי מימון: פנימי מקבוצת החברות בחו"ל (622439), ממקורות עצמיים בארץ (622440), פנימי סך (622438), חיצוני לא ממשלתי (622435), ממשלתי (622436, מהם רשות החדשנות 622437), סך (622434) 🟢; נבדק ב-18.12.2026 שהרכיבים מסתכמים לסך. הלמ"ס לא מפרסמת כמה מהגיוסים הגיעו מקרנות זרות.',
             'read': f'ב-{Y}: חברות האם בחו"ל מימנו ₪{f1(RD["622439"][Y] / 1000)} מיליארד ({f0(RD["622439"][Y] / T * 100)}%), המקורות העצמיים בארץ ₪{f1(RD["622440"][Y] / 1000)} מיליארד ({f0(RD["622440"][Y] / T * 100)}%), גורמים חיצוניים לא ממשלתיים ₪{f1(RD["622435"][Y] / 1000)} מיליארד ({f0(RD["622435"][Y] / T * 100)}%), והמדינה ₪{f1(RD["622436"][Y] / 1000)} מיליארד ({f1(RD["622436"][Y] / T * 100)}%), מהם רשות החדשנות ₪{f1(RD["622437"][Y] / 1000)} מיליארד (חישוב). במו"פ שהממשלה מבצעת בעצמה: ₪{f1(RD["621302"]["2023"] / 1000)} מיליארד ב-2023, ועוד ₪{f1(RD["621303"]["2023"] / 1000)} מיליארד באקדמיה.'},
    series=[('cbs.series.622434', 'raw'), ('cbs.series.622436', 'raw'), ('cbs.series.622438', 'raw'), ('cbs.series.622439', 'raw'), ('cbs.series.622440', 'raw')])
vy = [str(y) for y in range(2015, 2026) if str(y) in SER['71338']]
add(id='w2_cars_stock', wave=2, page='cars.html', page_label='רכב', where='בפרק "שוק הרכב בישראל: 4.2 מיליון", כאימות רשמי',
    section={'type': 'chart', 'kind': 'stack', 'title': 'כלי הרכב על הכביש: פרטיים ומשאיות',
             'sub': 'אלפים, מלאי כלי רכב מנועיים בשנה. מוצגים רק הפרטיים והמשאיות: סך כלי הרכב של הלמ"ס (71338) חוזר על אותו מספר, 3,840,104, ב-2021, 2022 ו-2023, ולכן לא ניתן לחשב ממנו "אחר".', 'labels': vy, 'unit': 'אלפים', 'dec': 0, 'axdec': 0, 'table': 'stock', 'totName': 'פרטי ומשאית',
             'series': [{'n': 'פרטי', 'c': C['a'], 'v': [round(SER['71345'][y] / 1000) for y in vy]}, {'n': 'משאית', 'c': C['b'], 'v': [round(SER['71402'][y] / 1000) for y in vy]}],
             'cap': 'הלמ"ס, כלי רכב מנועיים (71338, 71345, 71402) 🟢; הסך 71338 תקין ב-2024–2025 בלבד בטווח שבדקנו (נבדק מול ה-API ב-18.12.2026)',
             'read': f'{vy[-1]}: {f0(SER["71338"][vy[-1]] / 1000)} אלף כלי רכב, מהם {f0(SER["71345"][vy[-1]] / 1000)} אלף פרטיים (חישוב). המספר הרשמי לצד הספירה שלנו מהמאגר של משרד התחבורה.'},
    series=[('cbs.series.71345', 'raw'), ('cbs.series.71402', 'raw'), ('cbs.series.71338', 'raw')])
# tourism hotel nights: dropped 18.12.2026, the tourism page already shows nights by Israelis and tourists (bind that chart instead)
# ---------- write ----------
od = os.path.join(ROOT, 'gen', 'additions'); os.makedirs(od, exist_ok=True)
for a in ADD:
    p = os.path.join(od, a['id'] + '.json'); status = 'proposed'
    if os.path.exists(p): status = json.load(open(p, encoding='utf8')).get('status', 'proposed')  # a decision already taken survives a rebuild
    a['section']['id'] = 'x_' + a['id']; a['section']['nav'] = a['page_label']
    json.dump({**a, 'status': status, 'built': '18.12.2026'}, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# series files (series contract v1) for every series an addition reads
sd = os.path.join(ROOT, 'data', 'series'); made = 0
for a in ADD:
    for sid, tr in a['series']:
        p = os.path.join(sd, sid + '.json')
        if os.path.exists(p): continue
        if sid.startswith('cbs.price.'):
            c = sid.split('.')[2]; x = PRICE[c]; pts = [[q[0], q[1]] for q in x['points']]
            doc = {'id': sid, 'title': x['name'], 'unit': 'מדד, בבסיס ' + str(x.get('base') or ''), 'frequency': x['freq'],
                   'source': {'registry_id': '', 'publisher': 'הלשכה המרכזית לסטטיסטיקה', 'url': f'https://api.cbs.gov.il/index/data/price?id={c}&format=json&download=false', 'published': ''},
                   'license': 'open', 'param_type': 'price_index', 'overwrites': False, 'vintage': '18.12.2026', 'status': 'verified-source', 'points': pts}
        elif sid.startswith('boi.'):
            c = sid.split('.')[2].upper(); src_ = UE if c in UE else (DA if c in DA else {k_: v_['points'] for k_, v_ in BD.items()}); pts = sorted([q_, v] for q_, v in src_[c].items())
            doc = {'id': sid, 'title': ('LBM · ' if c in UE else 'DEBT_AGG · ') + c, 'unit': 'אלפים' if c == 'UE_M_SA' else ('מיליארדי ₪' if c not in UE else '%'), 'frequency': 'month',
                   'source': {'registry_id': '', 'publisher': 'בנק ישראל', 'url': f'https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/{"LBM" if c in UE else "DEBT_AGG"}/1.0/?c%5BSERIES_CODE%5D={c}&format=csv', 'published': ''},
                   'license': 'open', 'param_type': 'count', 'overwrites': False, 'vintage': '18.12.2026', 'status': 'verified-source', 'points': pts}
        elif sid.split('.')[2] in VS or sid.split('.')[2] in VO:
            continue  # written from the kept source file
        elif sid.split('.')[2] in WG or sid.split('.')[2] in RD or sid.split('.')[2] == '924476' or sid.split('.')[2] in SX or sid.split('.')[2] in US or sid.split('.')[2] in DMO:
            c = sid.split('.')[2]; X = WG if c in WG else (RD if c in RD else (SX if c in SX else (US if c in US else (DMO if c in DMO else {'924476': HH}))))
            doc = {'id': sid, 'title': c, 'unit': 'ש"ח' if c in WG else ('אלפים' if c == '924476' else ('מיליוני דולרים' if c in SX else ('דירות' if c == '574362' else ('חודשים' if c == '574500' else ('דירות' if c in DMO else 'מיליוני ש"ח'))))), 'frequency': 'month' if (c in SX or c in US or c in DMO) else 'year',
                   'source': {'registry_id': '', 'publisher': 'הלשכה המרכזית לסטטיסטיקה', 'url': f'https://apis.cbs.gov.il/series/data/list?id={c}&format=json&download=false', 'published': ''},
                   'license': 'open', 'param_type': 'amount', 'overwrites': False, 'vintage': '18.12.2026', 'status': 'verified-source', 'points': sorted([q, v] for q, v in X[c].items())}
        else:
            c = sid.split('.')[2]; m = META[c]
            doc = {'id': sid, 'title': m['name'], 'unit': m['unit'], 'frequency': {'שנה': 'year', 'רבע': 'quarter', 'חודש': 'month'}.get(m['freq'], m['freq']),
                   'source': {'registry_id': '', 'publisher': 'הלשכה המרכזית לסטטיסטיקה', 'url': f'https://apis.cbs.gov.il/series/data/list?id={c}&format=json&download=false', 'published': m['update']},
                   'license': 'open', 'param_type': 'amount', 'overwrites': False, 'vintage': '18.12.2026', 'status': 'verified-source', 'points': sorted([q, v] for q, v in SER[c].items())}
        json.dump(doc, open(p, 'w', encoding='utf8'), ensure_ascii=False); made += 1
print('new series files', made)
print(len(ADD), 'additions:', collections.Counter(a['wave'] for a in ADD))
