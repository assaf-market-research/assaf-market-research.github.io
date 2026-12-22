"""22.12.2026: four BIS indicators on the OECD page. In real estate the two real house-price changes replace the OECD annual one
(re_real); in banking the credit-to-GDP ratios of households and of businesses are added. Input: bis_rank.json (ISO3 -> value).
Idempotent; run after extract.py, before hub.py."""
import json
M = json.load(open('markets.json')); V = json.load(open('bis_rank.json')); f = lambda v: f'{v:.1f}'
def rk(d):
    v = d['d']['ISR']; x = [b for a, b in d['d'].items() if a != 'OECD']; return 1 + sum(y > v for y in x), len(x)
r = M['realestate']; b = M['banks']
r['R'].pop('re_real', None); r['IND'] = [i for i in r['IND'] if i['k'] not in ('re_real', 're_r1', 're_r5')]
for k in ('re_r1', 're_r5'): r['R'][k] = V[k]
for k in ('bk_hh', 'bk_co'): b['R'][k] = V[k]
g = lambda k, m: (m['R'][k]['d']['ISR'], m['R'][k]['d']['OECD'], *rk(m['R'][k]))
a1, o1, p1, n1 = g('re_r1', r); a5, o5, p5, n5 = g('re_r5', r); ah, oh, ph, nh = g('bk_hh', b); ac, oc, pc, nc = g('bk_co', b)
mi = lambda v: ('−' if v < 0 else '+') + f(abs(v)) + '%'
r['IND'] = [dict(k='re_r1', c='מחירים', t='שינוי ריאלי במחירי הדיור בשנה', u='% ב-Q2 2026 מול Q2 2025', pct=1, dir='מקור: BIS. בניכוי אינפלציה', w=f'{mi(a1)} מול {mi(o1)} בממוצע, מקום {p1} מתוך {n1}. בניכוי אינפלציה, המחירים בישראל ירדו בזמן שברוב המדינות הם עלו.'),
 dict(k='re_r5', c='מחירים', t='שינוי ריאלי במחירי הדיור בחמש שנים', u='% ב-Q2 2026 מול Q2 2021', pct=1, dir='מקור: BIS. בניכוי אינפלציה, חישוב שלנו מהמדד', w=f'{mi(a5)} מול {mi(o5)} בממוצע, מקום {p5} מתוך {n5}. העלייה של 2021 ו-2022 עוד לא נמחקה.')] + r['IND']
r['h1'] = 'מחירי הדירות בישראל ירדו ריאלית בשנה האחרונה, אבל הם עדיין יקרים מאוד ביחס לשכר הדירה'
r['lede'] = '5 מדדים: שלושה ממאגר מחירי הדירות של ה-OECD (<bdi dir="ltr">Analytical House Prices</bdi>) ושניים מהבנק להסדרי סליקה בין-לאומיים (<bdi dir="ltr">BIS</bdi>). ההשוואה היא בשינוי וביחס לממוצע ארוך הטווח של כל מדינה, ולא ברמת המחיר.'
old = '<b>המחירים נעצרו</b><span>ריאלית −0.2% ב-2025, ונומינלית +2.2%, מתחת לממוצע (5.1%).</span>'; new = f'<b>המחירים יורדים ריאלית</b><span>{mi(a1)} ברבעון השני של 2026 מול אותו רבעון ב-2025, מקום {p1} מתוך {n1}. נומינלית, בשנת 2025 כולה, +2.2%, מתחת לממוצע (5.1%).</span>'
assert old in r['con'] or new in r['con']; r['con'] = r['con'].replace(old, new)
bis = lambda t, f: f'<li>BIS: {t}, ה-API הציבורי (<code>stats.bis.org</code>), נמשך 22.12.2026. סדרה: <code>{f}</code>. הממוצע הוא ממוצע פשוט של המדינות החברות ב-OECD שיש להן נתון (חישוב שלנו).</li>'
r['src'] = r['src'].split('<li>BIS:')[0] + bis('מחירי דיור ריאליים, רבעוני. יפן וקוסטה ריקה לא דיווחו לרבעון הזה', 'WS_SPP')
r['src'] = r['src'].replace('<li>כל הדירוגים, הממוצעים והטבלה: OECD', '<li>שאר הדירוגים, הממוצעים והטבלה: OECD').replace('<li>השינויים השנתיים הם חישוב', '<li>השינוי הנומינלי והשינוי בשכר הדירה הם חישוב')
b['IND'] = [i for i in b['IND'] if i['k'] not in ('bk_hh', 'bk_co')] + [dict(k='bk_hh', c='חוב', t='אשראי למשקי בית', u='% מהתמ״ג', pct=1, dir='מקור: BIS. מכל המלווים, כולל משכנתאות', w=f'{f(ah)}% מול {f(oh)}% בממוצע, מקום {ph} מתוך {nh}. גם ביחס לתוצר החוב של משקי הבית בישראל נמוך מהממוצע.'),
 dict(k='bk_co', c='חוב', t='אשראי לעסקים לא פיננסיים', u='% מהתמ״ג', pct=1, dir='מקור: BIS. מכל המלווים, כולל אג״ח', w=f'{f(ac)}% מול {f(oc)}% בממוצע, מקום {pc} מתוך {nc}. פרשנות: הממוצע גבוה גם בגלל לוקסמבורג, שבה רשומות חברות החזקה בין-לאומיות.')]
b['lede'] = '4 מדדים מול המדינות החברות שדיווחו. שניים הם אחוז מהנכסים הפיננסיים של משקי הבית ב-2025, ושניים הם אשראי כאחוז מהתמ״ג ב-Q2 2026.'
x = f'<li><i>3</i><div><b>גם מול התוצר החוב נמוך</b><span>אשראי למשקי בית: {f(ah)}% מהתמ״ג, מקום {ph} מתוך {nh}. אשראי לעסקים: {f(ac)}%, מקום {pc} מתוך {nc}.</span></div></li>'
b['con'] = b['con'].split('<li><i>3</i>')[0] + x
b['src'] = b['src'].split('<li>BIS:')[0].replace('<li>כל הדירוגים, הממוצעים והטבלה: OECD', '<li>הדירוגים והממוצעים של הנכסים הפיננסיים: OECD') + bis('אשראי למגזר הלא פיננסי, רבעוני', 'WS_TC')
json.dump(M, open('markets.json', 'w'), ensure_ascii=False); print('ranks', p1, n1, p5, n5, ph, nh, pc, nc)
