#!/usr/bin/env python3
"""Run the offline checks of gen/lessons.json. Exit 1 if any lesson regressed.
Usage: python3 scripts/lessons_check.py [built_site_dir]"""
import json, os, re, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
G = lambda f: os.path.join(ROOT, 'gen', f)
fails = []
def check(lid, ok, msg=''):
    print(('PASS ' if ok else 'FAIL ') + lid + (' · ' + msg if msg else ''))
    if not ok: fails.append(lid)
reg = json.load(open(G('registry.json'), encoding='utf8'))['sources']
kinds = {s['check_kind'] for s in reg}
check('L02', kinds <= {'מול המקור', 'מלוח הפרסומים', 'לא נבדק'} and len(reg) == len({s['unit'] for s in reg}), f'{len(reg)} מקורות, מצבים {sorted(kinds)}')
site = sys.argv[1] if len(sys.argv) > 1 else None
if site:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'gate_light.py'), site], capture_output=True, text=True)
    check('L03', r.returncode == 0, (r.stdout.strip().splitlines() or [''])[-1][:120])
else:
    print('SKIP L03 · צריך תיקיית אתר בנוי')
r = subprocess.run(['node', os.path.join(ROOT, 'scripts', 'fetch', 'test_core.cjs')], capture_output=True, text=True)
check('L04', r.returncode == 0)
cars = open(os.path.join(ROOT, 'cars.html'), encoding='utf8').read()
m = re.search(r'"s15":\s*"([^"]+)"', cars)
check('L05', bool(m) and '38%' in m.group(1) and '46%' not in m.group(1), (m.group(1)[:60] if m else 's15 לא נמצא'))
run = open(os.path.join(ROOT, 'scripts', 'fetch', 'run.cjs'), encoding='utf8').read()
check('L06', 'fetch_result.partial.json' in run and 'bad.length === res.results.length' in run)
bad7 = [s['id'] for s in reg if (s['family'] == 'api' and re.search(r'Bizportal.*טבלאות הדוחות', s['label'])) or
        (s['family'] == 'company' and re.match(r'(מעריב|כלכליסט|גלובס|דה ?מרקר)', s['label']))]
check('L07', not bad7, f'{len(bad7)} סיווגים שגויים')
bad8 = [s['id'] for s in reg for k, v in (s.get('manual') or {}).items() if s.get(k) != v]
check('L08', not bad8, f'{sum(1 for s in reg if s.get("manual"))} רשומות ידניות')
en = open(os.path.join(ROOT, 'gen', 'enter_source.html'), encoding='utf8').read()
order = re.findall(r'<a class="c nl fly" data-g="([a-z]+)"', en)
need = ['עושים', 'סדר', 'במספרים', 'רוחב = מספר הדשבורדים', 'כל ישראל, מקצה לקצה', 'תוכנית ל-3 שנים', 'הפעל שוב']
check('L10', order == ['retail', 'fin', 'infra', 'ind', 'state', 'world', 'svc', 're'] and all(x in en for x in need) and os.path.exists(os.path.join(ROOT, 'design', 'enter-approved-2026-12-09.html')), 'סדר אריחים ' + ','.join(order))
import glob
bad11 = []
for f in glob.glob(os.path.join(ROOT, '*.html')):
    t = open(f, encoding='utf8').read()
    if re.search(r'class="band"[^>]*>\s*<(?!div class="kpi)\w+', t) and 'id="band-span"' not in t: bad11.append(os.path.basename(f))
check('L11', not bad11, ','.join(bad11) or 'פס המדדים פרוש בכל הדפים')
bad13 = []
for f in glob.glob(os.path.join(ROOT, '*.html')):
    t = open(f, encoding='utf8').read()
    if re.search(r'\.tm ?\{ ?position: ?absolute', t) and re.search(r'class="tm[ "][^>]*id="tm-|id="tm-[^"]*"[^>]*class="tm[ "]', t) and 'id="tm-box"' not in t: bad13.append(os.path.basename(f))
