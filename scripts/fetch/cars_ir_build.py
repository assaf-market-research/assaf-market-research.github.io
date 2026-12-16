#!/usr/bin/env python3
"""Build the data for the importers tab (חדר יבואנים) of cars.html from Ministry of Transport open data.
Inputs (raw/*.json, pulled by pull.py from data.gov.il):
  deliv  monthly first-registration of new vehicles by model code (P, M; two-wheelers come from moto)
  price  importer and list price per model code and model year (mehir_yevuan)
  wltp   model catalogue: maker, country of manufacture, body, fuel, drive technology, hp
  pub    active public vehicles (taxis) by model code and production year
  pimp   personal import vehicles, month of first registration
  moto   two-wheeler registry with month of first registration
  heavy  vehicles over 3.5 t with month of first registration (trucks, buses)
Output: ir.json
"""
import json, collections, re, sys, math

R = lambda n: json.load(open(f'raw/{n}.json'))
D, P, W, PUB, PI, MO, HV = R('deliv'), R('price'), R('wltp'), R('pub'), R('pimp'), R('moto'), R('heavy')

Y0 = 2019
LAST = max(r['sgira_month'] for r in D)          # last complete month published, e.g. 202611
MONTHS = []
y, m = Y0, 1
while y * 100 + m <= LAST:
    MONTHS.append(f'{y}-{m:02d}'); m += 1
    if m == 13: y, m = y + 1, 1
MI = {k: i for i, k in enumerate(MONTHS)}
def midx(y, m):
    return MI.get(f'{int(y)}-{int(m):02d}')

# ---------- dictionaries ----------
class Dim:
    def __init__(s): s.l = []; s.i = {}
    def __call__(s, v):
        if v not in s.i: s.i[v] = len(s.l); s.l.append(v)
        return s.i[v]
DIM = {k: Dim() for k in ('kind', 'imp', 'ch', 'br', 'md', 'fu', 'sg', 'co', 'bd')}
for k in ('רכב פרטי', 'מסחרי עד 3.5 טון', 'דו-גלגלי', 'תלת-אופנוע ורכב זעיר', 'משאית', 'אוטובוס ומיניבוס'):
    DIM['kind'](k)
for k in ('יבואן רשמי', 'יבוא מקביל', 'יבוא אישי', 'יבוא מסחרי (רשמי ומקביל יחד)'):
    DIM['ch'](k)
for k in ('בנזין', 'דיזל', 'היברידי', 'פלאג-אין', 'חשמלי', 'גז טבעי (CNG)', 'גפ"מ', 'לא ידוע במאגר'):
    DIM['fu'](k)

# importer display names and groups. Colmobil entities are one group (rule 13 of the dashboard skill).
IMPN = [
    (r'כלמוביל', 'כלמוביל'), (r'יוניון', 'יוניון מוטורס'), (r"צ'מפיון|צ\\'מפיון", "צ'מפיון מוטורס"),
    (r'טל - קאר|טלקאר', 'טלקאר'), (r'קרסו', 'קרסו מוטורס'), (r'דלק מוטורס', 'דלק מוטורס'),
    (r'לובינסקי', 'דוד לובינסקי'), (r'מכשירי תנועה', 'מכשירי תנועה'), (r'שלמה מוטורס', 'שלמה מוטורס'),
    (r'ש\.י\.ר', 'ש.י.ר. שלמה יבוא רכב'), (r'יוניברסל', 'יוניברסל מוטורס'), (r'קאר איסט', 'קאר איסט'),
    (r'^מאיר חברה', 'מאיר'), (r'טסלה', 'טסלה ישראל'), (r'גיאו מוביליטי', "גיאו מוביליטי"), (r'יפנאוטו', 'יפנאוטו'),
    (r'סמלת', 'סמלת'), (r'חברת המזרח', 'חברת המזרח'), (r'^אוטו חן', 'אוטו חן'), (r'מטרו מוטור', 'מטרו מוטור'),
    (r"צ'יינה מוטורס|צ\\'יינה מוטורס", "צ'יינה מוטורס"), (r'המאגר ב\.נ\.כ', 'המאגר ב.נ.כ'),
    (r'סין ישראל תחבורה', 'סין ישראל תחבורה חכמה'), (r'אוריון מוביליטי', 'אוריון מוביליטי'),
    (r'אורכיד', 'אורכיד ספורטס קארס'), (r'אוטומקס יבוא', 'אוטומקס'), (r'דלהום', 'דלהום'),
    (r"ישראל צ'יינה|ישראל צ\\'יינה", "ישראל צ'יינה א.וי. מוטורס"), (r'אלבר', 'אלבר'), (r'אוטוארט', 'אוטוארט'),
    (r'אוטו איטליה', 'אוטו איטליה'), (r'יו\.די\.אס', 'יו.די.אס'), (r'בליליוס', 'בליליוס'), (r'אוטו רואד', 'אוטו רואד פאי'),
    (r'הדר קאר', 'הדר קאר'),
]
OFFICIAL = {n for _, n in IMPN}          # recognised direct importers; all other importers are parallel
def impname(raw):
    raw = (raw or '').strip()
    for rx, n in IMPN:
        if re.search(rx, raw): return n
    n = re.sub(r'בע["\'״]*מ|בע"|בעמ|\(.*?\)|\)|\(|["״]', ' ', raw)
    n = re.sub(r'\s+', ' ', n).strip()
    return n or 'לא ידוע'

