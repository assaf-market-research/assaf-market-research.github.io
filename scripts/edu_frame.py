#!/usr/bin/env python3
"""education.html → the house frame of the hand-built dashboards (20.12.2026, Assaf: "the education dashboard is not
designed to the updated graphic rules"). Root cause: education was built with its own class names (div.tab panels,
buttons without .tab, .secnav, h1 + p.lead, .kpis, .card h2) that none of the site layers target, so it never received
the statement headline, KPI squares, sharp numbered tabs, numbered nav chips with scrollspy or numbered sections.
This rewrites the markup to the house names (police.html / food.html) and adds the small CSS + tab script they need.
Content and data are untouched. Idempotent (marker id="edu-frame"). Usage: python3 scripts/edu_frame.py [education.html]"""
import json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'education.html')
s = open(F, encoding='utf8').read()
if 'id="edu-frame"' in s:
    print('edu_frame: already applied'); sys.exit(0)
pol = open(os.path.join(ROOT, 'police.html'), encoding='utf8').read()

# 1. header: the house contact block (home link, brand, phone, mail) + brand row with the tabs, + one numbered nav per tab
contact = re.search(r'<div class="contact" aria-label="פרטי קשר">.*?</div>(?=\s*<div class="tr1">)', pol, re.S).group(0)
contact = contact.replace('<div class="contact" aria-label="פרטי קשר">', '<div class="contact" aria-label="פרטי קשר">', 1)
hb = re.search(r'<!--ora-hb-->.*?<!--/ora-hb-->', s, re.S).group(0)
assert s.count(hb) == 1
s = s.replace(hb, contact, 1)
TAB_NAMES = {'t1': 'ארבעת הזרמים', 't2': 'הוצאה משפחתית', 't3': 'מימון לאומי', 't4': 'מקורות ובדיקה'}
navs = {}
for t in ('t1', 't2', 't3', 't4'):
    m = re.search(r'<div class="tab(?: on)?" id="%s">' % t, s)
    end = s.find('<div class="tab', m.end()); end = end if end > 0 else s.find('</main>')
    blk = s[m.start():end]
    sn = re.search(r'\s*<div class="secnav">(.*?)</div>', blk, re.S)
    links = re.findall(r'<a href="#([^"]+)">([^<]+)</a>', sn.group(1)) if sn else []
    if t == 't1' and 's-x_w2_edu_teachers' in blk: links.append(('s-x_w2_edu_teachers', 'שכר מורים'))
    if t == 't4': links = [(i, n) for i, n in (('s-audit', 'טבלת בדיקה'), ('s-meth', 'שיטות האומדן'), ('s-gaps', 'פערים ידועים'), ('s-src', 'מקורות')) if f'id="{i}"' in blk]
    navs[t] = links
    nb = blk
    if sn: nb = nb.replace(sn.group(0), '', 1)
    # lead: statement headline (t1 takes the page's own conclusion headline), lead text, scope line, confidence legend
    h1 = re.search(r'<h1>(.*?)</h1>', nb, re.S); lp = re.search(r'\s*<p class="lead">(.*?)</p>', nb, re.S)
    head = h1.group(1).replace(' — ', ': ')
    if t == 't1':
        head = 'החינוך גדל בתקציב ובתלמידים, אבל התמהיל זז לזרמים שהתוצאות שלהם נמוכות'
        body = h1.group(1) + '. ' + (lp.group(1) if lp else '')
    else:
        body = lp.group(1) if lp else ''
    lead = (f'<div class="lead"><h2>{head}</h2>' + (f'<p>{body}</p>' if body else '') +
            f'<div class="leadmeta">Assaf Market Research · שוק החינוך · {TAB_NAMES[t]} · עדכון 05.12.2026</div>'
            '<div class="legendc"><span>🟢 נתון מדווח</span><span>🟡 משני או מעוגל</span><span>🟠 אומדן או מודל</span><span>🔴 ניחוש</span></div></div>')
    nb = nb.replace(h1.group(0), lead, 1)
    if lp: nb = nb.replace(lp.group(0), '', 1)
    nb = re.sub(r'<div class="kpis" id="(k\d)"', r'<div class="kpis band" id="\1"', nb)
    # numbered sections: a grid section gets a full-width numbered heading; a single card numbers its own title
    for n, (sid, label) in enumerate(links, 1):
        sm = re.search(r'<section id="%s"( class="([^"]*)")?>' % re.escape(sid), nb)
        if not sm:
            sm = re.search(r'<section class="([^"]*)" id="%s">' % re.escape(sid), nb)
            cls = sm.group(1) if sm else ''
        else:
            cls = sm.group(2) or ''
        if not sm: continue
        if 'grid' in cls.split():
            nb = nb[:sm.end()] + f'<h3 class="osh"><span class="no">{n}</span>{label}</h3>' + nb[sm.end():]
        else:
            h2 = re.compile(r'<h2>').search(nb, sm.end())
            nb = nb[:h2.start()] + f'<h2 class="osh2"><span class="no">{n}</span>' + nb[h2.end():]
    # panels: .tab → .panel (the site layers own .tab for the tab buttons)
    nb = re.sub(r'^<div class="tab(?: on)?" id="%s">' % t, f'<div class="panel" id="{t}"' + ('' if t == 't1' else ' hidden') + ' role="tabpanel">', nb)
    s = s[:m.start()] + nb + s[end:]

