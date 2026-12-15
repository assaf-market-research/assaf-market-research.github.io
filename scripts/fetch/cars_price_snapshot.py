#!/usr/bin/env python3
"""Monthly snapshot of the importers' new-car price list (data.gov.il dataset mehir_yevuan).
The government dataset keeps one price per model code and model year and overwrites it, so a price
change inside a model year is lost unless we keep our own copy. Each run writes
gen/car_prices/YYYY-MM.json.gz: [[sug_degem, maker code, model code, model year, importer code, price], ...]
The importers tab (cars.html, section 6) compares two snapshots once at least two exist.
Usage: python3 scripts/fetch/cars_price_snapshot.py [YYYY-MM]
"""
import json, gzip, os, sys, urllib.request, urllib.parse, datetime
RID = '39f455bf-6db0-4926-859d-017f34eacbcb'
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
tag = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime('%Y-%m')
out, off = [], 0
while True:
    q = {'resource_id': RID, 'limit': 32000, 'offset': off, 'fields': 'sug_degem,tozeret_cd,degem_cd,shnat_yitzur,semel_yevuan,mehir'}
    r = json.load(urllib.request.urlopen('https://data.gov.il/api/3/action/datastore_search?' + urllib.parse.urlencode(q), timeout=300))['result']
    out += [[x['sug_degem'], x['tozeret_cd'], x['degem_cd'], x['shnat_yitzur'], x['semel_yevuan'], x['mehir']] for x in r['records']]
    off += len(r['records'])
    if off >= r['total'] or not r['records']: break
assert len(out) > 50000, f'too few rows: {len(out)}'
d = os.path.join(root, 'gen', 'car_prices'); os.makedirs(d, exist_ok=True)
fn = os.path.join(d, tag + '.json.gz')
with gzip.open(fn, 'wt', encoding='utf8') as f:
    json.dump({'taken': datetime.date.today().isoformat(), 'source': 'https://data.gov.il/dataset/mehir_yevuan', 'rows': out}, f, separators=(',', ':'))
print(fn, len(out))
