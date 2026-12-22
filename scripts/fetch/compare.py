#!/usr/bin/env python3
"""Compare a fetch run (gen/fetch_result.json) with what the site shows (gen/api_series.json).

Statuses:  new      the source has a later period than the page
           current  same period
           changed  dataset files changed after the last pull (datasets without a period)
           unknown  the page records no period; the result is reported, not compared
           revised  same period, but the source changed figures the site shows (site_values)
           stopped  the series stopped at the source
           fail     fetch failed (reason given)
An `expect` mismatch is a FAIL of the reproduction check and blocks the run (exit 1).
Usage: python3 scripts/fetch/compare.py [result.json]   → writes gen/fetch_compare.json, prints a table
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, '..', '..', 'gen')


def norm(p, like):
    """Cut a source period to the precision the page uses (2026-12-09 vs 2026-12)."""
    if p is None or like is None:
        return p
    m = re.match(r'^(\d{4})-(\d{2})', str(p))
    if re.match(r'^\d{4}-Q[1-4]$', str(like)) and m:   # monthly source, quarterly page: last COMPLETE quarter
        y, q = int(m.group(1)), int(m.group(2)) // 3
        return f'{y - 1}-Q4' if q == 0 else f'{y}-Q{q}'
    return str(p)[:len(str(like))]


def main():
    res_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(GEN, 'fetch_result.json')
    cfg = {s['id']: s for s in json.load(open(os.path.join(GEN, 'api_series.json'), encoding='utf8'))['series']}
    run = json.load(open(res_path, encoding='utf8'))
    rows, failed_expect = [], 0
    for r in run['results']:
        s = cfg.get(r['id'], {})
        row = {'id': r['id'], 'site_last': s.get('site_last'), 'source_last': r.get('last_period'),
               'pages': s.get('pages', []), 'registry': s.get('registry', [])}
        if not r.get('ok'):
            row['status'], row['why'] = 'fail', r.get('error')
        elif s.get('status') == 'source_stopped':
            row['status'], row['why'] = 'stopped', s.get('note', '')
        elif s.get('kind') == 'ckan_blank':
            row['status'], row['why'] = 'current', 'שורות ממופות: ' + ', '.join(r.get('mapped', []))
        elif s.get('site_pulled'):
            mod = r.get('modified')
            row['source_last'] = mod
            row['status'] = 'changed' if mod and mod > s['site_pulled'] else 'current'
            row['site_last'] = 'נמשך ' + s['site_pulled']
        elif s.get('site_last') is None:
            row['status'] = 'unknown'
        else:
            a, b = norm(r.get('last_period'), s['site_last']), s['site_last']
            row['status'] = 'new' if a and a > b else 'current'
        if s.get('site_values') and r.get('ok'):
            vals = r.get('values') or {}
            dif = [(k, p, v, (vals.get(k) or {}).get(p)) for k, o in s['site_values'].items() for p, v in o.items()]
            dif = [x for x in dif if x[3] is None or abs(x[3] - x[2]) > 1e-9 * max(1, abs(x[2]))]
            row['revised'] = [dict(series=k, period=p, site=v, source=n) for k, p, v, n in dif]
            if dif:
                row['why'] = 'תוקן במקור: ' + '; '.join(f'{k} {p}: {v} → {n}' for k, p, v, n in dif[:3]) + (f' ועוד {len(dif) - 3}' if len(dif) > 3 else '')
                if row['status'] == 'current':
                    row['status'] = 'revised'
        if r.get('top_period') and r['top_period'] != r.get('last_period'):
            row['why'] = ((row.get('why') or '') + f" תקופה {r['top_period']} פורסמה רק בחלק מהסדרות").strip()
        exp = s.get('expect')
        if exp and r.get('ok'):
            if 'value' in exp:
                got, want = r.get('value'), exp['value']
                ok = got is not None and abs(got - want) <= abs(want) * exp.get('tolerance', 0)
                row['expect'] = f"{got} מול {want}: {'עבר' if ok else 'נכשל'}"
            else:
                vals = r.get('values') or {}
                ok = all(vals.get(k, {}).get('value') == v for k, v in exp.items())
                row['expect'] = ', '.join(f"{k} {vals.get(k, {}).get('value')} מול {v}" for k, v in exp.items()) + (': עבר' if ok else ': נכשל')
            failed_expect += 0 if ok else 1
        rows.append(row)
    out = {'ran_at': run.get('ran_at'), 'runtime': run.get('runtime'), 'rows': rows,
           'counts': {k: sum(1 for x in rows if x['status'] == k) for k in ('new', 'current', 'revised', 'changed', 'unknown', 'stopped', 'fail')},
           'expect_failed': failed_expect}
    json.dump(out, open(os.path.join(GEN, 'fetch_compare.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for x in rows:
        print(f"{x['status']:8} {x['id']:26} site={x['site_last']!s:14} source={x['source_last']!s:12} {x.get('expect', '')} {x.get('why', '') or ''}"[:200])
    print('counts', out['counts'], 'expect_failed', failed_expect)
    sys.exit(1 if failed_expect else 0)


if __name__ == '__main__':
    main()
