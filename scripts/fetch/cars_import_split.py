import json,collections,re
exec(open('build.py').read().split("imp=collections.defaultdict")[0])  # MAP, brand(), P,D,B
def norm(n):
  n=re.sub(r'בע["\'״]*מ|בע"|\(.*?\)|\)|\(|["״]|\d+',' ',n or '');w=n.split();return ' '.join(w[:2])
imp=collections.defaultdict(collections.Counter)
for r in P: imp[(r['tozeret_cd'],r['degem_cd'])][norm(r['shem_yevuan'])]+=1
codeimp={k:v.most_common(1)[0][0] for k,v in imp.items()}
Y=[str(y) for y in range(2014,2027)]
def ok(r):
  y=str(r['sgira_month'])[:4]
  return r['sug_degem']=='P' and y in Y and not (y=='2026' and int(str(r['sgira_month'])[4:])>11), y
raw=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))  # brand->y->importer
mkey={}
mraw=collections.defaultdict(lambda:collections.defaultdict(collections.Counter)) # model->y->importer
code2model={}
disp=collections.defaultdict(collections.Counter)
def mname(b,k):
  k=re.sub(r'\s+',' ',(k or '').strip().upper());return k
for r in D:
  g,y=ok(r)
  if not g: continue
  b=brand(r['tozeret_nm']) or 'X:'+(r['tozeret_nm'] or '?').split()[0];im=codeimp.get((r['tozeret_cd'],r['degem_cd']),'?')
  raw[b][y][im]+=r['car_num']
  if not b.startswith('X:'):
    nm=mname(b,r['kinuy_mishari']);mk=(b,re.sub(r'[\s\-]','',nm));disp[mk][nm]+=r['car_num'];code2model[(r['tozeret_cd'],r['degem_cd'])]=mk;mraw[mk][y][im]+=r['car_num']
# official importer per brand-year: largest known importer
off={b:{y:(max(((k,v) for k,v in c.items() if k!='?'),key=lambda x:x[1],default=('',0))[0]) for y,c in v.items()} for b,v in raw.items()}
# taxis
PUB=json.load(open('public.json'))
tx=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
mtx=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
for r in PUB:
  if 'מונית' not in (r['sug_rechev_nm'] or ''): continue
  y=str(r['shnat_yitzur']);
  if y not in Y: continue
  b=brand(r['tozeret_nm']) or 'X:'+(r['tozeret_nm'] or '?').split()[0];im=codeimp.get((r['tozeret_cd'],r['degem_cd']),'?')
  o=off.get(b,{}).get(y,'')
  k=0 if (im==o) else 1
  tx[b][y][k]+=1
  mk=code2model.get((r['tozeret_cd'],r['degem_cd']))
  if mk: mtx[mk][y][k]+=1
def split(c,o,t):
  of=sum(v for k,v in c.items() if k==o);pa=sum(c.values())-of
  ot=min(t[0],of);pt=min(t[1],pa)
  return [of-ot,ot,pa-pt,pt]
BR={}
for b in B:
  BR[b]=[]
  for k,y in enumerate(Y):
    c=raw[b][y];T=sum(c.values());v=split(c,off[b].get(y,''),tx[b][y])
    sc=B[b][k]/T if T else 0
    q=[round(x*sc) for x in v]; q[0]+=B[b][k]-sum(q)  # keep exact total
    BR[b].append(q)
# market split fractions
MK=[]
for y in Y:
  a=[0,0,0,0]
  for b in raw:
    v=split(raw[b][y],off.get(b,{}).get(y,''),tx[b][y])
    a=[x+z for x,z in zip(a,v)]
  MK.append(a)
# models
MD=[]
for mk,yy in mraw.items():
  tot=sum(sum(c.values()) for c in yy.values())
  if tot<300: continue
  b=mk[0];row=[b,disp[mk].most_common(1)[0][0]]
  ys={}
  for y,c in yy.items():
    if y<'2016':continue
    v=split(c,off[b].get(y,''),mtx[mk][y])
    if sum(v):ys[y]=v
  if ys: row.append(ys);MD.append(row)
print('models',len(MD))
# official importer names for caption
OFFN={b:off[b].get('2025') or off[b].get('2026') for b in B}
json.dump({'BR':BR,'MK':MK,'MD':MD,'OFFN':OFFN},open('impx.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print(os.path.getsize('impx.json'))
for b in ['טויוטה','מרצדס','ב.מ.וו','הונדה','טסלה',"ג'אקו אומודה",'יונדאי','סקודה']:
  print(b,OFFN[b],BR[b][11],BR[b][12])
print('MK2025',MK[11],'MK2026',MK[12])
