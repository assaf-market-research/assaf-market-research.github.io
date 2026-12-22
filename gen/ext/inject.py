"""Put the approved Eurostat / BIS / fuel / customs sections on the live pages (22.12.2026).
Every section is self-contained: markup + a JSON block, drawn by amrz.js, which carries the house chart, donut and table
functions as they are in the engine. Nothing else in a page changes, except the source list and one filled data gap; the
script proves it by taking the inserts out again and comparing with the page it started from.
Usage: python3 gen/ext/inject.py SRC_DIR OUT_DIR"""
import json, os, sys, html, re
H = os.path.dirname(os.path.abspath(__file__)); SRC, OUT = sys.argv[1], sys.argv[2]
B = json.load(open(os.path.join(H, 'blocks.json'), encoding='utf8')); S = json.load(open(os.path.join(H, 'sources.json'), encoding='utf8'))
CSS = '<style id="amrz-css">' + open(os.path.join(H, 'amrz.css'), encoding='utf8').read() + '</style>'
JS = '<script id="amrz-js">' + open(os.path.join(H, 'amrz.js'), encoding='utf8').read() + '</script>'
E = html.escape
PLACE = {  # page: [(anchor section, [blocks], nav label or None)]
 'energy': [('s-prices', ['f1', 'f2', 'f3', 'f4', 'f5'], 'דלק ובלו')],
 'transport': [('s-x_w1_transport_cost', ['f1'], 'מחיר הסולר')],
 'logistics-imports': [('s-trade', ['x1', 'x2', 'x4'], 'סחר עם אירופה'), ('s-x_w1_logistics_use', ['c4', 'c3', 'c1', 'b6'], 'מכס ויבוא אישי')],
 'wholesale': [('s-origin', ['x2', 'c3'], 'יבוא מאירופה')],
 'manufacturing': [('s-brx', ['x3', 'x9'], 'יצוא לאירופה')],
 'hitech': [('s-x_w1_hitech_monthly', ['x3', 'x9', 'x8_hitech'], 'סחר עם אירופה'), ('s-fx', ['b6'], 'השקל הריאלי')],
 'food-producers': [('s-costs', ['x7'], 'מחירי יבוא')],
 'general-retail': [('s-online', ['c1', 'x8_general_retail'], 'יבוא אישי')],
 'health': [('s-prices', ['x8_health'], 'יבוא מאירופה')],
 'home-electronics': [('s-prices', ['x8_home_electronics'], 'יבוא מאירופה')],
 'construction': [('s-credit', ['x8_construction'], 'יבוא מאירופה')],
 'nonbank-credit': [('s-x_w2_nonbank_govdebt', ['b4', 'b5', 'b3'], 'החוב מול התוצר')],
 'government': [('s-x_w2_gov_debt', ['b4'], 'החוב מול התוצר')],
 'cars': [('s5', ['x5', 'x6', 'x8_cars'], None), ('s14', ['f2'], None)],
 'food': [('m-price', ['x7', 'x8_food'], None)],
 'restaurants': [('m-price', ['x7'], None)],
 'fashion': [('m-abroad', ['c1', 'x8_fashion'], None)],
 'telecom': [('e1', ['x8_telecom'], None)],
 'banks': [('s6', ['b3', 'b5'], None), ('s7', ['b7'], None)],
 'capital-markets': [('s-mm', ['b7'], 'ריבית בעולם')],
 'connected': [('s-x_w4_connected_contrib_table', ['x1', 'b6'], 'סחר ושקל'), ('s-prices', ['f4'], None), ('s-debt', ['b4', 'b5'], None)],
 'state-revenue': [('s-tax', ['f2', 'f3'], 'בלו')],
 'tourism': [('s-three', ['b6'], 'השקל הריאלי')],
 'realestate': [('s2', ['b1'], None)],
}
def sec(k):
    b = B[k]; cap = ' · '.join(f'<a href="{E(S[s]["u"])}" target="_blank" rel="noopener">{E(S[s]["c"])}</a> ({E(S[s]["d"])})' for s in b['src'])
    wide = any(len(t['cols']) > 5 for t in b['tables']); g = []
    how = f'<div class="cap">איך זה חושב: {E(b["how"])}</div>'
    for i, c in enumerate(b['charts']):
        lg = f'<div class="ctl" data-l="{i}"></div>' if c['type'] in ('line', 'area') and len(c['s']) > 1 else ''
        cls = {'line': 'ch', 'area': 'ch', 'pie': 'dn', 'rank': 'rkw'}[c['type']]
        ax = f' · הציר מתחיל ב-{c["min"]}' if c.get('min') else ''
        g.append(f'<div class="box"><h4>{E(c["h4"])}</h4><div class="u">{E(c["u"] + ax)}</div>{lg}<div class="{cls}" data-c="{i}"></div><div class="cap">מקור: {cap} {b["conf"]}</div>' + (how if not b['tables'] and i == 0 else '') + '</div>')
    for i, t in enumerate(b['tables']):
        g.append(f'<div class="box"><h4>{E(t["h4"])}</h4><div class="u">{E(t["u"])}</div><div data-t="{i}"></div>{how if i == 0 else ""}</div>')
    data = json.dumps({'charts': b['charts'], 'tables': b['tables']}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return (f'\n<section id="s-x_e_{k}"><h3>{E(b["title"])}</h3><p class="sub">{E(b["sub"])}</p><div class="amrz"><div class="g{" w" if wide else ""}">{"".join(g)}</div>'
            f'<script type="application/json">{data}</script></div><p class="read"><b>קריאה (פרשנות):</b> {E(b["read"])}</p></section>')
def once(t, a, page):
    assert t.count(a) == 1, f'{page}: {a[:70]!r} found {t.count(a)} times'; return t.index(a) + len(a)
def add_sources(p, t, ks):
    """append the sources to the page's own list, in the page's own format; returns text and what was inserted"""
    q = lambda s: json.dumps(s, ensure_ascii=False); R = [S[k] for k in ks]; line = lambda r: f'{r["s"]} · {r["w"]}'
    i = t.find('G={"id"')
    if i > 0:
        g, e = json.JSONDecoder().raw_decode(t[i + 2:]); s = [x for x in g['sections'] if x['type'] == 'src']
        s = [x for x in s if x['id'] == 'src'] or s; full = json.dumps(s[0]['rows'], ensure_ascii=False); last = full[:-1]  # the whole list up to its closing bracket: unique even when two lists end with the same row
        ins = ''.join(', ' + json.dumps(dict(s=r['s'], w=r['w'], p=r['p'], d=r['d'], u=r['u']), ensure_ascii=False) for r in R); return t, last, ins
    if p in ('cars', 'banks'): ins = ''.join(f',[{q(line(r))},{q(r["u"])}]' for r in R); pat = r"const SRC=\[\['(?:Bizportal|בנק ישראל).*?\]\]"; back = 1
    elif p == 'telecom': ins = ''.join(f',\n[{q(line(r))},{q(r["u"])},{q(r["d"])}]' for r in R); pat = r"const SRC=\[\['בזק.*?\]\]"; back = 1
    elif p in ('food', 'fashion', 'restaurants'): ins = ''.join(f',\n [{q(line(r))},{q(r["d"])},{q(r["u"])}]' for r in R); pat = r"const SRC=\[\n \['.*?\n?\](?=\s*\];)"; back = 0
    elif p == 'tourism': ins = ''.join(f',{q(line(r) + " (" + r["d"] + ")")}' for r in R); pat = r"var SRC=\['.*?'(?=\];)"; back = 0
    elif p in ('capital-markets', 'connected'): ins = ''.join(',\n {' + f's:{q(r["s"])},w:{q(r["w"])},p:{q(r["p"])},d:{q(r["d"])}' + '}' for r in R); pat = r"table\(\$\('#tb-src'\).*?\}(?=\n\],\{s:'סך הכול)"; back = 0
    elif p == 'state-revenue': ins = ''.join(f'\n   <li><a href="{E(r["u"])}" target="_blank" rel="noopener">{E(r["s"])}</a> · {E(r["w"])} · {E(r["d"])} 🟢</li>' for r in R); pat = r'<ul class="src" id="srcl">.*?</li>(?=\n  </ul>)'; back = 0
    elif p == 'realestate': ins = ''.join(f",\n    [{q(line(r))},{q(r['d'])}]" for r in R); pat = r"\['FUNDER · רשות שוק ההון על שוק הערבויות','26\.07\.2026'\]"; back = 0
    m = re.search(pat, t, re.S); assert m, p + ': source list'
    a = m.group(0)[:len(m.group(0)) - back]; return t, a, ins
HAVE = {'cars': {'reg'}, 'connected': {'fx'}, 'hitech': {'fx'}}  # already on the page's list
def main():
    os.makedirs(OUT, exist_ok=True); n = 0
    for p, runs in PLACE.items():
        L = open(os.path.join(SRC, p + '.html'), encoding='utf8').read(); assert 'amrz-js' not in L, p; t = L; done = []; used = []
        for anchor, ks, nav in runs:
            i = once(t, f'<section id="{anchor}"', p); j = t.index('</section>', i) + len('</section>')
            x = ''.join(sec(k) for k in ks); t = t[:j] + x + t[j:]; done.append(x); n += len(ks)
            used += [s for k in ks for s in B[k]['src'] if s not in used]
            if nav:
                x = f'<a href="#s-x_e_{ks[0]}">{E(nav)}</a>'
                order = re.findall(r'<section id="([^"]+)"', t); q = order.index(anchor)
                while not re.search(r'<a href="#' + re.escape(order[q]) + r'">[^<]*</a>', t): q -= 1
                m = re.search(r'<a href="#' + re.escape(order[q]) + r'">[^<]*</a>', t); t = t[:m.end()] + x + t[m.end():]; done.append(x)
        used = list(dict.fromkeys(s for s in used if s not in HAVE.get(p, ())))
        t, a, ins = add_sources(p, t, used); k = once(t, a, p + ' src'); t = t[:k] + ins + t[k:]; done.append(ins)
        t = t.replace('</head>', CSS + '</head>', 1); k = t.rindex('</body>'); u = t.find('<!--uni-start-->'); k = u if u > 0 else k
        t = t[:k] + JS + t[k:]; done += [CSS, JS]
        back = t
        for x in done: assert back.count(x) == 1, (p, x[:80], back.count(x)); back = back.replace(x, '', 1)
        assert back == L, p + ': not byte-identical outside the inserts'
        if p == 'connected': t = re.sub(r"\{s:'סך הכול: 10 מקורות',w:'5 זרימות API של בנק ישראל ועוד 5 פרסומים'", lambda m: "{s:'סך הכול: %d מקורות',w:'מאגרים רשמיים ופרסומים'" % (10 + len(used)), t)
        if p == 'capital-markets': t = t.replace("{s:'סך הכול: 10 מקורות',w:'3 זרימות API ו-7 פרסומים'", "{s:'סך הכול: %d מקורות',w:'מאגרים רשמיים ופרסומים'" % (11 + len(used)))
        if p == 'logistics-imports':
            gap = '{"g": "חבילות יבוא אישי", "w": "גודל הסחר המקוון מחו\\"ל", "s": "דואר ישראל, רשות המסים"}, '; assert t.count(gap) == 1
            t = t.replace(gap, '{"g": "ערך היבוא האישי בכסף", "w": "מספר ההצהרות ידוע, הסכום לא", "s": "רשות המסים, הלמ\\"ס"}, ')
        open(os.path.join(OUT, p + '.html'), 'w', encoding='utf8').write(t); print(p, [k for r in runs for k in r[1]], '+ sources', used)
    print('sections placed:', n)
main()
