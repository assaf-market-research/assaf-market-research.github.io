#!/usr/bin/env python3
"""Link previews (WhatsApp, LinkedIn, Facebook): every page names its title, text and picture itself, so the preview never
depends on which icon an app picks (22.12.2026). Idempotent: the block between the markers is rewritten on every release.
The picture is share-logo.png, written by brand_icons.py. Raise V whenever the logo changes: the apps keep a picture per address.
python3 scripts/share_tags.py [SITE_DIR]"""
import glob, html, os, re, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
IMG = 'https://assaf-market-research.github.io/share-logo.png?v='; V = '2026-12-22'
desc = lambda s: (re.search(r'<meta name="description" content="([^"]*)"', s) or [None, None])[1]


def main():
    base = desc(open(os.path.join(ROOT, 'enter.html'), encoding='utf8').read()); n = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '*.html')) + [p for d in ('car', 'nadlan', 'police') for p in glob.glob(os.path.join(ROOT, d, '*.html'))]):
        if os.path.basename(f).startswith('_'): continue
        s = open(f, encoding='utf8').read(); t = re.sub(r'<!--share-->.*?<!--/share-->', '', s, flags=re.S); m = re.search(r'<title>(.*?)</title>', t, re.S)
        assert m, f + ': no title'
        q = lambda x: html.escape(html.unescape(x.strip()), quote=True)
        b = ('<!--share--><meta property="og:type" content="website"><meta property="og:locale" content="he_IL">'
             f'<meta property="og:title" content="{q(m[1])}"><meta property="og:description" content="{q(desc(t) or base)}">'
             f'<meta property="og:image" content="{IMG}{V}"><meta property="og:image:width" content="600"><meta property="og:image:height" content="600">'
             '<meta property="og:image:alt" content="Assaf Market Research"><meta name="twitter:card" content="summary"><!--/share-->')
        t = t[:m.end()] + b + t[m.end():]; n += 1
        if t != s: open(f, 'w', encoding='utf8').write(t)
    print(f'share tags on {n} pages')


if __name__ == '__main__': main()
