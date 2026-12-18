"""Plan B phase 3: build the proposed additions (waves 1 and 2 of the data-expansion plan).
Each addition = one engine chart section for an existing dashboard, built from official series.
Writes gen/additions/<id>.json (status: proposed | on | off), data/series for new series, and
gen/_preview_additions.json (the preview page config). Nothing here changes a live page.
Usage: python3 scripts/planb/additions.py --cbs-series DIR --cbs-price FILE"""
import json, os, sys, glob, re, argparse, collections
ap = argparse.ArgumentParser(); ap.add_argument('--cbs-series'); ap.add_argument('--cbs-price'); A = ap.parse_args()
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PRICE = json.load(open(A.cbs_price, encoding='utf8'))
NEED = {'574067', '674361', '574069', '574361', '574064', '271305', '271314', '643922', '84371', '84384', '90510', '90522',
        '58998', '59001', '59016', '63289', '63311', '63299', '63305', '650256', '650265', '650267', '650268', '650388', '238413',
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
lab, tel = price_vs('121410'); _, gen = price_vs('120010')
add(id='w1_telecom_prices', wave=1, page='telecom.html', page_label='תקשורת וסלולר', where='בפרק "הג׳יגה כמעט חינם", אחרי טבלת המחירונים',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחירי התקשורת לצרכן מול המדד הכללי',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}). טלפון, אינטרנט, טלוויזיה ומוצרי תקשורת.', 'labels': lab, 'unit': 'מדד',
             'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'תקשורת', 'c': C['a'], 'v': tel}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['121410', '120010']),
             'read': f'מחירי התקשורת ירדו ב-{f1(100 - tel[-1])}% מ-2015, בזמן שהמדד הכללי עלה ב-{f1(gen[-1] - 100)}% (חישוב). פער של {f1(gen[-1] - tel[-1])} נקודות: זו התחרות מאז הרפורמה, במספרים רשמיים.'},
    series=[('cbs.price.121410', 'avg'), ('cbs.price.120010', 'avg')])
lab, bus = price_vs('140665', '2021'); _, pt = price_vs('121335', '2021'); _, g21 = price_vs('120010', '2021')
inp_d = pr('451010'); ilab, iv = annual(inp_d, 'avg', list(range(2021, 2026))); inp = rebase(ilab, iv, '2021')
lab21 = [l for l in lab if l[:4] >= '2021']; k0 = lab.index('2021')
add(id='w1_transport_cost', wave=1, page='transport.html', page_label='תחבורה ציבורית', where='בפרק "מחיר הנסיעה מול עלות ההפעלה", במקום ההשוואה השנתית',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר הנסיעה מול עלות ההפעלה של האוטובוסים',
             'sub': f'מדד, 2021 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}). מדד התשומה מתחיל ב-2020.', 'labels': lab21, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'נסיעה באוטובוס', 'c': C['a'], 'v': bus[k0:]}, {'n': 'תחבורה ציבורית', 'c': C['c'], 'v': pt[k0:]},
                        {'n': 'תשומות אוטובוס בקו קבוע', 'c': C['b'], 'v': inp}, {'n': 'מדד כללי', 'c': C['gen'], 'v': g21[k0:]}],
             'cap': 'הלמ"ס, מדד המחירים לצרכן (140665, 121335, 120010) ומדד מחירי תשומה באוטובוסים בקווים קבועים (451010) 🟢; בסיס 2021 = 100 (חישוב)',
             'read': f'מאז 2021 עלות ההפעלה של אוטובוס עלתה ב-{f1(inp[-1] - 100)}%, והנסיעה לנוסע עלתה ב-{f1(bus[-1] - 100)}% (חישוב). את הפער סוגר הסבסוד של המדינה (פרשנות 🟠).'},
    series=[('cbs.price.140665', 'avg'), ('cbs.price.121335', 'avg'), ('cbs.price.451010', 'avg'), ('cbs.price.120010', 'avg')])