# brand display names: wltp 'tozar' by maker code; small fixes
BRFIX = {"ג'אקו": "ג'אקו אומודה", 'אומודה': "ג'אקו אומודה", 'דאציה': "דאצ'יה", 'אודי': 'אאודי', 'מרצדס בנץ': 'מרצדס', "ג'יפ אוונג'ר": "ג'יפ", 'רובר': 'לנד רובר',
         'לנדרובר': 'לנד רובר', "ג'י.אם.סי": "ג'י.אמ.סי"}
TZ = {}
for r in W:
    TZ[(r['tozeret_cd'])] = BRFIX.get(r['tozar'], r['tozar'])
CWORDS = {'אנגליה', 'ויאטנם', 'ויטנאם', 'הולנד', 'תאילנד', 'יפן', 'גרמניה', 'איטליה', 'צרפת', 'ספרד', 'סין', 'טאיוואן', 'הודו', 'אוסטריה',
          'בלגיה', 'שבדיה', 'טורקיה', 'קוריאה', 'ארהב', 'אמריקה', 'ברזיל', 'מקסיקו', 'פולין', 'צכיה', "צ'כיה", 'הונגריה', 'רומניה', 'אינדונזיה', 'מלזיה',
          'פורטוגל', 'סלובקיה', 'בריטניה', 'קנדה', 'ישראל', 'פינלנד', 'סלובניה', 'סרביה', 'מרוקו', 'אוסטרליה', 'אוקראינה', 'בולגריה', 'דנמרק'}
def brand_from_nm(nm, co=''):
    nm = (nm or '').replace('"', '').strip()
    w = nm.split()
    c = (co or '').replace('"', '').replace('.', '').strip()
    # the registry writes maker + country, the country often cut short: drop the trailing country tokens
    if len(w) == 1 and '-' in w[0]: w = w[0].split('-')
    while len(w) > 1 and ((c and (c.startswith(w[-1].replace('.', '')) or w[-1].replace('.', '').startswith(c[:3]) or w[-1] in c.split()))
                          or any(x.startswith(w[-1].replace('.', '')[:4]) for x in CWORDS if len(w[-1]) >= 3)):
        w = w[:-1]
    b = ' '.join(w) if w else 'לא ידוע'
    return BRFIX.get(b, b)

# country names unified
COFIX = {'ארהב"': 'ארה"ב', 'ארהב': 'ארה"ב', 'קוריאה הדרומית': 'ד. קוריאה', 'ד. אפריקה': 'דרום אפריקה'}
def country(c):
    c = (c or '').strip()
    return COFIX.get(c, c) or 'לא ידוע'

PREMIUM = {'מרצדס', 'ב מ וו', 'אאודי', 'לקסוס', 'וולבו', 'פורשה', 'לנד רובר', 'יגואר', 'קאדילאק', 'פולסטאר', 'אלפא רומיאו',
           'מזארטי', 'די אס', 'ג\'נסיס', 'בנטלי', 'פרארי', 'למבורגיני', 'רולס רויס', 'אסטון מרטין', 'מקלארן', 'לוטוס',
           'זיקר', 'לינקולן', 'אינפיניטי', 'סמארט', 'קופרה', 'טסלה', 'מורגן', 'אינאוס', 'מיני'}
