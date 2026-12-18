"""Shared helpers for Plan B data binding: period parsing, series transforms, reading data blocks out of pages."""
import json, re, collections
try:
    import json5
except ImportError:
    json5 = None
def variants(d):
    out = [('raw', d)]; ye, qe = {}, {}
    ys, yc, qs, qc = collections.defaultdict(float), collections.Counter(), collections.defaultdict(float), collections.Counter()
    for p, v in d.items():
        y = p[:4]
        if p.endswith('-12') or p.endswith('-Q4'): ye[y] = v
        if len(p) > 4: ys[y] += v; yc[y] += 1
        mm = re.fullmatch(r'(\d{4})-(\d{2})', p)
        if mm:
            q = f'{y}-Q{(int(mm[2]) + 2) // 3}'; qs[q] += v; qc[q] += 1
            if int(mm[2]) % 3 == 0: qe[q] = v
    fy = {y for y in ys if yc[y] in (4, 12)}; fq = {q for q in qs if qc[q] == 3}
    if ye: out.append(('yearend', {**d, **ye}))
    if fy: out += [('yearsum', {**d, **{y: ys[y] for y in fy}}), ('yearavg', {**d, **{y: ys[y] / yc[y] for y in fy}})]
    if qe: out.append(('quarterend', {**d, **qe}))
    if fq: out += [('quartersum', {**d, **{q: qs[q] for q in fq}}), ('quarteravg', {**d, **{q: qs[q] / 3 for q in fq}})]
    return out

