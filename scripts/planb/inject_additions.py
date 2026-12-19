"""Plan B release path for the approved additions: change the live page only where an addition goes.
For each engine page with additions 'on':
  * G: the live G text is replaced by the G built from gen/<id>.json (= live G + the additions); checked first that,
    without the additions, the built G is byte-identical to the live G.
  * body: the HTML the additions add (a nav link and a <section> per addition) is taken from the build diff
    (page built without additions vs with) and inserted into the live body after the same anchor text.
Everything else in the live file stays byte-identical; the script proves it by removing the inserts again.
Pages with a frozen body (government) get the section HTML from a fresh body build.
Usage: python3 scripts/planb/inject_additions.py BUILD_WITHOUT BUILD_WITH OUT_DIR"""
import json, os, re, sys, glob, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A0D, A1D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
dec = json.JSONDecoder()
ADD = [json.load(open(f, encoding='utf8')) for f in glob.glob(os.path.join(ROOT, 'gen', 'additions', 'w*.json'))]
ON = {}
for a in ADD:
    if a['status'] == 'on': ON.setdefault(a['page'], []).append(a['section']['id'])
def gspan(s):
    i = s.find('G={"id"') + 2; _, e = dec.raw_decode(s[i:]); return i, i + e
TOK = re.compile(r'(?<=>)')
def tokens(s): return TOK.split(s)
def inserts(a, b):
    """pure insertions turning a into b, as (index-in-a-tokens, inserted text); fails on anything else"""
    import difflib
    ta, tb = tokens(a), tokens(b); out = []
    for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if t == 'equal': continue
        if t != 'insert': raise SystemExit(f'non-insert change {t} {ta[i1:i2][:2]} -> {tb[j1:j2][:2]}')
        out.append((''.join(ta[:i1]), ''.join(tb[j1:j2])))
    return out
bad = 0
for page, sids in sorted(ON.items()):
    lp = os.path.join(ROOT, page)
    if not os.path.exists(os.path.join(A0D, page)): print(page, ': hand-built, skipped (phase 5)'); continue
    L = open(lp, encoding='utf8').read(); A0 = open(os.path.join(A0D, page), encoding='utf8').read(); A1 = open(os.path.join(A1D, page), encoding='utf8').read()
    li, le = gspan(L); ai, ae = gspan(A0); bi, be = gspan(A1)
    assert L[li:le] == A0[ai:ae], page + ': built G (no additions) differs from live G'
    g_live, g_new = json.loads(L[li:le]), json.loads(A1[bi:be])
    _lid = {x.get('id') for x in g_live['sections']}; sids = [x for x in sids if x not in _lid]  # only additions not yet live (19.12.2026)
    if not sids: print(page, ': nothing new'); continue
    assert [s for s in g_new['sections'] if s.get('id') not in sids] == g_live['sections'], page + ': G changes beyond the additions'
    assert {k: v for k, v in g_new.items() if k != 'sections'} == {k: v for k, v in g_live.items() if k != 'sections'}, page + ': G keys changed'
    body0, body1 = A0[:ai] + '\x00' + A0[ae:], A1[:bi] + '\x00' + A1[be:]
    ins = inserts(body0, body1)
    if page == 'government.html':  # frozen body: take the section HTML from a fresh body build
        gid = g_live['id']; tmp = os.path.join(OUT, '_g'); os.makedirs(tmp, exist_ok=True)
        subprocess.run([sys.executable, os.path.join(ROOT, 'gen', 'build_gen.py'), gid, tmp], check=True, capture_output=True)
        fresh = open(os.path.join(tmp, page), encoding='utf8').read()
        gids = [x.get('id') for x in g_new['sections']]; groups = {}
        for sid in sorted(sids, key=gids.index):  # consecutive new sections go in together after the nearest live section
            j = gids.index(sid) - 1
            while gids[j] in sids: j -= 1
            groups.setdefault(gids[j], []).append(sid)
        for anchor, run in groups.items():
            secs = ''; navs = ''
            for sid in run:
                m = re.search(r'<section id="s-' + re.escape(sid) + r'">.*?</section>', fresh, re.S); assert m, sid; secs += m.group(0)
                mn = re.search(r'<a href="#s-' + re.escape(sid) + r'">[^<]*</a>', fresh); navs += (mn.group(0) if mn and not navs else '')  # one nav link per run: more links wrap the sticky bar on phones
            ma = re.search(r'<section id="s-' + re.escape(anchor) + r'">.*?</section>', L, re.S); assert ma, anchor
            ins.append(('@' + ma.group(0), secs))
            na = re.search(r'<a href="#s-' + re.escape(anchor) + r'">[^<]*</a>', L)
            if navs and na: ins.append(('@' + na.group(0), navs))
    newL = L[:li] + A1[bi:be] + L[le:]
    done = []
    for ctx, txt in sorted(ins, key=lambda x: (x[0].startswith("@"), -len(x[0]))):  # later inserts first, so earlier anchors stay intact
        if ctx.startswith('@'): key = ctx[1:]
        else:
            key = ctx[-400:].replace('\x00', '')
            if '\x00' in ctx[-400:]: raise SystemExit(page + ': insert next to G, not handled')
        n = newL.count(key)
        if n != 1: print('FAIL', page, 'anchor found', n, 'times:', repr(key[-120:])); bad += 1; break
        k = newL.index(key) + len(key); newL = newL[:k] + txt + newL[k:]; done.append(txt)
    else:
        back = newL
        for txt in done: assert back.count(txt) == 1; back = back.replace(txt, '', 1)
        g0 = gspan(back); back = back[:g0[0]] + L[li:le] + back[g0[1]:]
        assert back == L, page + ': removing the inserts does not give the live file back'
        for sid in sids: assert ('id="s-' + sid + '"') in newL, page + ' missing ' + sid
        open(os.path.join(OUT, page), 'w', encoding='utf8').write(newL)
        print(page, ': +', len(sids), 'sections,', len(done), 'inserts, rest byte-identical to live')
# event lines (Q 18.12.2026): the shell's lineChart already draws cfg.events; the chart call passes them only if a page has a section with events
for page in sorted(ON):
    o = os.path.join(OUT, page)
    if not os.path.exists(o): continue
    s = open(o, encoding='utf8').read(); g = json.loads(s[slice(*gspan(s))])
    if any(x.get('events') for x in g['sections']) and 'events:s.events' not in s:
        old = 'totLabel:s.totLabel});}'; assert s.count(old) == 1, page + ': chart call not found'
        open(o, 'w', encoding='utf8').write(s.replace(old, 'totLabel:s.totLabel,events:s.events});}')); print(page, ': chart call passes event lines')
sys.exit(1 if bad else 0)
