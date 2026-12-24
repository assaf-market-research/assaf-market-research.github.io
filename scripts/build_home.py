#!/usr/bin/env python3
"""Builds index.html, the home page "עושים סדר במספרים", which is also the entry of the site: the approval of the terms is at its bottom (approved by Assaf 22.12.2026).

index.html is never edited by hand. Its content comes from:
  gen/home/source.html      the home data: categories, markets, card figures, terms and "how to read"
  gen/sources.json          the source census: every thread on the page is one source of one market
  connected.html            LINKS and SECTORS: the documented links between markets
  scripts/templates/home.html   the design and the behaviour
Run after gen/sources_census.py and gen/conclusions_digest.py, before share_tags.py.

    python3 scripts/build_home.py [SITE_DIR]"""
import collections, html, json, os, re, sys
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'gen'))
import sources_census as SC
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf8').read()
E = html.escape
text = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
CK = ['gov', 'oecd', 'co', 'res', 'med']
ALIAS = {'Globes': 'גלובס', 'ynetnews': 'ynet', 'ice.co.il': 'ice', 'Calcalist Tech': 'כלכליסט'}
TYPES = [('גופים רשמיים', 'רשמי'), ('ארגונים בין-לאומיים', 'בין-לאומי'), ('דוחות חברות', 'חברות'), ('מחקר ודירוגים', 'מחקר'), ('תקשורת ופורטלים', 'תקשורת')]
CATC = ['#2459C4', '#4AA8DE', '#14224F', '#E0A634', '#1F8F86']


def categories(src):
    """Categories and their markets, in the order of the picker kept in the home data."""
    nav = re.search(r'<nav class="sector sbd".*?</nav>', src, re.S).group(0); out = []
    for n, t, body in re.findall(r'<details class="sbd-c[^"]*"[^>]*><summary><span class="k">\d+</span><b class="n">(\d+)</b><span class="t">(.*?)</span></summary>(.*?)</details>', nav, re.S):
        L = []
        for h, inner in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, re.S):
            inner = re.sub(r'<span class="tg-map">.*?</span>', '', inner, flags=re.S)
            if h != 'plans-map.html': L.append((h, text(inner)))
        if any(h == 'realestate.html' for h, _ in L): L += [('realestate.html?tab=cre', 'קניונים ומשרדים'), ('plans-map.html', 'מפת תכניות')]
        assert sum(1 for h, _ in L if '?' not in h and h != 'plans-map.html') == int(n), t
        out.append((text(t), int(n), L))
    assert len(out) == 8, 'eight categories expected'
    return out


