"""Single source of truth for the site's headline counts.

Dashboards are counted from the index directory itself: every <a class="tile">
whose href is a plain dashboard file (no ?query, not a .companion tile).
Sources and publishers come from the census data block injected into index.html
(const D={...} written by sources_census.py) - exactly what the index shows.

Writes the same numbers into:
  index.html  - directory filter chips (all + per group) and the #dir-count line
  enter.html  - the three big numbers, the "N שווקים" line and the seven group cards

Run after sources_census.py on every release:  python3 gen/sync_counts.py [repo_root]
scripts/numbers_gate.py then proves every page agrees.
"""
import json, os, re, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
P = lambda f: os.path.join(ROOT, f)


def census(ix):
    m = re.search(r'const D=(\{"asOf".*?\});', ix)
    assert m, 'census block missing in index.html'
    return json.loads(m.group(1))


def counts():
    ix = open(P('index.html'), encoding='utf8').read()
    tiles = re.findall(r'<a class="(tile[^"]*)" href="([^"]+)" data-g="([a-z]+)"', ix)
    dash = [(h, g) for c, h, g in tiles if 'companion' not in c and re.fullmatch(r'[a-z0-9-]+\.html', h)]
    files = [h for h, _ in dash]
    assert len(files) == len(set(files)), 'a dashboard appears twice in the directory'
    groups = {}
    for _, g in dash:
        groups[g] = groups.get(g, 0) + 1
    names = dict(re.findall(r'<button type="button" class="fc" data-g="([a-z]+)" aria-pressed="[a-z]+">([^<]+?) <span class="n">', ix))
    src = census(ix)
    return ix, dict(n=len(files), groups=groups, names=names, unique=src['unique'], publishers=src['publishers'])


def main():
    ix, c = counts()
    n = c['n']
    # index: filter chips + directory line
    ix = re.sub(r'(<button type="button" class="fc all" data-g="" aria-pressed="[a-z]+">הכול <span class="n">)\d+', lambda m: m.group(1) + str(n), ix, count=1)
    for g, k in c['groups'].items():
        ix = re.sub(r'(<button type="button" class="fc" data-g="' + g + r'" aria-pressed="[a-z]+">[^<]+ <span class="n">)\d+', lambda m: m.group(1) + str(k), ix, count=1)
    ix = re.sub(r'(<span id="dir-count">)\d+ דשבורדים', lambda m: m.group(1) + f'{n} דשבורדים', ix)
    open(P('index.html'), 'w', encoding='utf8').write(ix)

    en = open(P('enter.html'), encoding='utf8').read()
    en = re.sub(r'(href="index\.html#h-dir"[^>]*><b data-to=")\d+(">)\d+', lambda m: f'{m.group(1)}{n}{m.group(2)}{n}', en)
    en = re.sub(r'(class="nl f" href="index\.html#sources"[^>]*><b data-to=")\d+(">)\d+', lambda m: f'{m.group(1)}{c["unique"]}{m.group(2)}{c["unique"]}', en)
    en = re.sub(r'(<a class="nl" href="index\.html#sources"[^>]*><b data-to=")\d+(">)\d+', lambda m: f'{m.group(1)}{c["publishers"]}{m.group(2)}{c["publishers"]}', en)
    en = re.sub(r'<b>\d+ שווקים, תמונה אחת\.</b>', f'<b>{n} שווקים, תמונה אחת.</b>', en)
    # group tiles of the approved entry design (09.12.2026): width (flex) and number follow the directory, markup is kept
    for g, k in c['groups'].items():
        en, hit = re.subn(r'(<a class="c nl fly" data-g="' + g + r'"[^>]*?flex:)\d+( 1 0[^>]*>(?:(?!</a>).)*?<b[^>]*>)\d+(</b>)',
                          lambda m: f'{m.group(1)}{k}{m.group(2)}{k}{m.group(3)}', en, count=1, flags=re.S)
        assert hit == 1, f'entry tile for group {g} not found'
    open(P('enter.html'), 'w', encoding='utf8').write(en)
    assert sum(c['groups'].values()) == n
    print('SYNC dashboards', n, c['groups'], 'unique', c['unique'], 'publishers', c['publishers'])


if __name__ == '__main__':
    main()
