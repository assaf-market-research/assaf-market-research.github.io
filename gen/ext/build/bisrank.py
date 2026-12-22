import sys,os,io,contextlib,json
os.chdir('/home/claude/review');sys.path.insert(0,'.');ns={'__name__':'x'}
with contextlib.redirect_stdout(io.StringIO()): exec(open('build.py').read(),ns)
I3=dict(zip(ns['O'],'AUT AUS BEL CAN CHL COL CRI CZE DNK EST FIN FRA DEU GRC HUN ISL IRL ISR ITA JPN KOR LVA LTU LUX MEX NLD NZL NOR POL PRT SVK SVN ESP SWE CHE TUR GBR USA'.split()))
assert ns['O'][0]=='AU'; I3['AU'],I3['AT']='AUS','AUT'
L=ns['L'];tl=ns['tl'];print([k for k in tl][:12])
def pack(d):
    r={I3[c]:round(v,1) for c,v in d.items() if c in I3}; av=sum(v for c,v in d.items() if c in I3)/len(r); return dict(y='Q2 2026',d={'OECD':round(av,1),**r},avg='simple')
hh=[k for k in tl if k[0].startswith('H') and k[1]=='2026-Q2'][0]; co=[k for k in tl if k[0].startswith('N') and k[1]=='2026-Q2'][0]
o=dict(re_r1=pack(L[('R','771','2026-Q2')]),re_r5=pack(ns['five']),bk_hh=pack(tl[hh]),bk_co=pack(tl[co]))
json.dump(o,open('/home/claude/repo/gen/oecd/bis_rank.json','w'),ensure_ascii=False)
D={x['id']:x for x in json.load(open('data.json'))['items']}
for k,i,c in(('re_r1','b2','chart'),('re_r5','b2','chart2'),('bk_hh','b3','chart'),('bk_co','b3','chart2')):
    a=sorted((v for q,v in o[k]['d'].items() if q!='OECD'),reverse=True); b=[r[2] for r in D[i][c]['rows']]; print(k,o[k]['d']['ISR'],o[k]['d']['OECD'],len(a),a==b)