lab, wat = price_vs('120620')
add(id='w1_water_price', wave=1, page='water.html', page_label='מים וסביבה', where='בפרק "תעריף המים הביתי", מעל טבלת התעריפים',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר המים והביוב לבית מול המדד הכללי',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}).', 'labels': lab, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'מים וביוב', 'c': C['a'], 'v': wat}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['120620', '120010']),
             'read': f'המים והביוב לבית: {"+" if wat[-1] >= 100 else "−"}{f1(abs(wat[-1] - 100))}% מאז 2015, מול {f1(gen[-1] - 100)}% במדד הכללי (חישוב). התעריף נקבע ברגולציה, ולכן הוא זז במדרגות ולא כל חודש.'},
    series=[('cbs.price.120620', 'avg'), ('cbs.price.120010', 'avg')])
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
add(id='w1_media_adprice', wave=1, page='media.html', page_label='מדיה ופרסום', where='בפרק "מי הרוויח ומי הפסיד"',
    section={'type': 'chart', 'kind': 'line', 'title': 'מחיר מודעה בעיתונות מול המדד הכללי',
             'sub': f'מדד, 2015 = 100, ממוצע שנתי (2026 = ינואר–{LMP[:2]}).', 'labels': lab, 'unit': 'מדד', 'partialLast': True, 'axdec': 0, 'table': 'stock',
             'series': [{'n': 'מודעות בעיתונים ובכתבי עת', 'c': C['d'], 'v': ad}, {'n': 'מדד כללי', 'c': C['gen'], 'v': gen}],
             'cap': SRC_P(['190900', '120010']),
             'read': f'מחיר המודעה המודפסת: {"+" if ad[-1] >= 100 else "−"}{f1(abs(ad[-1] - 100))}% מ-2015 (חישוב). כשהקהל עובר לדיגיטל, העיתון מוכר פחות מודעות, ובמחיר שלא עומד בקצב המדד.'},
    series=[('cbs.price.190900', 'avg'), ('cbs.price.120010', 'avg')])
ny = [str(y) for y in YEARS]; new = SER['674361']; sec = SER['574069']
n, cN, pN = ytd(SER['574361'], 2026); _, cS, pS = ytd(SER['574064'], 2026)
add(id='w1_construction_sales', wave=1, page='construction.html', page_label='בנייה ותשתיות', where='פרק חדש ליד "התחלות בנייה לפי מחוז"',
    section={'type': 'chart', 'kind': 'stack', 'title': 'דירות שנמכרו: חדשות ויד שנייה',
             'sub': f'דירות בשנה. 2026 חלקית (ינואר–{n:02d}) ולכן לא בגרף: חדשות {f0(cN)} מול {f0(pN)}, יד שנייה {f0(cS)} מול {f0(pS)} בתקופה המקבילה.', 'labels': ny, 'unit': 'דירות', 'dec': 0, 'table': 'flow',
             'series': [{'n': 'חדשות', 'c': C['a'], 'v': [new[y] for y in ny]}, {'n': 'יד שנייה', 'c': C['c'], 'v': [sec[y] for y in ny]}],
             'cap': 'הלמ"ס, דירות בעסקאות נדל"ן (674361, 574069 שנתי; 574361, 574064 חודשי) 🟢',
             'read': f'ב-{ny[-1]} נמכרו {f0(new[ny[-1]])} דירות חדשות ו-{f0(sec[ny[-1]])} יד שנייה. מול התחלות הבנייה באותו מחוז, זה מראה אם ההיצע עונה לביקוש או נערם.'},
    series=[('cbs.series.674361', 'raw'), ('cbs.series.574069', 'raw')])
