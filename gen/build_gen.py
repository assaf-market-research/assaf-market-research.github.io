"""Build a sector dashboard from /home/claude/gen/<id>.json using the site engine (payments.html CSS+lib) and gen/engine.js."""
import re, json, sys, html, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # plan B: every input comes from the repo
sid = sys.argv[1]; SITE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, '_build')
cfg = json.load(open(os.path.join(ROOT, 'gen', f'{sid}.json'), encoding='utf8'))
# build-only overlay (plan B, 18.12.2026): body wording the live page carries but G does not (b_* keys never reach G).
# Kept outside gen/<id>.json because extract_configs.py rewrites that file from the live G.
_ov = os.path.join(ROOT, 'gen', 'overlays', f'{sid}.json')
if os.path.exists(_ov):
    _o = json.load(open(_ov, encoding='utf8'))
    for _s in cfg['sections']: _s.update(_o.get('sections', {}).get(_s.get('id'), {}))
    for _k in ('concl', 'lead'): cfg[_k].update(_o.get(_k, {}))
pay = open(os.path.join(ROOT, 'payments.html'), encoding='utf8').read()
import os
pay = re.sub(r'<!--(xc|uni)-start-->.*?<!--\1-end-->', '', pay, flags=re.S)  # page-level layers are added by scripts/build_xc.py and scripts/build_uni.py, not copied
SPLIT = '<script>' + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uni', 'split.js'), encoding='utf8').read() + '</script>'  # split-wide v3, the only version
E = lambda s: html.escape(str(s), quote=False)
head = pay[:pay.find('<style>')].replace('<title>Assaf Market Research · שוק התשלומים</title>', f'<title>Assaf Market Research · {E(cfg["navLabel"])}</title>')
assert cfg['navLabel'] in head
styles = re.findall(r'<style[^>]*>.*?</style>', pay, re.S)
styles = [x for x in styles if '#panel-xc' not in x]  # payments' own conclusions-tab CSS is not part of the engine shell
scripts = re.findall(r'(<script[^>]*>)(.*?)</script>', pay, re.S)
big = max((s for t, s in scripts), key=len); lib = big[:big.find('var GEO=')]
small = [SPLIT if 'split-wide' in s else t + s + '</script>' for t, s in scripts if len(s) < 5000 and 'amr-polish' not in t]
if not any('split-wide v3' in x for x in small): small.append(SPLIT)
assert sum('split-wide' in x for x in small) == 1 and any('split-wide v3' in x for x in small)
nav = re.search(r'<nav class="sector[^"]*"[^>]*>(.*?)</nav>', pay, re.S).group(1).replace(' aria-current="page"', '')
nav = re.sub(r'<a class="sx" href="[^"]+"><i style="[^"]*" aria-hidden="true"></i>[^<]*</a>', '', nav)  # drop generated links already present in payments.html; NAVX re-adds them
NAVX = json.load(open(os.path.join(ROOT, 'gen', '_nav.json'), encoding='utf8'))  # [[file,label,color],...] new dashboards
add = ''.join(f'<a class="sx" href="{f}"{" aria-current=\"page\"" if f == cfg["file"] else ""}><i style="background:{c}" aria-hidden="true"></i>{E(l)}</a>' for f, l, c in NAVX)
nav = nav.replace('<a class="sx sx-home"', add + '<a class="sx sx-home"')

