"""Conclusions digest for connected.html ("מסקנות ופערים" tab).

Renders every dashboard linked from index.html in headless Chromium, opens its
conclusions section (#x-concl), reads each conclusion (headline, facts,
interpretation, risk) and the dashboard's headline, groups the dashboards
exactly as the index groups them, and injects the result into connected.html
between <!--CONCL-DIGEST:START--> and <!--CONCL-DIGEST:END-->.

Run on every release, after the dashboards are built:
    python3 gen/conclusions_digest.py [repo_root]

Gate: exits non-zero if any dashboard has no conclusions, or a conclusion has
no interpretation.
"""
import asyncio, html, json, os, re, sys
from datetime import date
from playwright.async_api import async_playwright

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
E = lambda s: html.escape(str(s), quote=True)
JS = r'''async()=>{const sec=document.querySelector('#x-concl');if(!sec)return null;
 const pn=sec.closest('[role=tabpanel]');
 if(pn&&pn.hidden){const t=document.querySelector('[aria-controls="'+pn.id+'"]');if(t)t.click();await new Promise(r=>setTimeout(r,900))}
 const lh=pn?pn.querySelector('.lead h2'):null;
 return {lead:sec.dataset.lead||(lh?lh.textContent.trim():''),
  con:[...sec.querySelectorAll('.concl')].map(c=>{const g=c.querySelectorAll('.cg > div');
   const txt=i=>g[i]&&g[i].querySelector('p')?g[i].querySelector('p').textContent.trim():'';
   return {h:c.querySelector('h4').textContent.trim(),f:g[0]?[...g[0].querySelectorAll('li')].map(l=>l.textContent.trim()):[],i:txt(1),r:txt(2)}})}}'''


def index_groups(ix):
    groups = []
    for gid, label, body in re.findall(r'<section class="grp" id="g-(\w+)".*?<h2 class="gh"[^>]*>(.*?)<span class="gn.*?<div class="tiles"[^>]*>(.*?)</div></section>', ix, re.S):
        tiles = []
        for href, acc, inner in re.findall(r'<a class="tile" href="([^"#?]+\.html)"[^>]*style="--acc:(#[0-9a-fA-F]{6})">(.*?)</a>', body, re.S):
            if any(t['file'] == href for g in groups for t in g['tiles']) or any(t['file'] == href for t in tiles):
                continue
            h3 = html.unescape(re.sub('<[^>]+>', '', re.search(r'<h3>(.*?)</h3>', inner, re.S).group(1))).strip()
            tiles.append({'file': href, 'name': h3, 'color': acc})
        groups.append({'id': gid, 'label': html.unescape(label).strip(), 'tiles': tiles})
    assert groups, 'no groups found in index.html'
    return groups


async def harvest(files):
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1400, 'height': 900})
        await pg.add_init_script("sessionStorage.setItem('amr-terms','v2');window.name='amr-terms-v2'")
        for f in files:
            await pg.goto('file://' + os.path.join(ROOT, f), wait_until='load')
            await pg.wait_for_timeout(1000)
            out[f] = await pg.evaluate(JS)
        await b.close()
    return out


CSS = '''<style>
.cd-ctl{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 14px}
.cd-ctl button{min-height:32px;padding:3px 12px;border:1px solid var(--bd-control,#5E5B55);border-radius:999px;background:none;color:var(--ink2);font:inherit;font-size:13px;cursor:pointer}
.cd-ctl button[aria-pressed="true"]{background:var(--br-tint,rgba(17,17,17,.18));border-color:var(--br);color:var(--ink)}
.cd-g{margin:18px 0 6px}.cd-g[hidden]{display:none}
.cd-gh{display:flex;align-items:center;gap:10px;margin:0 0 10px;font-size:15px;font-weight:600;color:var(--ink2)}
.cd-gh::after{content:"";flex:1;height:1px;background:var(--bd)}
.cd-gh span{font-size:12px;font-weight:500;color:var(--mut);border:1px solid var(--bd);border-radius:999px;padding:0 8px}
.cd-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:12px}
.cd-card{background:var(--card3);border:1px solid var(--bd);border-radius:12px;padding:14px 16px}
.cd-hd{display:flex;align-items:center;gap:8px;margin:0 0 6px}
.cd-hd i{flex:none;width:10px;height:10px;border-radius:3px}
.cd-hd a{font-weight:600;font-size:15.5px;color:var(--ink);text-decoration:none}
.cd-hd a:hover,.cd-hd a:focus-visible{color:var(--br2)}
.cd-hd span{margin-inline-start:auto;font-size:12px;color:var(--mut)}
.cd-lead{margin:0 0 10px;font-size:14px;line-height:1.5;color:var(--br2);font-weight:500}
.cd-card details{border-top:1px solid var(--bd);padding:6px 0}
.cd-card summary{cursor:pointer;list-style:none;font-size:13.5px;line-height:1.55;color:var(--ink2)}
.cd-card summary::-webkit-details-marker{display:none}
.cd-card summary b{color:var(--ink);font-weight:600}
.cd-card summary::before{content:"";display:inline-block;width:7px;height:7px;margin-inline-end:8px;border-inline-start:2px solid var(--mut);border-bottom:2px solid var(--mut);transform:rotate(-45deg) translateY(-2px);transition:transform .15s}
.cd-card details[open] summary::before{transform:rotate(-135deg) translateY(0)}
.cd-more{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:10px;margin:8px 0 4px;font-size:12.5px;color:var(--ink2)}
.cd-more b{display:block;font-size:11.5px;color:var(--br2);margin-bottom:2px}
.cd-more ul{margin:0;padding-inline-start:16px}.cd-more p{margin:0}
</style>'''


