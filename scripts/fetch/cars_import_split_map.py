import json,collections
P=json.load(open('price.json'));D=json.load(open('deliv.json'))
s=open('/home/claude/assaf-market-research.github.io/cars.html',encoding='utf8').read()
i=s.find('const B={');j=s.find('};',i);B=json.loads(s[i+8:j+1])
MAP={'טויוטה':['טויוטה'],'יונדאי':['יונדאי'],"צ'רי":["צ'רי"],'קיה':['קיה'],'סקודה':['סקודה'],"ג'אקו אומודה":["ג'אקו","אומודה"],'BYD':['בי ווי די'],"מ.ג'י":["מ.ג'י"],'מזדה':['מזדה'],'סיאט':['סיאט'],'ניסאן':['ניסאן'],'מיצובישי':['מיצובישי'],'אקספנג':['אקספנג'],'טסלה':['טסלה'],'סוזוקי':['סוזוקי'],'ב.מ.וו':['ב מ וו'],'סובארו':['סובארו'],"ג'ילי":["ג'ילי"],'רנו':['רנו'],'Lynk & Co':['לינק אנד'],"פיג'ו":["פיג'ו"],'מרצדס':['מרצדס'],'פולקסווגן':['פולקסווגן'],'לקסוס':['לקסוס'],'דונגפנג':['דונגפנג'],'דיפאל':['דיפאל'],'אאודי':['אאודי','אודי'],'זיקר':['זיקר'],"דאצ'יה":["דאצ'יה",'דאציה'],'KGM':["קיי ג'י",'סאנגיונג','ס.יונג'],'סרס':['סרס'],'מקסוס':['מקסוס'],'אופל':['אופל'],'קופרה':['קופרה'],'ליפמוטור':['ליפמוטור'],'שברולט':['שברולט'],'smart':['סמארט'],'לנד רובר':['לנדרובר','לנד רובר','לנד-רובר'],"ג'יפ":["ג'יפ"],'סיטרואן':['סיטרואן'],'פורד':['פורד'],'הונדה':['הונדה'],'אורה':['אורה'],'איון':['איון'],'פיאט':['פיאט'],'קרייזלר':['קרייזלר'],'מרוטי':['מרוטי'],'וולוו':['וולבו','וולוו']}
def brand(n):
  n=(n or '').strip()
  for b,ps in MAP.items():
    for p in ps:
      if n.startswith(p): return b
  return None
imp=collections.defaultdict(collections.Counter)
for r in P: imp[(r['tozeret_cd'],r['degem_cd'])][r['shem_yevuan']]+=1
codeimp={k:v.most_common(1)[0][0] for k,v in imp.items()}
Y=[str(y) for y in range(2014,2027)]
cnt=collections.defaultdict(lambda:collections.defaultdict(collections.Counter)) # brand->year->importer
mdl=collections.defaultdict(lambda:collections.defaultdict(collections.Counter))
unk=collections.Counter()
for r in D:
  if r['sug_degem']!='P':continue
  y=str(r['sgira_month'])[:4]
  if y not in Y: continue
  if y=='2026' and int(str(r['sgira_month'])[4:])>11: continue
  b=brand(r['tozeret_nm'])
  if not b: unk[r['tozeret_nm']]+=r['car_num'];continue
  im=codeimp.get((r['tozeret_cd'],r['degem_cd']),'__none')
  cnt[b][y][im]+=r['car_num']
  mdl[b][(r['tozeret_cd'],r['degem_cd'],r['kinuy_mishari'])][y]+=0
# compare totals
bad=[]
for b in B:
  for k,y in enumerate(Y):
    t=sum(cnt[b][y].values())
    if abs(t-B[b][k])>max(30,0.02*B[b][k]): bad.append((b,y,t,B[b][k]))
print('mismatches',len(bad),bad[:30])
print('unknown top',unk.most_common(10))
# official = max importer per brand-year excluding __none
none_tot=collections.Counter()
for b in ['טויוטה','הונדה','סוזוקי','טסלה','מרצדס',"פיג'ו",'ב.מ.וו','פולקסווגן']:
  for y in ['2016','2020','2025','2026']:
    c=cnt[b][y];print(b,y,c.most_common(4))
json.dump({b:{y:dict(c) for y,c in v.items()} for b,v in cnt.items()},open('cnt.json','w'),ensure_ascii=False)
