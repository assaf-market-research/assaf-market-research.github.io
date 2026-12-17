# Plan B phase 3: download the CBS series database by subtopic (data/path, 160 periods) into /tmp/cbs/sub; topics fetched whole earlier sit in /tmp/cbs/series
import json,urllib.request,concurrent.futures as cf,os,time,sys
T=[21,17,27,53,36,16,8,11,35,33,54,12,38,2,45,57,71,49,34]
def get(u,t=180):
    err=None
    for i in range(3):
        try: return json.load(urllib.request.urlopen(u,timeout=t))
        except Exception as e: err=e; time.sleep(3)
    raise err
subs=[]
for t in T:
    try:
        for c in get(f'https://apis.cbs.gov.il/series/catalog/level?id=2&subject={t}&format=json&download=false')['catalogs']['catalog']: subs.append(tuple(c['path']))
    except Exception as e: print('catalog fail',t,e,flush=True)
print('subtopics',len(subs),flush=True)
def one(pth):
    out=f"/tmp/cbs/sub/{'_'.join(map(str,pth))}.json"
    if os.path.exists(out): return pth,'cached'
    allS=[];p=1
    while True:
        j=get(f"https://apis.cbs.gov.il/series/data/path?id={','.join(map(str,pth))}&format=json&download=false&last=160&PageSize=200&Page={p}")
        d=j['DataSet']; allS+=d['Series'] or []
        if p>=d['paging']['last_page']: break
        p+=1
    json.dump(allS,open(out,'w'),ensure_ascii=False); return pth,len(allS)
ok=fail=0
with cf.ThreadPoolExecutor(6) as ex:
    for f in cf.as_completed({ex.submit(one,s):s for s in subs}):
        try: f.result(); ok+=1
        except Exception as e: fail+=1; print('FAIL',e,flush=True)
print('done ok',ok,'fail',fail,flush=True)