def section(s):
    i = s.get('id'); t = s['type']
    if t == 'part': return f'<div class="part"><b>{E(s["n"])}</b><span>{E(s["t"])}</span></div>'
    h = f'<section id="s-{i}"><h3>{E(s["title"])}</h3>' + (f'<p class="sub">{E(s["sub"])}</p>' if s.get('sub') else '')
    if t == 'chart':
        h += f'<div class="box"><div class="ctl" id="lg-{i}"></div><div class="ch" id="ch-{i}"></div><div id="tb-{i}"></div><div class="cap">{E(s.get("cap",""))}</div></div>'
    elif t == 'tm':
        h += f'<div class="grid2"><div class="box"><h4>{E(s.get("b_h4a",s.get("h4a","מפה")))}</h4><div class="u">{html.escape(s.get("u",""))}</div><div class="{"dn mvd" if s.get("pie") else "tm mvt"}" id="tm-{i}"></div><div class="cap">{E(s.get("cap",""))}</div></div><div class="box"><h4>{E(s.get("b_h4b",s.get("h4b","הטבלה")))}</h4><div class="u">{html.escape(s.get("b_u2", s.get("u2", s.get("u","") + " · % מהסך")))}</div><div id="tb-{i}"></div></div></div>'
    elif t == 'table':
        if s.get('search'): h += f'<div class="ctl"><span class="lab">חיפוש</span><input class="srch" id="q-{i}" type="search" placeholder="חיפוש" aria-label="חיפוש בטבלה"></div>'
        h += f'<div id="tb-{i}"></div>' + (f'<div class="cap">{E(s["cap"])}</div>' if s.get('cap') else '')
    elif t == 'fam':
        h += f'<div class="famg" id="fm-{i}"></div>' + (f'<div class="cap">{E(s["cap"])}</div>' if s.get('cap') else '') + ((f'<details class="more"><summary>{E(s["moreL"])}</summary>' + (f'<div class="ctl"><span class="lab">חיפוש</span><input class="srch" id="q-{i}" type="search" placeholder="חיפוש" aria-label="חיפוש בטבלה"></div>' if s.get('search') else '') + f'<div id="tb-{i}"></div></details>') if s.get('rows') else '')
    elif t == 'map':
        h += f'<div class="ctl" id="mm-{i}"></div><div class="mapwrap{(" "+s.get("b_wrapcls",s.get("wrapcls",""))) if s.get("b_wrapcls",s.get("wrapcls")) else ""}"><div class="mapcol"><div class="mapfig mvm"><svg id="mp-{i}" viewBox="0 0 170.5 400" preserveAspectRatio="xMidYMid meet" role="img" aria-label="מפת מחוזות"></svg><div class="mlbls" id="ml-{i}"></div></div></div><div><div class="mlegend" id="mg-{i}"></div><div id="ms-{i}"></div></div></div><div class="box"><h4>{E(s.get("h4","המחוזות"))}</h4><div class="u">{E(s.get("u",""))}</div><div id="tb-{i}"></div><div class="cap">{E(s.get("cap",""))}</div></div>'
    elif t == 'cards': h += f'<div class="cards" id="cd-{i}"></div>'
    elif t == 'links': h += f'<div class="ctl" id="fl-{i}"></div><div id="tb-{i}"></div>'
    elif t == 'src': h += f'<div id="tb-{i}"></div>'
    if s.get('read'): h += f'<p class="read"><b>קריאה (פרשנות):</b> {E(s["read"])}</p>'
    return h + '</section>'

