#!/usr/bin/env python3
"""One-file previews for approval. python3 build_preview.py SITE_DIR OUT_DIR page=name ...   Every data file the page loads is put inside the file.
Stops if the page still asks for a file that is not inside. The file keeps the page's own name: the links between markets are looked up by it. Always run gate_controls.py on the result before sending it."""
import base64, os, re, sys
S, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def b64(f): return 'data:image/png;base64,' + base64.b64encode(open(f'{S}/{f}', 'rb').read()).decode()
for a in sys.argv[3:]:
    f, o = a.split('='); t = open(f'{S}/{f}.html', encoding='utf8').read()
    G = next((g for g in ("location.replace('index.html?to=", "location.replace('enter.html") if g in t), None)
    if G and f != 'index':
        i = t.index(G); x = t.rfind('<script', 0, i); e = t.index('</script>', i) + 9; t = t[:x] + t[e:]
    t = re.sub(r'<noscript><meta http-equiv=.*?</noscript>', '', t, flags=re.S); t = re.sub(r'<script data-goatcounter.*?</script>', '', t, flags=re.S)
    t = re.sub(r'<link rel="(?:manifest|icon|apple-touch-icon)"[^>]*>', '', t)
    t = re.sub(r'(?<![\w/.-])((?:logo|icon)[\w-]*\.png)(\?v=[\w.-]+)?', lambda m: b64(m.group(1)) if os.path.exists(f'{S}/{m.group(1)}') else m.group(0), t)
    # a link in a preview never opens the live site or the installed app: it used to land on the old version there (24.12.2026)
    t = re.sub(r'href="(?:https://assaf-market-research\.github\.io/)?((?:index|[a-z-]+)\.html[^"]*)"', r'href="#" data-pv="\1"', t)
    NOTE = "<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('data-pv')||a.getAttribute('href')||'';if(!a.hasAttribute('data-pv')&&!/^(https:\\/\\/assaf-market-research\\.github\\.io|[a-z-]+\\.html)/.test(h))return;e.preventDefault();e.stopImmediatePropagation();var n=document.getElementById('pv-n')||document.body.appendChild(document.createElement('div'));n.id='pv-n';n.textContent='תצוגה מקדימה של דף אחד. הקישורים בין הדפים פעילים בתצוגת האתר המלא.';n.style.cssText='position:fixed;z-index:99999;top:12px;left:50%;transform:translateX(-50%);background:#14224F;color:#fff;padding:10px 18px;border-radius:6px;font:15px Arial;direction:rtl';clearTimeout(n.t);n.t=setTimeout(function(){n.remove()},3500)},true)</script>"
    t = t.replace('</head>', NOTE + '</head>', 1)
    t = re.sub(r'url\((["\']?)(fonts/[\w.-]+\.woff2)\1\)', lambda m: 'url(data:font/woff2;base64,' + base64.b64encode(open(f'{S}/{m.group(2)}', 'rb').read()).decode() + ')', t)
    data = ''
    def emb(m):
        global data
        n = m.group(1); k = 'pv-' + re.sub(r'\W', '-', n); data += f'<script type="application/json" id="{k}">' + open(f'{S}/{n}', encoding='utf8').read().replace('</', '<\\/') + '</script>'
        return "Promise.resolve({ok:true,status:200,json:function(){return Promise.resolve(JSON.parse(document.getElementById('%s').textContent))}})" % k
    t = re.sub(r"fetch\(['\"]([\w./-]+\.json)['\"](?:,\{[^}]*\})?\)", emb, t)
    left = [x for x in re.findall(r"fetch\(\s*['\"]([^'\"]+)", t) if not x.startswith(('http', 'data:'))] + [x for x in re.findall(r'<script[^>]+src="([^"]+)"', t) if not x.startswith('http')]
    left += re.findall(r'url\(["\']?((?!data:|#|https?:|%23)[\w./-]+\.\w+)', t)
    if left: sys.exit(f'{f}: still asks for {left}')
    j = t.index('>', t.index('<body')) + 1; t = t[:j] + data + t[j:]
    open(f'{OUT}/{o}.html', 'w', encoding='utf8').write(t); print(f, len(t))
