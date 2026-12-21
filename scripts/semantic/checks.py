"""Semantic audit, step 2: rule-based detectors over gen/semantic/corpus.json -> gen/semantic/findings.json.
D1 totals · D2 share/index semantics · D3 verb vs sign · D4 heading year vs data · D5 change columns
D6 inline year-on-year % · D7 same label, different value (page and cross-page) · D8 key macro facts across pages"""
import json, re, os, collections, itertools
H = os.path.join(os.path.dirname(__file__), '..', '..', 'gen', 'semantic')
C = json.load(open(os.path.join(H, 'corpus.json')))
F = []
def add(code, sev, page, b, msg, **kw): F.append(dict(code=code, sev=sev, page=page, tab=b.get('tab',''), sec=b.get('sec',''), h=(b.get('h') or '')[:90], msg=msg, **kw))
CLEAN = str.maketrans({'\u2066':'','\u2067':'','\u2068':'','\u2069':'','\u200e':'','\u200f':'','−':'-','–':'-'})
NUM = re.compile(r'(?<![\d.])([+-]?)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?')
def nums(s):
    s = (s or '').translate(CLEAN); out = []
    for m in NUM.finditer(s):
        v = float(m.group(2).replace(',', '') + ('.' + m.group(3) if m.group(3) else ''))
        if m.group(1) == '-': v = -v
        end = m.end(); pct = s[end:end+2].strip().startswith('%')
        dec = len(m.group(3) or '')
        out.append((v, pct, dec, m.group(1) == '+' or m.group(1) == '-'))
    return out
def prim(cell):
    n = nums(cell); return n[0] if n else None
