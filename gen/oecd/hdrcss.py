import re,sys
def rules(css):
    out=[];i=0;n=len(css)
    while i<n:
        j=css.find('{',i)
        if j<0:break
        sel=css[i:j].strip()
        if sel.startswith('@media') or sel.startswith('@supports'):
            d=1;k=j+1
            while d and k<n:
                if css[k]=='{':d+=1
                elif css[k]=='}':d-=1
                k+=1
            inner=rules(css[j+1:k-1]);out.append((sel,inner));i=k
        else:
            k=css.find('}',j);out.append((sel,css[j+1:k]));i=k+1
    return out
KEEP=re.compile(r'(^|[\s,>])(\.top\b|#top\b|\.contact\b|\.hb\b|\.hb-|\.cmade|\.csep|\.cl\b|\.ci\b|\.tr1\b|\.brand\b|\.pill\b|nav\.lk)')
def keep(rs):
    o=''
    for sel,body in rs:
        if isinstance(body,list):
            inner=keep(body)
            if inner:o+=sel+'{'+inner+'}'
        elif KEEP.search(sel) and not sel.startswith('@'):
            o+=sel+'{'+body+'}'
    return o
s=open(sys.argv[1]).read()
css=''.join(re.findall(r'<style[^>]*>(.*?)</style>',s[:s.index('</head>')],re.S))
css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
print(keep(rules(css)))
