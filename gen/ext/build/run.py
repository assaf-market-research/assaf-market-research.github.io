#!/usr/bin/env python3
"""Rebuild the external-data blocks and the OECD page's BIS ranks from a pull file.
python3 gen/ext/build/run.py PULL OUT_DIR   → OUT_DIR/blocks.json, OUT_DIR/bis_rank.json
With base.json.gz the result must equal gen/ext/blocks.json and gen/oecd/bis_rank.json (checked by --self-test)."""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, '..', '..')


def build(pull, out):
    os.makedirs(out, exist_ok=True)
    env = dict(os.environ, AMR_EXT_PULL=os.path.abspath(pull), AMR_EXT_BUILD=H, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf8')
    for f in ('mk_blocks.py', 'bisrank.py'):
        r = subprocess.run([sys.executable, os.path.join(H, f)], cwd=out, env=env, capture_output=True, text=True, encoding='utf8')
        if r.returncode: raise RuntimeError(f + ': ' + (r.stderr.strip().splitlines() or ['?'])[-1])


J = lambda p: json.load(open(p, encoding='utf8'))
if __name__ == '__main__':
    if sys.argv[1:] == ['--self-test']:
        with tempfile.TemporaryDirectory() as d:
            build(os.path.join(H, 'base.json.gz'), d)
            a = J(d + '/blocks.json') == J(os.path.join(G, 'ext', 'blocks.json')); b = J(d + '/bis_rank.json') == J(os.path.join(G, 'oecd', 'bis_rank.json'))
        print('blocks identical', a, '· bis_rank identical', b); sys.exit(0 if a and b else 1)
    build(sys.argv[1], sys.argv[2]); print('built', sys.argv[2])