check('L13', not bad13, ','.join(bad13) or 'מכלי מפות השטח בזרימה')
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'sort_picker.py'), '--check'], capture_output=True, text=True)
check('L12', r.returncode == 0, r.stdout.strip()[:80])
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'picker_tools.py'), '--check'], capture_output=True, text=True)
check('L14', r.returncode == 0, r.stdout.strip()[:80])
bad15 = []  # no published chart whose data ends in 2022 or earlier
for f in glob.glob(os.path.join(ROOT, '*.html')):
    t = open(f, encoding='utf8').read(); i = t.find('var G=')
    if i < 0: continue
    try: G, _ = json.JSONDecoder().raw_decode(t[i + 6:])
    except Exception: continue
    for sct in G.get('sections', []):
        if sct.get('type') != 'chart': continue
        yrs = [int(y) for y in re.findall(r'(20\d\d)', ' '.join(map(str, sct.get('labels') or [])))]
        if yrs and max(yrs) <= 2022: bad15.append(os.path.basename(f) + '#' + str(sct.get('id')))
        for se in sct.get('series', []):
            v = se.get('v') or []; lab = sct.get('labels') or []
            last = max((k for k, x in enumerate(v) if x is not None), default=None)
            m = re.findall(r'(20\d\d)', str(lab[last])) if last is not None and last < len(lab) else []
            if m and int(m[-1]) <= 2022 and yrs and max(yrs) > 2022: bad15.append(os.path.basename(f) + '#' + str(sct.get('id')) + ':' + se.get('n', '')[:20])
KNOWN15 = {'media.html#spend'}  # 2016–2022 ad spend; source of the media card's ₪ figure; awaiting Assaf's decision (10.12.2026)
new15 = [b for b in bad15 if b not in KNOWN15]
check('L15', not new15, ','.join(new15[:6]) or ('ממתין להחלטה: ' + ','.join(sorted(KNOWN15 & set(bad15))) if bad15 else 'אין גרף שנגמר ב-2022 או לפני'))
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'gate_stamps.py')], capture_output=True, text=True)
check('L16', r.returncode == 0 and 'stamp_release.py' in open(os.path.join(ROOT, 'scripts', 'release.sh'), encoding='utf8').read(), (r.stdout.strip().splitlines() or [''])[-1][:120])
gate_all = open(os.path.join(ROOT, 'scripts', 'gate_all.py'), encoding='utf8').read()
check('L17', 'sys.exit(1 if FAILS else 0)' in gate_all, 'gate_all מחזיר שגיאה כשדף נכשל')
bad18 = []  # a newest-first year table must not get the auto "change since start" row from an unfixed script
FIX18 = "desc=yr(first[0])>yr(first[first.length-1])"
src18 = all(FIX18 in open(os.path.join(ROOT, f), encoding='utf8').read() for f in ('core/engine-shell.v1.html', 'gen/layers/amr-fix-1209.html') if os.path.exists(os.path.join(ROOT, f)))  # sources live on the plan-b branch
for f in glob.glob(os.path.join(ROOT, '*.html')):
    t = open(f, encoding='utf8').read(); i = t.find('var G=')
    if i < 0 or FIX18 in t: continue
    try: G, _ = json.JSONDecoder().raw_decode(t[i + 6:])
    except Exception: continue
    for sct in G.get('sections', []):
        rows = sct.get('rows') or []
        if sct.get('type') != 'table' or sct.get('total') or len(rows) < 3: continue
        k0 = (sct.get('cols') or [{}])[0].get('k'); ys = [re.search(r'(19|20)\d\d', str(r.get(k0, ''))) for r in rows]
        if all(ys) and int(ys[0].group(0)) > int(ys[-1].group(0)): bad18.append(os.path.basename(f) + '#' + str(sct.get('id')))