yl = [str(y) for y in range(2019, 2026)]
def ysum(k, ys): return [round(sum(months(SER[k], int(y))) / 1000, 1) for y in ys]
cur_, dur_ = ysum('271314', yl), ysum('271305', yl)
n, cD, pD = ytd(SER['271305'], 2026)
add(id='w1_logistics_use', wave=1, page='logistics-imports.html', page_label='לוגיסטיקה ויבוא', where='אחרי "יבוא ויצוא של סחורות ושירותים"',
    section={'type': 'chart', 'kind': 'stack', 'title': 'מה עובר בנמלים בדרך לחנויות: יבוא מוצרי צריכה',
             'sub': f'מיליארדי ₪ בשנה, מחירים שוטפים. 2026 חלקית (ינואר–{n:02d}): בני-קיימא ₪{f1(cD / 1000)} מול ₪{f1(pD / 1000)} מיליארד בתקופה המקבילה.', 'labels': yl, 'unit': 'מיליארדי ₪', 'dec': 1, 'table': 'flow', 'totName': 'סך מוצרי צריכה',
             'series': [{'n': 'צריכה שוטפת', 'c': C['a'], 'v': cur_}, {'n': 'מוצרים בני-קיימא', 'c': C['b'], 'v': dur_}],
             'cap': 'הלמ"ס, יבוא סחורות: מוצרי צריכה (271314, 271305, חודשי) 🟢; סכום שנתי (חישוב)',
             'read': f'יבוא מוצרי הצריכה: ₪{f1(cur_[0] + dur_[0])} מיליארד ב-2019, ₪{f1(cur_[-1] + dur_[-1])} מיליארד ב-2025 (+{f1(pc(cur_[-1] + dur_[-1], cur_[0] + dur_[0]))}%, חישוב). בני-הקיימא (רכב, חשמל, ריהוט) הם החלק התנודתי: הם קופצים לפני מיסוי ונעלמים במשבר.'},
    series=[('cbs.series.271314', 'yearsum'), ('cbs.series.271305', 'yearsum')])
cl = [str(y) for y in range(2019, 2026)]; cv = [round(sum(months(SER['271314'], int(y))) / 1000, 1) for y in cl]
m = sorted(p for p in SER['271314'] if len(p) == 7)[-24:]
add(id='w1_wholesale_monthly', wave=1, page='wholesale.html', page_label='סיטונאות והפצה', where='בפרק "יבוא סחורות לפי שימוש", כקו חודשי מתחת לצילום של 2025',
    section={'type': 'chart', 'kind': 'line', 'title': 'יבוא מוצרים לצריכה שוטפת, חודש אחרי חודש',
             'sub': f'מיליוני ₪ בחודש, נתונים מקוריים, 24 החודשים האחרונים (עד {m[-1][5:]}.{m[-1][:4]}).', 'labels': [f'{p[5:]}.{p[2:4]}' for p in m], 'unit': 'מיליוני ₪', 'dec': 0, 'axdec': 0, 'table': 'none', 'sumable': False, 'trend': True,
             'series': [{'n': 'מוצרים לצריכה שוטפת', 'c': C['a'], 'v': [round(SER['271314'][p]) for p in m]}],
             'cap': 'הלמ"ס, יבוא סחורות: מוצרי צריכה לפי קבוצות (271314, חודשי) 🟢',
             'read': f'בשנה מלאה זה ₪{f1(cv[-1])} מיליארד ב-2025 מול ₪{f1(cv[0])} מיליארד ב-2019 (חישוב). הקו החודשי מראה את העונתיות: חגים, מבצעים וחודשי מלחמה.'},
    series=[('cbs.series.271314', 'raw')])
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
hm = sorted(p for p in SER['84371'] if len(p) == 7 and p >= '2023-01')
add(id='w1_hitech_monthly', wave=1, page='hitech.html', page_label='הייטק ויצוא', where='בפרק "יצוא ענפי ההייטק", כמבט חודשי מתחת לגרף השנתי',
    section={'type': 'chart', 'kind': 'line', 'title': 'יצוא השירותים, חודש אחרי חודש',
             'sub': f'מיליוני $ בחודש, מנוכה עונתיות, {hm[0][5:]}.{hm[0][:4]}–{hm[-1][5:]}.{hm[-1][:4]}. סך יצוא השירותים; הפירוק להייטק בחודשי חסר בחלק מהחודשים ולכן לא בגרף.', 'labels': [f'{p[5:]}.{p[2:4]}' for p in hm], 'unit': 'מיליוני $', 'dec': 0, 'axdec': 0, 'table': 'none', 'sumable': False, 'trend': True,
             'series': [{'n': 'יצוא שירותים, סך', 'c': C['a'], 'v': [round(SER['84371'][p]) for p in hm]}],
             'cap': 'הלמ"ס, יצוא שירותים, לוח 1 (84371, מנוכה עונתיות) 🟢',
             'read': f'ב-{hm[-1][5:]}.{hm[-1][:4]} יצאו שירותים ב-${f0(SER["84371"][hm[-1]])} מיליון, מול ${f0(SER["84371"][hm[0]])} מיליון ב-{hm[0][5:]}.{hm[0][:4]} ({"+" if SER["84371"][hm[-1]] >= SER["84371"][hm[0]] else "−"}{f1(abs(pc(SER["84371"][hm[-1]], SER["84371"][hm[0]])))}%, חישוב). חודשי במקום שנתי: שינוי מגמה נראה כמה חודשים מוקדם יותר.'},
    series=[('cbs.series.84371', 'raw')])

