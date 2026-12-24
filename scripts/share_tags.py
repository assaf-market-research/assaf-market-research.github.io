#!/usr/bin/env python3
"""Link previews (WhatsApp, LinkedIn, Facebook): every page names its title, text and picture itself, so the preview never
depends on which icon an app picks (22.12.2026). Idempotent: the block between the markers is rewritten on every release.
The picture is share-logo.png, written by brand_icons.py. Raise V whenever the logo changes: the apps keep a picture per address.
python3 scripts/share_tags.py [SITE_DIR]"""
import glob, html, os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
IMG = 'https://assaf-market-research.github.io/share-logo.png?v='; V = '2026-12-23'
# The apps keep a preview per address, and a preview kept before today shows a small or dark logo (/car/, /nadlan/). So on the public
# site every address that can be copied carries s=S. Raise S together with V whenever the preview changes: every copy is then fresh.
# The visit counter gets the address as it was before (no s, and the entry page under its old name), so its history stays one series.
S = 3
JS = ("<script>(function(){if(!/github\\.io$|^localhost$/.test(location.hostname))return;"
      "window.goatcounter={path:function(p){return p.replace(/%3Fs%3D\\d+|%26s%3D\\d+/g,'').replace(/([?&])s=\\d+(&|$)/,function(m,a,b){return b?a:''}).replace(/([?&])to=([a-z0-9-]+)/i,'$1next=$2.html')}};"
      "try{var u=new URL(location.href);if(u.searchParams.get('s')!=='SV'){u.searchParams.set('s','SV');history.replaceState(history.state,'',u)}}catch(e){}})()</script>").replace('SV', str(S))
desc = lambda s: (re.search(r'<meta name="description" content="([^"]*)"', s) or [None, None])[1]


def main():
    base = desc(open(os.path.join(ROOT, 'gen', 'enter_source.html'), encoding='utf8').read()); n = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '*.html')) + [p for d in ('car', 'nadlan', 'police') for p in glob.glob(os.path.join(ROOT, d, '*.html'))]):
        if os.path.basename(f).startswith('_'): continue
        s = open(f, encoding='utf8').read(); t = re.sub(r'<!--share-->.*?<!--/share-->', '', s, flags=re.S); m = re.search(r'<title>(.*?)</title>', t, re.S)
        assert m, f + ': no title'
        q = lambda x: html.escape(html.unescape(x.strip()), quote=True)
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')      # og:url: LinkedIn asks for it; it carries s, so no app falls back to an old preview
        rel = rel[:-len('index.html')] if rel.endswith('index.html') else rel
        b = ('<!--share--><meta property="og:type" content="website"><meta property="og:locale" content="he_IL">'
             f'<meta property="og:title" content="{q(m[1])}"><meta property="og:description" content="{q(desc(t) or base)}">'
             f'<meta property="og:url" content="https://assaf-market-research.github.io/{rel}?s={S}">'
             f'<meta property="og:image" content="{IMG}{V}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="627">'
             '<meta property="og:image:alt" content="Assaf Market Research"><meta name="twitter:card" content="summary_large_image">' + JS + '<!--/share-->')
        t = t[:m.end()] + b + t[m.end():]; n += 1
        if t != s: open(f, 'w', encoding='utf8').write(t)
    print(f'share tags on {n} pages')


if __name__ == '__main__': main()
