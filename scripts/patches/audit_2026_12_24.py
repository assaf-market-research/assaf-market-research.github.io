#!/usr/bin/env python3
"""Fact corrections of 24.12.2026 (cross-check of the site against company reports and official publications).

    python3 scripts/patches/audit_2026_12_24.py [REPO_ROOT] [--check] [--skip=food-2,energy-3]

Made to be merged with work done in parallel: every fix is an exact-string replacement in the SOURCE files only (seven
pages and the gen/ configs). It touches no version, no CHANGELOG, no census, no edition folder: those are built by release.sh.
Safe to run again. For each fix it prints: applied | already | CONFLICT. A conflict changes nothing for that fix, the rest go on, exit 1.
--check writes nothing.
"""
import os, re, sys
ROOT = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(os.path.dirname(__file__), '..', '..')))
DRY = '--check' in sys.argv
SKIP = {x for a in sys.argv if a.startswith('--skip=') for x in a[7:].split(',')}
J = lambda s: s.replace('"', '\\"')
# id, page, optional mirrors in gen/, [(old, new), ...]   text pairs are tried raw and JSON-escaped
F = []
def fix(i, page, pairs, mirrors=()): F.append((i, page, pairs, mirrors))

# ---- food ----
fix('food-1 private label 2025', 'food.html', [
 ("'27% ממחזור שופרסל, 22.5% ברמי לוי (2025)'", "'רמי לוי 26.4% מהמכירות, שופרסל 18.1% (2025)'"),
 (" ['פואנטה, שופרסל Q3 2026 (EBITDA, הוצאות, מותג פרטי)'", " ['וואלה, המותג הפרטי ברשתות: רמי לוי 26.44%, שופרסל 18.1% (2025)','10.08.2026','https://finance.walla.co.il/item/3859624'],\n ['פואנטה, שופרסל Q3 2026 (EBITDA, הוצאות, מותג פרטי)'")])
fix('food-2 Victory same-store', 'food.html', [
 ("'אחוזי שינוי, לא מתחברים. ממוצע לא משוקלל 🔴');}", "'אחוזי שינוי, לא מתחברים. ממוצע לא משוקלל 🔴'+(PG.some(g=>g.k==='vi')?'. ויקטורי: 3.5% כולל מכירות לעזה, 1.4% בלעדיהן':''));}")])