def normp(l):
    l = str(l).strip().rstrip('*').strip()
    m = re.fullmatch(r'Q([1-4])\s*[/ ]?\s*(\d{4})', l) or re.fullmatch(r'(\d{4})\s*[- /]?Q([1-4])', l)
    if m:
        a, b = m.groups(); return (b if len(b) == 4 else a) + '-Q' + (a if len(a) == 1 else b)
    if (re.fullmatch(r'\d{4}', l) or re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', l)) and 1990 <= int(l[:4]) <= 2035: return l
    m = re.fullmatch(r'(\d{1,2})[./](\d{4})', l)
    if m: return f'{m.group(2)}-{int(m.group(1)):02d}'
    return None
def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
def dp(x):
    s = repr(float(x)); return 0 if s.endswith('.0') else len(s.split('.')[1])
def cands(o, path=(), labels=None):
    if isinstance(o, dict):
        L = o.get('labels', labels)
        ks = list(o.keys())
        if len(ks) >= 4 and all(normp(k) for k in ks):
            vals = list(o.values())
            if all(num(v) for v in vals): yield path, {normp(k): v for k, v in o.items()}
            elif all(isinstance(v, dict) for v in vals):
                for sk in {k for v in vals for k in v}:
                    vec = {normp(k): v[sk] for k, v in o.items() if num(v.get(sk))}
                    if len(vec) >= 4: yield path + ('*', sk), vec
        plists = [k for k, v in o.items() if isinstance(v, list) and len(v) >= 4 and all(isinstance(x, (str, int)) and normp(x) for x in v)]
        for pk in plists:
            ps = [normp(x) for x in o[pk]]
            for k, v in o.items():
                if k != pk and isinstance(v, list) and len(v) == len(ps) and all(num(x) or x is None for x in v):
                    yield path + (k,), {p: x for p, x in zip(ps, v) if x is not None}
        for k, v in o.items():
            if k in ('v', 'values', 'data') and isinstance(v, list) and L and len(v) == len(L) and not plists and all(num(x) or x is None for x in v):
                ps = [normp(x) for x in L]
                if sum(1 for p in ps if p) >= 4: yield path + (k,), {p: x for p, x in zip(ps, v) if p and x is not None}
            yield from cands(v, path + (k,), L)
    elif isinstance(o, list):
        if len(o) >= 4 and all(isinstance(x, dict) for x in o):
            for pk in {k for k in o[0]}:
                if all(normp(x.get(pk, '')) for x in o):
                    for nk in {k for x in o for k in x if k != pk}:
                        vec = {normp(x[pk]): x[nk] for x in o if num(x.get(nk))}
                        if len(vec) >= 4: yield path + ('[]', pk, nk), vec
        if len(o) >= 4 and all(isinstance(x, list) and len(x) >= 2 and normp(x[0]) for x in o):
            for j in range(1, min(len(x) for x in o)):
                vec = {normp(x[0]): x[j] for x in o if num(x[j])}
                if len(vec) >= 4: yield path + ('[]', 0, j), vec
        for i, v in enumerate(o): yield from cands(v, path + (i,), labels)
PREF = {'raw': 2, 'yearsum': 1, 'yearavg': 1, 'yearend': 1}  # tie-break: the plainest reading wins

def span(s, i):
    """end index (exclusive) of the bracketed literal starting at s[i], skipping strings and comments"""
    depth = 0; n = len(s); q = None
    while i < n:
        c = s[i]
        if q:
            if c == '\\': i += 2; continue
            if c == q: q = None
        elif c in '"\'`': q = c
        elif c == '/' and s[i + 1:i + 2] == '/': i = s.find('\n', i); i = n if i < 0 else i; continue
        elif c == '/' and s[i + 1:i + 2] == '*': i = s.find('*/', i) + 2; continue
        elif c in '[{': depth += 1
        elif c in ']}':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    return -1
def blocks(s):
    """every top-level var/const/let NAME = [..] or {..} that parses as JSON or as a JS literal (JSON5)"""
    for mm in re.finditer(r'(?:var|const|let)\s+([A-Za-z_$][\w$]*)\s*=\s*([\[{])', s):
        a = mm.start(2); b = span(s, a)
        if b < 0 or b - a < 20: continue
        t = s[a:b]
        try: yield mm.group(1), json.loads(t), 'json'; continue
        except Exception: pass
        if json5 and 'function' not in t and '=>' not in t and '...' not in t:
            try: yield mm.group(1), json5.loads(t), 'js'
            except Exception: pass
def numarrays(o, path=()):
    if isinstance(o, list):
        if len(o) >= 4 and all(num(x) or x is None for x in o) and sum(1 for x in o if num(x)) >= 4: yield path, o
        else:
            for i, v in enumerate(o): yield from numarrays(v, path + (i,))
    elif isinstance(o, dict):
        for k, v in o.items(): yield from numarrays(v, path + (k,))

def pvars_of(B):
    return {name: [normp(x) for x in o] for name, o, _ in B if isinstance(o, list) and len(o) >= 4 and all(isinstance(x, (str, int)) for x in o)
            and sum(1 for x in o if normp(x)) >= max(4, len(o) - 2)}
def getp(o, path):
    for k in path: o = o[k]
    return o
def resolve(o, path):
    """keyed path -> index path. A step {"id": x} picks the list item whose id is x, {"n": x} the one named x,
    so a binding survives sections inserted before it (18.12.2026: 20 index paths broke on one insert)."""
    out = []
    for k in path:
        if isinstance(k, dict):
            (f, v), = k.items(); hit = [i for i, x in enumerate(o) if isinstance(x, dict) and x.get(f) == v]
            if len(hit) != 1: return None
            k = hit[0]
        o = o[k]; out.append(k)
    return out
def keyed(o, path):
    """index path -> keyed path: list steps over items that carry an id (or a name) become {"id": ...} / {"n": ...}"""
    out = []
    for k in path:
        if isinstance(o, list) and isinstance(k, int) and isinstance(o[k], dict):
            for f in ('id', 'n'):
                v = o[k].get(f)
                if v is not None and sum(1 for x in o if isinstance(x, dict) and x.get(f) == v) == 1: out.append({f: v}); break
            else: out.append(k)
        else: out.append(k)
        o = o[k]
    return out
def page_vector(s, block, path, labels_from=None):
    """the period->value vector a binding points at, read from the page source s"""
    B = list(blocks(s)); o = next((ob for name, ob, _ in B if name == block), None)
    if o is None: return None
    path = resolve(o, path)
    if path is None: return None
    if labels_from:
        ps = pvars_of(B).get(labels_from); arr = getp(o, path)
        return {p: x for p, x in zip(ps, arr) if p and num(x)}
    for pth, vec in cands(o):
        if list(pth) == list(path): return vec
    return None
