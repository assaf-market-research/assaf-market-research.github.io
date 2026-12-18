"""Plan B: realign the engine with the live pages, so assemble.py rebuilds every engine page byte for byte.
The live page is the source of truth. Shell = live page with its body and G cut out; frozen bodies are refreshed from live.
gen/shells/_pending.json lists changes that are in the source but not yet released ({file, old, new, why});
they are applied to the live text first, so the engine carries them and the next release ships them.
Usage: python3 scripts/planb/realign.py            (writes shells, frozen bodies, core, patches)
       then python3 scripts/planb/assemble.py OUT --check"""
import glob, json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
dec = json.JSONDecoder()
PEND = json.load(open(os.path.join(ROOT, 'gen', 'shells', '_pending.json'), encoding='utf8'))
def pending(f, s):
    for p in PEND:
        if p['file'] in (f, '*'):
            n = s.count(p['old'])
            assert n == p.get('count', 1) or (p['file'] == '*' and n <= 1), (f, p['why'], n)
            s = s.replace(p['old'], p['new'])
    return s
def split(s):
    gi = s.find('G={"id"') + 2; _, end = dec.raw_decode(s[gi:]); i = s.find('<h1>'); j = s.rfind('<script', 0, gi)
    return i, j, gi, gi + end
written = []
for pf in sorted(glob.glob(os.path.join(ROOT, 'gen', 'shells', '*.patch.json'))):
    gid = os.path.basename(pf)[:-11]; cfg = json.load(open(os.path.join(ROOT, 'gen', gid + '.json'), encoding='utf8'))
    live = pending(cfg['file'], open(os.path.join(ROOT, cfg['file']), encoding='utf8').read())
    i, j, gi, ge = split(live)
    open(os.path.join(ROOT, 'gen', 'shells', gid + '.html'), 'w', encoding='utf8').write(live[:i] + '%%BODY%%' + live[j:gi] + '%%G%%' + live[ge:])
    fb = os.path.join(ROOT, 'gen', 'shells', gid + '.frozen-body.html')
    if os.path.exists(fb): open(fb, 'w', encoding='utf8').write(live[i:j])
    written.append(gid)
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'planb', 'shells.py'), 'build'], capture_output=True, text=True)
print(r.stdout[-800:], r.stderr[-800:])
for gid in written: os.remove(os.path.join(ROOT, 'gen', 'shells', gid + '.html'))
print(len(written), 'shells realigned from live')
