#!/usr/bin/env python3
"""One segment per model family (approved table of 16.12.2026).

Replaces the old price-per-version rule, which split one family across segments
(Jaecoo 8 Luxury vs Limited, Corolla in seven segments). The key is (vehicle kind, family),
where family is the dashboard's brand|model. Passenger and commercial registrations of the
same name (Berlingo van vs Berlingo passenger) are different kinds and may differ.

Source of truth, in order: the curated map below (🟡, size by the family's length band and
its usual market positioning), then a rule on the family's dominant body, brand class and
median list price (🟠). check() fails if any family ends up in more than one segment.
"""
import collections, statistics, sys

# code, label (dashboard), group (the same groups as the importer room's group columns)
SEGMENTS = [
    ('A', 'מיני', 'קטן'),
    ('B', 'סופר-מיני', 'קטן'),
    ('BS', 'משפחתי קטן', 'משפחתי'),
    ('C', 'משפחתי', 'משפחתי'),
    ('D', 'משפחתי גדול', 'משפחתי'),
    ('E', 'מנהלים', 'מנהלים ויוקרה'),
    ('F', 'יוקרה', 'מנהלים ויוקרה'),
    ('JB', 'פנאי קטן', 'פנאי שטח'),
    ('JC', 'פנאי בינוני', 'פנאי שטח'),
    ('JD', 'פנאי גדול', 'פנאי שטח'),
    ('JEF', 'פנאי פול-סייז', 'פנאי שטח'),
    ('LJC', 'פנאי-יוקרה קטן', 'פנאי-יוקרה'),
    ('LJD', 'פנאי-יוקרה בינוני', 'פנאי-יוקרה'),
    ('LJE', 'פנאי-יוקרה גדול', 'פנאי-יוקרה'),
    ('MC', 'מיניוואן קומפקטי', 'רב-תכליתי'),
    ('MDE', 'מיניוואן גדול', 'רב-תכליתי'),
    ('S', 'ספורט', 'ספורט'),
    ('PU', 'טנדר', 'מסחרי קל'),
    ('N1', 'מסחרי קל / וואן', 'מסחרי קל'),
]
# vehicles outside private and light commercial (decision 16.12.2026: every vehicle gets a class). The build already
# writes the class into the body field of these rows: engine volume for two-wheelers, gross weight for trucks, EU
# category for buses.
HEAVY = [
    ('2E', 'דו-גלגלי חשמלי', 'דו-גלגלי ותלת', ('דו-גלגלי', 'חשמלי')),
    ('2S', 'דו-גלגלי עד 125 סמ"ק', 'דו-גלגלי ותלת', ('דו-גלגלי', 'עד 125 סמ"ק')),
    ('2M', 'דו-גלגלי 126–500 סמ"ק', 'דו-גלגלי ותלת', ('דו-גלגלי', '126 עד 500 סמ"ק')),
    ('2L', 'דו-גלגלי מעל 500 סמ"ק', 'דו-גלגלי ותלת', ('דו-גלגלי', 'מעל 500 סמ"ק')),
    ('2U', 'דו-גלגלי, נפח לא ידוע', 'דו-גלגלי ותלת', ('דו-גלגלי', None)),
    ('3W', 'תלת-אופנוע ורכב זעיר', 'דו-גלגלי ותלת', ('תלת-אופנוע ורכב זעיר', None)),
    ('T1', 'משאית 3.5–12 טון', 'משאיות', ('משאית', 'עד 12 טון')),
    ('T2', 'משאית 12–26 טון', 'משאיות', ('משאית', '12 עד 26 טון')),
    ('T3', 'משאית מעל 26 טון', 'משאיות', ('משאית', 'מעל 26 טון')),
    ('BM', 'מיניבוס', 'אוטובוסים', ('אוטובוס ומיניבוס', 'מיניבוס (M2)')),
    ('BB', 'אוטובוס', 'אוטובוסים', ('אוטובוס ומיניבוס', 'אוטובוס (M3)')),
]
SEGMENTS_ALL = SEGMENTS + [(c, l, g) for c, l, g, _ in HEAVY]
LABEL = {c: l for c, l, _ in SEGMENTS_ALL}
ORDER = [l for _, l, _ in SEGMENTS]
ORDER_ALL = [l for _, l, _ in SEGMENTS_ALL]
UNCLASSIFIED = 'לא מסווג'
def heavy_label(kind, cls):
    """kind and class (the row's body field) -> label, for vehicles outside private and light commercial."""
    exact = next((l for _, l, _, (k, c) in HEAVY if k == kind and c == cls), None)
    return exact or next((l for _, l, _, (k, c) in HEAVY if k == kind and c is None), UNCLASSIFIED)