secs = [s for s in cfg['sections']]
navm = ''.join(f'<a href="#s-{s["id"]}">{E(s["nav"])}</a>' for s in secs if s.get('nav'))
P = cfg.get('companies')
tabs = '<button class="tab" role="tab" id="t-m" aria-selected="true" aria-controls="p-m">שוק</button>' + ('<button class="tab" role="tab" id="t-p" aria-selected="false" aria-controls="p-p">חברות</button>' if P else '') + '<button class="tab" role="tab" id="t-c" aria-selected="false" aria-controls="p-c">מסקנות ותחזית</button>'
L = cfg['lead']; C = cfg['concl']
body = f'''<nav class="sector" aria-label="בחירת שוק">{nav}</nav>
<header class="top" id="top"><div class="tr1"><div class="brand"><h1>{E(cfg["h1"])}</h1><span class="made">Assaf Market Research · <span lang="en" dir="ltr">Made for Assaf Shachar™</span> · <a class="nw" href="tel:+972547700732"><bdi dir="ltr">054-7700732</bdi></a> · <a class="nw" href="mailto:ashachar17@gmail.com"><bdi dir="ltr">ashachar17@gmail.com</bdi></a></span></div><div class="tabs" role="tablist">{tabs}</div></div>
<nav class="lk" id="nav-m" aria-label="ניווט בלשונית השוק">{navm}</nav>
{('<nav class="lk" id="nav-p" aria-label="ניווט בלשונית החברות" hidden><a href="#c-kpi">מבט על</a><a href="#c-rev">הכנסות</a><a href="#c-net">רווח</a><a href="#c-tbl">טבלת חברות</a>' + ''.join(f'<a href="#s-{x["id"]}">{E(x["nav"])}</a>' for x in P.get('extra', [])) + '<a href="#c-notes">הערות</a></nav>') if P else ''}
<nav class="lk" id="nav-c" aria-label="ניווט בלשונית המסקנות" hidden><a href="#x-concl">מסקנות</a><a href="#x-fc">{"תחזית" if C.get("fch") else "תחזית 2027–2029"}</a><a href="#x-risk">סיכונים וסיכויים</a><a href="#x-plan">תוכנית עבודה</a><a href="#x-gaps">פערי נתונים</a><a href="#x-audit">בדיקת נאותות</a></nav>
</header><main>
<div class="panel" id="p-m" role="tabpanel" aria-labelledby="t-m"><div class="lead"><h2>{E(L["h"])}</h2><p>{E(L["p"])}</p><div class="eyebrow" style="margin-top:8px">{E(L["eyebrow"])}</div><div class="conf"><span>🟢 נתון רשמי מדווח</span><span>🟡 משני, מעוגל או מומר</span><span>🟠 אומדן או מודל</span><span>🔴 ניחוש</span></div></div>
<div class="band" id="kpiM"></div>{''.join(section(s) for s in secs)}</div>'''
if P:
    body += f'''<div class="panel" id="p-p" role="tabpanel" aria-labelledby="t-p" hidden><div class="lead"><h2>{E(P["lead"]["h"])}</h2><p>{E(P["lead"]["p"])}</p><div class="eyebrow" style="margin-top:8px">{E(P["lead"]["eyebrow"])}</div></div>
<div class="ctl" id="flt-co"></div><div class="ctl"><span class="lab">תקופה</span><span class="seg" id="seg-per"></span></div><div class="band" id="kpiP"></div>
<section id="c-kpi"><h3>מבט על</h3><p class="sub">הכנסות בתקופה הנבחרת ונתח כל חברה. חברה בלי נתון מלא לתקופה לא נכנסת לסכום.</p><div class="grid2"><div class="box"><h4>חלוקת ההכנסות</h4><div class="u">{E(P["unitL"])}</div><div class="dn mvd" id="dn-rev"></div><div class="cap">{E(P["cap"])}</div></div><div class="box"><h4>שולי רווח נקי</h4><div class="u">סך רווח נקי ÷ הכנסות (חישוב)</div><div id="tb-mg"></div></div></div></section>
<section id="c-rev"><h3>הכנסות לפי רבעון</h3><p class="sub">{E(P["unitL"])}. ריחוף מציג כל חברה וסך.</p><div class="box"><div class="ch" id="ch-rev"></div><div id="tb-rev"></div></div></section>
<section id="c-net"><h3>סך רווח נקי לפי רבעון</h3><p class="sub">{E(P["unitL"])}, כולל זכויות מיעוט.</p><div class="box"><div class="ch" id="ch-net"></div><div id="tb-net"></div></div></section>
<section id="c-tbl"><h3>טבלת החברות</h3><p class="sub">חיפוש בשם ובתחום. מיון בלחיצה על כותרת.</p><div class="ctl"><span class="lab">חיפוש</span><input class="srch" id="q-co" type="search" placeholder="שם חברה או תחום" aria-label="חיפוש חברה"></div><div id="tb-co"></div></section>
{''.join(section(x) for x in P.get('extra', []))}
<section id="c-notes"><h3>הערות לנתונים</h3><div id="notes"></div></section></div>'''
body += f'''<div class="panel" id="p-c" role="tabpanel" aria-labelledby="t-c" hidden><div class="lead"><h2>{E(C["lead"]["h"])}</h2><p>{E(C["lead"]["p"])}</p><div class="eyebrow" style="margin-top:8px">מסקנות ותחזית · {E(C.get("b_asof",C.get("asof","05.12.2026")))}</div></div>
<section id="x-concl"><h3>מסקנות</h3><div id="concl"></div></section>
<section id="x-fc"><h3>{E(C.get("fch","תחזית 2027–2029: שלושה תרחישים"))}</h3><p class="sub">{E(C["fcsub"])}</p><div class="ctl"><span class="lab">מדד</span><span class="seg" id="seg-fc"></span></div><div class="box"><div class="ctl" id="lg-fc"></div><div class="ch" id="ch-fc"></div><div id="tb-fc"></div><div class="cap">בפועל: {E(C["fccap"])} 🟢. תרחישים: אומדן 🟠, ההנחות בטבלה שמתחת.</div></div><div id="tb-fca" style="margin-top:12px"></div></section>
<section id="x-risk"><h3>מרשם סיכונים וסיכויים</h3><p class="sub">הסתברות והשפעה הן אומדן (🟠). מיון בלחיצה על כותרת.</p><div id="tb-risk"></div></section>
<section id="x-plan"><h3>תוכנית עבודה מומלצת ל-3 שנים</h3><p class="sub">למי שפועל, משקיע או נכנס לשוק. פרשנות.</p><div id="tb-plan"></div></section>
<section id="x-gaps"><h3>פערי נתונים</h3><div id="tb-gaps"></div></section>
<section id="x-audit"><h3>בדיקת נאותות</h3><div id="tb-audit"></div></section></div></main>'''
def _strip(o):
    if isinstance(o, dict): return {k: _strip(v) for k, v in o.items() if not k.startswith('b_')}
    if isinstance(o, list): return [_strip(v) for v in o]
    return o