check('L18', src18 and not bad18, ','.join(bad18) or ('תיקון הסדר במקור' if src18 else 'המקור בלי תיקון הסדר'))
pl = os.path.join(ROOT, 'scripts', 'planb')
ia = open(os.path.join(pl, 'inject_additions.py'), encoding='utf8').read() if os.path.exists(os.path.join(pl, 'inject_additions.py')) else 'and not navs'
check('L19', 'and not navs' in ia, 'קישור ניווט אחד לרצף סעיפים חדשים')
bad20 = []
for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'series', 'manual.*.json'))):
    s20 = json.load(open(f, encoding='utf8'))
    if s20.get('status') not in ('verified-source', 'press-verified'): bad20.append(os.path.basename(f) + ':status')
    ps = [p[0] for p in s20.get('points', [])]
    if s20.get('frequency') == 'month':
        for a_, b_ in zip(ps, ps[1:]):
            y, m = int(a_[:4]), int(a_[5:])
            if f'{y + (m == 12)}-{m % 12 + 1:02d}' != b_: bad20.append(os.path.basename(f) + ':gap ' + a_)
if os.path.exists(os.path.join(pl, 'w4_build.py')):
    r = subprocess.run([sys.executable, os.path.join(pl, 'w4_build.py'), '--check'], capture_output=True, text=True)
    if r.returncode: bad20.append('w4_build: ' + r.stdout.strip()[-80:])
check('L20', not bad20, ','.join(bad20[:5]) or 'סדרות ידניות במקור מאומת, רציפות, והתוספות נבנות מהן')
px = os.path.join(ROOT, 'gen', 'registry_extra.json')
miss21 = []
if os.path.exists(px):
    units = {x['unit'] for x in json.load(open(os.path.join(ROOT, 'gen', 'registry.json'), encoding='utf8'))['sources']}
    miss21 = [e['unit'] for e in json.load(open(px, encoding='utf8')) if e['unit'] not in units]
check('L21', not miss21, ','.join(miss21) or 'מקורות גל 4 ברשימת המקורות')
br = open(os.path.join(ROOT, 'gen', 'build_registry.py'), encoding='utf8').read()
check('L22', not re.search(r'^TODAY = date\(', br, re.M), 'תאריך הבנייה הוא היום')
if site:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'test_polarity.py'), site], capture_output=True, text=True)
    check('L26', r.returncode == 0, (r.stdout.strip().splitlines() or [''])[-1][:120])
    check('L27', 'old stacked trend' not in r.stdout, 'קו מגמה לכל שכבה בגרף מוערם')
if site:
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'test_frame.py'), site], capture_output=True, text=True)
    check('L28', r.returncode == 0, (r.stdout.strip().splitlines() or [''])[-1][:120])
oc = open(os.path.join(ROOT, 'uni', 'ora.css'), encoding='utf8').read()
check('L29', 'overflow-wrap:normal!important;word-break:normal!important' in oc and 'table.cardify td[data-l]::before' in oc and not re.search(r'\.qa\{text-align:left', ''.join(open(f, encoding='utf8').read() for f in glob.glob(os.path.join(ROOT, '*.html')))), 'מילה לא נשברת; התוויות ברשת צמודות לקווים (הבדיקה המלאה: test_wordbreak.py ב-release.sh)')
import html as _h
_KW = re.compile(r'גרסת (בדיקה|ניסיון|טיוטה|פיתוח|בטא)|גרסה \d|אפיון גרסה|יתחבר לאפליקציה|בבנייה (הנוכחית|הזו)|TODO|FIXME|טיוטה|\bv\d+\.\d+\b|changelog|תיקוני גרסה|release notes', re.I)
bad30 = []
for f in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'car', '*.html')):
    t = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', open(f, encoding='utf8').read(), flags=re.S)
    t = _h.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)))
    bad30 += [os.path.basename(f) + ': ' + t[max(0, m.start() - 20):m.end() + 10] for m in _KW.finditer(t)]
check('L30', not bad30, '; '.join(bad30[:3]) or 'אין הערות גרסה או פיתוח בטקסט הגלוי של האתר')

