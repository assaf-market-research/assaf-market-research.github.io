"""Plan B phase 5 (first step): put approved additions on the hand-built pages (fashion, telecom, education).
Their chart engine lives inside a closure, so each addition gets a self-contained block: legend, SVG line chart,
hover readout, data table with a change row (scripts/planb/mini_chart.js). The block goes after a named anchor
section; nothing else in the page changes, and the script proves it by removing the inserts again.
Usage: python3 scripts/planb/inject_handbuilt.py SRC_DIR OUT_DIR   (SRC_DIR holds the live pages)"""
import json, os, sys, glob, html
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[3:]  # optional: limit to these pages
PLACE = {'fashion.html': ('<section id="m-dec">', 'h3'), 'telecom.html': ('<section id="m3">', 'h3'), 'education.html': ('<section id="s-cls" class="card">', 'h2'),
         'payments.html': ('<section id="s-cards">', 'h3'), 'connected.html': ('<section id="s-macro">', 'h3')}
ORDER = ['w4_connected_index', 'w4_connected_index_table', 'w4_connected_contrib', 'w4_connected_contrib_table', 'w4_payments_shva', 'w4_payments_shva_years']  # same-page blocks go in this order
CSS = ('<style id="amrx-css">.amrx{margin:10px 0 4px}.amrx-lg{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px}'
       '.amrx-chip{font:inherit;font-size:12.5px;border:1px solid #E2DFD6;background:#FFFFFF;color:#1A1A1A;border-radius:999px;padding:3px 10px;cursor:pointer}'
       '.amrx-chip i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-inline-end:6px}.amrx-chip.off{opacity:.45}'
       '.amrx-ch{width:100%;min-height:230px;direction:ltr}.amrx-rd{font-size:12.5px;color:#5E5A52;margin:4px 0 8px;min-height:1.4em}'
       '.amrx-t{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums lining-nums}'
       '.amrx-t th,.amrx-t td{padding:5px 8px;border-bottom:1px solid #ECE9E1;text-align:right}.amrx-t th{color:#5E5A52;font-weight:600}'
       '.amrx-t td.num,.amrx-t th.num{text-align:left;direction:ltr}.amrx-t tfoot td{border-top:2px solid #A07842;font-weight:600}</style>')
JS = '<script id="amrx-js">' + open(os.path.join(ROOT, 'scripts', 'planb', 'mini_chart.js'), encoding='utf8').read() + '</script>'
E = html.escape
def _ord(f):
    b = os.path.basename(f)[:-5]; return (ORDER.index(b) if b in ORDER else -1, b)
for f in sorted(glob.glob(os.path.join(ROOT, 'gen', 'additions', 'w*.json')), key=_ord):
    a = json.load(open(f, encoding='utf8'))
    if a['status'] != 'on' or a['page'] not in PLACE or (ONLY and a['page'] not in ONLY): continue
    page = a['page']; anchor, hx = PLACE[page]; s = a['section']; sid = s['id']
    out = os.path.join(OUT, page); src = out if os.path.exists(out) else os.path.join(SRC, page)
    L = open(src, encoding='utf8').read(); live = open(os.path.join(SRC, page), encoding='utf8').read()
    assert L.count(anchor) == 1, page + ' anchor'
    k = L.index('</section>', L.index(anchor)) + len('</section>')
    while L.startswith('\n<section id="s-x_w', k): k = L.index('</section>', k) + len('</section>')  # after blocks already put here
    if s['type'] == 'table':  # static table: no script needed
        def cell(v, c):
            if v is None or v == '': return '—'
            return E(v) if isinstance(v, str) else (f"{v:,.{c.get('dec', 1)}f}".replace('-', '−'))
        th = ''.join(f'<th{" class=\"num\"" if c.get("num") else ""}>{E(c["h"])}</th>' for c in s['cols'])
        tr = ''.join('<tr>' + ''.join(f'<td{" class=\"num\"" if c.get("num") else ""}>{cell(r.get(c["k"]), c)}</td>' for c in s['cols']) + '</tr>' for r in s['rows'])
        tf = ('<tfoot><tr>' + ''.join(f'<td{" class=\"num\"" if c.get("num") else ""}>{cell(s["total"].get(c["k"]), c)}</td>' for c in s['cols']) + '</tr></tfoot>') if s.get('total') else ''
        cls = ' class="card"' if hx == 'h2' else ''
        block = (f'\n<section id="s-{sid}"{cls}><{hx}>{E(s["title"])}</{hx}><p class="sub">{E(s["sub"])}</p>'
                 f'<div class="amrx"><table class="amrx-t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody>{tf}</table></div><div class="cap">{E(s["cap"])}</div>'
                 f'<p class="read"><b>קריאה (פרשנות):</b> {E(s["read"])}</p></section>')
        L = L[:k] + block + L[k:]
        if 'id="amrx-css"' not in L: L = L.replace('</head>', CSS + '</head>', 1)
        open(out, 'w', encoding='utf8').write(L); print(page, '+', sid); continue
    cfg = {'labels': s['labels'], 'series': [{'n': x['n'], 'c': x['c'], 'v': x['v']} for x in s['series']], 'dec': s.get('dec', 1), 'axdec': s.get('axdec', 0), 'zero': not s.get('unit', '').startswith('מדד')}
    cls = ' class="card"' if hx == 'h2' else ''
    block = (f'\n<section id="s-{sid}"{cls}><{hx}>{E(s["title"])}</{hx}><p class="sub">{E(s["sub"])}</p>'
             f'<div class="amrx" data-cfg="{E(json.dumps(cfg, ensure_ascii=False))}"><div class="amrx-lg"></div><div class="amrx-ch"></div>'
             f'<div class="amrx-rd"></div><div class="amrx-tb"{" hidden" if s.get("notable") else ""}></div></div><div class="cap">{E(s["cap"])}</div>'
             f'<p class="read"><b>קריאה (פרשנות):</b> {E(s["read"])}</p></section>')
    L = L[:k] + block + L[k:]
    if 'id="amrx-css"' not in L: L = L.replace('</head>', CSS + '</head>', 1)
    if 'id="amrx-js"' not in L: L = L.replace('</body>', JS + '</body>', 1)
    back = L.replace(block, '').replace(CSS, '').replace(JS, '')
    assert back == live or out == src, page + ': removing the inserts does not give the live file back'
    open(out, 'w', encoding='utf8').write(L); print(page, '+', sid)
for p in (ONLY or PLACE):
    o = os.path.join(OUT, p)
    if os.path.exists(o):
        back = open(o, encoding='utf8').read().replace(CSS, '').replace(JS, '')
        import re
        back = re.sub(r'\n<section id="s-x_w\d_[a-z_]+"(?: class="card")?>.*?</section>', '', back, flags=re.S)
        assert back == open(os.path.join(SRC, p), encoding='utf8').read(), p + ': not byte-identical outside the inserts'
        print(p, ': rest byte-identical to live')