# ---------- wave 2 ----------
q = sorted(p for p in SER['58998'] if p >= '2019')
def ql(p): return f'Q{p[-1]} {p[:4]}'
add(id='w2_gov_debt', wave=2, page='government.html', page_label='ממשלה והכנסת', where='בפרק "ביצוע התקציב והחוב", רבעוני במקום שנתי',
    section={'type': 'chart', 'kind': 'stack', 'title': 'חוב הממשלה לפי מחזיק: מקומי וזר',
             'sub': f'מיליארדי ₪, סוף רבעון, {ql(q[0])}–{ql(q[-1])}. הסכום בכל רבעון = החוב הממשלתי.', 'labels': [ql(p) for p in q], 'unit': 'מיליארדי ₪', 'dec': 0, 'axdec': 0, 'table': 'stock', 'totName': 'חוב ממשלתי',
             'series': [{'n': 'מחזיקים מקומיים', 'c': C['a'], 'v': [round(SER['59001'][p] / 1000) for p in q]}, {'n': 'מחזיקים זרים', 'c': C['b'], 'v': [round(SER['59016'][p] / 1000) for p in q]}],
             'cap': 'הלמ"ס, SDDS PLUS: חוב ממשלתי (58998, 59001, 59016, רבעוני) 🟢',
             'read': f'החוב עלה מ-₪{f0(SER["58998"][q[0]] / 1000)} מיליארד ל-₪{f0(SER["58998"][q[-1]] / 1000)} מיליארד ({"+" if SER["58998"][q[-1]] > SER["58998"][q[0]] else "−"}{f1(abs(pc(SER["58998"][q[-1]], SER["58998"][q[0]])))}%, חישוב). חלק הזרים: {f1(SER["59016"][q[-1]] / SER["58998"][q[-1]] * 100)}% ברבעון האחרון.'},
    series=[('cbs.series.59001', 'raw'), ('cbs.series.59016', 'raw')])
add(id='w2_nonbank_govdebt', wave=2, page='nonbank-credit.html', page_label='אשראי חוץ-בנקאי', where='בפרק "האשראי שאינו מבנק", כרקע',
    section={'type': 'chart', 'kind': 'line', 'title': 'החוב הממשלתי: המתחרה הגדול על כסף המוסדיים',
             'sub': f'מיליארדי ₪, סוף רבעון, {ql(q[0])}–{ql(q[-1])}.', 'labels': [ql(p) for p in q], 'unit': 'מיליארדי ₪', 'dec': 0, 'axdec': 0, 'table': 'avg', 'avgWhy': 'יתרות, לא מצטברות', 'trend': True,
             'series': [{'n': 'חוב ממשלתי', 'c': C['e'], 'v': [round(SER['58998'][p] / 1000) for p in q]}],
             'cap': 'הלמ"ס, SDDS PLUS: חוב ממשלתי (58998, רבעוני) 🟢',
             'read': 'כל שקל שהממשלה מגייסת באג"ח הוא שקל שהמוסדיים לא מלווים לעסקים ולמשקי בית. כשהחוב קופץ, האשראי החוץ-בנקאי מתחרה על אותו כסף.'},
    series=[('cbs.series.58998', 'raw')])