YEAR = re.compile(r'\b(19[5-9]\d|20[0-3]\d)\b')
TOT = re.compile(r'סה"כ|סה״כ|סך|סכום|total|מצטבר|כל ה', re.I)
AVG = re.compile(r'ממוצע|חציון|ממוצעת')
for page, blocks in C.items():
    for b in blocks:
        if b['kind'] != 'table': continue
        head = b['head'][-1] if b['head'] else []
        rows = [r for r in b['rows'] if len(r) >= 2]
        # ---- D1 totals: only where the foot is a real sum
        complete = any(re.search(r'אחר|שאר|יתר|לא ידוע|לא מסווג', r[0]) for r in rows)
        hassub = any(TOT.search(r[0]) for r in rows)
        for fr in b['foot']:
            if not fr or not TOT.search(fr[0]) or AVG.search(fr[0]) or 'מצטבר' in fr[0]: continue
            rr = [r for r in rows if not re.match(r'\s*(מזה|מתוכ|מתוכם|מהם|כולל|פחות)', r[0])]
            yr = re.findall(r'(20\d\d|19\d\d)\s*[-–]\s*(20\d\d)', fr[0].translate(CLEAN))
            if yr: rr = [r for r in rr if YEAR.fullmatch(r[0].strip()) and int(yr[0][0]) <= int(r[0]) <= int(yr[0][1])]
            if len(fr) > 1 and len(rows[0]) > 1 and not prim(fr[1]) and fr[1]:  # second column is a label (metric)
                m = re.search(r'סה"כ\s+(\S+)', fr[0]); 
                if m: rr = [r for r in rr if m.group(1) in r[1]]
            elif m2 := re.search(r'סה"כ\s+(\S+)', fr[0]):
                if len(rows[0]) > 2 and any(m2.group(1) in r[1] for r in rows): rr = [r for r in rr if m2.group(1) in r[1]]
            for j in range(1, len(fr)):
                t = prim(fr[j])
                if t is None: continue
                hj = head[j] if j < len(head) else ''
                if re.search(r'שינוי|צמיחה|ממוצע|מחיר|שיעור|יחס|שכר|לנפש|למ"ר|תשואה|ריבית|מדד|פי |מרווח|שולי|ROE|הסתברות|השפעה|ציון|קשר|לכל', hj): continue
                vals = [prim(r[j]) for r in rr if j < len(r)]
                vals = [v for v in vals if v is not None]
                if len(vals) < 2: continue
                if t[1]:
                    if abs(t[0] - 100) > 0.6 or not all(v[1] for v in vals): continue
                    s = sum(v[0] for v in vals)
                    if abs(s - 100) > 1.6 and (s > 100 or complete):
                        add('D1', 'גבוה', page, b, f'עמודה "{hj}": האחוזים מסתכמים ל-{s:.1f}% ושורת הסה"כ אומרת 100%', col=hj)
                    continue
                if any(v[1] for v in vals) or t[0] < max(v[0] for v in vals) or hassub: continue
                s = sum(v[0] for v in vals); tol = max(0.006 * abs(t[0]), 10 ** -min(v[2] for v in vals) * len(vals) * 0.6 + 1e-9)
                d = s - t[0]
                if abs(d) <= tol: continue
                rel = d / t[0] * 100 if t[0] else 0
                if d > 0 and s < 1.9 * t[0]:
                    add('D1', 'גבוה', page, b, f'עמודה "{hj}": החלקים ({s:,.1f}) גדולים מהסה"כ ({t[0]:,.1f}), פער {rel:+.1f}%', col=hj)
                elif d < 0 and complete:
                    add('D1', 'בינוני', page, b, f'עמודה "{hj}": הטבלה כוללת "אחר" ועדיין החלקים ({s:,.1f}) קטנים מהסה"כ ({t[0]:,.1f}), פער {rel:+.1f}%', col=hj)
        # ---- D2 share > 100 / index shown as %
        for r in rows:
            lab = r[0]
            for j, c in enumerate(r[1:], 1):
                hj = head[j] if j < len(head) else ''
                for v in nums(c)[:1]:
                    if v[1] and ('=100' in lab or '=100' in hj or re.search(r'^מדד|\bמדד ', lab + ' ' + hj)) and abs(v[0]) > 60 and not v[3]:
                        add('D2', 'גבוה', page, b, f'ערך מדד מוצג כאחוז: "{lab}" = {c}', row=lab); break
                    if v[1] and v[0] > 100.5 and re.search(r'נתח|חלק |שיעור|מתוך|מהסך|מסך', hj + ' ' + lab) and not re.search(r'שינוי|צמיחה|גידול|יחס', hj + lab):
                        add('D2', 'גבוה', page, b, f'נתח/שיעור מעל 100%: "{lab}" / "{hj}" = {c}', row=lab)
        # ---- D5 change columns
        cj = [j for j, h in enumerate(head) if re.search(r'שינוי|צמיחה', h) and '%' in h + ''.join(r[j] for r in rows[:3] if j < len(r))]
        yj = [j for j, h in enumerate(head) if YEAR.fullmatch(h.strip())]
        if cj and len(yj) >= 2:
            ys = sorted(yj, key=lambda j: int(head[j]))
            a, z = ys[-2], ys[-1]
            cy = YEAR.findall(head[cj[0]].translate(CLEAN)); yi = {head[j].strip(): j for j in yj}
            if len(cy) == 2 and cy[0] in yi and cy[1] in yi: a, z = yi[min(cy)], yi[max(cy)]
            elif len(cy) == 1 and cy[0] in yi and str(int(cy[0]) - 1) in yi: a, z = yi[str(int(cy[0]) - 1)], yi[cy[0]]
            elif len(cy) >= 1: a = z = None
            if a is not None and (int(head[z]) - int(head[a]) <= 1 or len(cy) >= 1):
                for r in rows:
                    if max(a, z, cj[0]) >= len(r): continue
                    p, q, ch = prim(r[a]), prim(r[z]), prim(r[cj[0]])
                    if not (p and q and ch) or p[1] or q[1] or p[0] == 0: continue
                    calc = (q[0] / p[0] - 1) * 100; e = 0.5 * 10 ** -min(p[2], q[2])
                    lo = ((q[0] - e) / (p[0] + e) - 1) * 100; hi = ((q[0] + e) / (p[0] - e) - 1) * 100
                    if ch[1] and not (lo - 0.6 <= ch[0] <= hi + 0.6) and abs(calc - ch[0]) > 1.0:
                        add('D5', 'גבוה', page, b, f'"{r[0]}": שינוי מוצג {ch[0]:+.1f}%, מחושב {head[a]}→{head[z]} {calc:+.1f}%', row=r[0])
        # ---- D6 inline YoY next to value, columns are consecutive years
        if len(yj) >= 3:
            for r in rows:
                cells = {int(head[j]): r[j] for j in yj if j < len(r)}
                for y, c in cells.items():
                    n = nums(c)
                    if len(n) < 2 or not n[1][3] or not n[1][1] or (y - 1) not in cells: continue
                    pv = prim(cells[y - 1])
                    if not pv or pv[0] == 0 or pv[1] != n[0][1]: continue
                    if n[0][1]:  # rates: change may be in points
                        continue
                    calc = (n[0][0] / pv[0] - 1) * 100; e = 0.5 * 10 ** -min(n[0][2], pv[2])
                    lo = ((n[0][0] - e) / (pv[0] + e) - 1) * 100; hi = ((n[0][0] + e) / (pv[0] - e) - 1) * 100
                    if not (lo - 0.6 <= n[1][0] <= hi + 0.6) and abs(calc - n[1][0]) > 1.2:
                        add('D6', 'בינוני', page, b, f'"{r[0]}" {y}: שינוי מוצג {n[1][0]:+.1f}%, מחושב מ-{y-1} {calc:+.1f}%', row=r[0])
        # ---- D4 heading year vs data years
        hy = [int(y) for y in YEAR.findall((b.get('h') or '') + ' ' + (b.get('cap') or '')[:120])]
        dy = {int(y) for y in YEAR.findall(' '.join(head) + ' ' + ' '.join(r[0] for r in rows))}
        if hy and len(dy) >= 3 and max(hy) > max(dy) and not re.search(r'עד|תחזית|יעד', b.get('h') or ''):
            add('D4', 'בינוני', page, b, f'הכותרת מציינת {max(hy)}, הנתונים בטבלה עד {max(dy)}')