# ---- energy ----
EN = ('gen/en.json',)
fix('energy-1 three gas fields', 'energy.html', [
 ('"h": "שני מאגרים מחזיקים את כל המשק", "f": "גז ~73% מהייצור, וצפוי מעל 80% עם הפסקת הפחם (הכנסת, ice) 🟡", "i": "ישראל תלויה בלוויתן ובתמר, ובתשתית הולכה אחת לכל אזור.',
  '"h": "שלושה מאגרים מחזיקים את כל המשק", "f": "גז ~73% מהייצור ב-2025 (הכנסת) 🟡; לשוק המקומי ב-Q3 2026: תמר 2.46 BCM 🟢, כריש ~1.59 ולוויתן ~0.6 (חישוב מדוחות החברות) 🟡", "i": "ישראל תלויה בתמר, בכריש ובלוויתן, ובתשתית הולכה אחת לכל אזור. לוויתן הוא הגדול בהפקה, אבל רוב הגז שלו מיוצא.'),
 ('הפער ייסגר בגז, כלומר בשני מאגרים ובצנרת אחת.', 'הפער ייסגר בגז, כלומר בשלושה מאגרים ובצנרת אחת.'),
 ('{"m": "מחיר גז מקומי"', '{"m": "גז לשוק המקומי לפי מאגר, Q3 2026", "v": "תמר 2.46, כריש ~1.59, לוויתן ~0.6 BCM", "s": "דוחות ישראמקו, אנרג\'יאן וניו-מד (חישוב) 🟡"}, {"m": "מחיר גז מקומי"'),
 ('{"s": "FUNDER, ice, PRNewswire", "w": "הודעות תוצאות דליה', '{"s": "FUNDER, תוצאות ישראמקו Q3 2026", "w": "מכירות תמר: 3.58 BCM, מהן 2.46 לשוק המקומי", "p": "Q3 2026", "d": "18.11.2026", "u": "https://www.funder.co.il/article/215050"}, {"s": "אנרג\'יאן ישראל, דוחות ביניים", "w": "כריש: 3.72 BCM ב-9 חודשים, 2.13 במחצית; Q3 = ההפרש", "p": "01–09.2026", "d": "19.11.2026", "u": "https://6ix.com/news/energean-israel-3q-2026-accounts"}, {"s": "ice, תוצאות ניו-מד Q3 2026", "w": "לוויתן: 3.6 BCM, מהם 2.1 למצרים ו-0.9 לירדן; מקומי = ההפרש", "p": "Q3 2026", "d": "17.11.2026", "u": "https://www.ice.co.il/finance/news/article/1137953"}, {"s": "FUNDER, ice, PRNewswire", "w": "הודעות תוצאות דליה'),
], EN)
fix('energy-2 solar connections 2026', 'energy.html', [
 ('{"m": "יעד מתחדשות 2025 / בפועל 2024"', '{"m": "סולארי שחובר ב-2026", "v": "612 MW (ינואר–ספטמבר)", "s": "רשות החשמל דרך כלכליסט 🟡"}, {"m": "יעד מתחדשות 2025 / בפועל 2024"'),
 ('"f": "1.3 GW מתחדשות חוברו ב-2025; היעד דורש ~2.1 GW בשנה (Bizportal) 🟡"', '"f": "1.3 GW מתחדשות חוברו ב-2025, ורק 612 MW סולארי בינואר–ספטמבר 2026; היעד דורש ~2.1 GW בשנה (Bizportal, כלכליסט) 🟡"'),
 ('{"s": "מרכז המחקר והמידע של הכנסת", "w": "גז ופחם', '{"s": "כלכליסט, שפל בחיבור מתקנים סולאריים", "w": "612 MW ב-9 חודשים (נתוני רשות החשמל)", "p": "01–09.2026", "d": "11.11.2026", "u": "https://www.calcalist.co.il/local_news/article/by11lekz0zl"}, {"s": "מרכז המחקר והמידע של הכנסת", "w": "גז ופחם'),
], EN)
fix('energy-3 data-centre queue', 'energy.html', [
 ('{"m": "צריכת גז כולל יצוא"', '{"m": "בקשות חיבור של חוות שרתים", "v": "~27,000 MW; הטיפול הוקפא ב-15.07.2026", "s": "רשות החשמל, החלטה 74506; כלכליסט 🟡"}, {"m": "צריכת גז כולל יצוא"'),
 ('"f": "OPC חתמה על PPA עם דאטה סנטר בהיקף של עד 460 MW (Bizportal) 🟡"', '"f": "OPC חתמה על PPA עם דאטה סנטר בהיקף של עד 460 MW (Bizportal); בקשות החיבור הגיעו ל-~27,000 MW, וביולי 2026 הטיפול בהן הוקפא 🟡"'),
 ('{"s": "משרד האנרגיה, סקירת משק הגז 2025"', '{"s": "רשות החשמל, החלטה 74506", "w": "התליית בקשות חיבור של חוות שרתים מ-8 מו\\"א", "p": "2026", "d": "15.07.2026", "u": "https://www.gov.il/BlobFolder/policy/74506/he/74506.pdf"}, {"s": "כלכליסט (CTech), עומס בקשות של חוות שרתים", "w": "היקף הבקשות: 27,000 MW", "p": "2026", "d": "07.2026", "u": "https://www.calcalistech.com/ctechnews/article/tvp6729tr"}, {"s": "משרד האנרגיה, סקירת משק הגז 2025"'),
], EN)

