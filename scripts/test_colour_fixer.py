"""Regression test for the site-wide colour fixer (script#amr-fix-1209), 16.12.2026.
Old behaviour: the remap was planned once per legend and keyed by colour, so a chart that re-rendered
with new colours kept a stale map and series swapped or shared colours (importers-room share ring).
Fails if any page's fixer keeps a stale remap after a re-render, or if pages carry different fixers."""
import asyncio, glob, hashlib, sys, tempfile, os
from playwright.async_api import async_playwright
def fx(s):
    i=s.find('<script id="amr-fix-1209">');j=s.find('</script>',i);return s[i:j+9] if i>=0 else None
site=sys.argv[1] if len(sys.argv)>1 else '.'
fixers={}
for f in glob.glob(os.path.join(site,'*.html')):
    x=fx(open(f,encoding='utf8').read())
    if x:fixers.setdefault(hashlib.md5(x.encode()).hexdigest(),[]).append(os.path.basename(f))
if len(fixers)!=1:print('FAIL colour fixer differs between pages:',{k[:8]:v[:3] for k,v in fixers.items()});sys.exit(1)
fixer=fx(open(os.path.join(site,list(fixers.values())[0][0]),encoding='utf8').read())
page='''<!doctype html><html><body><main><section class="box"><div id="lg"></div><svg width="200" height="20" id="ch"></svg></section></main><script>
function draw(c){lg.innerHTML=c.map((x,i)=>'<div><i style="display:inline-block;width:10px;height:10px;background:'+x+'"></i>s'+i+'</div>').join('');ch.innerHTML=c.map((x,i)=>'<rect x="'+i*20+'" width="18" height="18" fill="'+x+'"/>').join('')}
draw(['#2F67B2','#2F6AB8','#E37B12']);</script>'''+fixer+'</body></html>'
JS="()=>({L:[...document.querySelectorAll('#lg i')].map(i=>getComputedStyle(i).backgroundColor),C:[...document.querySelectorAll('#ch rect')].map(r=>getComputedStyle(r).fill)})"
async def main():
    d=tempfile.mkdtemp();p=os.path.join(d,'t.html');open(p,'w',encoding='utf8').write(page)
    async with async_playwright() as pw:
        b=await pw.chromium.launch();pg=await b.new_page();await pg.goto('file://'+p);await pg.wait_for_timeout(1500)
        a=await pg.evaluate(JS)
        await pg.evaluate("draw(['#2F6AB8','#2BA59A','#E37B12'])");await pg.wait_for_timeout(1200);c=await pg.evaluate(JS);await b.close()
    bad=[]
    if a['L']!=a['C']:bad.append('legend and chart differ before re-render')
    if c['L']!=c['C']:bad.append('legend and chart differ after re-render')
    if c['L'][0]!='rgb(47, 106, 184)':bad.append('stale remap after re-render: '+c['L'][0])
    if len(set(c['L']))<3:bad.append('duplicate colours after re-render')
    print(('FAIL colour fixer: '+'; '.join(bad)) if bad else 'PASS colour fixer · re-plans on re-render, legend = chart');sys.exit(1 if bad else 0)
asyncio.run(main())
