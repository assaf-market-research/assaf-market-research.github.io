"""Write search/lexicon.txt into the LEX array of search/amr-search.js (one group per line, phrases comma-separated, first = dashboard term)."""
import json, os, re
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'search')
lex = [l.strip() for l in open(os.path.join(here, 'lexicon.txt'), encoding='utf8') if l.strip() and not l.startswith('#')]
p = os.path.join(here, 'amr-search.js'); t = open(p, encoding='utf8').read()
t2 = re.sub(r'const LEX = \[.*?\];', 'const LEX = ' + json.dumps(lex, ensure_ascii=False) + ';', t, count=1, flags=re.S)
assert t2 != t or 'const LEX = ' + json.dumps(lex, ensure_ascii=False) in t
open(p, 'w', encoding='utf8').write(t2); print('lexicon:', len(lex), 'groups')
