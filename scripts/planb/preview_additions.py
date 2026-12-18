"""Plan B phase 3: build the preview page of the proposed additions with the real site engine, then add a
V / ✕ choice to every addition. Output: _build/additions-preview.html (not a site page; nothing is published).
Usage: python3 scripts/planb/preview_additions.py"""
import json, os, glob, copy, subprocess, sys, re, html
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = [json.load(open(f, encoding='utf8')) for f in sorted(glob.glob(os.path.join(ROOT, 'gen', 'additions', '*.json'))) if not os.path.basename(f).startswith('_')]
A.sort(key=lambda a: (a['wave'], a['page_label']))
cfg = copy.deepcopy(json.load(open(os.path.join(ROOT, 'gen', 'cn.json'), encoding='utf8')))
cfg.pop('companies', None)
cfg.update({'id': 'zz_additions_preview', 'file': 'additions-preview.html', 'navLabel': 'תוספות מוצעות', 'h1': 'תוספות מוצעות לדשבורדים',
            'kpis': [{'l': 'תוספות', 'v': str(len(A)), 'n': f'{sum(a["wave"] == 1 for a in A)} בגל 1, {sum(a["wave"] == 2 for a in A)} בגל 2', 'cls': 'info'},
                     {'l': 'דשבורדים', 'v': str(len({a["page"] for a in A})), 'n': 'כל תוספת נכנסת לדשבורד קיים'},
                     {'l': 'מקור', 'v': 'הלמ"ס', 'n': 'סדרות רשמיות, מתעדכנות במחזור החודשי 🟢'}]})
cfg['lead'] = dict(cfg['lead'], h='כל תוספת כפי שתיראה בדשבורד: סמן V כדי לצרף, ✕ כדי לוותר',
                   p='כל גרף נבנה במנוע של האתר מהסדרה הרשמית שכבר ירדה. מעל כל גרף כתוב לאיזה דשבורד הוא נכנס ובאיזה פרק. הבחירה נשמרת בדפדפן, והכפתור בסוף הדף מעתיק את כל ההחלטות.')
secs = []
for a in A:
    secs.append({'type': 'part', 'n': f'גל {a["wave"]} · {a["page_label"]}', 't': a['where']})
    s = dict(a['section']); secs.append(s)
cfg['sections'] = secs
p = os.path.join(ROOT, 'gen', 'zz_additions_preview.json')
json.dump(cfg, open(p, 'w', encoding='utf8'), ensure_ascii=False)
out = os.path.join(ROOT, '_build'); os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, os.path.join(ROOT, 'gen', 'build_gen.py'), 'zz_additions_preview', out], check=True)
os.remove(p)
page = os.path.join(out, 'additions-preview.html'); h = open(page, encoding='utf8').read()
meta = {a['section']['id']: {'id': a['id'], 'page': a['page_label'], 'wave': a['wave']} for a in A}
ui = '''<style>
.dec{display:flex;gap:8px;align-items:center;margin:0 0 10px;flex-wrap:wrap}
.dec button{font:inherit;font-weight:600;min-width:44px;min-height:36px;padding:4px 14px;border-radius:8px;border:1.5px solid var(--ln,#cfc8b8);background:transparent;color:inherit;cursor:pointer}
.dec button.v[aria-pressed=true]{background:#2E7D32;border-color:#2E7D32;color:#fff}
.dec button.x[aria-pressed=true]{background:#B3261E;border-color:#B3261E;color:#fff}
.dec .st{font-size:13px;opacity:.75}
#dec-sum{margin:28px 0 40px;padding:16px;border:1px solid var(--ln,#cfc8b8);border-radius:10px}
#dec-sum textarea{width:100%;min-height:140px;font:13px/1.5 monospace;direction:ltr}
#dec-sum button{font:inherit;font-weight:600;min-height:40px;padding:6px 16px;border-radius:8px;cursor:pointer}
</style>
<script>(function(){var M=__META__,K='amr-additions-decisions-v1',D={};
try{D=JSON.parse(localStorage.getItem(K)||'{}')||{};}catch(e){D={};}
function save(){try{localStorage.setItem(K,JSON.stringify(D));}catch(e){}render();}
function txt(){return Object.keys(M).map(function(s){var m=M[s],d=D[m.id];return m.id+' : '+(d==='v'?'V add':d==='x'?'X remove':'- undecided')+'  ('+m.page+', wave '+m.wave+')';}).join('\\n');}
function render(){Object.keys(M).forEach(function(s){var m=M[s],b=document.querySelector('#s-'+s+' .dec');if(!b)return;var d=D[m.id];
 b.querySelector('.v').setAttribute('aria-pressed',String(d==='v'));b.querySelector('.x').setAttribute('aria-pressed',String(d==='x'));
 b.querySelector('.st').textContent=d==='v'?'יצורף לדשבורד '+m.page:d==='x'?'לא יצורף':'עוד לא הוחלט';});
 var t=document.getElementById('dec-txt');if(t)t.value=txt();
 var c=document.getElementById('dec-count');if(c){var v=0,x=0;Object.keys(M).forEach(function(s){var d=D[M[s].id];if(d==='v')v++;else if(d==='x')x++;});c.textContent='V: '+v+' · ✕: '+x+' · עוד לא הוחלט: '+(Object.keys(M).length-v-x);}}
function init(){Object.keys(M).forEach(function(s){var sec=document.getElementById('s-'+s);if(!sec)return;var m=M[s],b=document.createElement('div');b.className='dec';
 b.innerHTML='<button type="button" class="v" aria-pressed="false" aria-label="לצרף את התוספת">V לצרף</button><button type="button" class="x" aria-pressed="false" aria-label="לוותר על התוספת">✕ לוותר</button><span class="st"></span>';
 b.querySelector('.v').onclick=function(){D[m.id]=D[m.id]==='v'?undefined:'v';save();};b.querySelector('.x').onclick=function(){D[m.id]=D[m.id]==='x'?undefined:'x';save();};
 var h3=sec.querySelector('h3');h3.parentNode.insertBefore(b,h3.nextSibling);});
 var host=document.querySelector('#p-m')||document.body,box=document.createElement('section');box.id='dec-sum';
 box.innerHTML='<h3>ההחלטות שלך</h3><p class="sub" id="dec-count"></p><textarea id="dec-txt" readonly aria-label="סיכום ההחלטות"></textarea><p><button type="button" id="dec-copy">העתק את ההחלטות</button> <span id="dec-msg" class="sub"></span></p>';
 host.appendChild(box);
 document.getElementById('dec-copy').onclick=function(){var t=document.getElementById('dec-txt'),msg=document.getElementById('dec-msg');
  (navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t.value):Promise.reject()).then(function(){msg.textContent='הועתק. הדבק בצ׳אט.';},function(){t.select();try{document.execCommand('copy');msg.textContent='הועתק. הדבק בצ׳אט.';}catch(e){msg.textContent='ההעתקה נחסמה: סמן את הטקסט והעתק ידנית.';}});};
 render();}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();})();</script>'''.replace('__META__', json.dumps(meta, ensure_ascii=False))