el = [str(y) for y in range(2015, 2026) if str(y) in SER['650256']]
oth = [round(SER['650256'][y] - SER['650267'][y] - SER['650265'][y] - SER['650388'][y] - SER['650268'][y]) for y in el]
add(id='w2_energy_final', wave=2, page='energy.html', page_label='אנרגיה, דלק וחשמל', where='פרק חדש ליד "ממה מייצרים חשמל"',
    section={'type': 'chart', 'kind': 'stack', 'title': 'כל האנרגיה שהמשק צורך, לפי סוג',
             'sub': 'אלפי טון שווה ערך נפט (שעט"ן) בשנה, צריכה סופית. "אחר" = פחם, פסולת וחימום סולרי (חישוב: סך פחות הרכיבים).', 'labels': el, 'unit': 'אלפי שעט"ן', 'dec': 0, 'axdec': 0, 'table': 'flow', 'totName': 'צריכה סופית',
             'series': [{'n': 'מוצרי נפט', 'c': C['b'], 'v': [round(SER['650388'][y]) for y in el]}, {'n': 'חשמל', 'c': C['a'], 'v': [round(SER['650267'][y]) for y in el]},
                        {'n': 'גז טבעי', 'c': C['c'], 'v': [round(SER['650265'][y]) for y in el]}, {'n': 'מתחדשת', 'c': '#7FC933', 'v': [round(SER['650268'][y]) for y in el]}, {'n': 'אחר', 'c': '#7D7A71', 'v': oth}],
             'cap': 'הלמ"ס, מאזן האנרגיה של ישראל (650256, 650388, 650267, 650265, 650268) 🟢',
             'read': f'ב-{el[-1]} מוצרי הנפט היו {f0(SER["650388"][el[-1]] / SER["650256"][el[-1]] * 100)}% מהאנרגיה שהמשק צרך, והחשמל {f0(SER["650267"][el[-1]] / SER["650256"][el[-1]] * 100)}% (חישוב). הדשבורד מדבר על חשמל, אבל רוב האנרגיה עדיין נשרפת בכבישים.'},
    series=[('cbs.series.650388', 'raw'), ('cbs.series.650267', 'raw'), ('cbs.series.650265', 'raw'), ('cbs.series.650268', 'raw')])
tl = [str(y) for y in range(2015, 2025) if str(y) in SER['800533']]
add(id='w2_edu_teachers', wave=2, page='education.html', page_label='חינוך', where='פרק חדש "מי מלמד ובכמה", אחרי "צפיפות ושעות הוראה"',
    section={'type': 'chart', 'kind': 'line', 'title': 'שכר המורים: ממוצע חודשי למשרה מלאה',
             'sub': 'ש"ח בחודש, מחירים שוטפים, כל המגזרים.', 'labels': tl, 'unit': '₪ בחודש', 'dec': 0, 'axdec': 0, 'table': 'avg', 'avgWhy': 'שכר, לא מצטבר', 'trend': True,
             'series': [{'n': 'שכר ממוצע למשרה מלאה', 'c': C['a'], 'v': [round(SER['800533'][y]) for y in tl]}],
             'cap': 'הלמ"ס, עובדי הוראה: שכר חודשי ממוצע למשרה מלאה (800533) 🟢',
             'read': f'מורה במשרה מלאה הרוויח ₪{f0(SER["800533"][tl[-1]])} בחודש ב-{tl[-1]}, מול ₪{f0(SER["800533"][tl[0]])} ב-{tl[0]} (+{f1(pc(SER["800533"][tl[-1]], SER["800533"][tl[0]]))}%, חישוב). זה הצד של ההוצאה שמסביר את רוב העלות לתלמיד.'},
    series=[('cbs.series.800533', 'raw')])