LUX = {'מרצדס', 'ב מ וו', 'אאודי', 'לקסוס', 'וולבו', 'לנד רובר', 'פורשה', 'קאדילאק', 'אינפיניטי', 'ג\'נסיס',
       'אלפא רומיאו', 'די אס', 'יגואר', 'מזרטי', 'לינקולן', 'בנטלי', 'רולס רויס', 'פרארי', 'למבורגיני', 'אסטון מרטין', 'מקלארן'}
SUV = {'פנאי-שטח', 'שדה'}
CAB = {'תא כפול', 'תא בודד'}
VAN = {'MPV', 'ואן/נוסעים', 'קומבי'}
SPORT = {'קופה', 'קבריולט'}

# premium marker, independent of size (decision 16.12.2026): every luxury brand, plus Mini and Abarth,
# which sit in small segments by size but are sold as premium
PREMIUM_FAMILIES = {'ב מ וו|COOPER', 'ב מ וו|JOHN', 'ב מ וו|ONE', 'ב מ וו|COUNTRYMAN', 'פיאט|ABARTH 500'}
NOT_PREMIUM_MODELS = {'SPRINTER', 'VITO', 'CITAN', 'CRAFTER'}
def is_premium(family, code=None):
    """Premium marker. Vans and pickups are never premium, whatever the brand."""
    if code in ('N1', 'PU') or family.split('|', 1)[-1] in NOT_PREMIUM_MODELS: return False
    b, m = (family.split('|', 1) + [''])[:2]
    return (b in LUX or b == 'מיני' or family in PREMIUM_FAMILIES or m in MINI_NAMES
            or family.startswith(('יונדאי|GENESIS', 'ניסאן|INFINITI', 'ניסאן|QX')))
MINI_NAMES = {'COOPER', 'ONE', 'JOHN', 'JCW', 'MINI', 'COUNTRYMAN'}