# ---- hitech ----
HI = ('gen/hi.json',)
MX = '"נתון מטריקס ל-Q3 2025 הוא לפני איחוד מג\'יק (המיזוג הושלם ב-24.02.2026), ולכן אין להשוות אותו ל-Q3 2026. בהשוואה זהה ההכנסות ב-Q3 2026 עלו ב-7.9% (דיווח החברה, 17.11.2026).'
fix('hitech-1 IT depends on the dollar', 'hitech.html', [
 ('"f": "מטריקס, וואן, חילן: הכנסות ₪4.5 מיליארד ב-Q3 2026 (חישוב) 🟢", "i": "חברות השירותים מוכרות לבנקים, לממשלה ולמערכת הביטחון בשקלים. הן לא תלויות בשער, ותלויות בתקציב.", "r": "קיצוץ בתקציבי IT ממשלתיים ובנקאיים."',
  '"f": "מטריקס, וואן, חילן: הכנסות ₪4.5 מיליארד ב-Q3 2026 (חישוב) 🟢; מטריקס ב-9 חודשים: +5.6% בדיווח, +13.0% בשער קבוע 🟡", "i": "חברות השירותים מוכרות לבנקים, לממשלה ולמערכת הביטחון, ולכן הן תלויות בתקציב. הן תלויות גם בשער: חומרה, ענן ופעילות בחו\\"ל נמכרים בדולר, והשקל החזק שחק את הצמיחה המדווחת.", "r": "קיצוץ בתקציבי IT ממשלתיים ובנקאיים; שקל חזק."'),
 ('{"s": "Eurostat API · COMEXT", "w": "סחר בסחורות', '{"s": "FUNDER, בנק הפועלים על מטריקס Q3 2026", "w": "צמיחה בדיווח ובשער קבוע, 9 חודשים", "p": "01–09.2026", "d": "18.11.2026", "u": "https://www.funder.co.il/article/215116"}, {"s": "Eurostat API · COMEXT", "w": "סחר בסחורות'),
], HI)
fix('hitech-2 Formula holdings', 'hitech.html', [
 ('"seg": "אחזקות תוכנה (סאפיינס, מגיק, מטריקס*)"', '"seg": "אחזקות תוכנה (מטריקס* שכוללת את מג\'יק, ועוד)"'),
 ('"פורמולה מחזיקה בין היתר במטריקס ובסאפיינס; הכנסותיה כוללות את מטריקס, ולכן הסכום של שמונה החברות כולל כפילות. לא אומת בפירוט."',
  '"פורמולה מחזיקה במטריקס, שמג\'יק מוזגה אליה ב-24.02.2026. סאפיינס נמכרה ל-Advent ב-17.12.2025, ולפורמולה נשארה החזקת מיעוט. הכנסות פורמולה כוללות את מטריקס, ולכן הסכום של שמונה החברות כולל כפילות."'),
 ('"פורמולה Q4 2025: רווח ₪1.68 מיליארד, כנראה רווח הון חד-פעמי. לא אומת."', '"פורמולה Q4 2025: רווח ₪1.68 מיליארד, אחרי השלמת מכירת סאפיינס ל-Advent. רווח חד-פעמי (הודעת החברה, 26.03.2026)."'),
 ('{"s": "Bizportal, טבלאות הדוחות", "w": "8 חברות', '{"s": "פורמולה מערכות, דוח שנתי 20-F ל-2025 (SEC)", "w": "מכירת סאפיינס, מיזוג מטריקס ומג\'יק", "p": "2025", "d": "2026", "u": "https://www.sec.gov/Archives/edgar/data/0001045986/000121390026055948/ea0289446-20f_formula.htm"}, {"s": "Bizportal, טבלאות הדוחות", "w": "8 חברות'),
], HI)
fix('hitech-3 Matrix comparison quarter', 'hitech.html', [
 ('"מטריקס Q4 2025: קפיצה בהכנסות מ-₪1.64 ל-₪2.67 מיליארד; ייתכן איחוד רכישה. לא אומת."', MX + ' הנתון ל-Q4 2025 (₪2.67 מיליארד) לא אומת."')], HI)
