#!/usr/bin/env python3
"""Head of every market page (22.12.2026): no market picker, a large logo and "דף הבית" that lead back to the home page,
a floating home button where the page head scrolls away, and the details that left the home page
(what the page holds, figures not shown at its top, sources by type). Idempotent: the block between the markers is
rewritten on every release from gen/home/source.html and gen/sources.json. Run after gen/sources_census.py.

    python3 scripts/market_head.py [SITE_DIR]"""
import html, json, os, re, sys
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf8').read()
E = html.escape
# figures of the home data that the top of the page does not already show
KEEP = {'fashion': [1, 2], 'food': [1], 'entertainment': [2], 'tourism': [1], 'banks': [2], 'realestate': [0], 'education': [0, 1], 'plans-map': [0, 1, 2], 'cre': [0]}
COL = {'gov': ('רשמי', '#0F62E6'), 'oecd': ('בין-לאומי', '#0F9D8F'), 'co': ('חברות', '#33BF46'), 'res': ('מחקר', '#4A1FB8'), 'med': ('משני', '#E37B12')}
STYLE = '''<style id="amr-head">.hb{display:flex!important;align-items:center!important;gap:18px!important}.hb .hb-home,.hb .hb-brand{pointer-events:auto!important}.hb .hb-sep{display:none!important}.hb .hb-brand{order:-1}.hb .hb-logo{height:46px!important;width:auto!important}.hb .hb-home{display:inline-flex!important;align-items:center!important;gap:8px!important;font-size:18px!important;font-weight:500!important;color:#0C1A33!important;padding:8px 4px!important;text-decoration:none!important;white-space:nowrap}.hb .hb-home svg{width:23px!important;height:23px!important;color:#B98939}.hb .hb-home:hover,.hb .hb-home:focus-visible{color:#1D4A9E!important;text-decoration:underline!important;text-underline-offset:6px!important;text-decoration-color:#B98939!important}@media(max-height:760px) and (min-width:801px){.hb .hb-logo{height:38px!important}}@media(min-width:801px) and (max-width:1200px){.hb{gap:10px!important}.hb .hb-logo{height:32px!important}.hb .hb-home{font-size:16px!important;gap:6px!important;padding:2px 0!important}.hb .hb-home svg{width:19px!important;height:19px!important}}@media(min-width:960px) and (max-width:1200px){header .contact{flex-wrap:nowrap!important;column-gap:9px!important}}@media(max-width:800px){.hb{flex:1 0 100%!important;width:100%!important;justify-content:space-between!important}.hb .hb-logo{height:42px!important}}
.hfab{position:fixed;z-index:60;bottom:16px;inset-inline-start:16px;width:48px;height:48px;border-radius:50%;background:#F9F8F6;border:1px solid #B98939;color:#0C1A33;display:grid;place-items:center;box-shadow:0 4px 14px rgba(12,26,51,.18)}.hfab[hidden]{display:none}.hfab:hover,.hfab:focus-visible{color:#1D4A9E;border-color:#1D4A9E}.hfab svg{width:23px;height:23px}@media print{.hfab{display:none}}
.mkd{direction:rtl;text-align:right;display:flex;flex-wrap:wrap;gap:18px 40px;margin:18px 0 22px;padding:16px 20px;background:#F9F8F6;border:1px solid #DCD8CD;border-radius:12px;color:#1E1D1B;font-size:14px;line-height:1.5}.mkd>div{flex:1 1 280px;min-width:0}.mkd h4{margin:0 0 6px;font-size:14px;font-weight:600;color:#1E1D1B}.mkd p{margin:0;color:#4E4C47}.mkd .fx{display:flex;flex-wrap:wrap;gap:10px 26px}.mkd .fx div{flex:1 1 110px}.mkd .fx b{display:block;font-size:20px;font-weight:300;line-height:1.3;white-space:nowrap}.mkd .fx span{color:#4E4C47;font-size:13px}.mkd .fx b span{font-size:inherit;color:inherit}.mkd .br{display:flex;gap:2px;height:8px;border-radius:4px;overflow:hidden;margin:4px 0 8px}.mkd .br i{display:block;min-width:3px}.mkd .lg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:#4E4C47}.mkd .lg span{display:inline-flex;align-items:center;white-space:nowrap}.mkd .lg i{width:8px;height:8px;border-radius:50%;margin-inline-end:5px}.mkd .sh{font-size:13px;margin-top:4px}</style>'''
HOME = '<a class="hfab" href="index.html" aria-label="דף הבית" title="דף הבית" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h5v-6h4v6h5V9.5"/></svg></a>'
JS = '''<script>(function(){var t=document.getElementById('mkd-t');if(t){var f=t.content,put=function(p,a,m){if(p&&a)a.insertAdjacentElement(m,p)},c=f.getElementById('mkd-cre');
if(c){var z=document.querySelector('section.cre .lead');put(c,z,'afterend')}
var p=f.firstElementChild,L=[].filter.call(document.querySelectorAll('.lead'),function(e){return e.tagName==='DIV'})[0];if(L)put(p,L,c?'beforeend':'afterend');else put(p,document.querySelector('header'),'afterend')}
/* the home button shows only when the link in the page head is out of sight, and stands above a bar fixed to the bottom */
var h=document.querySelector('.hb-home'),b=document.querySelector('.hfab');if(!h||!b||!('IntersectionObserver' in window))return;
var lift=function(){b.style.bottom='16px';if(b.hidden)return;var r=b.getBoundingClientRect(),m=16;b.style.pointerEvents='none';[[r.left+4,r.bottom-4],[r.left+24,r.top+24],[r.right-4,r.top+4]].forEach(function(q){var e=document.elementFromPoint(q[0],q[1]);while(e&&e!==document.body){if(getComputedStyle(e).position==='fixed'){m=Math.max(m,innerHeight-e.getBoundingClientRect().top+10);break}e=e.parentElement}});b.style.pointerEvents='';b.style.bottom=Math.min(m,innerHeight*.4)+'px'};
new IntersectionObserver(function(es){b.hidden=es[es.length-1].isIntersecting;lift()}).observe(h);var k=0;addEventListener('scroll',function(){clearTimeout(k);k=setTimeout(lift,160)},{passive:true});addEventListener('resize',lift)})()</script>'''


