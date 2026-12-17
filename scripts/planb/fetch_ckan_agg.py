"""(The portal answers 404 to a SQL query that has no LIMIT, so every query gets ORDER BY 1 LIMIT 32000.)
Plan B phase 3: build aggregate monthly/annual series from the data.gov.il resources the site uses,
with grouped sums done by the portal (datastore_search_sql). Output: one JSON {series_id: {meta, points}}.
Usage: python3 scripts/planb/fetch_ckan_agg.py OUT.json"""
import json, sys, urllib.request, urllib.parse, time, collections, subprocess
API = 'https://data.gov.il/api/3/action/datastore_search_sql?sql='
def q(sql):
    for i in range(3):
        try:
            r = subprocess.run(['curl', '-sfG', '--max-time', '300', 'https://data.gov.il/api/3/action/datastore_search_sql', '--data-urlencode', 'sql=' + sql + ' ORDER BY 1 LIMIT 32000'], capture_output=True, text=True, check=True)
            return json.loads(r.stdout)['result']['records']
        except Exception as e: err = e; time.sleep(5)
    print('FAILED', sql[:160], err, file=sys.stderr); return []
def per(v):
    s = str(int(v)); return f'{s[:4]}-{s[4:6]}' if len(s) == 6 else s
OUT = {}
def put(sid, meta, recs, pk, vk):
    d = {per(r[pk]): float(r[vk]) for r in recs if r.get(vk) is not None and r.get(pk) is not None}
    if len(d) >= 4: OUT[sid] = {'meta': meta, 'points': sorted(d.items())}
FUNDS = {'gemel': 'a30dcbea-a1d2-482c-ae29-8f781f5025fb', 'pensia': '6d47d6b5-cb08-488b-b333-f1e717b1e1bd', 'bituah': 'c6c62cc7-fe02-4b18-8f3e-813abfbb4647'}
for name, rid in FUNDS.items():
    flds = ['TOTAL_ASSETS'] + ([] if name == 'bituah' else ['DEPOSITS', 'WITHDRAWLS', 'NET_MONTHLY_DEPOSITS'])
    groups = [None, 'FUND_CLASSIFICATION'] + (['PARENT_COMPANY_NAME'] if name != 'gemel' else ['MANAGING_CORPORATION'])
    if name == 'pensia': groups.append('MANAGING_CORPORATION')
    for g in groups:
        sel = ', '.join(f'SUM("{f}") "{f}"' for f in flds)
        recs = q(f'SELECT "REPORT_PERIOD"{", " + chr(34) + g + chr(34) if g else ""}, {sel} FROM "{rid}" GROUP BY 1{", 2" if g else ""}')
        bucket = collections.defaultdict(list)
        for r in recs: bucket[r.get(g) if g else 'total'].append(r)
        for gv, rs in bucket.items():
            for f in flds:
                put(f'ckan.{name}.{f.lower()}.{g.lower() if g else "total"}.{gv}', {'src': 'data.gov.il', 'resource': rid, 'dataset': name, 'field': f, 'group': g, 'group_value': gv, 'unit': 'מיליוני ₪'}, rs, 'REPORT_PERIOD', f)
cars = '602ac32d-19c0-4b41-88e0-e3ce8a7e80b7'
put('ckan.newcars.total', {'src': 'data.gov.il', 'resource': cars, 'field': 'car_num'}, q(f'SELECT "sgira_month", SUM("car_num") n FROM "{cars}" GROUP BY 1'), 'sgira_month', 'n')
for g in ('sug_degem', 'tozeret_nm'):
    b = collections.defaultdict(list)
    for r in q(f'SELECT "sgira_month", "{g}", SUM("car_num") n FROM "{cars}" GROUP BY 1, 2'): b[r[g]].append(r)
    for gv, rs in b.items(): put(f'ckan.newcars.{g}.{gv}', {'src': 'data.gov.il', 'resource': cars, 'field': 'car_num', 'group': g, 'group_value': gv}, rs, 'sgira_month', 'n')
# annual new cars as well (sum of months handled by the discover transforms)
la = '8cf35c58-1df5-44c6-82b4-1b171d29299a'
b = collections.defaultdict(list)
for r in q(f'SELECT "קוד", "שנת_נתונים", SUM("ערך") v FROM "{la}" WHERE "תקופה" = \'שנתי\' GROUP BY 1, 2'): b[r['קוד']].append(r)
for k, rs in b.items(): put(f'ckan.la.{k}', {'src': 'data.gov.il', 'resource': la, 'field': 'ערך', 'code': k, 'unit': 'אלפי ₪'}, rs, 'שנת_נתונים', 'v')
json.dump(OUT, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False); print(len(OUT), 'series')