# L31 (21.12.2026): the site is for outside readers only — no text about how the site is built or maintained
_IN = re.compile(r'שכבת (ה)?בסיס|SECTORS|בקוד הדף|קוד הדף|הסקריפט|\b[\w-]+\.(py|cjs|sh)\b|\bgen/|\bscripts/|נוספה ב-\d|שנוספ(ה|ו) ב-\d|עוד לא נבנה|שייבנה|בגל \d|גל \d+ של|לפי החלטת אסף|באישור אסף')
_INJS = re.compile(r'[\'"][^\'"]*(שכבת (ה)?בסיס|עוד לא נבנה|בקוד הדף|באישור אסף)[^\'"]*[\'"]')
bad31 = []
for f in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'car', '*.html')) + glob.glob(os.path.join(ROOT, 'police', '*.html')):
    raw = open(f, encoding='utf8').read()
    t = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', raw, flags=re.S)
    t = _h.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)))
    bad31 += [os.path.basename(f) + ': ' + t[max(0, m.start() - 20):m.end() + 10] for m in _IN.finditer(t)]
    js = ''.join(re.findall(r'<script[^>]*>(.*?)</script>', raw, re.S))
    bad31 += [os.path.basename(f) + ' (js): ' + m.group(0)[:60] for m in _INJS.finditer(js)]
check('L31', not bad31, '; '.join(bad31[:3]) or 'אין בדף מלל פנימי על בניית האתר או תחזוקתו')
# L32 (21.12.2026): meaning errors — an index shown as %, one name for two series, a claim computed to a partial year
_rs = open(os.path.join(ROOT, 'realestate.html'), encoding='utf8').read()
_rel = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'release.sh'), encoding='utf8').read()
_mx = open(os.path.join(ROOT, 'connected.html'), encoding='utf8').read()
bad32 = []
if 'gate_semantic.py' not in _rel: bad32.append('release.sh בלי gate_semantic')
if "tabFmt:v=>nf(v,1),tab:[{name:'מדד מחירי הדירות (1993=100)'" not in _rs: bad32.append('realestate: מדד המחירים חזר לפורמט אחוזים')
if '"hitech_wage": [20117,' not in _mx: bad32.append('connected: שכר בהייטק לא מאותה סדרה כמו דשבורד ההייטק (CLS11_AW_HITECH_M_SA)')
check('L32', not bad32, '; '.join(bad32) or 'השכבה הסמנטית בשער; מדד לא מוצג כאחוז; שכר הייטק מסדרה אחת')
# L33 (21.12.2026): one table per year series; the summary row covers the whole body (no year blocks, no half-period totals)
import glob as _g
bad33 = []
for f in _g.glob(os.path.join(ROOT, '*.html')):
    raw = open(f, encoding='utf8').read()
    if 'var B=blocksOf(rows.length);' in raw or 'if(labels.length>10&&opts.split){' in raw or 'Math.ceil(rows.length/2)],[Math.ceil' in raw or 'var half=Math.ceil(rows.length/2),blocks=' in raw:
        bad33.append(os.path.basename(f))
if 'D19' not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gate_semantic.py'), encoding='utf8').read(): bad33.append('gate_semantic בלי D19')
check('L33', not bad33, 'בלוקי שנים חזרו: ' + ', '.join(bad33[:4]) if bad33 else 'טבלת שנים אחת לכל סדרה, ושורת סיכום על כל השנים המלאות')
# L34 (21.12.2026): no dollar rate and no date in the site chrome (the bar showed "דולר יציג 3.2690 · 08.12.2026" weeks later)
bad34 = [os.path.basename(f) for f in _g.glob(os.path.join(ROOT, '*.html')) + _g.glob(os.path.join(ROOT, '*', '*.html'))
         if 'דולר יציג' in open(f, encoding='utf8').read() or 'hb-fx' in open(f, encoding='utf8').read()]