# brand|MODEL (as in dims.md) -> code. Passenger kind unless the family is mainly commercial.
_C = """
A: קיה|PICANTO; יונדאי|I10; שברולט|SPARK; מיצובישי|SPACE STAR; סוזוקי|IGNIS; פיאט|FIAT 500; טויוטה|AYGO; סוזוקי|CELERIO; אופל|ADAM; ליפמוטור|T03; ליפמוטור|T03D; פיאט|ABARTH 500; סמארט|EQ; סיטרואן|C1
B: יונדאי|I20; טויוטה|YARIS; מזדה|2; מזדה|MAZDA 2; סיאט|IBIZA; סוזוקי|SWIFT; סקודה|FABIA; סיטרואן|C3; מ.ג'י|MG3; רנו|CLIO; פיג'ו|208; הונדה|JAZZ; קיה|RIO; מרוטי סוזוקי|BALENO; אופל|CORSA; דאצ'יה|SANDERO; פולקסווגן|POLO; ניסאן|MICRA; אאודי|A1; ב מ וו|COOPER; דונגפנג|BOX; רנו|ZOE; ג'אק|JAC 30; פיאט|GRAND PANDA; ב מ וו|ONE; ב מ וו|JOHN
BS: יונדאי|ACCENT; דאצ'יה|LOGAN; מיצובישי|ATTRAGE; סקודה|RAPID; הונדה|CITY
C: טויוטה|COROLLA; סקודה|OCTAVIA; יונדאי|IONIQ; יונדאי|ELANTRA; רנו|MEGANE; סקודה|SCALA; ניסאן|SENTRA; מזדה|3; מזדה|MAZDA 3; מ.ג'י|MG4; פולקסווגן|GOLF; בי ווי די|DOLPHIN; קיה|CEED; הונדה|CIVIC; פורד|FOCUS; סיאט|LEON; קיה|XCEED; אורה|ORA; אורה|ORA 3; אאודי|A3; מרצדס|A; מרצדס|CLA; ב מ וו|סדרה 1; איויאיסי|LIMO; בי ווי די|SEAL 5; טויוטה|PRIUS; קופרה|CUPRA; מ.ג'י|MG5; סיטרואן|C4X; רנו|GRAND COUPE; טויוטה|AURIS; יונדאי|I30; לקסוס|CT200H; מרצדס|B; פיג'ו|408; ניסאן|LEAF; סובארו|IMPREZA; וולבו|V40; אופל|ASTRA; די אס|DS4; צ'רי|FX; אלפא רומיאו|ALFA GIULIETTA; פיג'ו|308; סיטרואן|E-C4 X; אורה|ORA 03; רנו|MEGAN; שברולט|CRUZE; באייק|EU5
D: טסלה|MODEL 3; סקודה|SUPERB; יונדאי|SONATA; טויוטה|CAMRY; צ'רי|ARRIZO 8; מזדה|6; מזדה|MAZDA 6; מרצדס|C; ב מ וו|סדרה 3; אאודי|A4; אאודי|A5; וולבו|S60; אקספנג|P7I; אקספנג|P7 PLUS; יונדאי|IONIQ 6; זיקר|ZEEKR 001; פולסטאר|POLESTAR 2; פולקסווגן|PASSAT; ניסאן|ALTIMA; ניסאן|MAXIMA; קיה|OPTIMA; לקסוס|IS300; לקסוס|IS300H; שברולט|MALIBU; פורתינג|S7; אף איי דבליו|EH7; ב מ וו|I4; אלפא רומיאו|GIULIA; וולבו|V60CC; פיג'ו|508; אורה|ORA 07; פולקסווגן|ARTEON; בי ווי די|HAN; פולקסווגן|ID.7; שברולט|IMPALA
E: מרצדס|E; ב מ וו|סדרה 5; מרצדס|EQE; לקסוס|ES300H; אאודי|A6; אאודי|A7; ב מ וו|I5; טסלה|MODEL S; וולבו|S90; מרצדס|CLS
F: מרצדס|S; ב מ וו|סדרה 7; אאודי|A8
JB: טויוטה|YARIS CROSS; קיה|STONIC; סיאט|ARONA; יונדאי|VENUE; קיה|SELTOS; סקודה|KAMIQ; ג'אקו אומודה|JAECOO 5; מיצובישי|ASX; סוזוקי|VITARA; סוזוקי|S-CROSS; פיג'ו|2008; מ.ג'י|ZS; צ'רי|TIGGO 4; ניסאן|JUKE; מזדה|CX-3; דאצ'יה|DUSTER; טויוטה|AYGO X; סוזוקי|SX4; בי ווי די|ATTO 2; יונדאי|BAYON; שברולט|TRAIL; הונדה|HR-V; סוזוקי|CROSSOVER; סוזוקי|JIMNY; פולקסווגן|T-CROSS; רנו|CAPTUR; סמארט|HASHTAG; אופל|MOKKA; סרס|SERES 3; פולקסווגן|T-ROC; ג'יפ|AVENGER; פורד|PUMA; קיה|EV3; קיי ג'י מובילי|TIVOLI; אופל|CROSSLAND; אופל|CROSSLAND X; פולקסווגן|TAIGO; רנו|SYMBIOZ; גי.איי.סי|GE3; ג'אק|JAC 40; יונדאי|KONA; סאנגיונג|TIVOLI; סוזוקי|E VITARA
JC: קיה|SPORTAGE; טויוטה|RAV 4; יונדאי|TUCSON; קיה|NIRO; קיה|NIRO PLUS; בי ווי די|ATTO 3; מזדה|CX-5; טויוטה|COROLLA CROSS; טויוטה|C-HR; טויוטה|C-HR PLUS; ג'אקו אומודה|JAECOO 7; ג'ילי|GEOMETRY; ניסאן|QASHQAI; פיג'ו|3008; סובארו|FORESTER; סקודה|KAROQ; סיאט|ATECA; מיצובישי|ECLIPSE CROSS; סובארו|XV; סובארו|CROSSTREK; מ.ג'י|EHS; מ.ג'י|HS; צ'רי|TIGGO 7 PRO; צ'רי|TIGGO 7; מזדה|CX-30; יונדאי|IONIQ 5; סיאט|CUPRA; פולקסווגן|TIGUAN; סיטרואן|C5; ג'ילי|EX5; שברולט|TRAX; רנו|ARKANA; שברולט|EQUINOX; דיפאל|S05; לינק אנד קו|LYNKCO 02; לינק אנד קו|LYNKCO 01; סקודה|ENYAQ; ג'אקו אומודה|OMODA 7; זיקר|ZEEKR X; טויוטה|BZ4X; איווייס|U5; אורה|GWM; קופרה|FORMENTOR; איון|AION; גי.איי.סי|AION; הונדה|CR-V; מ.ג'י|MARVEL; רנו|AUSTRAL; פולקסווגן|ID4; פולקסווגן|ID.5; רנו|KADJAR; קיה|EV6; פורתינג|FRIDAY; פורד|KUGA; אופל|GRANDLAND X; אופל|GRANDLAND; מ.ג'י|S6; מ.ג'י|S5; ליפמוטור|B10; דונגפנג|MAGE; דאצ'יה|BIGSTER; ג'יי איי סי|E-JS4; אף איי דבליו|EHS 5; קופרה|TAVASCAN; סאנגיונג|KORANDO; לינק אנד קו|LYNK; ג'יפ|COMPASS; הונדה|ZR-V; קופרה|TERRAMAR
JD: מיצובישי|OUTLANDER; סקודה|KODIAQ; טסלה|MODEL Y; צ'רי|TIGGO8PRO; צ'רי|TIGGO 8; בי ווי די|SEAL; אקספנג|G6; ניסאן|X-TRAIL; ג'אקו אומודה|JAECOO 8; קיה|SORENTO; מ.ג'י|S9; ג'ילי|STARRAY; בי ווי די|SEALION 5; פיג'ו|5008; ג'יפ|WRANGLER; קרייזלר|WRANGLER; ג'יפ|GRAND CHEROKEE; קרייזלר|GRAND CHEROKEE; סרס|SERES; יונדאי|SANTA FE; סקיוול|ET5; קיי ג'י מובילי|TORRES; טויוטה|HIGHLANDER; קיי ג'י מובילי|REXTON; סאנגיונג|REXTON; זיקר|ZEEKR; ליפמוטור|C10; דיפאל|DEEPAL; אקספנג|G9; צ'רי|TIGGO 9; ג'אקו אומודה|OMODA 9; לינק אנד קו|LYNKCO 08; שברולט|BLAZER; רנו|KOLEOS; פורד|BRONCO; וואי|WEY; אף איי דבליו|EHS 7; וויה|COURAGE; בי ווי די|SEALION 7; וויה|FREE; בי ווי די|TANG; פורד|EDGE; אוואטר|AVATR 11; איי אם|IM6; קרייזלר|JEEP; ג'יפ|JEEP; פורד|EDGE-SEL; סובארו|OUTBACK; סובארו|EVOLTIS; פורד|FORD; די.אף.אס.קיי|G580; אופל|FRONTERA
JEF: טויוטה|LAND CRUISER; שברולט|TRAVERSE; פורד|EXPLORER-ST; פורד|EXPLORER; פורד|EXPLORER-LIMITE; קאדילאק|ESCALADE; יונדאי|PALISADE; מזדה|CX-90; ג'י.אמ.סי|HUMMER; פולקסווגן|ATLAS; טסלה|MODEL X; ב מ וו|X7; מרצדס|GLS; מרצדס|G; לנד רובר|RANGE ROVER; אף איי דבליו|E-HS9; פורד|EXPEDITION; פורד|LINCOLN; טויוטה|TOYOTA
LJC: אאודי|Q3; וולבו|XC40; וולבו|XC40P8; וולבו|XC40P6; וולבו|EX30; וולבו|C40; ב מ וו|X1; ב מ וו|X2; מרצדס|GLA; מרצדס|EQA; מרצדס|EQB; אאודי|Q2; אאודי|Q4; אאודי|RSQ 3; לקסוס|UX250H; לקסוס|UX300H; לקסוס|UX300; לקסוס|UX200; לקסוס|LBX; קאדילאק|XT4; קאדילאק|OPTIQ; אלפא רומיאו|TONALE; אלפא רומיאו|JUNIOR; די אס|DS7; ב מ וו|COUNTRYMAN; לקסוס|RZ350E; די אס|DS3; יגואר|E-PACE
LJD: מרצדס|GLC; מרצדס|EQC; וולבו|XC60; ב מ וו|X3; ב מ וו|X4; אאודי|Q5; אאודי|SQ5; לקסוס|NX350H; לקסוס|NX300H; לקסוס|NX450PHEV; לקסוס|RZ300E; יונדאי|GENESIS; לנד רובר|R.ROVER; לנד רובר|DEFENDER 90; פורשה|MACAN; קאדילאק|XT5; אלפא רומיאו|STELVIO; ניסאן|INFINITI; ניסאן|QX55; לקסוס|NX300; לנד רובר|DISCOVRY SPORT; לקסוס|RZ450E; פורשה|MACAN 4; יגואר|I-PACE
LJE: מרצדס|GLE; ב מ וו|X5; ב מ וו|X6; ב מ וו|IX; מרצדס|EQS; מרצדס|AMG; אאודי|Q7; אאודי|Q8; אאודי|ETRON; וולבו|XC90; לקסוס|RX350H; לקסוס|RX450H; לקסוס|RX300; לקסוס|RX450PHEV; לנד רובר|R ROVER; לנד רובר|RANGE R.SPORT; לנד רובר|DEFENDER 110; פורשה|CAYENNE; קאדילאק|XT6; לנד רובר|DEFENDER; לנד רובר|RANGE R.; לנד רובר|DISCOVERY; לנד רובר|RANG
MC: סיטרואן|BERLINGO; טויוטה|CITY; פולקסווגן|CADDY; אופל|COMBO; טויוטה|PRIUS PLUS; רנו|KANGOO; סיטרואן|C4; דאצ'יה|JOGGER; דאצ'יה|DOKKER; דאצ'יה|LODGY; רנו|GRAND SCENIC; ניסאן|NV200; קיה|CARENS; פיאט|DOBLO
MDE: קיה|CARNIVAL; פולקסווגן|CARAVELLE; יונדאי|STARIA; טויוטה|SIENNA; מקסוס|MIFA 7; מקסוס|MIFA 9; מקסוס|MAXUS; מרצדס|V; מרצדס|VITO; קרייזלר|PACIFICA; יונדאי|H1; רנו|TRAFIC; סיטרואן|JUMPY; מרצדס|SPRINTER; פולקסווגן|T6; טויוטה|PROACE
S: ב מ וו|סדרה 4; ב מ וו|סדרה 2; ב מ וו|M4; ב מ וו|M2; ב מ וו|Z4; פורד|MUSTANG; מרצדס|CLE; סובארו|BRZ; אאודי|TT; אאודי|RS3; פורשה|911; פורשה|718; פורשה|TAYCAN; שברולט|CORVETTE; שברולט|CAMARO; אאודי|S3; ב מ וו|M3; פורשה|PANAMERA 4
PU: טויוטה|HILUX; איסוזו|D-MAX; מיצובישי|L200; איסוזו|PICK-UP; פורד|RANGER; פוטון|TUNLAND; פולקסווגן|AMAROK; קיי ג'י מובילי|MUSSO; מקסוס|ETERRON 9; שברולט|COLORADO; פוטון|E TUNLAND; קיה|K2500; קרייזלר|GLADIATOR; פורד|F150
"""
CURATED = {}
for _line in _C.strip().splitlines():
    _code, _rest = _line.split(':', 1)
    for _fam in _rest.split(';'):
        _fam = _fam.strip()
        if _fam:
            if _fam in CURATED: raise SystemExit('duplicate family in curated map: ' + _fam)
            CURATED[_fam] = _code.strip()


