# Plan B phase 3: find page numbers that equal Bank of Israel series (raw, year-end, yearly sum or average; scaled and rounded as on the page). Input: flow CSVs in /tmp/boi. Output: /tmp/bindings_found.json
import csv,json,re,glob,os,sys,collections,math
dec=json.JSONDecoder(); SITE='/home/claude/assaf-market-research.github.io'
idx={}  # code -> {period: value}
byp=collections.defaultdict(list)
for f in glob.glob('/tmp/boi/*.csv'):
    flow=os.path.basename(f)[:-4]
    for r in csv.DictReader(open(f,encoding='utf8')):
        v=r.get('OBS_VALUE');
        if not v: continue
        try: v=float(v)
        except: continue
        idx.setdefault((flow,r['SERIES_CODE']),{})[r['TIME_PERIOD']]=v
for k,d in idx.items():
    for p in d: pass
print('series',len(idx),file=sys.stderr)
def normp(l):
    l=str(l).strip()
    m=re.fullmatch(r'Q([1-4])\s*(\d{4})',l) or re.fullmatch(r'(\d{4})\s*Q([1-4])',l)
    if m:
        a,b=m.groups(); return (b if len(b)==4 else a)+'-Q'+(a if len(a)==1 else b)
    if re.fullmatch(r'\d{4}',l) or re.fullmatch(r'\d{4}-\d{2}',l): return l
    m=re.fullmatch(r'(\d{1,2})[./](\d{4})',l)
    if m: return f'{m.group(2)}-{int(m.group(1)):02d}'
    return None
def dec_places(x):
    s=repr(x); return len(s.split('.')[1]) if '.' in s and not s.endswith('.0') else 0
def cands(o,path=(),labels=None):
    if isinstance(o,dict):
        L=o.get('labels',labels)
        ks=list(o.keys())
        if len(ks)>=4 and all(normp(k) for k in ks) and all(isinstance(v,(int,float)) for v in o.values()):
            yield path,{normp(k):v for k,v in o.items()}
        for k,v in o.items():
            if k in('v','values','data') and isinstance(v,list) and L and len(v)==len(L) and all(isinstance(x,(int,float)) or x is None for x in v):
                ps=[normp(x) for x in L]
                if sum(1 for p in ps if p)>=4: yield path+(k,),{p:x for p,x in zip(ps,v) if p and x is not None}
            yield from cands(v,path+(k,),L)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from cands(v,path+(i,),labels)
derived={}
def variants(key,d):
    if key in derived: return derived[key]
    out=[('raw',d)]
    ye={};ys=collections.defaultdict(float);yc=collections.Counter()
    for p,v in d.items():
        y=p[:4]
        if p.endswith('-12') or p.endswith('-Q4'): ye[y]=v
        if len(p)>4: ys[y]+=v; yc[y]+=1
    if ye: out.append(('yearend',{**d,**ye}))
    full={y:ys[y] for y in ys if yc[y] in (4,12)}
    if full: out.append(('yearsum',{**d,**full})); out.append(('yearavg',{**d,**{y:ys[y]/yc[y] for y in full}}))
    derived[key]=out; return out
def match(vec):
    best=None; per=list(vec.items())
    lastp=max(vec)
    for key,d0 in idx.items():
      for tr,d in variants(key,d0):
        ref=[p for p,x in per if p in d and d[p]]
        if len(ref)<4: continue
        rp=ref[len(ref)//2]
        for sc in (1,1e-3,1e-6,1e3,0.01,100):
            if round(d[rp]*sc,dec_places(vec[rp]))!=vec[rp]: continue
            ok=sum(1 for p,x in per if p in d and round(d[p]*sc,dec_places(x))==x); n=len(per)
            if ok>=max(4,int(0.8*n)) and (best is None or ok>best[1]): best=(key,ok,n,sc,tr)
    return best
out=[]
for p in sorted(glob.glob(SITE+'/*.html')):
    s=open(p,encoding='utf8').read()
    for mm in re.finditer(r'(?:var|const|let)\s+([A-Z][A-Za-z0-9_]*)\s*=\s*([\[{])',s):
        try: o,end=dec.raw_decode(s[mm.start(2):])
        except Exception: continue
        if end<300: continue
        for path,vec in cands(o):
            m=match(vec)
            if m: out.append({'page':os.path.basename(p),'block':mm.group(1),'path':list(path),'flow':m[0][0],'code':m[0][1],'ok':m[1],'n':m[2],'scale':m[3],'transform':m[4]})
json.dump(out,open('/tmp/bindings_found.json','w'),ensure_ascii=False,indent=1)
c=collections.Counter(x['page'] for x in out); print(len(out),'bindings',dict(c))