def rfuel(d):
    d = (d or '').strip()
    if d == 'חשמל': return 'חשמלי'
    if 'גז טבעי' in d or 'גטד' in d: return 'גז טבעי (CNG)'
    if 'גפמ' in d or 'גפ"מ' in d: return 'גפ"מ'
    if '/' in d and 'חשמל' in d: return 'היברידי'
    if 'דיזל' in d: return 'דיזל'
    if 'בנזין' in d: return 'בנזין'
    return 'לא ידוע במאגר'
def fuel(tech, delek):
    t, d = tech or '', delek or ''
    if 'חשמלי' in t or d == 'חשמל': return 'חשמלי'
    if 'PLUG' in t: return 'פלאג-אין'
    if 'היברידי' in t or '/' in d: return 'היברידי'
    if 'דיזל' in d: return 'דיזל'
    if 'בנזין' in d: return 'בנזין'
    if 'גפמ' in d: return 'גפ"מ'
    return 'לא ידוע במאגר'
def segment(kind, body, price, hp, br):
    """Site classification (🟠): body from the registry, size and class from list price and power."""
    if kind == 'M' or body in ('תא כפול', 'תא בודד', 'משא אחוד', 'סגור/משלוח', 'קומבי', 'שדה'):
        return 'טנדר' if body in ('תא כפול', 'תא בודד') else 'מסחרי קל'
    if body in ('קופה', 'קבריולט') or (hp or 0) >= 450: return 'ספורט'
    if price and price >= 450000: return 'יוקרה'
    if br in PREMIUM or (price and price >= 280000): return 'פרימיום'
    if body in ('MPV', 'ואן/נוסעים'): return 'מיניוואן'
    if body == 'פנאי-שטח':
        if not price: return 'פנאי-שטח משפחתי'
        return 'פנאי-שטח קטן' if price < 150000 else ('פנאי-שטח משפחתי' if price < 230000 else 'פנאי-שטח גדול')
    if not price: return 'משפחתי'
    return 'מיני וסופרמיני' if price < 115000 else ('משפחתי' if price < 175000 else 'מנהלים')
SEGORDER = ['מיני וסופרמיני', 'משפחתי', 'מנהלים', 'פנאי-שטח קטן', 'פנאי-שטח משפחתי', 'פנאי-שטח גדול', 'מיניוואן',
            'פרימיום', 'יוקרה', 'ספורט', 'טנדר', 'מסחרי קל']
for s in SEGORDER: DIM['sg'](s)

STRIP = {'HYBRID', 'HSD', 'HEV', 'PHEV', 'EV', 'SDN', 'SEDAN', 'TS', 'HB', 'HATCHBACK', 'SW', 'PLUG-IN', 'PLUGIN', 'E-HYBRID',
         'SPORTBACK', 'TOURER', 'AWD', '4X4', '4WD', 'AUTO', 'AT', 'MT', 'NEW', 'THE', 'ALL'}
def spaced(x):
    # 'JAECOO7' and 'JAECOO 7' are the same model: one spelling, a space between a word and its number
    return re.sub(r'\b([A-Z]{3,})(\d+)\b', r'\1 \2', re.sub(r'\s+', ' ', (x or '').upper().strip()))
COMFORT = [('halon_bagg_ind', 'חלון גג'), ('galgaley_sagsoget_kala_ind', 'חישוקי סגסוגת'), ('matzlemat_reverse_ind', 'מצלמת רוורס'),
           ('bakarat_shyut_adaptivit_ind', 'בקרת שיוט אדפטיבית'), ('mispar_halonot_hashmal', '4 חלונות חשמל'), ('mispar_kariot_avir', '7 כריות אוויר ומעלה')]
def comfort(cat):
    m = 0
    for i, (f, _) in enumerate(COMFORT):
        x = cat.get(f) or 0
        ok = x >= 4 if f == 'mispar_halonot_hashmal' else (x >= 7 if f == 'mispar_kariot_avir' else x == 1)
        if ok: m |= 1 << i
    return m
