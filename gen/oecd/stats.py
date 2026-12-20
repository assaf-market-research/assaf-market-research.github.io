import re,json,glob
S={}
for f in sorted(glob.glob('/home/claude/oecd-waves/fresh/*.html')):
    n=f.split('/')[-1][:-5]
    if n in('index','oecd'): continue
    t=open(f,encoding='utf-8').read()
    R=json.loads(re.search(r'const R=(\{.*?\});\n',t).group(1))
    m=re.search(r'const IND=(\[.*?\]);\n',t)
    if m: I=json.loads(m.group(1))
    else:
        s=t.index('const IND=[');e=t.index('];',s)
        I=[dict(k=a,t=b,u=c) for a,b,c in re.findall(r'k:"([^"]+)".*?t:"([^"]+)",u:"([^"]+)"',t[s:e])]
    rows=[]
    for i in I:
        if i['k'] not in R: continue
        d=R[i['k']]['d'];v=d.get('ISR');o=d.get('OECD')
        if v is None or o is None: continue
        vals=[x for c,x in d.items() if c!='OECD'];rk=1+sum(1 for x in vals if x>v)
        rows.append(dict(t=i['t'],u=i['u'],y=R[i['k']]['y'],isr=v,oecd=o,rk=rk,n=len(vals)))
    extra=0
    if not m:
        s=t.index('const D=[');e=t.index('];',s);extra=len(re.findall(r'\n\["',t[s:e]))-len(rows)
    h1=re.sub('<.*?>','',re.search(r'<h1>(.*?)</h1>',t,re.S).group(1))
    S[n]=dict(h1=h1,ind=rows,extra=extra)
json.dump(S,open('/home/claude/oecd-waves/hubstats.json','w'),ensure_ascii=False);print(len(S),sum(len(s['ind']) for s in S.values()))