# ---- D3 verb vs sign (text, kpi, table rows)
UP = r'(?:עלה|עלתה|עלו|עלייה|עליה|גדל|גדלה|גדלו|גידול|צמח|צמחה|צמיחה|זינק|זינקה|קפץ|קפצה|התחזק|התייקר|התייקרות)'
DN = r'(?:ירד|ירדה|ירדו|ירידה|צנח|צנחה|קטן|קטנה|קטנו|התכווץ|התכווצות|הצטמצם|הצטמצמה|נחלש|הוזל|הוזלה|קיטון)'
RX_UPNEG = re.compile(r'(?<![\u0590-\u05FF])' + UP + r' (?:של |ב-|ב־|בשיעור של )?(?<![בל])-\d'); RX_DNPOS = re.compile(r'(?<![\u0590-\u05FF])' + DN + r' (?:של |ב-|ב־|בשיעור של )?\+\d')
for page, blocks in C.items():
    for b in blocks:
        t = (b.get('t') or '').translate(CLEAN)
        if b['kind'] == 'table': t = ' | '.join(' '.join(r) for r in b['rows']).translate(CLEAN)
        for m in RX_UPNEG.finditer(t): add('D3', 'גבוה', page, b, f'פועל עלייה עם ערך שלילי: "…{t[max(0,m.start()-40):m.end()+20]}…"')
        for m in RX_DNPOS.finditer(t): add('D3', 'גבוה', page, b, f'פועל ירידה עם ערך חיובי: "…{t[max(0,m.start()-40):m.end()+20]}…"')
# ---- D7 same KPI label, different value
lab = collections.defaultdict(list)
for page, blocks in C.items():
    for b in blocks:
        if b['kind'] != 'kpi': continue
        t = b['t'].translate(CLEAN); n = [x for x in nums(t) if not (YEAR.fullmatch(str(int(abs(x[0])))) and x[2]==0)]
        if not n: continue
        key = re.sub(r'[\d.,%₪$€+\-🟢🟡🟠🔴]+', ' ', t.split('\n')[0] if len(t.split('\n')[0]) > 8 else t)
        key = re.sub(r'\s+', ' ', key).strip()[:60]
        if len(key) < 10: continue
        lab[key].append((page, b.get('tab',''), n[0][0], t[:120]))
