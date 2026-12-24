#!/usr/bin/env python3
"""Every icon of the site and the app, built from the light brand logo (decision of 22.12.2026: the logo always sits on a
light background; the navy tile is retired). Source: logo-horizontal-lg.png, the mark only, shape and colours unchanged.
python3 scripts/brand_icons.py          writes the icon files in the repo root (editions copy them in their builders)
python3 scripts/brand_icons.py --check  fails if an icon has a dark tile"""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAPER = (241, 239, 232)   # #F1EFE8, the site's own background
P = lambda f: os.path.join(ROOT, f)
SIZES = {'icon-512.png': 512, 'icon-256.png': 256, 'icon-192.png': 192, 'apple-touch-icon.png': 180, 'maskable-512.png': 512, 'favicon-32.png': 32, 'share-logo.png': 1200}


def mark():
    im = Image.open(P('logo-horizontal-lg.png')).convert('RGBA')
    a = im.getchannel('A'); cols = [max(a.crop((x, 0, x + 1, im.height)).tobytes()) > 60 for x in range(im.width)]
    x0 = cols.index(True); x1 = cols.index(False, x0)          # the first gap ends the mark, the words follow
    im = im.crop((x0, 0, x1, im.height)); im.putalpha(im.getchannel('A').point(lambda v: 0 if v < 45 else v))
    return im.crop(im.getchannel('A').getbbox())


def fit(m, w):
    """resize with premultiplied alpha, so no fringe appears at the edges"""
    size = (w, round(w * m.height / m.width)); a = m.getchannel('A')
    rgb = Image.composite(m.convert('RGB'), Image.new('RGB', m.size, PAPER), a).resize(size, Image.LANCZOS)
    if w > m.width: rgb = rgb.filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    return rgb


def icon(m, n, share, shape):
    k = 4; tile = Image.new('RGB', (n, n), PAPER); g = fit(m, round(n * share)); tile.paste(g, ((n - g.width) // 2, (n - g.height) // 2))
    if shape == 'square': return tile
    r = round(n * .22 * k); big = Image.new('L', (n * k, n * k), 0); ImageDraw.Draw(big).rounded_rectangle((0, 0, n * k - 1, n * k - 1), r, fill=255)
    if n >= 180:   # a hairline keeps the tile visible on a white desktop
        ring = Image.new('L', (n * k, n * k), 0); ImageDraw.Draw(ring).rounded_rectangle((0, 0, n * k - 1, n * k - 1), r, outline=255, width=max(k, round(n * k / 170)))
        tile.paste((214, 208, 194), (0, 0), ring.resize((n, n), Image.LANCZOS))
    tile = tile.convert('RGBA'); tile.putalpha(big.resize((n, n), Image.LANCZOS)); return tile


def share_card(w=1200, h=627):
    """LinkedIn asks for 1200x627. The full logo stays at its own size, so it is sharp and also survives a square crop."""
    im = Image.open(P('logo-horizontal-lg.png')).convert('RGBA'); im.putalpha(im.getchannel('A').point(lambda v: 0 if v < 45 else v))
    im = im.crop(im.getchannel('A').getbbox()); card = Image.new('RGB', (w, h), PAPER); card.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im); return card


def main():
    if '--check' in sys.argv:
        bad = []
        for f in SIZES:
            for d in ('', 'car/', 'nadlan/'):
                if not os.path.exists(P(d + f)): continue
                i = Image.open(P(d + f)).convert('RGBA'); n = i.width; px = i.getpixel((n // 2, max(1, n // 14)))
                if px[3] < 200 or min(px[:3]) < 200: bad.append(d + f)
        print('dark icon tiles:', bad or 'none'); sys.exit(1 if bad else 0)
    m = mark()
    icon(m, 512, .76, 'round').save(P('icon-512.png')); icon(m, 256, .76, 'round').save(P('icon-256.png')); icon(m, 192, .76, 'round').save(P('icon-192.png'))
    icon(m, 180, .76, 'square').save(P('apple-touch-icon.png'))      # iOS rounds the corners itself; transparent corners turn black there
    icon(m, 512, .60, 'square').save(P('maskable-512.png'))          # Android cuts to a circle: the mark stays inside the safe zone
    share_card().save(P('share-logo.png'))                           # the picture of link previews (scripts/share_tags.py)
    icon(m, 32, .94, 'round').save(P('favicon-32.png'))
    icon(m, 48, .92, 'round').save(P('favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icon(m, 16, 1.0, 'round'), icon(m, 32, .94, 'round')])
    print('icons written')


if __name__ == '__main__': main()
