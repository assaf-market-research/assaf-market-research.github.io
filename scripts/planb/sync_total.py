"""Plan B: copy one addition's 'total' (summary row) into the G of a page, nothing else.
Usage: sync_total.py IN_PAGE OUT_PAGE ADDITION_ID"""
import json, re, sys
IN, OUT, AID = sys.argv[1:4]
h = open(IN, encoding='utf8').read()
k = re.search(r'var G=', h).end(); G, e = json.JSONDecoder().raw_decode(h, k)
assert h[k:e] == json.dumps(G, ensure_ascii=False)
tot = json.load(open(f'gen/additions/{AID}.json', encoding='utf8'))['section']['total']
sec = [s for s in G['sections'] if s.get('id') == 'x_' + AID]; assert len(sec) == 1
old = dict(sec[0]); sec[0]['total'] = tot
out = h[:k] + json.dumps(G, ensure_ascii=False) + h[e:]
G2 = json.loads(out[k:k + len(json.dumps(G, ensure_ascii=False))])
s2 = [s for s in G2['sections'] if s.get('id') == 'x_' + AID][0]; s2.pop('total'); assert s2 == old
open(OUT, 'w', encoding='utf8').write(out); print(OUT, 'total set for x_' + AID)
