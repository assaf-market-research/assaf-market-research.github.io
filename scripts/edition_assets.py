"""Brand assets for single-market and category editions (car/, nadlan/ and any later one).

Rule of 21.12.2026 (car icon not updated "in every place"): an edition folder carries the same
icons and logo as the main site, under the same versioned names, so the browser tab, the bookmark
or home-screen icon and the Claude desktop-app icon all show the current brand.
- head_icons(): the icon <link> set and the desktop-icon script, copied from enter.html.
- copy_assets(): every icon and logo file into the edition folder.
- check_folder(): fails when a page names an icon or logo file that is not next to it, when an
  icon link lacks the site's version, or when a page has no icon link or no logo.
"""
import os, re, shutil, hashlib

ASSETS = ['favicon-32.png', 'favicon.ico', 'apple-touch-icon.png', 'icon-192.png', 'icon-256.png',
          'logo-horizontal.png', 'logo-horizontal-lg.png']
ICON_RE = r'((?:favicon|apple-touch-icon|icon|logo)[a-z0-9-]*\.(?:png|ico))(\?v=[^"\')\s]*)?'


def _enter(root):
    return open(os.path.join(root, 'gen', 'enter_source.html'), encoding='utf8').read()


def site_version(root):
    """Icon version for editions: a hash of the icon files, not the site's date stamp. A browser that once
    got a 404 for an icon URL keeps showing no icon for that exact URL (car/, 21.12.2026), so the edition's
    icon URLs must change whenever the files change and differ from any URL that was ever missing."""
    h = hashlib.sha256()
    for a in ASSETS:
        h.update(open(os.path.join(root, a), 'rb').read())
    return 'h' + h.hexdigest()[:10]


def version_icons(html, root):
    v = site_version(root)
    return re.sub(r'((?:favicon(?:-32)?|apple-touch-icon|icon-\d+)\.(?:png|ico))\?v=[^"\'\s)]*', lambda m: m.group(1) + '?v=' + v, html)


def head_icons(root):
    """The icon links and the desktop-icon script exactly as enter.html has them."""
    s = _enter(root)
    links = re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', s)
    assert len(links) >= 3, 'icon links not found in enter.html'
    desk = re.search(r'<script id="amr-desktop-icon">.*?</script>', s, re.S)
    assert desk, 'desktop-icon script not found in enter.html'
    return ''.join(links) + desk.group(0)


def set_head_icons(html, root):
    """Replace any icon links in a page head with the site's current set."""
    html = re.sub(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', '', html)
    html = re.sub(r'<script id="amr-desktop-icon">.*?</script>', '', html, flags=re.S)
    return version_icons(html.replace('</head>', head_icons(root) + '</head>', 1), root)


def copy_assets(root, out):
    for a in ASSETS:
        shutil.copyfile(os.path.join(root, a), os.path.join(out, a))


def check_folder(out, pages, root):
    ver = site_version(root)
    for p in pages:
        s = open(os.path.join(out, p), encoding='utf8').read()
        assert re.search(r'<link rel="icon"[^>]*href="favicon-32\.png\?v=' + re.escape(ver), s), f'{p}: icon link missing or not at version {ver}'
        assert 'id="amr-desktop-icon"' in s, f'{p}: desktop-app icon script missing'
        assert re.search(r'<img class="amr-logo" src="logo-horizontal', s), f'{p}: brand logo missing'
        assert 'assaf-market-research.github.io/favicon' not in s, f'{p}: icon still points at the main site'
        for name, _ in re.findall(r'(?:href|src)="' + ICON_RE, s) + re.findall(r'["\']' + ICON_RE + r'["\']', s):
            assert os.path.exists(os.path.join(out, name)), f'{p}: {name} is named but not in {os.path.basename(out)}/'
    print(f'{os.path.basename(out)}/: icons at version {ver}, desktop icon, logo and every named asset present on {len(pages)} pages')
