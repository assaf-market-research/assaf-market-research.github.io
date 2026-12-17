"""Plan B, phase 3: one engine shell for all engine pages.
core/engine-shell.v1.html holds the shared shell; gen/shells/<id>.patch.json holds each page's small deviations
(token-level diff ops). Title and the market-picker 'current page' marks are restored from the config.
Usage: python3 scripts/planb/shells.py build   (writes core/ and the patches from gen/shells/<id>.html)
       python3 scripts/planb/shells.py expand  (rewrites gen/shells/<id>.html from core/ + patches)"""
import re, json, os, sys, glob, difflib, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TOK = re.compile(r'(?=<)')
def norm(s, f):
    s = re.sub(r'<title>[^<]*</title>', '<title>%%TITLE%%</title>', s, count=1)
    s = s.replace(f'<a class="sx" href="{f}" aria-current="page">', f'<a class="sx" href="{f}">')
    return s.replace('<details class="sbd-c on" open>', '<details class="sbd-c" open>')
def denorm(s, cfg):
    f = cfg['file']; s = s.replace('%%TITLE%%', 'Assaf Market Research · ' + cfg['navLabel'], 1)
    a = f'<a class="sx" href="{f}">'; i = s.find(a)
    if i >= 0:
        s = s[:i] + f'<a class="sx" href="{f}" aria-current="page">' + s[i + len(a):]
        d = s.rfind('<details class="sbd-c" open>', 0, i)
        if d >= 0: s = s[:d] + '<details class="sbd-c on" open>' + s[d + len('<details class="sbd-c" open>'):]
    return s
def cfgs():
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'gen', 'shells', '*.html'))):
        if p.endswith('.frozen-body.html'): continue
        gid = os.path.basename(p)[:-5]; out[gid] = (p, json.load(open(os.path.join(ROOT, 'gen', gid + '.json'), encoding='utf8')))
    return out
def main():
  if sys.argv[1:2] == ['build']:
      sh = {g: norm(open(p, encoding='utf8').read(), c['file']) for g, (p, c) in cfgs().items()}
      ref = collections.Counter(sh.values()).most_common(1)[0][0]; rt = TOK.split(ref)
      os.makedirs(os.path.join(ROOT, 'core'), exist_ok=True); open(os.path.join(ROOT, 'core', 'engine-shell.v1.html'), 'w', encoding='utf8').write(ref)
      for g, s in sh.items():
          st = TOK.split(s); ops = [[i1, i2, st[j1:j2]] for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, rt, st, autojunk=False).get_opcodes() if t != 'equal']
          json.dump({'core': 'engine-shell.v1', 'ops': ops}, open(os.path.join(ROOT, 'gen', 'shells', g + '.patch.json'), 'w', encoding='utf8'), ensure_ascii=False)
          print(g, len(ops), 'ops')
  else:
      rt = TOK.split(open(os.path.join(ROOT, 'core', 'engine-shell.v1.html'), encoding='utf8').read())
      for pf in sorted(glob.glob(os.path.join(ROOT, 'gen', 'shells', '*.patch.json'))):
          g = os.path.basename(pf)[:-11]; cfg = json.load(open(os.path.join(ROOT, 'gen', g + '.json'), encoding='utf8'))
          toks = list(rt)
          for i1, i2, rep in reversed(json.load(open(pf, encoding='utf8'))['ops']): toks[i1:i2] = rep
          open(os.path.join(ROOT, 'gen', 'shells', g + '.html'), 'w', encoding='utf8').write(denorm(''.join(toks), cfg))
      print('expanded')

if __name__ == '__main__': main()
