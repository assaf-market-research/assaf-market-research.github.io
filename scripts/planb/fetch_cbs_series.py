"""Plan B phase 3: download the CBS series database (apis.cbs.gov.il) by subtopic, 160 periods per series.
The server answers slowly to large requests, so it goes subtopic by subtopic, 40 series a page, and skips what is already on disk
(a run can be resumed). Usage: python3 scripts/planb/fetch_cbs_series.py OUTDIR [threads] [topic,topic,...]"""
import json, urllib.request, concurrent.futures as cf, os, time, sys
TOPICS = [47, 42, 44, 4, 40, 51, 21, 37, 52, 7, 58, 39, 35, 11, 8, 28, 34, 49, 16, 54, 18, 20, 17, 27, 33, 36, 53, 71, 12, 38, 2, 45, 57]
OUT = sys.argv[1]; TH = int(sys.argv[2]) if len(sys.argv) > 2 else 4; os.makedirs(OUT, exist_ok=True)
if len(sys.argv) > 3: TOPICS = [int(x) for x in sys.argv[3].split(',')]  # optional: only these topics
def get(u, t=400):
    err = None
    for i in range(3):
        try: return json.load(urllib.request.urlopen(u, timeout=t))
        except Exception as e: err = e; time.sleep(5)
    raise err
subs = []
for t in TOPICS:
    try: subs += [tuple(c['path']) for c in get(f'https://apis.cbs.gov.il/series/catalog/level?id=2&subject={t}&format=json&download=false')['catalogs']['catalog']]
    except Exception as e: print('catalog failed', t, e, flush=True)
def one(pth):
    out = os.path.join(OUT, '_'.join(map(str, pth)) + '.json')
    if os.path.exists(out): return
    S, p = [], 1
    while True:
        d = get(f"https://apis.cbs.gov.il/series/data/path?id={','.join(map(str, pth))}&format=json&download=false&last=160&PageSize=40&Page={p}")['DataSet']
        S += d['Series'] or []
        if p >= d['paging']['last_page']: break
        p += 1
    json.dump(S, open(out, 'w'), ensure_ascii=False)
fails = []
with cf.ThreadPoolExecutor(TH) as ex:
    fs = {ex.submit(one, s): s for s in subs}
    for f in cf.as_completed(fs):
        try: f.result()
        except Exception as e: fails.append(fs[f])
print(len(subs), 'subtopics ·', len(fails), 'failed', fails, flush=True)