def model(br, kinuy):
    k = re.sub(r'\s+', ' ', (kinuy or '').upper().strip())
    for p in ('TOYOTA ', 'HYUNDAI ', 'KIA ', 'SKODA ', 'MAZDA ', 'BYD ', 'MG ', 'CHERY ', 'GEELY ', 'NISSAN ', 'RENAULT ', 'PEUGEOT ', 'CITROEN ', 'SUZUKI ', 'VW ', 'VOLKSWAGEN ', 'FORD ', 'HONDA ', 'SUBARU ', 'MITSUBISHI ', 'OPEL ', 'SEAT ', 'DACIA ', 'LEXUS ', 'TESLA '):
        if k.startswith(p): k = k[len(p):]
    k = k.replace('RAV 4', 'RAV4').replace('CROSS HSD', 'CROSS')
    if not k: return 'ללא שם מסחרי'
    w = [x for x in k.split() if x not in STRIP] or k.split()
    if br == 'ב מ וו':
        f = w[0]
        mm = re.match(r'^I?(X\d|Z\d|M\d|I\d|IX\d?)', f)
        if mm: return mm.group(1)
        mm = re.match(r'^(\d)\d\d', f)
        if mm: return f'סדרה {mm.group(1)}'
        return f
    if br == 'מרצדס':
        f = w[0]
        mm = re.match(r'^(EQ[A-Z]|[A-Z]{1,3})\s?\d', f + ' ' + (w[1] if len(w) > 1 else ''))
        return mm.group(1) if mm else f
    if br == 'אאודי':
        mm = re.match(r'^(E TRON|Q\d|A\d|S\d|RS\s?\d|TT|R8)', ' '.join(w))
        return mm.group(1) if mm else w[0]
    keep = w[:2] if (len(w) > 1 and (w[1] in ('CROSS', 'PLUS', 'X', 'MAX', 'PRO', 'SPORT', 'CRUISER', 'ROVER', 'STAR') or w[0] in ('LAND', 'GRAND', 'RANGE', 'MODEL', 'SANTA', 'ID.', 'E', 'NEW', 'ALFA') or re.match(r'^\d+$', w[1] or ''))) else w[:1]
    return ' '.join(keep)

# ---------- price, importer and catalogue per model code ----------
PR = collections.defaultdict(dict)   # (sug,maker,code) -> {model year: price}
IMPR = {}                             # (sug,maker,code) -> importer raw
for r in P:
    k = (r['sug_degem'], r['tozeret_cd'], r['degem_cd'])
    IMPR[k] = r['shem_yevuan']
    if r['mehir']: PR[k][r['shnat_yitzur']] = r['mehir']
CAT = collections.defaultdict(dict)
for r in W:
    CAT[(r['sug_degem'], r['tozeret_cd'], r['degem_cd'])][r['shnat_yitzur']] = r
def near(d, y):
    if not d: return None
    return d[min(d, key=lambda x: (abs(x - y), -x))]

# ---------- taxis: active taxis by model code and production year ----------
TAXI = collections.Counter()
for r in PUB:
    if 'מונית' in (r['sug_rechev_nm'] or '') and r['degem_cd'] is not None and r['shnat_yitzur']:
        TAXI[(r['tozeret_cd'], r['degem_cd'], int(r['shnat_yitzur']))] += 1

