#!/usr/bin/env python3
"""A pie without a selection of its own gets one (23.12.2026): in the engine pages a click on a slice or on its legend mark did nothing.
python3 donut_sel.py FILE...   Idempotent. The added code holds no less-than sign (the engine shell is split at it)."""
import sys
A = " var a0=-Math.PI/2,R=46,r=28;\n var sel=host._sel;"
B = " var a0=-Math.PI/2,R=46,r=28;\n host._di=items;host._do=opts;var dk=items.map(function(x){return x.n}).join('|');if(!host._sel||(host._sel.auto&&host._sel.auto!==dk)){host._sel=new Sel(items.length,function(){donut(host,host._di,host._do)});host._sel.auto=dk}\n var sel=host._sel;"
C = "b.onclick=function(){if(sel)sel.click(i);};lg.appendChild(b);"
D = "b.onclick=function(){if(sel)sel.click(i);};b.setAttribute('aria-pressed',String(sel.on!==null&&sel.has(i)));if(!sel.has(i))b.style.opacity='.3';lg.appendChild(b);"
n = 0
for f in sys.argv[1:]:
    s = open(f, encoding='utf8').read(); t = s.replace(A, B)
    i = 0
    while (i := t.find(B, i)) >= 0:
        j = t.find(C, i); e = t.find('MV.arm(host);}', i)
        if i < j < e: t = t[:j] + D + t[j + len(C):]
        i += len(B)
    if t != s: open(f, 'w', encoding='utf8').write(t); n += 1
print(f'pies with a working click: {n} pages changed')
