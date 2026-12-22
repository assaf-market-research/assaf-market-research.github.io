import json,re,html
M=json.load(open('markets.json'));old=json.load(open('hubstats.json'));S={}
for n,m in M.items():
    rows=[]
    for i in m['IND']:
        d=m['R'][i['k']]['d'];v=d.get('ISR');o=d.get('OECD')
        if v is None or o is None: continue
        vals=[x for c,x in d.items() if c!='OECD']
        rows.append(dict(t=i['t'],u=i['u'],y=m['R'][i['k']]['y'],isr=v,oecd=o,rk=1+sum(x>v for x in vals),n=len(vals)))
    S[n]=dict(h1=re.sub('<.*?>','',m['h1']),ind=rows,extra=old[n]['extra'])
S={k:S[k] for k in old}
json.dump(S,open('hubstats.json','w'),ensure_ascii=False)
if __name__=='__main__': print([k for k in S if S[k]!=old[k]])