check('L34', not bad34, 'שער דולר או תאריך בסרגל: ' + ', '.join(bad34[:5]) if bad34 else 'אין שער דולר ותאריך בסרגל העליון')
# L35 (22.12.2026): an API source of the external sections that no monthly fetch covers, or a fetch scheduled on the busy hour
_rt = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
_ids = {i for s in json.load(open(os.path.join(_rt, 'gen', 'api_series.json'), encoding='utf8'))['series'] for i in s.get('registry', [])}
_rg = json.load(open(os.path.join(_rt, 'gen', 'registry.json'), encoding='utf8'))['sources']
bad35 = [s['unit'] + ' בלי שליפה חודשית' for s in _rg if s['family'] == 'api' and s['publisher'] in ('BIS', 'Eurostat') and s['id'] not in _ids]
_cr = re.findall(r"cron: '(\d+) ", open(os.path.join(_rt, '.github', 'workflows', 'monthly-fetch.yml'), encoding='utf8').read())
if len(_cr) < 2 or '0' in _cr: bad35.append('השליפה החודשית: פחות משתי ריצות, או ריצה בשעה עגולה')
check('L35', not bad35, '; '.join(bad35) or 'כל מקורות ה-API של Eurostat ו-BIS בשליפה החודשית, בשתי ריצות מוקדמות')
# L36 (22.12.2026): the logo and every icon sit on a light background, in the site, the app and the editions
_ic = subprocess.run([sys.executable, os.path.join(_rt, 'scripts', 'brand_icons.py'), '--check'], capture_output=True, text=True, encoding='utf8')
_old = [os.path.relpath(f, ROOT) for f in _g.glob(os.path.join(ROOT, '*.html')) + _g.glob(os.path.join(ROOT, '*', '*.html')) + [os.path.join(ROOT, 'manifest.webmanifest')]
        if re.search(r'(?:favicon(?:-32)?|apple-touch-icon|icon-\d+|maskable-512)\.(?:png|ico)\?v=2026-12-21', open(f, encoding='utf8').read())]
import base64 as _b64
for f in _g.glob(os.path.join(ROOT, '*.html')) + _g.glob(os.path.join(ROOT, '*', '*.html')):
    for u in re.findall(r'<img class="(?:amr|hb)-logo" src="data:image/png;base64,([^"]*)"', open(f, encoding='utf8').read()):
        try: _b64.b64decode(u, validate=True)
        except Exception: _old.append(os.path.relpath(f, ROOT) + ' (לוגו שבור)')
check('L36', _ic.returncode == 0 and not _old, (_ic.stdout.strip() + ' ' + _ic.stderr.strip()[-120:]) if _ic.returncode else ('כתובת האייקון הכהה הישן: ' + ', '.join(_old[:4]) if _old else 'כל האייקונים על רקע בהיר'))
# L37 (22.12.2026): every page names its own link-preview picture, and the gate no longer sends to the address cached with the dark logo
bad37 = []
for f in _g.glob(os.path.join(ROOT, '*.html')) + [p for d in ('car', 'nadlan', 'police') for p in _g.glob(os.path.join(ROOT, d, '*.html'))]:
    if os.path.basename(f).startswith('_'): continue
    t = open(f, encoding='utf8').read()
    if len(re.findall(r'<meta property="og:image" content="https://assaf-market-research\.github\.io/share-logo\.png\?v=', t)) != 1: bad37.append(os.path.relpath(f, ROOT) + ' בלי תמונת שיתוף')
    if "u.searchParams.set('s','" not in t: bad37.append(os.path.relpath(f, ROOT) + ' בלי סימון כתובת לשיתוף')
    if "enter.html?next='" in t: bad37.append(os.path.relpath(f, ROOT) + ' שולח לכתובת הישנה')
check('L37', not bad37, '; '.join(bad37[:4]) or 'לכל דף תמונת שיתוף בהירה, והכניסה בכתובת החדשה')
# L38 (22.12.2026): the entry button was disabled until the box was ticked, so on a phone taps got no answer
_et = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'entry_tap.py'), '--check'], capture_output=True, text=True)
bad38 = [] if _et.returncode == 0 else [(_et.stdout + _et.stderr).strip()[-160:]]
for f in ('index.html', 'car/index.html', 'nadlan/index.html', 'police/index.html'):
    t = open(os.path.join(ROOT, f), encoding='utf8').read()
    if re.search(r'id="go"[^>]*\bdisabled', t) or re.search(r'\bdisabled\s*=\s*!', t): bad38.append(f + ': כפתור כניסה חסום')
    if re.search(r'<link href="https://fonts\.googleapis\.com[^>]*rel="stylesheet">', t): bad38.append(f + ': הגופנים חוסמים את הדף')