rl = [str(y) for y in range(2015, 2025) if str(y) in SER['622042']]
add(id='w2_hitech_rnd', wave=2, page='hitech.html', page_label='הייטק ויצוא', where='בפרק "זוויות נסתרות"',
    section={'type': 'chart', 'kind': 'line', 'title': 'כמה החברות מוציאות על מחקר ופיתוח',
             'sub': 'מיליארדי ₪ בשנה, מחירים שוטפים, הוצאה שוטפת על מו"פ פנימי במגזר העסקי.', 'labels': rl, 'unit': 'מיליארדי ₪', 'dec': 1, 'table': 'flow', 'sumable': False, 'trend': True,
             'series': [{'n': 'מו"פ עסקי', 'c': C['d'], 'v': [round(SER['622042'][y] / 1000, 1) for y in rl]}],
             'cap': 'הלמ"ס, מחקר ופיתוח עסקי (622042) 🟢',
             'read': f'ב-{rl[-1]} החברות הוציאו ₪{f1(SER["622042"][rl[-1]] / 1000)} מיליארד על מו"פ, פי {f1(SER["622042"][rl[-1]] / SER["622042"][rl[0]])} מ-{rl[0]} (חישוב). זה הדלק של היצוא שבגרף למעלה.'},
    series=[('cbs.series.622042', 'raw')])
vy = [str(y) for y in range(2015, 2026) if str(y) in SER['71338']]
add(id='w2_cars_stock', wave=2, page='cars.html', page_label='רכב', where='בפרק "שוק הרכב בישראל: 4.2 מיליון", כאימות רשמי',
    section={'type': 'chart', 'kind': 'stack', 'title': 'כלי הרכב על הכביש, לפי סוג',
             'sub': 'אלפים, מלאי כלי רכב מנועיים בשנה. "אחר" = אוטובוסים, מוניות, אופנועים ומיוחדים (חישוב).', 'labels': vy, 'unit': 'אלפים', 'dec': 0, 'axdec': 0, 'table': 'stock', 'totName': 'סך כלי רכב',
             'series': [{'n': 'פרטי', 'c': C['a'], 'v': [round(SER['71345'][y] / 1000) for y in vy]}, {'n': 'משאית', 'c': C['b'], 'v': [round(SER['71402'][y] / 1000) for y in vy]},
                        {'n': 'אחר', 'c': '#7D7A71', 'v': [round((SER['71338'][y] - SER['71345'][y] - SER['71402'][y]) / 1000) for y in vy]}],
             'cap': 'הלמ"ס, כלי רכב מנועיים (71338, 71345, 71402) 🟢',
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
        else:
            c = sid.split('.')[2]; m = META[c]
            doc = {'id': sid, 'title': m['name'], 'unit': m['unit'], 'frequency': {'שנה': 'year', 'רבע': 'quarter', 'חודש': 'month'}.get(m['freq'], m['freq']),
                   'source': {'registry_id': '', 'publisher': 'הלשכה המרכזית לסטטיסטיקה', 'url': f'https://apis.cbs.gov.il/series/data/list?id={c}&format=json&download=false', 'published': m['update']},
                   'license': 'open', 'param_type': 'amount', 'overwrites': False, 'vintage': '18.12.2026', 'status': 'verified-source', 'points': sorted([q, v] for q, v in SER[c].items())}
        json.dump(doc, open(p, 'w', encoding='utf8'), ensure_ascii=False); made += 1
print('new series files', made)
print(len(ADD), 'additions:', collections.Counter(a['wave'] for a in ADD))
