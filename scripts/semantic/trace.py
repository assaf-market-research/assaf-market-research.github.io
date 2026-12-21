"""Semantic audit, traceability: every number in an interpretation block ("פרשנות", "קריאה", conclusions) must trace
to the data a reader sees on the same page (a table cell or KPI in the same section, or any KPI on the page), or be
derivable from two of them (% change, ratio "פי N", share). Writes gen/semantic/trace.json with the untraced numbers
for review. Years, list ordinals and small counts are skipped."""
import json, os, re, collections, itertools
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'gen', 'semantic')
C = json.load(open(os.path.join(H, 'corpus.json')))
CLEAN = str.maketrans({'\u2066':'','\u2067':'','\u2068':'','\u2069':'','\u200e':'','\u200f':'','−':'-','–':'-'})
NUM = re.compile(r'(?<![\d.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?')
YEAR = re.compile(r'^(19|20)\d\d$')
def vals(t):
    out = []
    for m in NUM.finditer((t or '').translate(CLEAN)):
        s = m.group(1).replace(',', '') + ('.' + m.group(2) if m.group(2) else '')
        out.append((float(s), len(m.group(2) or ''), m.group(0)))
    return out
INTERP = re.compile(r'פרשנות|קריאה|בשורה אחת|מסקנ')
def near(x, d, pool):
    tol = max(0.5 * 10 ** -d, abs(x) * 0.006)
    return any(abs(x - p) <= tol or abs(x - abs(p)) <= tol for p in pool)
out = {}; total = 0; traced = 0
def first(c):
    v = vals(c); return v[0][0] if v else None
for page, blocks in C.items():
    sec = collections.defaultdict(set); der = collections.defaultdict(set); pagek = set()
    for b in blocks:
        if b['kind'] == 'table':
            rows = [r for r in b['rows'] + b['foot'] if r]
            for r in rows:
                for c in r:
                    for v, d, _ in vals(c): sec[b['sec']].add(v)
            grid = [[first(c) for c in r[1:]] for r in rows]
            lines = [list(filter(None, r)) for r in grid]
            ncol = max((len(r) for r in grid), default=0)
            lines += [list(filter(None, [r[j] for r in grid if j < len(r)])) for j in range(ncol)]
            for ln in lines:
                tot = sum(ln)
                for a_, c_ in itertools.permutations(ln, 2):
                    der[b['sec']].update(((c_ / a_ - 1) * 100, c_ / a_, a_ / c_ * 100, c_ - a_))
                if tot: der[b['sec']].update(x / tot * 100 for x in ln)
        elif b['kind'] == 'kpi':
            for v, d, _ in vals(b['t']): pagek.add(v); sec[b['sec']].add(v)
        elif not INTERP.search(b['t'] + ' ' + b.get('cls', '')):
            for v, d, _ in vals(b['t']): sec[b['sec']].add(v)
    allpage = set().union(*sec.values()) if sec else set()
    src = open(os.path.join(ROOT, page), encoding='utf8').read() if os.path.exists(os.path.join(ROOT, page)) else ''
    srcn = sorted({float(x) for x in re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?(?![\w])', src[:3_000_000]) if len(x) < 14})
    for b in blocks:
        if b['kind'] != 'text' or not INTERP.search(b['t'] + ' ' + b.get('cls', '')): continue
        base = sec[b['sec']] | pagek
        for v, d, raw in vals(b['t']):
            if (v == int(v) and (YEAR.match(str(int(v))) or v <= 12)): continue
            total += 1
            tol = 0.5 * 10 ** -d + 1e-9
            if any(abs(v - p) <= max(tol, abs(v) * 0.002) for p in base) or any(abs(v - abs(p)) <= tol for p in der[b['sec']]):
                traced += 1; continue
            import bisect
            def insrc(x, t):
                for y in (x, x * 1000, x / 1000, x * 1e6, x / 1e6):
                    i = bisect.bisect_left(srcn, y - t * max(1, y / x if x else 1))
                    if i < len(srcn) and abs(srcn[i] - y) <= t * max(1, abs(y / x) if x else 1): return True
                return False
            where = 'page' if any(abs(v - p) <= tol for p in allpage) else ('source' if insrc(v, tol) else 'none')
            i = b['t'].find(raw)
            out.setdefault(page, []).append(dict(sec=b['sec'], h=(b.get('h') or '')[:70], num=raw, found=where, ctx=re.sub(r'\s+', ' ', b['t'][max(0, i - 80):i + 50].translate(CLEAN))))
for p in out:  # one entry per number and context
    seen = set(); out[p] = [x for x in out[p] if not ((x['num'], x['ctx']) in seen or seen.add((x['num'], x['ctx'])))]
json.dump(out, open(os.path.join(H, 'trace.json'), 'w'), ensure_ascii=False, indent=1)
print(f'numbers in interpretation: {total}; traced to page data or derived: {traced}; untraced: {sum(len(v) for v in out.values())}')
for p, v in sorted(out.items(), key=lambda kv: -len(kv[1])): print(f'  {p}: {len(v)}')