def _bymodel():
    m = collections.defaultdict(set)
    for f, c in CURATED.items(): m[f.split('|', 1)[1]].add(c)
    out = {k: next(iter(v)) for k, v in m.items() if len(v) == 1}
    out.update({'COOPER': 'B', 'ONE': 'B', 'JOHN': 'B', 'JCW': 'B', 'MINI': 'B', 'COUNTRYMAN': 'LJC', 'ACEMAN': 'LJC'})
    return out
BYMODEL = _bymodel()


def rule(kind, body, price, brand):
    """Fallback for families not in the curated map (🟠)."""
    p = price or 0
    if kind == 1:
        return 'PU' if body in CAB else 'N1'
    if body in CAB: return 'PU'
    if body in SPORT: return 'S'
    lux = brand in LUX
    if body in SUV:
        if lux: return 'LJC' if p < 320000 else ('LJD' if p < 480000 else 'LJE')
        return 'JB' if p < 150000 else ('JC' if p < 210000 else ('JD' if p < 320000 else 'JEF'))
    if body in VAN or body in ('סגור/משלוח', 'משא אחוד'):
        return 'MC' if p < 230000 else 'MDE'
    if lux: return 'C' if p < 280000 else ('D' if p < 400000 else ('E' if p < 700000 else 'F'))
    if not p: return 'C'
    return 'A' if p < 100000 else ('B' if p < 135000 else ('C' if p < 210000 else ('D' if p < 320000 else 'E')))


