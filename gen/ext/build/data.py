import json,csv,glob,collections
exec(open('/home/claude/load.py').read())
D={}; MO=lambda a,b:[f'{y}-{m:02d}' for y in range(int(a[:4]),int(b[:4])+1) for m in range(1,13) if a<=f'{y}-{m:02d}'<=b]
rd=lambda n:json.load(open(glob.glob('/home/claude/raw/'+n)[0]))
fx={}
for c in('USD','EUR'):
    t=collections.defaultdict(list)
    for r in csv.DictReader(open(f'/home/claude/fx_{c}.csv')):
        if r['OBS_VALUE']: t[r['TIME_PERIOD'][:7]].append(float(r['OBS_VALUE']))
    fx[c]={k:sum(v)/len(v) for k,v in t.items()}
# ---- fuel
orl=rd('orl_*'); exc=rd('excise_*')
def ser(rows,names,ukey='מחיר'):
    o={}
    for r in rows:
        if r['מוצר'].strip() in names:
            k=r['תאריך'][:7]; v=float(r[ukey])
            if k in o and abs(o[k]-v)>1e-6: print('DUP',names[0],k,o[k],v)
            o[k]=v
    return o
g95=ser(orl,['בנזין 95 אוקטן נטול עופרת בהזרמה'])
gd=ser(orl,['סולר לתחבורה שתכולת הגופרית בו אינה עולה על 10 מ"ג לק"ג בהזרמה','סולר לתחבורה בהזרמה'])
e95=ser(exc,['בלו בנזין (סעיף 1 לתוספת לצו)']); ed=ser(exc,['בלו סולר'])
lpg=ser(exc,['בלו גפ"מ']); m_low=ser(exc,['בלו מזוט דל גופרית']); m_oth=ser(exc,['בלו מזוט אחר'])
for n,s in dict(g95=g95,gd=gd,e95=e95,ed=ed,lpg=lpg,m_low=m_low,m_oth=m_oth).items():
    k=sorted(s); print(n,len(s),k[0],k[-1],'missing',[m for m in MO(k[0],k[-1]) if m not in s],'min',min(s.items(),key=lambda x:x[1]),'max',max(s.items(),key=lambda x:x[1]))
# ---- customs
R=rd('releasespeed*'); 
for r in R: r['m']=f"{int(r['שנה'])}-{int(r['חודש']):02d}"; r['n']=int(r['כמות הצהרות'] or 0); r['t']=float(r['זמן ממוצע בדקות'] or 0); r['c']=int(r['מספר הצהרות שהיו בתור חובה'] or 0); r['p']=r['תהליך להצהרה']; r['h']=r['בית מכס']
def agg(f,months=None):
    o={}
    for r in R:
        if f(r):
            a=o.setdefault(r['m'],[0,0,0]); a[0]+=r['n']; a[1]+=r['n']*r['t']; a[2]+=r['c']
    return o
if __name__=='__main__':
    cm=MO('2023-01','2026-11')
    ch={'בלדרים':['יבוא אישי-בלדרים','יבוא אישי-אוטונומיה-בלדרים'],'דואר חבילות':['יבוא אישי-דואר חבילות','יבוא אישי-אוטונומיה-דואר חבילות'],'EMS':['יבוא אישי-EMS']}
    for k,v in ch.items():
        a=agg(lambda r:r['p'] in v); print(k,{y:sum(a[m][0] for m in a if m[:4]==y) for y in('2023','2024','2025','2026')},'ytd11 25',sum(a[m][0] for m in a if '2025-01'<=m<='2025-11'),'hrs',[ (y,round(sum(a[m][1] for m in a if m[:4]==y)/max(1,sum(a[m][0] for m in a if m[:4]==y))/60,1)) for y in('2023','2024','2025','2026')], [m for m in cm if m not in a][:5])
    for h in ['אשדוד','חיפה','נתב"ג']:
        a=agg(lambda r:r['p']=='יבוא מסחרי' and r['h']==h); print(h,[(m,a[m][0],round(a[m][1]/a[m][0]/1440,1),round(100*a[m][2]/a[m][0],1)) for m in cm])
    c=collections.Counter()
    for r in R:
        if r['סוג תהליך']=='מסחרי': c[(r['p'],r['h'])]+=r['n']
    print(c.most_common(14))
    # rows per month+house+process duplicates
    d=collections.Counter((r['m'],r['h'],r['p']) for r in R); print('dups',[k for k,v in d.items() if v>1][:5])