for key, occ in lab.items():
    vals = sorted({round(o[2], 3) for o in occ})
    same = lambda x, y: abs(x - y) <= max(0.005 * max(abs(x), abs(y)), 0.5 if (x == int(x) or y == int(y)) and max(abs(x), abs(y)) < 1000 else 0.05)
    if len(vals) > 1 and not all(same(vals[0], v) for v in vals):
        pages = sorted({o[0] for o in occ})
        if len(occ) <= 12:
            F.append(dict(code='D7', sev='בינוני', page=', '.join(pages), tab='', sec='', h=key, msg='אותה תווית KPI, ערכים שונים: ' + ' | '.join(f'{o[0]}:{o[2]:g}' for o in occ)))
# ---- D8 key macro facts across pages
FACTS = {
 'אוכלוסיית ישראל (מיליון)': r'(?:אוכלוסי(?:ית ישראל|יה)|תושבים)[^.\n]{0,25}?(\d{1,2}\.\d{1,2}) מיליון',
 'ריבית בנק ישראל (%)': r'ריבית (?:בנק ישראל|הבסיס|בנק ישראל עומדת על)[^.\n%]{0,20}?(\d\.\d{1,2})%',
 'אינפלציה (%)': r'(?:אינפלציה|מדד המחירים לצרכן)[^.\n%]{0,25}?(\d\.\d)%',
 'אבטלה (%)': r'(?:אבטלה|שיעור האבטלה)[^.\n%]{0,20}?(\d\.\d)%',
 'תוצר (₪ טריליון)': r'(?:תוצר|תמ"ג|GDP)[^.\n]{0,25}?₪(\d\.\d{1,2}) טריליון',
 'שכר ממוצע (₪)': r'שכר (?:ה)?ממוצע[^.\n]{0,25}?₪(\d{1,2},\d{3})',
 'מע"מ (%)': r'מע"מ[^.\n%]{0,15}?(1\d(?:\.\d)?)%',
 'חוב-תוצר (%)': r'(?:יחס החוב(?: הציבורי)? לתוצר|חוב ציבורי)[^.\n%]{0,20}?(\d{2}(?:\.\d)?)%',
 'משקי בית (מיליון)': r'משקי בית[^.\n]{0,15}?(\d\.\d{1,2}) מיליון',
 'שער דולר (₪)': r'(?:שער (?:ה)?דולר|\$1 ?=)[^.\n]{0,15}?(?:₪ ?)?(3\.\d{2,3})',
}
for name, rx in FACTS.items():
    occ = []
    for page, blocks in C.items():
        for b in blocks:
            t = (b.get('t') or '').translate(CLEAN)
            for m in re.finditer(rx, t):
                yrs = YEAR.findall(t[max(0, m.start()-60):m.end()+40])
                occ.append((page, m.group(1), '/'.join(sorted(set(yrs))) or '?', t[max(0,m.start()-30):m.end()+15].replace('\n',' ')))
    vals = {o[1] for o in occ}
    if len(vals) > 1:
        F.append(dict(code='D8', sev='לבדיקה', page=', '.join(sorted({o[0] for o in occ})), tab='', sec='', h=name, msg=f'{name}: {len(vals)} ערכים שונים', occ=occ))
# ---- D9 same sentence on two pages, different numbers
WORDS = re.compile(r'[\u0590-\u05FFA-Za-z"׳״]{2,}')
sent = []
for page, blocks in C.items():
    for b in blocks:
        if b['kind'] == 'table': continue
        for sx in re.split(r'(?<=[.!?])\s+|\n', (b.get('t') or '').translate(CLEAN)):
            if len(sx) < 40: continue
            n = [x[0] for x in nums(sx)]
            if not n: continue
            w = frozenset(WORDS.findall(sx))
            if len(w) >= 6: sent.append((page, b, sx, w, tuple(n)))