# tab buttons → .tab; numbered navs after the brand row
s = re.sub(r'<button role="tab" data-tab="(t\d)"', r'<button class="tab" role="tab" data-tab="\1"', s)
brand = re.search(r'<div class="brand"><b>(.*?)</b><span>(.*?)</span></div>', s)
s = s.replace(brand.group(0), f'<div class="brand"><h1>{brand.group(1)}</h1><span class="made">{brand.group(2)}</span></div>', 1)
navhtml = ''.join(f'<nav class="lk" data-for="{t}" aria-label="ניווט: {TAB_NAMES[t]}"{"" if t == "t1" else " hidden"}>' +
                  ''.join(f'<a href="#{i}"><i>{k}</i>{n}</a>' for k, (i, n) in enumerate(links, 1)) + '</nav>'
                  for t, links in navs.items() if links)
fi = s.find('<div class="filt" id="filt">')
s = s[:fi] + navhtml + s[fi:]

# the page's own tab code toggled .tab.on; it now toggles hidden on the panels and the nav of the open tab
old_show = re.search(r"function showTab\(id\)\{.*?\n", s).group(0)
s = s.replace(old_show, "function showTab(id){document.querySelectorAll('main > .panel[id^=t]').forEach(function(p){p.hidden=p.id!==id;});document.querySelectorAll('nav.tabs button[data-tab]').forEach(function(b){b.setAttribute('aria-selected',String(b.getAttribute('data-tab')===id));});document.querySelectorAll('nav.lk[data-for]').forEach(function(n){n.hidden=n.getAttribute('data-for')!==id;});if(window.MV&&MV.scan)MV.scan();window.dispatchEvent(new Event('resize'));}\n", 1)
s = s.replace('.tab{display:none}\n.tab.on{display:block}', '', 1)

# wave 3: bagrut eligibility as a 100-square waffle per stream, last five years, values read from the page's own data
yrs = json.loads(re.search(r"bagYears:(\[[^\]]*\])", s).group(1).replace("'", '"'))
bag = re.search(r"bag:\{mm:\[([^\]]*)\],md:\[([^\]]*)\],hr:\[([^\]]*)\],ar:\[([^\]]*)\]\}", s)
ROWS = [('ממלכתי', '#196CD2'), ('ממלכתי-דתי', '#33C14A'), ('חרדי', '#972EC3'), ('ערבי', '#E25D12')]
cfg = {'years': yrs[-5:], 'pol': 'up', 'rows': [{'n': n, 'c': c, 'v': [float(x) for x in bag.group(k + 1).split(',')][-5:]} for k, (n, c) in enumerate(ROWS)]}
wf = ('<h4 class="owt">כמה חסר עד בגרות לכולם: 100 משבצות לכל שנה</h4><p class="sub">כל משבצת היא אחוז אחד מתלמידי י"ב. משבצת מלאה: זכאי לבגרות. '
      'השינוי מול השנה הקודמת בנקודות אחוז, עלייה בירוק.</p><div class="owaf" data-cfg="' + json.dumps(cfg, ensure_ascii=False).replace('"', '&quot;') + '"></div>')
anchor = '<div id="tbBag" style="margin-top:10px"></div>'
assert s.count(anchor) == 1
s = s.replace(anchor, wf + anchor, 1)

# 20.12.2026: the ministry budget table was year blocks side by side (columns crushed to 22px). One table, a row per year,
# change vs the year before, and the CAGR line kept; placed beside its chart.
mo = re.search(r"function moeTable\(\)\{.*?\nmoeTable\(\);var mt;.*?\n", s, re.S)
assert mo, 'moeTable not found'
s = s.replace(mo.group(0), r"""function moeTable(){var c=$('tbMoe');var ys=D.moeYears,v=D.moe;var h='<table class="moe1"><thead><tr><th>שנה</th><th class="num">מיליארד ₪</th><th class="num">שינוי משנה קודמת</th></tr></thead><tbody>';
 ys.forEach(function(y,i){var x=v[i],p=i?v[i-1]:null;h+='<tr class="mv"><td>'+y+'</td><td class="num n">'+fmt(x,1)+'</td><td class="num">'+(p?(x>=p?'+':'−')+fmt(Math.abs((x/p-1)*100),1)+'%':'—')+'</td></tr>';});
 var cagr=(Math.pow(v[v.length-1]/v[0],1/(v.length-1))-1)*100;h+='</tbody><tfoot><tr class="tot"><td>'+ys[0]+'–'+ys[ys.length-1]+'</td><td class="num n">פי '+fmt(v[v.length-1]/v[0],1)+'</td><td class="num">'+fmt(cagr,1)+'% בשנה</td></tr></tfoot></table>';
 h+='<div class="read"><b>סיכום:</b> צמיחה שנתית ממוצעת 2000–2025 (נומינלי) '+fmt(cagr,1)+'%, פי '+fmt(v[v.length-1]/v[0],1)+' בסך הכל. סכום תקציבים של שנים שונות אינו משמעותי, ולכן השורה התחתונה היא שינוי וקצב שנתי ולא סכום.</div>';c.innerHTML=h;c.querySelectorAll('.mv').forEach(function(m){m.classList.add('in');});}
moeTable();
""", 1)

