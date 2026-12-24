"""Page-level layer for every dashboard: frozen headers on tables over 10 rows, sort never moves the page, uniform headings (old pages), split-wide v4.
Usage: python3 scripts/build_uni.py [file.html ...]   (default: every dashboard in /home/claude/site). Idempotent."""
import re,sys,glob,os
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','uni')
if not os.path.isfile(os.path.join(U,'uni.js')): U='/home/claude/uni'
rd=lambda n: open(os.path.join(U,n),encoding='utf8').read()
J=rd('uni.js')+'\n'+rd('srclink.js');C=rd('uni.css');H=rd('head.css')
OC=rd('ora.css');OJ=rd('ora.js');OT=rd('ora-ties.js')  # OT: market ties data (scripts/build_ties.py)  # Ora site layer: decisions approved in the preview, 19.12.2026
L=rd('legal.html').strip()  # legal line on every dashboard: no advice, decisions are the user's responsibility
SW='<script>'+rd('split.js')+'</script>'
OLD={'banks','cars','fashion','food','insurance','realestate','restaurants','telecom'}
files=sys.argv[1:] or sorted(glob.glob('/home/claude/site/*.html'))
for f in files:
  n=os.path.basename(f)[:-5]
  if n=='index' or n.startswith('_'): continue
  s=open(f,encoding='utf8').read()
  s=re.sub(r'<!--uni-start-->.*?<!--uni-end-->','',s,flags=re.S)
  sw=0
  for m in reversed(list(re.finditer(r'<script>/\* split-wide v[0-9].*?</script>',s,re.S))):
    if sw==0: s=s[:m.start()]+SW+s[m.end():]
    else: s=s[:m.start()]+s[m.end():]
    sw+=1
  css=C+(H if n in OLD else '')
  extra=SW if sw==0 else ''
  blk=f'<!--uni-start-->{L}{extra}<style id="uni-css">{css}</style><script id="uni-js">{J}</script><style id="ora-site-css">{OC}</style><script id="ora-ties-js">{OT}</script><script id="ora-site-js">{OJ}</script><!--uni-end-->'
  i=s.rfind('</body>'); s=s[:i]+blk+s[i:]
  open(f,'w',encoding='utf8').write(s); print(n,'split-fixed' if sw else '', 'head' if n in OLD else '')
