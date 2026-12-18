"""Plan B, phase 2: rebuild every engine page from the repo alone.
page = core/engine-shell.v1.html + gen/shells/<id>.patch.json + body from gen/build_gen.py + G from gen/<id>.json.
Pages whose body still needs an engine feature (gen/shells/<id>.frozen-body.html) keep that body until phase 5.
Usage: python3 scripts/planb/assemble.py OUT_DIR [--check]   (--check: compare each page with the live file in the repo root, exit 1 on any difference)"""
import json, os, re, subprocess, sys, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
out_dir = os.path.abspath(sys.argv[1]); check = '--check' in sys.argv; os.makedirs(out_dir, exist_ok=True)
dec = json.JSONDecoder(); bad = []; n = 0
PEND = json.load(open(os.path.join(ROOT, 'gen', 'shells', '_pending.json'), encoding='utf8'))
sys.path.insert(0, os.path.dirname(__file__)); import shells as SH
RT = SH.TOK.split(open(os.path.join(ROOT, 'core', 'engine-shell.v1.html'), encoding='utf8').read())
def shell_for(gid, cfg):
    toks = list(RT)
    for i1, i2, rep in reversed(json.load(open(os.path.join(ROOT, 'gen', 'shells', gid + '.patch.json'), encoding='utf8'))['ops']): toks[i1:i2] = rep
    return SH.denorm(''.join(toks), cfg)
def split(s):
    gi = s.find('G={"id"') + 2; _, end = dec.raw_decode(s[gi:]); i = s.find('<h1>'); j = s.rfind('<script', 0, gi)
    return s[i:j], s[gi:gi + end]
for pf in sorted(glob.glob(os.path.join(ROOT, 'gen', 'shells', '*.patch.json'))):
    gid = os.path.basename(pf)[:-11]; sh = pf[:-11] + '.html'
    cfg = json.load(open(os.path.join(ROOT, 'gen', gid + '.json'), encoding='utf8')); f = cfg['file']; shell = shell_for(gid, cfg)
    tmp = os.path.join(out_dir, '_tmp'); os.makedirs(tmp, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'gen', 'build_gen.py'), gid, tmp], capture_output=True, text=True)
    if r.returncode: bad.append((f, 'build failed: ' + r.stderr[-200:])); continue
    body, graw = split(open(os.path.join(tmp, f), encoding='utf8').read())
    fb = sh[:-5] + '.frozen-body.html'
    if os.path.exists(fb): body = open(fb, encoding='utf8').read()
    page = shell.replace('%%BODY%%', body).replace('%%G%%', graw)
    open(os.path.join(out_dir, f), 'w', encoding='utf8').write(page); n += 1
    if check:
        live = open(os.path.join(ROOT, f), encoding='utf8').read()
        for pp in PEND:  # released next: gen/shells/_pending.json (source fixed, not yet on the live page)
            if pp['file'] in (f, '*'): live = live.replace(pp['old'], pp['new'])
        if page != live: bad.append((f, 'differs from live'))
for b in bad: print('FAIL', *b)
print(f'{n} pages assembled', '' if not check else f'· {n - len(bad)} identical to live')
sys.exit(1 if bad else 0)