fix('business-1 Matrix comparison quarter', 'business-services.html', [
 ('כנראה בגלל איחוד מג\'יק.", "החברות לא הושוו', 'כנראה בגלל איחוד מג\'יק.", ' + MX + '", "החברות לא הושוו')])

# ---- construction ----
fix('construction-1 headline dated', 'construction.html', [
 ('שיא של 80 אלף התחלות בנייה, אבל מי שבונה השתנה: פחות פלסטינים', 'שיא של 80 אלף התחלות בנייה ב-2025, ומאז ירידה. מי שבונה השתנה: פחות פלסטינים')])
fix('construction-2 unsold stock', 'construction.html', [
 ('"v": "~85–86 אלף (09.2026); ~83 אלף בסוף 2025", "s": "בוני הארץ; בנק ישראל 🟡"', '"v": "84,585 (10.2026); 86,095 בסוף 2025", "s": "הלמ\\"ס API, סדרה 574362 🟢"')])
fix('construction-3 workers Q2 2026', 'construction.html', [
 ('{"m": "ישראלים בענף"', '{"m": "מועסקים ב-Q2 2026", "v": "~352 אלף, ‎−9% מהשיא", "s": "אגף הכלכלן הראשי, 16.11.2026, דרך FUNDER 🟡"}, {"m": "ישראלים בענף"'),
 ('"s": "רשות האוכלוסין דרך Bizportal; בוני הארץ 🟡"}], "total": {"m": "סך: 6 מדדים"', '"s": "רשות האוכלוסין דרך Bizportal; בוני הארץ 🟡"}], "total": {"m": "סך: 7 מדדים"'),
 ('{"s": "Bizportal: ישראלים שיצאו מענף הבנייה (אגף הכלכלן הראשי)"', '{"s": "FUNDER: תמורות בתעסוקה בענף הבינוי (אגף הכלכלן הראשי)", "w": "352 אלף מועסקים ב-Q2 2026", "p": "Q2 2026", "d": "11.2026", "u": "https://www.funder.co.il/article/214813"}, {"s": "Bizportal: ישראלים שיצאו מענף הבנייה (אגף הכלכלן הראשי)"')])

# ---- defence ----
DF = ('gen/df.json',)
fix('defense-1 Elbit backlog and Germany', 'defense.html', [
 ('"f": ["~$90 מיליארד צבר לשלוש הגדולות 🟡"]', '"f": ["~$90 מיליארד צבר לשלוש הגדולות, Q1 2026 🟡", "אלביט לבדה: $33.0 מיליארד ב-30.09.2026 🟢"]'),
 ('"f": "אירופה 36% מהיצוא ב-2025, $6.9 מיליארד (Times of Israel) 🟢"', '"f": "אירופה 36% מהיצוא ב-2025, $6.9 מיליארד (Times of Israel); ב-17.12.2026 אלביט קיבלה שני חוזים לגרמניה, יחד ~$4.9 מיליארד 🟢"'),
 ('{"s": "Bizportal, טבלאות הדוחות", "w": "5 חברות; תע', '{"s": "ישראל היום, חוזי אלביט בגרמניה", "w": "$3.96 מיליארד + $955 מיליון; צבר $33.0 מיליארד", "p": "Q3 2026", "d": "17.12.2026", "u": "https://www.israelhayom.com/2026/12/17/germany-turns-to-israel-in-5-billion-arms-deal/"}, {"s": "Bizportal, טבלאות הדוחות", "w": "5 חברות; תע')], DF)