tmpl = collections.defaultdict(set)
for x in sent: tmpl[x[3]].add(x[0])
sent = [x for x in sent if len(tmpl[x[3]]) < 4 and not re.search(r'API|שורת הסיכום|נמשך|לוח \d', x[2])]
idx = collections.defaultdict(list)
for i, x in enumerate(sent):
    for wd in sorted(x[3], key=len, reverse=True)[:3]: idx[wd].append(i)
done = set()
for i, a in enumerate(sent):
    cand = set()
    for wd in sorted(a[3], key=len, reverse=True)[:3]: cand.update(idx[wd])
    for j in cand:
        if j <= i: continue
        bb = sent[j]
        if a[0] == bb[0] or a[4] == bb[4]: continue
        J = len(a[3] & bb[3]) / len(a[3] | bb[3])
        if J < 0.8: continue
        ny = lambda t: {v for v in t if not (1950 <= v <= 2035 and v == int(v))}
        sa, sb = ny(a[4]), ny(bb[4])
        if sa <= sb or sb <= sa: continue
        key = (a[2][:60], bb[0])
        if key in done: continue
        done.add(key)
        F.append(dict(code='D9', sev='גבוה', page=a[0] + ' ↔ ' + bb[0], tab='', sec=a[1].get('sec','') + ' ↔ ' + bb[1].get('sec',''), h='', msg=f'אותו משפט, מספרים שונים: [{a[0]}] "{a[2][:160]}" ↔ [{bb[0]}] "{bb[2][:160]}"'))
# dedupe
seen = set(); out = []
for f in F:
    k = (f['code'], f['page'], f['msg']);
    if k in seen: continue
    seen.add(k); out.append(f)
json.dump(out, open(os.path.join(H, 'findings.json'), 'w'), ensure_ascii=False, indent=1)
c = collections.Counter((f['code'], f['sev']) for f in out)
for k in sorted(c): print(k, c[k])
print('total', len(out))
# ---- D10 (report only, written to facts.json): metric phrase -> values across pages
STOP = set('של על את עם גם רק כ ו או אבל מול לעומת כלומר היא הוא הם זה זו שהם כל עוד יותר פחות כמעט בערך בשנה שנה'.split())
def norm(w):
    w = re.sub(r'^[והבלמש](?=[\u0590-\u05FF]{3,})', '', w); return re.sub(r'^ה(?=[\u0590-\u05FF]{3,})', '', w)
RX = re.compile(r'((?:[\u0590-\u05FF"׳״\-]+ ){2,5})(?:\(?\d{4}\)?:? )?(?:של |על |הוא |היא |עומד על |עמד על |הגיע ל-?|כ-|כ־|~)?(₪|\$)?(\d[\d,]*(?:\.\d+)?)(%| מיליארד| טריליון| מיליון| אלף)')
facts = collections.defaultdict(list)
for page, blocks in C.items():
    for b in blocks:
        if b['kind'] == 'table': continue
        t = (b.get('t') or '').translate(CLEAN)
        for m in RX.finditer(t):
            ws = [norm(w) for w in m.group(1).split() if w not in STOP]
            ws = [w for w in ws if len(w) > 1 and not re.search(r'\d', w)]
            if len(ws) < 2: continue
            key = ' '.join(ws[-3:]) + ' |' + (m.group(2) or '') + m.group(4)
            yrs = YEAR.findall(t[max(0, m.start() - 50):m.end() + 30])
            facts[key].append((page, b.get('sec',''), m.group(3), ','.join(sorted(set(yrs))), t[max(0, m.start()-20):m.end()+25].replace('\n', ' ')))