def main():
    src, hub = rd('gen/home/source.html'), rd('connected.html')
    cen = json.loads(rd('gen/sources.json')); dash = {d['file']: d for d in cen['dash']}
    G = categories(src)
    # ---- sources: one thread per source of every market
    M, pubs = [], collections.Counter()
    def threads(f):
        d = dash[f]; want = dict(d['cnt']); L = []
        for c, t, nu, dq in d['items']:
            for _ in range(nu):
                if want.get(c, 0) > 0:
                    want[c] -= 1; p = SC.canon_pub(SC.first_seg(t)); L.append((ALIAS.get(p, p), CK.index(c)))
        assert not sum(want.values()) and len(L) == d['n'], f'{f}: {want}'
        return sorted(L, key=lambda s: (s[1], s[0]))
    raw = [(f[:-5], k, f, threads(f)) for k, (_, _, L) in enumerate(G) for f, _ in L if f in dash] + [('connected', len(G), 'connected.html', threads('connected.html'))]
    assert len(raw) == len(dash), 'every dashboard of the census is on the home page'
    for *_, L in raw: pubs.update(p for p, _ in L)
    names = [p for p, _ in pubs.most_common()]; ix = {p: i for i, p in enumerate(names)}
    M = [dict(k=i, d=k, n=dash[f]['n'], s=[[ix[p], c] for p, c in L]) for i, k, f, L in raw]
    # ---- links between markets
    sec = {m[0]: m[1] for m in re.findall(r"\{id:'(\w+)',n:'[^']*',href:'([^']*)'", hub)}
    links = re.findall(r"\{g:'((?:[^'\\]|\\.)*)',a:'(\w+)',b:'(\w+)'", hub[hub.index('var LINKS=['):])
    cat = {h: k for k, (_, _, L) in enumerate(G) for h, _ in L if '?' not in h}; nm = {h: n for _, _, L in G for h, n in L if '?' not in h}
    NET = [[g.replace("\\'", "'"), cat[sec[a]], cat[sec[b]], sec[a], sec[b], nm[sec[a]], nm[sec[b]]] for g, a, b in links]
    assert NET, 'no links in connected.html'
    # ---- markup
    def row(j, h, n):
        d = dash.get(h); tail = f'<bdi>{d["n"]}</bdi><em> מקורות</em><i class="go">כניסה ←</i>' if d else ('טאב' if '?' in h else 'מפה')
        return f'<a {"data-k=" + h[:-5] + " " if d else ""}href="{h}" style="--i:{j}"><b>{n}</b><span class="n">{tail}</span></a>'
    CATS = (f'<a class="all" data-k="connected" href="connected.html"><h2>התמונה המחוברת</h2><small><span class="n">{len(NET)}</span><em> קשרים</em></small><i class="go2" aria-hidden="true">←</i>'
            '<i class="pm" aria-hidden="true"></i><span class="sb">כל השווקים יחד</span></a><a class="full" href="connected.html">לתמונה המלאה ←</a>'
            + ''.join(f'<section class="cat"><button aria-expanded="false" aria-controls="m{k}"><h2>{t}</h2><small><span class="n">{n}</span><em> דשבורדים</em></small><i class="pm" aria-hidden="true"></i></button>'
                      f'<nav class="nm" aria-label="{t}">' + ''.join(f'<a href="{h}">{m}</a>' for h, m in L) + f'</nav><div class="mk" id="m{k}">' + ''.join(row(j, h, m) for j, (h, m) in enumerate(L)) + '</div></section>'
                      for k, (t, n, L) in enumerate(G)))
    PUBS = (''.join(f'<section class="g{" sc" if i > 2 else ""}"><button class="gh"><b><s>{a}</s><i>{b}</i></b><small></small></button><div class="gl"></div></section>' for i, (a, b) in enumerate(TYPES))
            + f'<div class="np"><b class="n">{len(NET)}</b><p>קשרים מתועדים בין השווקים</p><div class="nl"><span></span><strong></strong></div></div>')
    U = cen['total']; by = [cen['bycat'][k] for k in CK]; assert sum(by) == U
    official = round(sum(by[:3]) / U * 100); dt = cen['dated']; pc = lambda n: f'{round(n / U * 100)}%'
    body = lambda i: re.search(r'<details id="' + i + r'">.*?(<div class="body[^"]*">.*?)</details>', src, re.S).group(1)
    how = re.sub(r'<li><b>המספר הראשי בכל כרטיס</b>.*?</li>', '', body('d-trust'), flags=re.S)
    census = (f'בכל עדכון של האתר עוברים על כל דשבורד וקוראים את רשימת המקורות שלו. יחידת הספירה היא מסמך אחד או מאגר נתונים אחד: סדרה שכמה דשבורדים משתמשים בה נספרת פעם אחת בסך הכול, ובדף של כל שוק נספרים המקורות שלו, ולכן סכום הדשבורדים גדול מהסך ({cen["refs"]} הפניות). '
              '"רשמיים ודוחות חברות" הם מקורות שבהם המספר בא ממי שמדד או דיווח אותו: גוף רשמי (בנק ישראל, הלמ"ס, משרדי ממשלה), ארגון בין-לאומי (OECD) או דוח של החברה עצמה. מקור שנקרא דרך פורטל או עיתון נספר כתקשורת, גם כשהמספר עצמו רשמי או מדוח של חברה. '
              f'תאריך פרסום: {pc(dt["day"])} ביום מדויק, {pc(dt["month"])} בחודש, {pc(dt["api"])} מאגרים וטבלאות חיים (מוצגים תאריך המשיכה ותקופת הנתונים), {pc(dt["year"])} בשנה בלבד. ספירה (חישוב) 🟢 · סיווג אוטומטי 🟡 · נכון ל-{cen["asOf"]}.')
    table = ('<table><tbody>' + ''.join(f'<tr><th><i style="background:{CATC[i]}"></i>{E(c[1])}</th><td class="n">{by[i]}</td><td class="n">{by[i] / U * 100:.1f}%</td></tr>' for i, c in enumerate(cen['cats']))
             + f'</tbody><tfoot><tr><th>סה"כ</th><td class="n">{U}</td><td class="n">100%</td></tr></tfoot></table>')
    dlg = lambda i, lab, t, b: f'<dialog id="g-{i}" aria-label="{lab}"><header><h2>{t}</h2><button aria-label="סגירה">×</button></header><div class="dc">{b}</div></dialog>'
    DLG = dlg('src', 'מקורות', 'על מה נשען כל מספר', table + f'<p>{E(census, quote=False)}</p>') + dlg('read', 'איך לקרוא את הנתונים', 'איך לקרוא את הנתונים', how) + dlg('legal', 'תנאי שימוש', 'תנאי שימוש והבהרות משפטיות', body('d-legal'))
    # ---- head and tail kept from the home data: icons, terms gate, app, counter
    keep = lambda rx: re.search(rx, src, re.S).group(0)
    ver = re.search(r'<!--amr-version [^>]*-->', src).group(0); title = keep(r'<title>.*?</title>')
    HEAD = (ver + '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + ''.join(re.findall(r'<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>', src)) + '<meta name="amr-theme" content="ora-1"><meta name="theme-color" content="#F4F2EC">'
            + title + ''.join(re.findall(r'<meta name="(?:apple-mobile-web-app-[a-z-]+|mobile-web-app-capable|application-name|description)"[^>]*>', src)) + '<meta property="og:site_name" content="Assaf Market Research">'
            + keep(r'<script data-goatcounter[^>]*></script>'))
    TAIL = keep(r"<script>if\('serviceWorker' in navigator\)\{.*?</script>") + (re.search(r'<script[^>]*id="amr-desktop-icon"[^>]*>.*?</script>', src, re.S) or [''])[0]
    nxt = re.search(r'עדכון הבא <b>(\d\d\.\d\d\.\d{4})</b>', src).group(1); qtr = re.search(r'נתוני החברות עד\D{0,40}?(Q[1-4] 20\d\d)', src, re.S).group(1)
    gid = {}
    for g, lab in re.findall(r'<section class="grp" id="(g-\w+)".*?<h2 class="gh"[^>]*>(.*?)<span', src, re.S):
        gid[g] = next(k for k, (t, _, _) in enumerate(G) if t == text(lab))
    assert len(gid) == 8
    p = rd('scripts/templates/home.html')
    for k, v in dict(HEAD=HEAD, TAIL=TAIL, CATS=CATS, PUBS=PUBS, DLG=DLG, NET=js(NET), M=js(M), P=js([[n] for n in names]), G=js(by), GIDS=js(gid), UNIQUE=str(U), PUBN=str(cen['publishers']), OFF=str(official), NEXT=nxt, QTR=qtr).items():
        assert f'@@{k}@@' in p, k; p = p.replace(f'@@{k}@@', v)
    assert '@@' not in p, re.findall(r'@@\w+', p)[:3]
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf8').write(p)
    print(f'home: {len(p) // 1024} KB · {len(raw) - 1} dashboards · {U} sources, {official}% official or company reports · {sum(m["n"] for m in M)} threads · {len(NET)} links · next update {nxt}')


if __name__ == '__main__': main()