CSS = '''<style id="edu-frame">/* house frame for education (scripts/edu_frame.py, 20.12.2026) */
header.top{min-height:0!important}/* the page measured the header into its own min-height (--top-h), so it grew on every resize */
.top .tr1,.top .top-in{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;max-width:1500px;margin:0 auto}
.top h1{font-size:17px;font-weight:500;margin:0;letter-spacing:-.01em}
.top .made{display:block;font-size:11.5px;color:var(--mut)}
.contact{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:2px 0 8px;padding:6px 12px;background:var(--card3,#F2F0EB);border:1px solid #966728;border-radius:12px;font-size:12px}
.cmade{font-weight:700;color:var(--br2,#111110);letter-spacing:.04em;font-size:12px}.cmade sup{font-size:.7em}
.csep{display:none}.cl{display:inline-flex;align-items:center;gap:6px;color:var(--ink);text-decoration:none;min-height:28px;font-size:12px}
.ci{width:18px;height:18px;flex:none;color:var(--br2,#111110)}
nav.lk{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:4px;max-width:1500px;margin:6px auto 0;padding-bottom:2px}
nav.lk[hidden]{display:none!important}
nav.lk a{font-size:12px;font-weight:600;text-decoration:none;color:var(--ink2);border:1px solid #858176;border-radius:999px;padding:3px 9px;min-height:28px;display:inline-flex;align-items:center;gap:5px;white-space:nowrap;flex:0 0 auto}
nav.lk a i{font-style:normal;display:inline-grid;place-items:center;min-width:18px;height:18px;border-radius:999px;background:var(--card2,#EBE8E0);font-size:12px;font-weight:700}
.panel[hidden]{display:none!important}
.lead{margin:6px 0 16px}
.lead h2{font-weight:400;letter-spacing:-.025em;font-size:clamp(26px,3.4vw,44px);line-height:1.14;max-width:26ch;margin:10px 0 14px;text-wrap:balance}
.lead p{color:var(--ink2);font-size:15.5px;max-width:72ch;margin:0}
.leadmeta{margin-top:8px;font-size:12px;font-weight:600;color:var(--br2,#111110);letter-spacing:.02em}
.legendc{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--ink2);margin-top:8px}
.band{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px!important;border:0!important;background:none!important;margin:0 0 22px}
.band>.kpi{background:#F7F6F2!important;border:1px solid #DAD7CE!important;border-radius:12px!important;margin:0!important;padding:16px 18px!important}
.band>.kpi:hover{border-color:#111110!important}.band>.kpi .kv{white-space:normal!important;overflow:visible!important}
.osh{grid-column:1/-1;display:flex;align-items:center;gap:10px;font-size:clamp(20px,2vw,26px);font-weight:400;letter-spacing:-.015em;margin:0 0 2px}
.owt{font-size:15px;font-weight:600;margin:16px 0 2px}
.osh2{display:flex;align-items:center;gap:10px}
.osh .no,.osh2 .no{display:inline-grid;place-items:center;min-width:28px;height:28px;border-radius:999px;background:#111110;color:#fff;font-size:13px;font-weight:700;flex:none}
@media (max-width:700px){header.top{position:static!important}:root{--top-h:0px!important}}/* like police: on phones the header scrolls away, so it never takes over a quarter of the screen */
@media (min-width:901px){#s-moe{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:4px 22px;align-items:start}#s-moe>h2,#s-moe>.sub,#s-moe>.read{grid-column:1/-1}#s-moe>#lnMoe{grid-column:1;position:sticky;top:210px}#s-moe>#tbMoe{grid-column:2;margin-top:0!important}}
@media (min-width:901px){#s-x_w2_edu_teachers .amrx{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:4px 22px;align-items:start}
 #s-x_w2_edu_teachers .amrx>.amrx-lg,#s-x_w2_edu_teachers .amrx>.amrx-rd{grid-column:1}#s-x_w2_edu_teachers .amrx>.amrx-ch{grid-column:1}
 #s-x_w2_edu_teachers .amrx>.amrx-tb{grid-column:2;grid-row:1/span 3}}
</style>'''
ui = s.find('<!--uni-start-->')
s = s[:ui] + CSS + s[ui:]
open(F, 'w', encoding='utf8').write(s)
print('edu_frame: applied ·', {t: len(l) for t, l in navs.items()})