multi = {k: v for k, v in facts.items() if len({o[0] for o in v}) >= 2 and len({o[2] for o in v}) >= 2}
json.dump(multi, open(os.path.join(H, 'facts_multi.json'), 'w'), ensure_ascii=False, indent=1)
print('D10 phrase groups on 2+ pages with 2+ values:', len(multi))
# ---- D11 growth claims in text vs the section's own year table
GR = re.compile(r'(?<![\u0590-\u05FF])(?:' + UP[3:-1] + '|' + DN[3:-1] + r')\s(?:ב-|בשיעור של )?(\d+(?:\.\d+)?)%\s(?:מ-|משנת |בין |מאז )(20[0-3]\d|19\d\d)(?:\s?(?:ל-|עד |ו-)(20[0-3]\d))?')
D11 = []
for page, blocks in C.items():
    tables = collections.defaultdict(list)
    for b in blocks:
        if b['kind'] == 'table': tables[b['sec']].append(b)
    for b in blocks:
        if b['kind'] != 'text' or not b['sec']: continue
        t = b['t'].translate(CLEAN)
        for m in GR.finditer(t):
            claim = float(m.group(1)); y1 = int(m.group(2)); y2 = int(m.group(3)) if m.group(3) else None
            down = re.match(r'(?<![\u0590-\u05FF])' + DN, m.group(0)) is not None
            cands = []
            merged = collections.OrderedDict()  # year blocks of one table (same header) are read as one table
            for tb0 in tables.get(b['sec'], []):
                k0 = tuple(tb0['head'][-1]) if tb0['head'] else ()
                if k0 in merged: merged[k0]['rows'] = merged[k0]['rows'] + tb0['rows']
                else: merged[k0] = dict(tb0)
            for tb in merged.values():
                rows = [r for r in tb['rows'] if r and re.match(r'(19|20)\d\d(\*| \(|$)', r[0].strip())]
                if len(rows) < 2: continue
                yrow = {int(r[0][:4]): ([r[0][:4] + ('*' if re.search(r'\*|\(', r[0]) else '')] + r[1:]) for r in rows}
                if y1 not in yrow: continue
                ends = [y2] if y2 in yrow else ([] if y2 else sorted(yrow)[-2:])
                for yy in ends:
                    star = yrow[yy][0].strip().endswith('*')
                    for j in range(1, len(yrow[y1])):
                        p, q = prim(yrow[y1][j]), prim(yrow[yy][j]) if j < len(yrow[yy]) else None
                        if p and q and p[0] and not p[1]:
                            cands.append(((q[0] / p[0] - 1) * 100, (tb['head'][-1][j] if tb['head'] and j < len(tb['head'][-1]) else ''), yy, star))
            if not cands: continue
            target = -claim if down else claim
            best = min(cands, key=lambda c: abs(c[0] - target))
            ok = abs(best[0] - target) <= max(1.0, 0.04 * abs(target))
            if ok and best[3] and not y2 and not re.search(r'חלקית|עד \d{1,2}[./]|ינואר|רבעון|Q\d|חודשים', t[max(0, m.start()-80):m.end()+60]):
                F.append(dict(code='D12', sev='גבוה', page=page, tab=b.get('tab',''), sec=b['sec'], h=(b.get('h') or '')[:90],
                    msg=f'טענה "{m.group(0)}" מחושבת עד {best[2]}*, שנה חלקית, בלי לציין זאת'))
            if not ok:
                F.append(dict(code='D11', sev='גבוה', page=page, tab=b.get('tab',''), sec=b['sec'], h=(b.get('h') or '')[:90],
                    msg=f'טענה "{m.group(0)}" · הקרוב ביותר בטבלת הסעיף: {best[1]} {y1}→{best[2]} = {best[0]:+.1f}%'))
            D11.append(1)