check('L38', not bad38, '; '.join(bad38[:4]) or 'כל הקשה על כפתור הכניסה מקבלת תגובה, בלי כפתור חסום')
# L39 (23.12.2026): the logo graphics are on every page, and the district table and the sankey match by name, not by position
bad39 = []
_lp = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'logo_palette.py'), site or ROOT, '--check'], capture_output=True, text=True, encoding='utf8')
if _lp.returncode: bad39.append(_lp.stdout.strip()[-160:] or _lp.stderr.strip()[-160:])
for f in ('fashion.html', 'food.html', 'restaurants.html'):
    if 'q.find(w=>w[0]===z[0])' not in open(os.path.join(ROOT, f), encoding='utf8').read(): bad39.append(f + ': התאמה לפי מיקום')
check('L39', not bad39, '; '.join(bad39[:3]) or 'כל הדפים בגרפיקה מהלוגו; התאמה לפי שם')
# L40 (23.12.2026): every pie has a selection of its own, and the release really operates every control
bad40 = [os.path.basename(f) for f in glob.glob(os.path.join(site or '.', '*.html')) if ' var a0=-Math.PI/2,R=46,r=28;\n var sel=host._sel;' in open(f, encoding='utf8').read()]
if 'gate_controls.py' not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'release.sh'), encoding='utf8').read(): bad40.append('release.sh')
check('L40', not bad40, '; '.join(bad40[:3]) or 'כל עוגה מגיבה ללחיצה, וכל פקד מופעל לפני שחרור')

# L42 (24.12.2026): the fast, staged start of the car page reached only the artifacts, not GitHub, and the next release almost dropped it
bad42 = [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'uni', '*.css')) if re.search(r'(?<!\*)div:has\(>table[^…]', open(f, encoding='utf8').read())]
_c = open(os.path.join(ROOT, 'cars.html'), encoding='utf8').read()
if _c.count('type="text/plain" data-stage=') != 9 or 'id="stage-js"' not in _c: bad42.append('cars.html בלי טעינה בשלבים')
if 'amrTg=mark' not in _c: bad42.append('cars.html בלי סימון הטבלאות המהיר')
check('L42', not bad42, '; '.join(bad42[:3]) or 'הטעינה המהירה של דף הרכב נשמרת')
# L41 (23.12.2026): no crimson as a data colour, the legal line has room under it, and the home page is the entry
bad41 = []
for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    n = os.path.basename(f); t = open(f, encoding='utf8').read()
    if n == '404.html' or n.startswith('_'): continue
    if re.search(r'#A9383C|#A8373D|#AF3E4E', t, re.I): bad41.append(n + ' צבע ארגמן')
    if n == 'index.html':
        if 'id="agree"' not in t or 'id="ok"' not in t: bad41.append('דף הבית בלי אישור תנאי השימוש')
    elif 'amr-legal' in t and 'off the legal line' not in t: bad41.append(n + ' בלי שוליים לשורה המשפטית')
check('L41', not bad41, '; '.join(bad41[:3]) or 'צבעי הגרפים לפי הכללים, השורה המשפטית גלויה, ודף הבית הוא הכניסה')
# L43 (24.12.2026): the importer filter cuts the models tab, and its test runs in every release; L44: OECD averages equal the published ones
import subprocess
_h = os.path.dirname(os.path.abspath(__file__)); _r = open(os.path.join(_h, 'release.sh'), encoding='utf8').read()
check('L43', 'test_ir_links.py' in _r and 'S.imp.size>1' in _c, 'פילטר היבואן מסנן את טאב הדגמים, והבדיקה שלו רצה בכל שחרור')
_o = subprocess.run([sys.executable, os.path.join(_h, 'test_oecd_avg.py'), ROOT], capture_output=True, text=True)
check('L44', _o.returncode == 0 and 'test_oecd_avg.py' in _r, _o.stdout.strip()[:300])
print('lessons failed:', fails or 'none'); sys.exit(1 if fails else 0)