app = open(os.path.join(ROOT, 'gen', 'engine.js'), encoding='utf8').read().replace('%%CFG%%', json.dumps(_strip(cfg), ensure_ascii=False))  # b_* keys are build-only
css = open(os.path.join(ROOT, 'hub', 'extra.css'), encoding='utf8').read() + '\n.srch{min-height:32px;padding:4px 10px;border-radius:8px;border:1px solid var(--bd-control);background:var(--card3);color:var(--ink);font:inherit}\n#notes ul{margin:0;padding-inline-start:18px;font-size:13px}#notes li{margin:0 0 6px}\n.famg{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}.famc{background:var(--card);border:1px solid var(--bd);border-top:3px solid var(--acc);border-radius:10px;padding:12px 14px;display:flex;flex-direction:column;gap:8px}.famc .fh{display:flex;align-items:center;gap:8px}.famc .fh i{width:10px;height:10px;border-radius:2px;flex:none}.famc .fh b{font-size:15px;color:var(--ink)}.famc .fh a{margin-inline-start:auto;font-size:12px;color:var(--br2);text-decoration:none;white-space:nowrap}.famc .fk{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;color:var(--mut)}.famc .fk b{display:block;font-size:18px;color:var(--ink);font-weight:600}.famc .fl{display:flex;flex-direction:column;gap:3px}.famc .fr{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(40px,1fr) auto;column-gap:8px;align-items:center;font-size:13px}.famc .fr .fn{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.famc .fr .fn em{font-style:normal;font-size:11px;color:var(--mut);margin-inline-start:6px}.famc .fb{height:6px;background:var(--card3);border-radius:3px;overflow:hidden}.famc .fb i{display:block;height:100%;border-radius:3px}.famc .fv{text-align:left;font-variant-numeric:tabular-nums;white-space:nowrap}.famc .fr .fs{grid-column:1/-1;font-size:11px;color:var(--mut);margin-top:-2px}.famc .fr .fs:empty{display:none}.famc .ft{display:flex;gap:8px;align-items:baseline;border-top:1px solid var(--bd);padding-top:6px;font-size:13px}.famc .ft b{margin-inline-start:auto}.famc .ft .fs{flex-basis:100%;font-size:11px;color:var(--mut)}details.more{margin-top:10px}details.more summary{cursor:pointer;color:var(--br2);font-size:13px;min-height:32px;display:flex;align-items:center}\n.rcard .rrow{display:grid;grid-template-columns:minmax(0,1fr) auto 56px;gap:8px;align-items:baseline;font-size:13px;padding:4px 0;border-bottom:1px solid var(--bd)}.rcard .rrow small{color:var(--mut);text-align:left}\n'
out = head + '\n'.join(styles) + '<style>\n' + css + '</style>\n</head>\n<body>\n' + body + '\n<script>\n' + lib + '\n' + app + '\n</script>\n' + '\n'.join(small) + '\n</body>\n</html>\n'
if cfg.get('shareL'):  # market-share wording (scripts/share_terms.py)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts')); import share_terms; out = share_terms.apply(out)[0]
open(f'{SITE}/{cfg["file"]}', 'w', encoding='utf8').write(out); print(cfg['file'], len(out))
# page-level layer (frozen headers, sort keeps the page, split-wide v3): always applied, so a new dashboard starts with it
import subprocess
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'build_uni.py'), f'{SITE}/{cfg["file"]}'], check=True)