# ---------- passenger and light commercial: versions ----------
VER = {}   # key -> dict
for r in D:
    if r['sug_degem'] not in ('P', 'M') or r['sgira_month'] < Y0 * 100: continue
    k = (r['sug_degem'], r['tozeret_cd'], r['degem_cd'])
    mi = midx(r['sgira_month'] // 100, r['sgira_month'] % 100)
    if mi is None: continue
    v = VER.get(k)
    if not v:
        v = VER[k] = {'s': collections.Counter(), 'kinuy': collections.Counter(), 'nm': r['tozeret_nm'], 'dg': r['degem_nm']}
    v['s'][mi] += r['car_num']; v['kinuy'][r['kinuy_mishari'] or ''] += r['car_num']

# official importer per brand and year: the recognised direct importer with most units that year
BYI = collections.defaultdict(collections.Counter)
for k, v in VER.items():
    br = TZ.get(k[1]) or brand_from_nm(v['nm']); im = impname(IMPR.get(k))
    for mi, c in v['s'].items():
        BYI[(br, MONTHS[mi][:4])][im] += c
OFF = {}
for (br, y), c in BYI.items():
    o = [(n, x) for n, x in c.most_common() if n in OFFICIAL]
    OFF[(br, y)] = o[0][0] if o else None

V = []
MDISP = {}
tot_taxi_wanted = tot_taxi_put = 0
for k, v in VER.items():
    sug, tcd, dcd = k
    ys = sorted({int(MONTHS[mi][:4]) for mi in v['s']})
    cat = near(CAT.get(k, {}), ys[-1]) or {}
    br = TZ.get(tcd) or brand_from_nm(v['nm'])
    kin = v['kinuy'].most_common(1)[0][0]
    md = model(br, kin)
    md = spaced(md)
    mk = re.sub(r'[\s\-]', '', md); MDISP.setdefault((br, mk), collections.Counter())[md] += sum(v['s'].values()); md = (br, mk)
    prices = [x for y, p in sorted(PR.get(k, {}).items()) if y >= Y0 - 1 for x in (y, p)]
    plast = near(PR.get(k, {}), ys[-1])
    fu = fuel(cat.get('technologiat_hanaa_nm'), cat.get('delek_nm'))
    hp = cat.get('koah_sus') or 0
    body = cat.get('merkav') or ''
    sg = segment(sug, body, plast, hp, br)
    co = country(cat.get('tozeret_eretz_nm') or (v['nm'].split()[-1] if v['nm'] else ''))
    imraw = IMPR.get(k); im = impname(imraw)
    # channel per year (official importer can change between years)
    ser = sorted(v['s'].items())
    # taxis: active taxis of this code built in year y are allocated to this code's registrations in y, then y+1
    tx = collections.Counter()
    for y in ys:
        want = TAXI.get((tcd, dcd, y), 0)
        if not want: continue
        tot_taxi_wanted += want
        for yy in (y, y + 1):
            mon = [(mi, c - tx[mi]) for mi, c in ser if MONTHS[mi][:4] == str(yy) and c - tx[mi] > 0]
            cap = sum(c for _, c in mon)
            if not cap or not want: continue
            put = min(want, cap)
            # largest remainder allocation across months
            raw = [(mi, put * c / cap) for mi, c in mon]
            fl = {mi: int(x) for mi, x in raw}
            rest = put - sum(fl.values())
            for mi, x in sorted(raw, key=lambda z: -(z[1] - int(z[1])))[:rest]: fl[mi] += 1
            for mi, x in fl.items(): tx[mi] += x
            want -= put; tot_taxi_put += put
    chs = {}
    for mi, c in ser:
        y = MONTHS[mi][:4]
        o = OFF.get((br, y))
        chs[mi] = 0 if (o and im == o) else 1
    # one record per (version, channel) so channel filters are exact
    for ch in sorted(set(chs.values())):
        s = []; t = []
        for mi, c in ser:
            if chs[mi] != ch: continue
            s += [mi, c]
            if tx[mi]: t += [mi, tx[mi]]
        name = spaced(kin or v['dg'] or '')
        trim = re.sub(r'\s+', ' ', (cat.get('ramat_gimur') or '').strip())
        saf = cat.get('ramat_eivzur_betihuty')
        cm = comfort(cat) if cat else -1
        V.append([DIM['kind']('רכב פרטי' if sug == 'P' else 'מסחרי עד 3.5 טון'), DIM['imp'](im), ch, DIM['br'](br),
                  ['MD', md], DIM['fu'](fu), DIM['sg'](sg), DIM['co'](co), DIM['bd'](body or 'לא ידוע'),
                  hp, name, prices, s, t, trim, -1 if saf is None else saf, cm, cat.get('nefah_manoa') or 0, (cat.get('hanaa_nm') or '').strip(), 1 if cat.get('automatic_ind') else 0,
                  -1 if not cat.get('kvutzat_zihum') else int(cat.get('kvutzat_zihum')), ['PL', prices[-1] if prices else 0, prices[-2] if prices else 0]])

# resolve canonical model names
for rec in V:
    if isinstance(rec[4], list) and rec[4][0] == 'MD':
        br, mk = rec[4][1]; rec[4] = DIM['md'](br + '|' + MDISP[(br, mk)].most_common(1)[0][0])
# trim tier inside each importer's model, drive type and price-list year: the versions are ranked by their list price
# (equipment score when there is no price) and split into three: basic, plus, premium
FAM = collections.defaultdict(dict)
for idx, rec in enumerate(V):
    if len(rec) > 21 and isinstance(rec[21], list) and rec[21][0] == 'PL':
        cm = rec[16] if rec[16] is not None and rec[16] >= 0 else 0
        score = rec[21][1] or (bin(cm).count('1') * 1000 + max(rec[15], 0) * 100 + rec[9])
        vk = (rec[10], rec[14], rec[9], rec[17], rec[18], rec[19])
        FAM[(rec[1], rec[4], rec[5], rec[21][2])].setdefault(vk, []).append((idx, score, bool(rec[21][1])))
TIERN = {}
for fam, vers in FAM.items():
    sc = {vk: max(x[1] for x in lst) for vk, lst in vers.items()}
    lv = sorted(set(sc.values())); n = len(lv)   # versions at the same price share a tier
    for vk, lst in vers.items():
        r = lv.index(sc[vk])
        t = 0 if n == 1 else (0 if r == 0 else 2) if n == 2 else min(2, r * 3 // n)
        for idx, _, _ in lst: TIERN[idx] = t
for idx, rec in enumerate(V):
    if len(rec) > 21 and isinstance(rec[21], list): rec[21] = TIERN.get(idx, -1)
# personal import, new vehicles only (used personal imports are not new-vehicle sales)
PIPLATE = {r['mispar_rechev']: r['sug_yevu'] for r in PI}
HPLATE = {r['mispar_rechev'] for r in HV}
MPLATE = {r['mispar_rechev'] for r in MO}
PIA = collections.defaultdict(collections.Counter)
for r in PI:
    if r['sug_yevu'] != 'יבוא אישי-חדש': continue
    if r['mispar_rechev'] in HPLATE or r['mispar_rechev'] in MPLATE: continue   # counted in the heavy or two-wheeler registry
    mm = str(r['moed_aliya_lakvish'] or '').split('-')
    if len(mm) != 2 or not mm[0].isdigit(): continue
    mi = midx(mm[0], mm[1])
    if mi is None: continue
    st = r['sug_rechev_nm'] or ''
    kind = 'דו-גלגלי' if 'אופנוע' in st else ('מסחרי עד 3.5 טון' if 'משא' in st else 'רכב פרטי')
    br = brand_from_nm(r['tozeret_nm'], r['tozeret_eretz_nm'])
    fu = rfuel(r['sug_delek_nm'])
    PIA[(kind, br, re.sub(r'\s+', ' ', r['degem_nm'] or '').strip(), fu, country(r['tozeret_eretz_nm']))][mi] += 1
for (kind, br, nm, fu, co), c in PIA.items():
    s = []
    for mi, x in sorted(c.items()): s += [mi, x]
    V.append([DIM['kind'](kind), DIM['imp']('יבוא אישי'), 2, DIM['br'](br), DIM['md'](br + '|' + (nm.split(' - ')[-1].split()[0] if nm else 'ללא שם')),
              DIM['fu'](fu), DIM['sg']('לא מסווג'), DIM['co'](co), DIM['bd']('לא ידוע'), 0, nm, [], s, []])

# two-wheelers from the registry (month of first registration). Personal imports there are marked by mkoriut.
MA = collections.defaultdict(collections.Counter)
for r in MO:
    mm = str(r['moed_aliya_lakvish'] or '').split('-')
    if len(mm) != 2 or not mm[0].isdigit(): continue
    mi = midx(mm[0], mm[1])
    if mi is None: continue
    pi = PIPLATE.get(r['mispar_rechev'])
    if 'משומש' in (r['mkoriut_nm'] or '') or (pi and 'משומש' in pi): continue   # used imports are not new-vehicle sales
    st = r['sug_rechev_nm'] or ''
    kind = 'דו-גלגלי' if st.startswith('אופנוע') else 'תלת-אופנוע ורכב זעיר'
    ch = 2 if ('יבוא אישי' in (r['mkoriut_nm'] or '') or pi) else 3
    fu = rfuel(r['sug_delek_nm'])
    br = brand_from_nm(r['tozeret_nm'], r['tozeret_eretz_nm'])
    cc = r['nefach_manoa'] or 0
    cls = 'חשמלי' if fu == 'חשמלי' else ('עד 125 סמ"ק' if cc <= 125 else ('126 עד 500 סמ"ק' if cc <= 500 else 'מעל 500 סמ"ק'))
    if kind != 'דו-גלגלי': cls = kind
    MA[(kind, ch, br, re.sub(r'\s+', ' ', r['degem_nm'] or '').strip(), fu, country(r['tozeret_eretz_nm']), cls)][mi] += 1
for (kind, ch, br, nm, fu, co, cls), c in MA.items():
    s = []
    for mi, x in sorted(c.items()): s += [mi, x]
    V.append([DIM['kind'](kind), DIM['imp']('יבוא אישי' if ch == 2 else 'ללא יבואן במאגר (דו-גלגלי וכבד)'), ch, DIM['br'](br), DIM['md'](br + '|' + (nm or 'ללא שם')),
              DIM['fu'](fu), DIM['sg']('לא מסווג'), DIM['co'](co), DIM['bd'](cls), 0, nm, [], s, []])

# trucks and buses over 3.5 t from the heavy registry
HA = collections.defaultdict(collections.Counter)
for r in HV:
    eu = r['tkina_EU'] or ''; kv = r['kvutzat_sug_rechev'] or ''
    if eu in ('N2', 'N3') and kv in ('משא', 'רכב עבודה', 'מסחרי'): kind = 'משאית'
    elif eu in ('M2', 'M3') and kv == 'אוטובוס': kind = 'אוטובוס ומיניבוס'
    else: continue
    mm = str(r['moed_aliya_lakvish'] or '').split('-')
    if len(mm) != 2 or not mm[0].isdigit(): continue
    mi = midx(mm[0], mm[1])
    if mi is None: continue
    pi = PIPLATE.get(r['mispar_rechev'])
    if pi and 'משומש' in pi: continue
    ch = 2 if pi else 3
    fu = rfuel(r['sug_delek_nm'])
    br = brand_from_nm(r['tozeret_nm'], r['tozeret_eretz_nm'])
    w = r['mishkal_kolel'] or 0
    cls = (('עד 12 טון' if w <= 12000 else ('12 עד 26 טון' if w <= 26000 else 'מעל 26 טון')) if kind == 'משאית'
           else ('מיניבוס (M2)' if eu == 'M2' else 'אוטובוס (M3)'))
    HA[(kind, ch, br, cls, fu, country(r['tozeret_eretz_nm']))][mi] += 1
for (kind, ch, br, nm, fu, co), c in HA.items():
    cls = nm
    s = []
    for mi, x in sorted(c.items()): s += [mi, x]
    V.append([DIM['kind'](kind), DIM['imp']('יבוא אישי' if ch == 2 else 'ללא יבואן במאגר (דו-גלגלי וכבד)'), ch, DIM['br'](br), DIM['md'](br + '|' + (nm or 'ללא שם')),
              DIM['fu'](fu), DIM['sg']('לא מסווג'), DIM['co'](co), DIM['bd'](cls), 0, nm, [], s, []])

out = {'v': 1, 'built': None, 'months': MONTHS, 'dims': {k: d.l for k, d in DIM.items()}, 'V': V,
       'src': {
           'deliv': 'https://data.gov.il/dataset/amount_monthly_closures_vehicles',
           'price': 'https://data.gov.il/dataset/mehir_yevuan',
           'wltp': 'https://data.gov.il/dataset/degem-rechev-wltp',
           'pub': 'https://data.gov.il/dataset/kli_rechev_ciburiim',
           'pimp': 'https://data.gov.il/dataset/personal_import_vehicles',
           'moto': 'https://data.gov.il/dataset/motorcycle',
           'heavy': 'https://data.gov.il/dataset/heavy-truck'},
       'taxi': {'wanted': tot_taxi_wanted, 'placed': tot_taxi_put}, 'comfort': [n for _, n in COMFORT]}
import datetime
out['built'] = datetime.date.today().isoformat()
json.dump(out, open('cars-ir.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('months', MONTHS[0], MONTHS[-1], 'records', len(V), 'taxi', tot_taxi_wanted, tot_taxi_put)
for k, d in DIM.items(): print(k, len(d.l))
