#!/usr/bin/env python3
"""Release stamps for Assaf Market Research, run by scripts/release.sh before the gates.

    python3 scripts/stamp_release.py [--date dd.mm.yyyy] [--pages realestate.html:17.12.2026,cars.html:16.12.2026]

What it writes (only these, nothing else):
  index.html   version in the masthead (taken from sw.js VERSION), "עודכן <date>" in the footer,
               "עדכון הבא" = the next 18th (the monthly cycle) after <date>.
  README.md    "גרסה נוכחית: <version>".
  --pages      for each page given, the "נכון ל-<dd.mm.yyyy>" inside <span class="pill"> and <span class="fmeta">
               (the page's as-of line). Give a page only when its data was refreshed; the date is the refresh date.
Lesson L16 (17.12.2026): these stamps were hand-written, nothing updated them, and the home page showed
"עודכן 07.12.2026" and "עדכון הבא 16.12.2026" after several releases. scripts/gate_stamps.py checks them.
"""
import argparse, datetime as dt, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf8').read()
def wr(f, s): open(os.path.join(ROOT, f), 'w', encoding='utf8').write(s)
D = r'\d{2}\.\d{2}\.\d{4}'

def next_cycle(d):
    """The monthly cycle runs on the 18th (moved from the 17th on 22.12.2026): the next one strictly after d."""
    if d.day < 18: return d.replace(day=18)
    y, m = (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)
    return dt.date(y, m, 18)

def version():
    m = re.search(r"const VERSION = 'amr-([0-9.]+[a-z]?)'", rd('sw.js'))
    if not m: sys.exit('stamp: VERSION not found in sw.js')
    return m.group(1)

def sub1(s, rx, rep, what):
    s2, n = re.subn(rx, rep, s)
    if n != 1: sys.exit(f'stamp: expected one {what}, found {n}')
    return s2

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', default=dt.date.today().strftime('%d.%m.%Y'))
    ap.add_argument('--pages', default='')
    a = ap.parse_args()
    d = dt.datetime.strptime(a.date, '%d.%m.%Y').date()
    v = version(); nxt = next_cycle(d).strftime('%d.%m.%Y')
    ix = rd('gen/home/source.html')
    ix = sub1(ix, r'(<!--amr-version )[^ ]+(-->)', r'\g<1>' + v + r'\g<2>', 'version marker')
    ix = sub1(ix, r'(<span>עדכון הבא <b>)' + D + r'(</b></span>)', r'\g<1>' + nxt + r'\g<2>', '"עדכון הבא"')
    ix = sub1(ix, r'(© \d{4} Assaf Shachar · עודכן )' + D, r'\g<1>' + a.date, 'footer "עודכן"')
    wr('gen/home/source.html', ix)
    rm = rd('README.md')
    rm = sub1(rm, r'(גרסה נוכחית: )[0-9.]+[a-z]?', r'\g<1>' + v, 'README version')
    wr('README.md', rm)
    print(f'stamp: index version {v}, עודכן {a.date}, עדכון הבא {nxt}; README {v}')
    for item in filter(None, a.pages.split(',')):
        f, _, pd = item.partition(':'); pd = pd or a.date
        dt.datetime.strptime(pd, '%d.%m.%Y')
        s = rd(f)
        s, n = re.subn(r'(<span class="(?:pill|fmeta)">[^<]*?נכון ל-)' + D, r'\g<1>' + pd, s)
        if n == 0: sys.exit(f'stamp: no as-of line in {f}')
        wr(f, s); print(f'stamp: {f} נכון ל-{pd} ({n})')

if __name__ == '__main__':
    main()
