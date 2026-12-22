#!/usr/bin/env python3
"""Release gate for the dates and version the reader sees (lesson L16, 17.12.2026).

    python3 scripts/gate_stamps.py [--today dd.mm.yyyy]

Fails when:
  - the version in index.html, README.md, the top of CHANGELOG.md and sw.js are not the same;
  - the home page "עודכן" date is earlier than the date in that version (2026.12.17e = 17.12.2026);
  - "עדכון הבא" on the home page is already in the past;
  - any page's as-of line (<span class="pill"> / <span class="fmeta"> "נכון ל-") is in the future or unreadable.
Run after scripts/stamp_release.py.
"""
import argparse, datetime as dt, glob, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf8').read()
P = lambda s: dt.datetime.strptime(s, '%d.%m.%Y').date()
ap = argparse.ArgumentParser(); ap.add_argument('--today', default=dt.date.today().strftime('%d.%m.%Y'))
today = P(ap.parse_args().today)
fails = []
def check(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

sw = re.search(r"const VERSION = 'amr-([0-9.]+[a-z]?)'", rd('sw.js')).group(1)
ix = rd('gen/home/source.html'); home = rd('index.html')
m_ix = re.search(r'<!--amr-version ([^ ]+)-->', ix)  # the version is not shown on the site (20.12.2026); it lives in a comment
m_rm = re.search(r'גרסה נוכחית: ([0-9.]+[a-z]?)', rd('README.md'))
m_cl = re.search(r'^## ([0-9]{4}\.[0-9]{2}\.[0-9]{2}[a-z]?)\s*$', rd('CHANGELOG.md'), re.M)
vers = {'sw.js': sw, 'home source': m_ix and m_ix.group(1), 'index.html': (re.search(r'<!--amr-version ([^ ]+)-->', home) or [0, None])[1], 'README.md': m_rm and m_rm.group(1), 'CHANGELOG.md': m_cl and m_cl.group(1)}
check(len(set(vers.values())) == 1, 'one version everywhere: ' + ', '.join(f'{k} {v}' for k, v in vers.items()))
y, mo, d = sw[:10].split('.')
rel = dt.date(int(y), int(mo), int(d))
m_up = re.search(r'© \d{4} Assaf Shachar · עודכן (\d{2}\.\d{2}\.\d{4})', ix)
check(bool(m_up) and P(m_up.group(1)) >= rel, f'home page "עודכן" {m_up and m_up.group(1)} not before the release date {rel:%d.%m.%Y}')
m_nx = re.search(r'<span>עדכון הבא <b>(\d{2}\.\d{2}\.\d{4})</b></span>', ix)
check(bool(m_nx) and P(m_nx.group(1)) >= today, f'"עדכון הבא" {m_nx and m_nx.group(1)} not in the past (today {today:%d.%m.%Y})')
check(bool(m_nx) and f'עדכון הבא {m_nx.group(1)}' in home, 'the home page shows the same next update date')
bad = []
for f in sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'car', '*.html'))):
    for s in re.findall(r'<span class="(?:pill|fmeta)">[^<]*?נכון ל-(\d{2}\.\d{2}\.\d{4})', open(f, encoding='utf8').read()):
        try:
            if P(s) > today: bad.append(f'{os.path.basename(f)} {s} (future)')
        except ValueError:
            bad.append(f'{os.path.basename(f)} {s} (unreadable)')
check(not bad, 'page as-of lines readable and not in the future' + (': ' + '; '.join(bad) if bad else ''))
print('GATE stamps', 'PASS' if not fails else f'FAIL ({len(fails)})')
sys.exit(1 if fails else 0)