def value(v):
    m = re.match(r'^(פי )?([^א-ת]+?)(\s+.*)?$', v.replace('\u200e', ''))
    return f'<span class="n">{m[1] or ""}<bdi dir="ltr">{E(m[2].strip())}</bdi>{E(m[3] or "")}</span>' if m else E(v)


def home_tiles():
    text = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()
    out = {}
    for href, body in re.findall(r'<a class="tile[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', rd('gen/home/source.html'), re.S):
        ks = [(text(v), text(l)) for v, l in re.findall(r'<div class="k[^"]*"><b[^>]*>(.*?)</b><span>(.*?)</span></div>', body, re.S)]
        p = re.search(r'<p class="t-p">(.*?)</p>', body, re.S)
        out[href] = {'p': text(p.group(1)) if p else '', 'k': ks}
    return out


def panel(key, t, d):
    ks = [t['k'][i] for i in KEEP.get(key, []) if i < len(t['k'])]
    o = f'<div><h4>מה יש בדף</h4><p>{E(t["p"])}</p></div>'
    if ks: o += '<div><h4>עוד מספרים</h4><div class="fx">' + ''.join(f'<div><b>{value(v)}</b><span>{E(l)}</span></div>' for v, l in ks) + '</div></div>'
    if d:
        cs = [(k, d['cnt'][k]) for k in COL if d['cnt'].get(k)]
        assert sum(n for _, n in cs) == d['n'], key
        sh = 'כולם ייחודיים לדשבורד הזה' if not d['shared'] else f'{d["shared"]} מהם משותפים לדשבורדים אחרים' if d['shared'] > 1 else 'אחד מהם משותף לדשבורד אחר'
        o += (f'<div><h4>{d["n"]} מקורות</h4><div class="br" role="img" aria-label="חלוקת המקורות לפי סוג">' + ''.join(f'<i style="flex:{n};background:{COL[k][1]}"></i>' for k, n in cs)
              + '</div><div class="lg">' + ''.join(f'<span><i style="background:{COL[k][1]}"></i>{COL[k][0]} {n}</span>' for k, n in cs) + f'</div><p class="sh">{sh}</p></div>')
    return f'<div class="mkd" id="mkd-{key}">{o}</div>'


def main():
    T = home_tiles(); cen = {d['file']: d for d in json.load(open(os.path.join(ROOT, 'gen', 'sources.json'), encoding='utf8'))['dash']}
    pages = sorted(cen) + ['plans-map.html']; n = 0
    for f in pages:
        s0 = s = rd(f); key = f[:-5]
        s = re.sub(r'<!--amr-head-->.*?<!--/amr-head-->', '', s, flags=re.S)
        s = re.sub(r'<nav class="sector sbd".*?</nav>\n?', '', s, flags=re.S)
        s = re.sub(r'<script>\s*/\* one button folds every field.*?</script>', '', s, flags=re.S)
        t = T.get(f) or next((v for h, v in T.items() if h.split('?')[0] == f and 'tab=' not in h), None)
        ps = panel(key, t, cen.get(f)) if t else ''
        if key == 'realestate': ps += panel('cre', next(v for h, v in T.items() if 'tab=cre' in h), None)
        block = '<!--amr-head-->' + STYLE + (f'<template id="mkd-t">{ps}</template>' if ps else '') + HOME + JS + '<!--/amr-head-->'
        i = s.rfind('</body>'); assert i > 0, f
        s = s[:i] + block + s[i:]
        if s != s0: open(os.path.join(ROOT, f), 'w', encoding='utf8').write(s); n += 1
    print(f'market head on {len(pages)} pages, {n} changed, {sum(1 for f in pages if "mkd-t" in rd(f))} with details')


if __name__ == '__main__': main()
