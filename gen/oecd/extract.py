import re,json,glob,subprocess
M={}
def sec(t,start,end_tag):
    i=t.find(start)
    if i<0: return ''
    e=t.find(end_tag,i)+len(end_tag);return t[i:e]
for f in sorted(glob.glob('fresh/*.html')):
    n=f.split('/')[-1][:-5]
    if n in('index','oecd'): continue
    t=open(f,encoding='utf-8').read()
    R=json.loads(re.search(r'const R=(\{.*?\});\n',t).group(1))
    m=re.search(r'const IND=(\[.*?\]);\n',t)
    EX=[];KEYMAP=None
    if m: I=json.loads(m.group(1))
    else:
        s=t.index('const IND=[');e=t.index('\n];',s)+3
        ind_js=t[s:e]
        a=t.index('const API=');b=t.index('const C=[',a)
        js=f"const R={json.dumps(R,ensure_ascii=False)};{ind_js}{t[a:b]};console.log(JSON.stringify({{IND,D,KEYMAP}}))"
        out=json.loads(subprocess.run(['node','-e',js],capture_output=True,text=True,check=True).stdout)
        I=out['IND'];KEYMAP=out['KEYMAP']
        inv={v:k for k,v in KEYMAP.items()}
        # D rows: [c,name,i,o,y,p]; extras = those whose name not in KEYMAP
        for r in out['D']:
            if r['n'] in KEYMAP: continue
            EX.append(r)
        # category for IND from D rows
        cat={KEYMAP[r['n']]:r['c'] for r in out['D'] if r['n'] in KEYMAP}
        for i in I: i.setdefault('c',cat.get(i['k'],''))
        print('edu IND',len(I),'EX',len(EX),[i['c'] for i in I][:3])
    h1=re.search(r'<h1>(.*?)</h1>',t,re.S).group(1)
    lede=re.search(r'</h1>\s*<p>(.*?)</p>',t,re.S).group(1)
    con=re.search(r'<section class="con".*?<ol>(.*?)</ol>',t,re.S).group(1)
    cov=sec(t,'<section class="cov"','</section>')
    src=re.search(r'<section class="src">.*?<ul>(.*?)</ul>',t,re.S).group(1)
    title=re.search(r'<title>(.*?) מול OECD',t).group(1) if ' מול OECD' in t[:600] else n
    M[n]=dict(title=title,h1=h1,lede=lede,R=R,IND=I,EX=EX,con=con,cov=cov,src=src)
json.dump(M,open('markets.json','w'),ensure_ascii=False)
for k,v in M.items(): print(k,'|',v['title'],'|',len(v['IND']),'ind',len(v['EX']),'ex','cov' if v['cov'] else '')