# internal preview: no terms gate (it redirects to enter.html) and no visit counter
h = re.sub(r'<script>/\* terms gate.*?</script>(<noscript>.*?</noscript>)?', '', h, flags=re.S)
h = re.sub(r'<script data-goatcounter=[^>]*></script>', '', h)
assert 'terms gate' not in h and 'goatcounter' not in h
h = re.sub(r'(<title>[^<]*</title>)', r'\1<meta name="claude:search" content="תצוגה מקדימה של תוספות נתונים לדשבורדים של Assaf Market Research. כל תוספת מוצגת כגרף וטבלה כפי שתיראה בדשבורד, עם כפתורי V ו-✕ לבחירה והעתקה של ההחלטות. סקירת שינויים, דף אישור.">', h, count=1)
# up/down colouring for the vacancy tables (first made in the page, 18.12.2026)
_ud = open(os.path.join(ROOT, 'scripts', 'planb', 'vac_ud_snippet.html'), encoding='utf8').read()
_ud2 = _ud.replace('x_w1_bs_vacancies_by_industry', 'x_w1_bs_vacancies_by_occupation').replace('vac-ud-css', 'vac-ud-css-occ').replace('vac-ud-js', 'vac-ud-js-occ')
_k = h.find('<script id="mvr-guard">'); _e = h.find('</script>', _k) + len('</script>')
assert _k > 0
_vx = open(os.path.join(ROOT, 'scripts', 'planb', 'vxc_ind_snippet.html'), encoding='utf8').read()
h = h[:_e] + '\n' + _vx + '\n' + _ud + '\n' + _ud2 + h[_e:]
# page edits made inside the artifact (map district card vs whole country, 18.12.2026); preview only, core untouched until phase 5
for _p in json.load(open(os.path.join(ROOT, 'scripts', 'planb', 'page_patches.json'), encoding='utf8')):
    if _p['after'] is not None:
        _a = _p['after'] + '\n'; assert h.count(_a) == 1, 'patch anchor'; h = h.replace(_a, _a + _p['new'] + '\n', 1)
    else:
        assert h.count(_p['old']) == 1, 'patch old'; h = h.replace(_p['old'], _p['new'], 1)
h = h.replace('</body>', ui + '</body>', 1)
# closed for decisions (18.12.2026): the same banner as the live artifact, so a rebuild does not undo it
h = h.replace('<body>', '<body><div dir="rtl" style="position:sticky;top:0;z-index:50;background:#111;color:#fff;font:600 14px/1.5 Heebo,Arial,sans-serif;padding:10px 16px;text-align:right">הדף נסגר להחלטות ב-18.12.2026: אושרו 22 תוספות ו-4 הוסרו. כל ה-22 באתר החי מגרסה 2026.12.18b. כפתורי V ו-✕ כאן כבר לא משנים דבר, והמצב העדכני מופיע במסמך העבודה.</div>', 1)
# household energy index chart (made in the page, 18.12.2026)
h = h.replace('</body>', '\n' + open(os.path.join(ROOT, 'scripts', 'planb', 'hh_chart_snippet.html'), encoding='utf8').read() + '</body>', 1)
# the preview has no conclusions tab: hide the tab bar and the other panels
h = h.replace('</head>', '<style>.tabs,[role=tablist],#p-p,#p-c,#nav-c{display:none!important}</style></head>', 1)
open(page, 'w', encoding='utf8').write(h); print(page, len(h))