# ---- D13 currency conversion in text: $X ... ₪Y ... rate R
CUR = re.compile(r'\$(\d[\d,]*(?:\.\d+)?) ?(מיליארד|מיליון|אלף)?[^.\n]{0,60}?₪ ?(\d[\d,]*(?:\.\d+)?) ?(מיליארד|מיליון|אלף)?[^.\n]{0,25}?בשער (?:של |ממוצע של |יציג של )?(\d\.\d{2,3})')
MULT = {'מיליארד': 1e9, 'מיליון': 1e6, 'אלף': 1e3, None: 1, '': 1}
RATES = {'3.453': '2025', '3.06': '2026', '3.068': '2026', '3.699': '2024', '3.687': '2023', '3.69': '2023', '3.358': '2022'}
for page, blocks in C.items():
    for b in blocks:
        t = (b.get('t') or '').translate(CLEAN)
        if b['kind'] == 'kpi': t = t.replace('\n', ' ')
        for m in CUR.finditer(t):
            usd = float(m.group(1).replace(',', '')) * MULT[m.group(2)]; ils = float(m.group(3).replace(',', '')) * MULT[m.group(4) or m.group(2)]
            r = float(m.group(5))
            if usd and abs(ils / usd - r) / r > 0.02:
                F.append(dict(code='D13', sev='גבוה', page=page, tab=b.get('tab',''), sec=b.get('sec',''), h=(b.get('h') or '')[:90],
                    msg=f'המרה לא תואמת: "{m.group(0)[:120]}" → {ils/usd:.3f} ולא {r}'))
            if m.group(5) not in RATES:
                F.append(dict(code='D13', sev='בינוני', page=page, tab=b.get('tab',''), sec=b.get('sec',''), h=(b.get('h') or '')[:90],
                    msg=f'שער {m.group(5)} אינו שער שנתי ממוצע מוכר (2025: 3.453, 2026: 3.06): "{m.group(0)[:100]}"'))
# ---- D17 multipliers "פי N" in a sentence: some two numbers in the same block must give that ratio
PI = re.compile(r'(?<![\u0590-\u05FF])פי (\d+(?:\.\d+)?)')
for page, blocks in C.items():
    for b in blocks:
        if b['kind'] != 'text': continue
        t = b['t'].translate(CLEAN)
        for sx in re.split(r'(?<=[.;])\s+', t):
            for m in PI.finditer(sx):
                N = float(m.group(1))
                if N < 1.2: continue
                vals = [v[0] for v in nums(sx) if v[0] > 0 and abs(v[0] - N) > 1e-9 and not (1950 <= v[0] <= 2035 and v[2] == 0)]
                if len(vals) < 2: continue
                okr = any(abs(a / c - N) <= max(0.06 * N, 0.25 if N == int(N) else 0) for a in vals for c in vals if c)
                if not okr:
                    F.append(dict(code='D17', sev='לבדיקה', page=page, tab=b.get('tab',''), sec=b.get('sec',''), h=(b.get('h') or '')[:90],
                        msg=f'"פי {m.group(1)}" לא יוצא משני מספרים באותו משפט: "{sx[:200]}"'))
# ---- D19 one table per year series: no year blocks, and a summary row that covers the whole body
for page, blocks in C.items():
    seen = {}
    for b in blocks:
        if b['kind'] != 'table' or not b['rows'] or not b['head']: continue
        ys = [int(r[0][:4]) for r in b['rows'] if re.match(r'(19|20)\d\d', r[0] or '')]
        if len(ys) < 3: continue
        seen.setdefault((b.get('tab',''), b['sec'], tuple(b['head'][-1])), []).append(frozenset(ys))
        if b['foot'] and b['foot'][0]:
            m = re.search(r'((?:19|20)\d\d)\s*[–-]\s*\D{0,8}((?:19|20)\d\d)', b['foot'][0][0].translate(CLEAN))
            if m and not re.search(r'שינוי', b['foot'][0][0]) and (int(m.group(1)) > min(ys) + 1 or int(m.group(2)) + 1 < max(ys)):
                F.append(dict(code='D19', sev='גבוה', page=page, tab=b.get('tab',''), sec=b['sec'], h=(b.get('h') or '')[:90],
                    msg=f'שורת הסיכום "{b["foot"][0][0][:50]}" מכסה רק חלק מהשנים בטבלה ({min(ys)}–{max(ys)})'))
    for k, sets in seen.items():
        n = len(sets)
        if n > 1 and any(not (a & c) for a, c in itertools.combinations(sets, 2)):  # blocks of one series cover different years
            F.append(dict(code='D19', sev='גבוה', page=page, tab=k[0], sec=k[1], h='', msg=f'טבלת שנים מפוצלת ל-{n} בלוקים עם אותה כותרת'))
print('D11 claims checked:', len(D11), 'flagged:', sum(1 for f in F if f['code'] == 'D11'))
json.dump(F, open(os.path.join(H, 'findings_all.json'), 'w'), ensure_ascii=False, indent=1)
