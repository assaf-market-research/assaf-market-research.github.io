# Plan B phase 3: download CBS series leaf by leaf for topics whose larger pieces time out. Usage: python3 scripts/planb/fetch_cbs_leaf.py TOPIC,TOPIC THREADS (reads /tmp/cbs/l3.json, writes /tmp/cbs/leaf). Empty levels must be sent as an empty segment.
import json,os,urllib.request,concurrent.futures as cf,time,sys
TOP=[int(x) for x in sys.argv[1].split(',')]; TH=int(sys.argv[2])
L=json.load(open('/tmp/cbs/l3.json')); have={f[:-5] for f in os.listdir('/tmp/cbs/l3')}
l3=[tuple(p) for v in L.values() for p in v if p[0] in TOP and '_'.join(map(str,p)) not in have]
def get(u,t=120):
    err=None
    for i in range(3):
        try: return json.load(urllib.request.urlopen(u,timeout=t))
        except Exception as e: err=e; time.sleep(3)
    raise err
def leaves(p):
    out=[];pg=1
    while True:
        c=get(f"https://apis.cbs.gov.il/series/catalog/path?id={','.join('' if x is None else str(x) for x in p)}&format=json&download=false&PageSize=1000&Page={pg}")['catalogs']
        out+=[tuple(x['path']) for x in c['catalog']]
        if pg>=c['paging']['last_page']: break
        pg+=1
    return out
LV=[]
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(lambda p:(p,leaves(p)),l3): LV+=r[1]
LV=sorted(set(LV),key=lambda p:TOP.index(p[0])); print('leaves',len(LV),flush=True)
def one(p):
    out='/tmp/cbs/leaf/'+'_'.join(map(str,p))+'.json'
    if os.path.exists(out): return
    d=get(f"https://apis.cbs.gov.il/series/data/path?id={','.join('' if x is None else str(x) for x in p)}&format=json&download=false&last=160&PageSize=100",t=180)['DataSet']
    json.dump(d['Series'] or [],open(out,'w'),ensure_ascii=False)
n=f=0;t0=time.time()
with cf.ThreadPoolExecutor(TH) as ex:
    fs={ex.submit(one,p):p for p in LV}
    for x in cf.as_completed(fs):
        try: x.result(); n+=1
        except Exception as e: f+=1; open('/tmp/cbs/leaf_fail.txt','a').write(repr(fs[x])+'\n')
        if (n+f)%200==0: print(n,f,int(time.time()-t0),'s',flush=True)
print('END',n,f,flush=True)