def assign(records, md_names, bd_names, br_names, units, price):
    """records: list of V rows of kinds 0 and 1. Returns {(kind, md_index): (label, how)}.
    units(v) -> registrations of the row, price(v) -> latest list price or 0."""
    fam = collections.defaultdict(lambda: {'bd': collections.Counter(), 'pr': [], 'br': None})
    for v in records:
        k = (v[0], v[4]); f = fam[k]
        f['bd'][bd_names[v[8]]] += units(v) or 1
        p = price(v)
        if p: f['pr'].append(p)
        f['br'] = br_names[v[3]]
    out, w = {}, {}
    for (kind, mi), f in fam.items():
        name = md_names[mi]
        body = f['bd'].most_common(1)[0][0]
        pr = statistics.median(f['pr']) if f['pr'] else 0
        code = CURATED.get(name)
        how = 'curated'
        if not code and kind == 0 and body not in SPORT:
            code = BYMODEL.get(name.split('|', 1)[1]); how = 'model-name' if code else 'rule'
        # a commercial registration of a passenger family (fleet two-seaters) keeps the family's segment;
        # only van families (Berlingo, Caddy, Caravelle) split into passenger MPV and commercial van
        if code and kind == 1 and code in VANPAIR:
            code = None
        if kind == 1 and body in CAB:
            code = 'PU'
        if not code: how = 'rule'
        out[(kind, mi)] = [code or rule(kind, body, pr, f['br']), how]
        w[(kind, mi)] = sum(f['bd'].values())
    # one family, one segment: when the two kinds disagree and they are not an MPV/van pair, the kind
    # with more registrations decides for both
    for (kind, mi) in list(out):
        if kind != 0 or (1, mi) not in out: continue
        a, b = out[(0, mi)], out[(1, mi)]
        if a[0] == b[0] or allowed_pair(a[0], b[0]): continue
        win = a if w[(0, mi)] >= w[(1, mi)] else b
        out[(0, mi)] = out[(1, mi)] = [win[0], win[1]]
    return {k: (LABEL[c], h) for k, (c, h) in out.items()}

