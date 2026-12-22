#!/usr/bin/env python3
"""Turn the approved consolidated draft (fresh/oecd-full.html) into the site page oecd.html.
House head (terms gate, manifest, icons), market picker, house frame (.lead h2, .band .kpi, nav.lk),
visit counter, no draft wording. Usage: python3 site_oecd.py SRC REPO_DIR"""
import re, sys
src, repo = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf8').read()
pol = open(repo + '/police.html', encoding='utf8').read()

# ---- head
headpre = pol[pol.index('<head>') + 6:pol.index('<meta charset="utf-8">')]
icons = re.search(r'<link rel="manifest".*?<meta name="apple-mobile-web-app-status-bar-style"[^>]*>', pol, re.S)
icons = icons.group(0) if icons else ''
s = s.replace('<head>\n', '<head>' + headpre, 1)
s = re.sub(r'<title>.*?</title>', '<title>Assaf Market Research · ישראל מול ה-OECD</title>', s, count=1)
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s)
s = s.replace('<link rel="preconnect"', icons + '\n<link rel="preconnect"', 1)
pcss = ''.join(re.findall(r'<style id="(?:sector-board|sbd-swatch)">.*?</style>', pol, re.S))
assert pcss.count('<style')==2
s = s.replace('</head>', pcss + '\n</head>', 1)
gc = '<script data-goatcounter="https://assafmr.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
s = s.replace('</head>', gc + '\n</head>', 1)

# ---- body: picker first (the picker script adds the OECD entry to every page, this one included)
nav = re.search(r'<nav class="sector sbd".*?</nav>', pol, re.S).group(0).replace(' aria-current="page"', '')
s = s.replace('<body>', '<body>\n' + nav, 1)

# ---- no draft wording, no own legal line (the site layer adds it)
s = re.sub(r'<div class="draft">.*?</div>\n?', '', s, count=1, flags=re.S)
s = re.sub(r'<div class="legal">.*?</div>\n?', '', s, count=1, flags=re.S)
assert 'טיוטה' not in re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S), 'draft wording left'

# ---- house frame
m = re.search(r'<span class="badge">OECD</span>\s*<h1>(.*?)</h1>\s*(<p class="kick">.*?</p>)\s*(<p class="lede">.*?</p>)', s, re.S)
assert m, 'hero not found'
lead = ('<div class="lead"><span class="badge">OECD</span><h2 class="oh1">' + m.group(1) + '</h2>' + m.group(2) + m.group(3) +
        '<div class="leadmeta">Assaf Market Research · מדינה וחברה · השוואה בין-לאומית</div></div>\n'
        '<nav class="lk" aria-label="ניווט"><a href="#s-meth"><i>1</i>איך נבחנו</a><a href="#s-sum"><i>2</i>סיכום</a>'
        '<a href="#x-concl"><i>3</i>מסקנות</a><a href="#market"><i>4</i>השוואה לפי שוק</a><a href="#mcards"><i>5</i>סיכום לפי שוק</a><a href="#s-srcall"><i>6</i>מקורות</a></nav>')
navlk = lead[lead.index('<nav class="lk"'):]
lead = lead[:lead.index('<nav class="lk"')]
s = s[:m.start()] + lead + s[m.end():]
hdr = re.search(r'<header class="top" id="top">.*?</header>', pol, re.S).group(0)
contact = re.search(r'<div class="contact".*?</div>\s*(?=<div class="tr1">)', hdr, re.S).group(0)
header = ('<header class="top" id="top">\n  ' + contact + '\n  <div class="tr1"><div class="brand"><h1>' + str(__import__('json').load(open('hubn.json'))['n']) + ' מדדים ב-19 שווקים: ישראל מול מדינות ה-OECD</h1></div>'
          '<span class="pill">מקורות: ה-API הציבורי של ה-OECD ושל BIS · נכון ל-22.12.2026</span></div>\n  ' + navlk + '\n</header>\n')
s = s.replace('<main>', header + '<main>', 1)
hcss = open('/home/claude/oecd-waves/hdr.css', encoding='utf8').read()
hvars = '#top{--band:rgba(241,239,232,.94);--bd-control:#BDB8AC;--card3:#F3F1EB;--br:#111111;--br2:#111111;position:static!important}'
s = s.replace('</head>', '<style id="oecd-top">' + hcss + hvars + '</style>\n</head>', 1)
s = s.replace('<section class="panel meth reveal" aria-labelledby="mh">', '<section class="panel meth reveal" id="s-meth" aria-labelledby="mh">', 1)
s = s.replace('<section class="panel sum reveal" aria-labelledby="sh">', '<section class="panel sum reveal" id="s-sum" aria-labelledby="sh">', 1)
s = s.replace('<section class="src">', '<section class="src" id="s-src">', 1)
assert s.count('id="s-meth"') == s.count('id="s-sum"') == s.count('id="s-src"') == 1
s = s.replace('<div class="kp">', '<div class="kp band">', 1)
s = re.sub(r'(<div class="kp band">)(.*?)(</div></div>)', lambda g: g.group(1) + re.sub(r'<div( class="(up|dn)")?>', lambda h: '<div class="kpi' + (' ' + h.group(2) if h.group(2) else '') + '">', g.group(2)) + g.group(3), s, count=1, flags=re.S)
assert s.count('class="kpi') >= 4, 'kpi squares'
css = ('<style id="oecd-frame">main .lead{margin:6px 0 12px}main .lead h2.oh1{font-size:clamp(30px,4vw,44px);line-height:1.1;font-weight:600;margin:8px 0 8px}'
       'main .lead .leadmeta{font-size:12.5px;color:var(--mut);margin-top:6px}'
       'main .band .kpi{border:1px solid var(--bd);border-radius:10px}'
       'nav.lk{display:flex;flex-wrap:wrap;gap:4px;margin:6px 0 10px}nav.lk a{font-size:12.5px;text-decoration:none;color:var(--ink2);border:1px solid var(--bd);border-radius:6px;padding:3px 9px;min-height:28px;display:inline-flex;align-items:center;gap:5px}'
       'nav.lk a i{font-style:normal;font-size:12px;color:var(--mut)}#s-meth,#s-sum,#s-src,#mcards{scroll-margin-top:12px}</style>')
s = s.replace('</head>', css + '\n</head>', 1)

open(repo + '/oecd.html', 'w', encoding='utf8').write(s)
print('oecd.html', len(s))
