# Plan B phase 3: download every CBS price index (catalog -> chapters -> subjects -> codes) with 160 periods of history. Usage: python3 scripts/planb/fetch_cbs_price.py OUT.json
import json,urllib.request,concurrent.futures as cf,time
def get(u):
    for i in range(3):
        try: return json.load(urllib.request.urlopen(u,timeout=300))
        except Exception as e: err=e; time.sleep(3)
    raise err
B='https://api.cbs.gov.il/index'
chap=get(B+'/catalog/catalog?format=json&download=false')['chapters']
codes={}
for c in {c['chapterId'] for c in chap}:
    subs=get(f'{B}/catalog/chapter?id={c}&format=json&download=false').get('subject') or []
    for s in subs:
        for k in get(f"{B}/catalog/subject?id={s['subjectId']}&format=json&download=false").get('code') or []:
            codes[k['codeId']]=k['codeName']
print('codes',len(codes),flush=True)
ids=list(codes); out={}
def chain(pts):
    """CBS publishes each period in the base that was current then ("2022 ממוצע", "2024 ממוצע").
    Rebase every point to the newest base: a base "Y ממוצע" means the average of year Y in the previous base = 100."""
    import re as _re
    if not pts: return pts
    out = [list(p) for p in pts]; factor = 1.0; cur = out[-1][4]
    for i in range(len(out) - 1, -1, -1):
        b = out[i][4]
        if b != cur and b:
            m = _re.match(r'(\d{4})', cur or '')
            yr = [q[1] for q in pts if q[0][:4] == (m.group(1) if m else '') and q[4] == b]
            if m and len(yr) in (4, 12): factor *= 100.0 / (sum(yr) / len(yr))
            else: factor = None
            cur = b
        out[i].append(out[i][1])                       # [5] value as published
        out[i][1] = round(out[i][1] * factor, 4) if factor else None
    return [p for p in out if p[1] is not None]
def batch(b):
  try:
      j=get(f"{B}/data/price?id={','.join(map(str,b))}&format=json&download=false&last=160&PageSize=1000")
      r={}
      for kind in ('month','quarter'):
          for m in j.get(kind) or []:
              pts=[]
              for d in m['date']:
                  if not d.get('currBase'): continue
                  p=f"{d['year']}-{d['month']:02d}" if kind=='month' else f"{d['year']}-Q{d['quarter']}"
                  pts.append([p,d['currBase']['value'],d.get('percent'),d.get('percentYear'),d['currBase'].get('baseDesc')])
              pts=chain(sorted(pts))
              r[m['code']]={'name':m['name'],'freq':kind,'base':(m['date'][0]['currBase'] or {}).get('baseDesc') if m['date'] else None,'points':pts}
      return r
  except Exception:
    if len(b)==1: return {}
    r={}
    for x in b: r.update(batch([x]))
    return r
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(batch,[ids[i:i+6] for i in range(0,len(ids),6)]): out.update(r)
import sys,os; os.makedirs(os.path.dirname(sys.argv[1]) or '.',exist_ok=True); json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False); print('fetched',len(out))
