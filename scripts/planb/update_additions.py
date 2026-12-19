"""Plan B (19.12.2026): refresh additions that are already live, after their data changed (w4_build.py or a hand edit).
inject_additions.py / inject_handbuilt.py only insert new sections; this script replaces live ones in place.
  * hand-built pages (payments, connected, ...): every addition block is taken out of the live page and put back from
    gen/additions by inject_handbuilt.py; the page outside the blocks is proven byte-identical.
  * engine pages: the section object in G and in gen/<id>.json is replaced (nav kept); for a frozen body the section HTML
    comes from a fresh build_gen.py body. Removing the changed parts gives the live page back.
Usage: python3 scripts/planb/update_additions.py OUT_DIR [ids...]   (default: every w4_* addition; live pages are read from the repo root)"""
import json, os, re, sys, glob, subprocess, shutil
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
WANT = sys.argv[2:] or [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, 'gen', 'additions', 'w4_*.json'))]
ADD = {i: json.load(open(os.path.join(ROOT, 'gen', 'additions', i + '.json'), encoding='utf8')) for i in WANT}
ENGINE = {'government.html': 'gv'}  # engine pages that carry w4 additions (extend when a new one is added)
dec = json.JSONDecoder()
def gspan(s):
    i = s.find('G={"id"') + 2; _, e = dec.raw_decode(s[i:]); return i, i + e
pages = {}
for i, a in ADD.items(): pages.setdefault(a['page'], []).append(i)
for page, ids in sorted(pages.items()):
    live = open(os.path.join(ROOT, page), encoding='utf8').read()
    if page in ENGINE:
        gid = ENGINE[page]; li, le = gspan(live); G = json.loads(live[li:le])
        cp = os.path.join(ROOT, 'gen', gid + '.json'); raw = open(cp, encoding='utf8').read(); C = json.loads(raw)
        for i in ids:
            new = dict(ADD[i]['section']); sid = new['id']
            for obj in (G, C):
                k = [s.get('id') for s in obj['sections']].index(sid); new['nav'] = obj['sections'][k].get('nav', new.get('nav')); obj['sections'][k] = dict(new)
        open(cp, 'w', encoding='utf8').write(json.dumps(C, ensure_ascii=False, indent=1) + ('\n' if raw.endswith('\n') else ''))
        tmp = os.path.join(OUT, '_b'); os.makedirs(tmp, exist_ok=True)
        subprocess.run([sys.executable, os.path.join(ROOT, 'gen', 'build_gen.py'), gid, tmp], check=True, capture_output=True)
        fresh = open(os.path.join(tmp, page), encoding='utf8').read()
        newG = json.dumps(G, ensure_ascii=False)  # same form as the live G
        L = live[:li] + newG + live[le:]
        swaps = []
        for i in ids:
            sid = ADD[i]['section']['id']; rx = re.compile(r'<section id="s-' + re.escape(sid) + r'">.*?</section>', re.S)
            old, new = rx.search(L).group(0), rx.search(fresh).group(0)
            if old != new: L = L.replace(old, new, 1); swaps.append((old, new))
        back = L
        for old, new in swaps: back = back.replace(new, old, 1)
        g0 = gspan(back); back = back[:g0[0]] + live[li:le] + back[g0[1]:]
        assert back == live, page + ': outside the replaced sections the page is not the live page'
        open(os.path.join(OUT, page), 'w', encoding='utf8').write(L); print(page, ':', len(ids), 'sections refreshed,', len(swaps), 'body sections changed, rest byte-identical')
    else:
        src = os.path.join(OUT, '_src'); os.makedirs(src, exist_ok=True)
        base = re.sub(r'\n<section id="s-x_w4_[a-z_]+"(?: class="card")?>.*?</section>', '', live, flags=re.S)
        if not re.search(r'<section id="s-x_w[123]_', base):  # the shared style and script came with the w4 blocks: take them out too, they go back in
            base = re.sub(r'<style id="amrx-css">.*?</style>', '', base, count=1, flags=re.S); base = re.sub(r'<script id="amrx-js">.*?</script>', '', base, count=1, flags=re.S)
        open(os.path.join(src, page), 'w', encoding='utf8').write(base)
        o = os.path.join(OUT, page)
        if os.path.exists(o): os.remove(o)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'planb', 'inject_handbuilt.py'), src, OUT, page], capture_output=True, text=True)
        print(r.stdout.strip()); assert r.returncode == 0, r.stderr[-400:]
        outp = open(o, encoding='utf8').read()
        print(page, ':', 'unchanged' if outp == live else 'refreshed', '(outside the w4 blocks byte-identical, checked by inject_handbuilt)')
shutil.rmtree(os.path.join(OUT, '_b'), ignore_errors=True); shutil.rmtree(os.path.join(OUT, '_src'), ignore_errors=True)