def render(groups, data):
    total = sum(len(t) for g in groups for t in [g['tiles']])
    ncon = sum(len(data[t['file']]['con']) for g in groups for t in g['tiles'])
    chips = '<button type="button" data-g="" aria-pressed="true">הכול</button>' + ''.join(
        f'<button type="button" data-g="{g["id"]}" aria-pressed="false">{E(g["label"])} {len(g["tiles"])}</button>' for g in groups)
    body = ''
    for g in groups:
        cards = ''
        for t in g['tiles']:
            d = data[t['file']]
            items = ''.join(
                f'<details><summary><b>{E(c["h"])}.</b> {E(c["i"])}</summary><div class="cd-more">'
                f'<div><b>עובדות</b><ul>{"".join(f"<li>{E(x)}</li>" for x in c["f"])}</ul></div>'
                f'<div><b>סיכון</b><p>{E(c["r"])}</p></div></div></details>' for c in d['con'])
            cards += (f'<article class="cd-card"><div class="cd-hd"><i style="background:{t["color"]}"></i>'
                      f'<a href="{t["file"]}">{E(t["name"])}</a><span>{len(d["con"])} מסקנות</span></div>'
                      f'<p class="cd-lead">{E(d["lead"])}</p>{items}</article>')
        body += (f'<div class="cd-g" data-g="{g["id"]}"><h4 class="cd-gh">{E(g["label"])} <span>{len(g["tiles"])}</span></h4>'
                 f'<div class="cd-grid">{cards}</div></div>')
    script = '''<script>/* conclusions digest filter: plain click multi-select */
(()=>{const B=[...document.querySelectorAll('#cd-ctl button')],G=[...document.querySelectorAll('.cd-g')],sel=new Set();
const run=()=>{G.forEach(g=>g.hidden=sel.size>0&&!sel.has(g.dataset.g));B.forEach(b=>b.setAttribute('aria-pressed',b.dataset.g?sel.has(b.dataset.g):!sel.size))};
B.forEach(b=>b.addEventListener('click',()=>{const g=b.dataset.g;if(!g)sel.clear();else if(sel.has(g))sel.delete(g);else sel.add(g);if(sel.size===B.length-1)sel.clear();run()}));})();</script>'''
    return (CSS + f'<section id="c-dash"><h3>מסקנה מכל דשבורד, לפי תחום</h3>'
            f'<p class="sub">{total} הדשבורדים, מקובצים כמו בדף הכניסה, ו-{ncon} מסקנות. לכל דשבורד מוצגת הכותרת שמסכמת אותו, ולכל מסקנה מוצגת הפרשנות. לחיצה על מסקנה פותחת את העובדות והסיכון. '
            f'המסקנות נאספות אוטומטית מלשונית המסקנות של כל דשבורד, נכון ל-{date.today().strftime("%d.%m.%Y")}.</p>'
            f'<div class="cd-ctl" id="cd-ctl" role="group" aria-label="סינון לפי תחום">{chips}</div>{body}</section>' + script), total, ncon


def main():
    ix = open(os.path.join(ROOT, 'gen', 'home', 'source.html'), encoding='utf8').read()
    groups = index_groups(ix)
    files = [t['file'] for g in groups for t in g['tiles']]
    data = asyncio.run(harvest(files))
    errors = []
    for f in files:
        d = data[f]
        if not d or not d['con']:
            errors.append(f'no conclusions in {f}')
            continue
        for c in d['con']:
            if not c['i']:
                errors.append(f'conclusion without interpretation in {f}: {c["h"]}')
        if not d['lead']:
            errors.append(f'no headline in {f}')
    for f in files:
        print(f'{len((data[f] or {}).get("con", [])):3} {f}')
    if errors:
        print('\n'.join('GATE: ' + e for e in errors))
        sys.exit(1)
    block, total, ncon = render(groups, data)
    cp = os.path.join(ROOT, 'connected.html')
    c = open(cp, encoding='utf8').read()
    assert '<!--CONCL-DIGEST:START-->' in c, 'digest marker missing in connected.html'
    c = re.sub(r'<!--CONCL-DIGEST:START-->.*?<!--CONCL-DIGEST:END-->', lambda m: '<!--CONCL-DIGEST:START-->' + block + '<!--CONCL-DIGEST:END-->', c, flags=re.S)
    open(cp, 'w', encoding='utf8').write(c)
    json.dump({'groups': groups, 'data': data}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conclusions.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('OK', total, 'dashboards', ncon, 'conclusions')


if __name__ == '__main__':
    main()