# ---- banks ----
fix('banks-1 concentration group appeal', 'banks.html', [
 ("'הוראות בתחום הפיקדונות; בנק ישראל: מהלך הצהרתי בעיקרו'", "'הוראות בתחום הפיקדונות, בתוקף מ-06.05.2027; חמשת הבנקים הגישו ערר (08.2026); בנק ישראל: מהלך הצהרתי בעיקרו'"),
 ("['רשות התחרות · קביעה בדבר קבוצת ריכוז (05.2026)'", "['גלובס · הבנקים הגישו ערר על ההכרזה כקבוצת ריכוז (08.2026)','https://www.globes.co.il/news/article.aspx?did=1001552575'],['רשות התחרות · קביעה בדבר קבוצת ריכוז (05.2026)'")])

# ---- real estate ----
fix('realestate-1 Tel Aviv office rent', 'realestate.html', [
 ('בזמן ששכר הדירה בתל אביב עולה.', 'ושכר הדירה הממוצע במגדלי תל אביב עלה ב-1.1% בלבד במחצית הראשונה של 2026.'),
 ('לפי סקר של Newmark Natam למחצית הראשונה של 2026: בציר בגין', 'לפי סקר של Newmark Natam למחצית הראשונה של 2026: הממוצע במגדלי Class A בתל אביב עלה מ-124.8 ל-126.1 ₪ למ״ר (+1.1%, חישוב), והתפוסה הגיעה ל-98.9%. בציר בגין'),
 ("['Globes · סקר Newmark Natam למשרדים','03.09.2026'],", "['Globes · סקר Newmark Natam למשרדים','03.09.2026'],\n    ['מרכז הנדל״ן · דוח Newmark Natam, מחצית ראשונה 2026','09.2026'],")])

# ---- food producers ----
fix('food-producers-1 Strauss Q3', 'food-producers.html', [
 ('Q3 2026: רווח ₪341 מיליון, גבוה פי 2 מרבעון רגיל; כנראה רווח חד-פעמי. לא אומת.', 'Q3 2026: רווח ₪341 מיליון, מהם ₪312 מיליון לבעלי המניות. בדוח המתואם של החברה הרווח לבעלי המניות הוא ₪212 מיליון; הפער הוא סעיפים שהחברה מנטרלת (הודעת החברה, 25.11.2026).')], ('gen/ag.json',))

buf = {}
def rd(f):
    if f not in buf: buf[f] = open(os.path.join(ROOT, f), encoding='utf8').read()
    return buf[f]
def one(f, old, new):
    t = rd(f)
    if new in t: return 'already'
    n = t.count(old)
    if n: buf[f] = t.replace(old, new); return f'applied x{n}'
    return None
bad = 0
for i, page, pairs, mir in F:
    if i.split()[0] in SKIP: print('skipped  ', i); continue
    snap = dict(buf); res = [one(page, o, n) for o, n in pairs]
    if None in res:
        buf.clear(); buf.update(snap); bad += 1
        print(f'CONFLICT  {i}: part {res.index(None) + 1} of {len(pairs)} not found in {page}: {pairs[res.index(None)][0][:70]}'); continue
    ms = []
    for m in mir:
        r = [one(m, o, n) for o, n in pairs]; ms.append(f'{m} {sum(x is not None for x in r)}/{len(r)}')
    print(f"{'already ' if all(r == 'already' for r in res) else 'applied '}  {i}" + (f"   [{', '.join(ms)}]" if ms else ''))
# the total row of the energy system table counts its own rows, whichever fixes went in
for f in ('energy.html', 'gen/en.json'):
    t = rd(f); a = t.find('"id": "sys"'); z = t.find('"total"', a)
    if a > 0 and z > 0:
        n = t.count('{"m": ', a, z); buf[f] = t[:z] + re.sub(r'סך הכול: \d+ מדדים', f'סך הכול: {n} מדדים', t[z:z + 90]) + t[z + 90:]
if not DRY:
    for f, t in buf.items():
        p = os.path.join(ROOT, f)
        if open(p, encoding='utf8').read() != t: open(p, 'w', encoding='utf8').write(t)
print(f'{len(F) - bad - len(SKIP)} of {len(F)} fixes in place, {bad} conflicts' + (' (check only)' if DRY else ''))
sys.exit(1 if bad else 0)
