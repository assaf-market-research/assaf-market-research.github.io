import json,collections,re
ns={};exec(open('build.py').read().split("imp=collections.defaultdict")[0],ns);brand=ns['brand']
D=json.load(open('deliv.json'));PM=json.load(open('price_m.json'))
def norm(n):
  n=re.sub(r'בע["\'״]*מ|בע"|\(.*?\)|\)|\(|["״]|\d+',' ',n or '');w=n.split();return ' '.join(w[:2])
pr=collections.defaultdict(dict);imp=collections.defaultdict(collections.Counter)
for r in PM:
  k=(r['tozeret_cd'],r['degem_cd']);imp[k][norm(r['shem_yevuan'])]+=1
  if r['mehir']: pr[k][r['shnat_yitzur']]=r['mehir']
codeimp={k:v.most_common(1)[0][0] for k,v in imp.items()}
def price(k,y):
  d=pr.get(k)
  if not d:return 0
  return d[min(d,key=lambda x:abs(x-y))]
U=collections.defaultdict(collections.Counter);VV=collections.defaultdict(collections.Counter)
for r in D:
  if r['sug_degem'] not in('P','M'):continue
  m=str(r['sgira_month']);y=int(m[:4])
  if y<2014 or (y==2026 and int(m[4:])>11):continue
  b=brand(r['tozeret_nm']) or 'X:'+(r['tozeret_nm'] or '?').split()[0]
  k=(r['tozeret_cd'],r['degem_cd']);im=codeimp.get(k,'?')
  U[(b,y)][im]+=r['car_num'];VV[(b,y)][im]+=r['car_num']*price(k,y)
res={}
for y in range(2014,2027):
  tot=sum(sum(VV[k].values()) for k in VV if k[1]==y);par=0;pu=0;tu=0
  for (b,yy),c in U.items():
    if yy!=y:continue
    off=max(((i,v) for i,v in c.items() if i!='?'),key=lambda x:x[1],default=('',0))[0]
    par+=sum(v for i,v in VV[(b,yy)].items() if i!=off);pu+=sum(v for i,v in c.items() if i!=off);tu+=sum(c.values())
  res[y]=(round(tot/1e6),round(par/1e6),pu,tu)
  print(y,'value ₪M',round(tot/1e6),'parallel ₪M',round(par/1e6),f'{par/tot:.1%}','units',pu,tu,f'{pu/tu:.1%}')
json.dump(res,open('parval.json','w'))