VANPAIR = ('MC', 'MDE')
def allowed_pair(passenger, commercial):
    return (passenger in VANPAIR and commercial == 'N1') or commercial == 'PU'



def check(V, sg_index, md_names=None, labels=None):
    """Fail when a family sits in more than one segment. Passenger and commercial registrations of one
    family must agree, except van families (curated MC/MDE), whose commercial side is a van (N1)."""
    seen = collections.defaultdict(set)
    for v in V:
        if v[0] not in (0, 1): continue
        seen[v[4]].add(v[sg_index])
    lab = {l: c for c, l, _ in SEGMENTS}
    def ok(s):
        if len(s) == 1: return True
        if len(s) != 2 or not labels: return False
        c = sorted(lab.get(labels[i]) for i in s)
        return c in (['MC', 'N1'], ['MDE', 'N1']) or 'PU' in c
    bad = [md_names[k] if md_names else k for k, s in seen.items() if not ok(s)]
    if bad:
        raise SystemExit(f'SEGMENT CHECK FAILED: {len(bad)} families split across segments, e.g. {bad[:5]}')
    return len(seen)


def apply_to(data):
    """Re-segment an ir.json dict in place (dims.sg and field 6 of every row). Returns a summary."""
    D, V = data['dims'], data['V']
    units = lambda v: sum(v[12][1::2]) if v[12] else 0
    price = lambda v: (v[11][-1] if v[11] else 0)
    pm = [v for v in V if v[0] in (0, 1)]
    seg = assign(pm, D['md'], D['bd'], D['br'], units, price)
    labels = ORDER_ALL + [UNCLASSIFIED]
    idx = {l: i for i, l in enumerate(labels)}
    how = collections.Counter()
    for v in V:
        if v[0] in (0, 1):
            lab, h = seg[(v[0], v[4])]
            v[6] = idx[lab]; how[h] += units(v)
        else:
            v[6] = idx[heavy_label(D['kind'][v[0]], D['bd'][v[8]])]   # two-wheelers, trucks, buses: their own class
    D['sg'] = labels
    fams = check(V, 6, D['md'], labels)
    return {'families': fams, 'units_curated': how['curated'], 'units_model_name': how['model-name'], 'units_rule': how['rule']}


def check_page(path):
    """The importer room's group columns (const GRP in cars.html) must name every segment label,
    or units fall into the "other" column. Fails on the old labels too."""
    import re
    html = open(path, encoding='utf-8').read()
    m = re.search(r"const GRP=\[\['.*?\]\]\];", html)
    if not m: raise SystemExit('SEGMENT PAGE CHECK: const GRP not found in ' + path)
    missing = [l for l in ORDER_ALL if "'" + l.replace('"', '\\"') + "'" not in m.group(0) and "'" + l + "'" not in m.group(0)]
    if missing: raise SystemExit(f'SEGMENT PAGE CHECK FAILED: {path} GRP lacks {missing}')
    return 'page groups cover all %d segments' % len(ORDER_ALL)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--page']:
        print(check_page(sys.argv[2])); sys.exit(0)
    import json
    for path in sys.argv[1:]:
        d = json.load(open(path, encoding='utf-8'))
        print(path, apply_to(d))
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
