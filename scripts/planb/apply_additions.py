"""Plan B: add or remove an addition on a dashboard with one decision, without touching anything else.
Every addition lives in gen/additions/<id>.json with status: proposed | on | off.
  --decide FILE   read the decisions copied from the preview page ("<id> : V add" / "<id> : X remove") and set status
  --set ID on|off set one addition by hand
  (no flag)       dry run: print what would change on each engine page
  --write         insert every 'on' section into gen/<page>.json after its anchor section, remove every 'off' one
Pages built by hand (telecom, fashion, food, cars, education) are listed and left alone: they take the section in phase 5.
Nothing is published: the monthly release (and Assaf's approval by email) does that."""
import json, os, sys, glob, re, argparse
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ENGINE = {'transport.html': ('tp', 'price'), 'water.html': ('wa', 'tariff'), 'food-producers.html': ('ag', 'costs'), 'media.html': ('md', 'shift'),
          'construction.html': ('cn', 'geo'), 'logistics-imports.html': ('lg', 'trade'), 'wholesale.html': ('ws', 'use'), 'business-services.html': ('bs', 'jobs'),
          'hitech.html': ('hi', 'exp'), 'government.html': ('gv', 'fiscal'), 'nonbank-credit.html': ('nb', 'map'), 'energy.html': ('en', 'mix')}
AFTER = {'w2_hitech_rnd': 'fx', 'w1_construction_sales_map': 'x_w1_construction_sales', 'w1_media_by_channel': 'x_w1_media_adprice', 'w1_bs_vacancies_by_industry': 'x_w1_bs_vacancies', 'w2_energy_by_sector': 'x_w2_energy_final', 'w2_energy_per_household': 'x_w2_energy_by_sector', 'w1_bs_vacancies_by_occupation': 'x_w1_bs_vacancies', 'w2_business_debt_by_industry': 'x_w2_nonbank_govdebt', 'w4_gov_pension_liab': 'x_w2_gov_debt', 'w4_gov_pension_flow': 'x_w4_gov_pension_liab', 'w4_gov_pension_horizon': 'x_w4_gov_pension_flow', 'w4_gov_pension_groups': 'x_w4_gov_pension_horizon', 'w4_gov_pension_retired': 'x_w4_gov_pension_groups', 'w4_gov_pension_recipients': 'x_w4_gov_pension_retired'}  # R&D goes after the last chart, before the hidden angles
ORDER = ['w1_bs_unemployed_vs_vacancies', 'w1_bs_vacancies', 'w1_bs_vacancies_by_occupation', 'w1_bs_vacancies_by_industry', 'w1_construction_sales', 'w1_construction_sales_map',
         'w1_media_adprice', 'w1_media_by_channel', 'w2_energy_final', 'w2_energy_by_sector', 'w2_energy_per_household', 'w2_nonbank_govdebt', 'w2_business_debt_by_industry', 'w1_hitech_monthly', 'w2_hitech_rnd', 'w4_gov_pension_liab', 'w4_gov_pension_flow', 'w4_gov_pension_horizon', 'w4_gov_pension_groups', 'w4_gov_pension_retired', 'w4_gov_pension_recipients']
MAP_OK = None  # phase 5 (19.12.2026): rMap is in the engine core, so every engine page can carry a map
ap = argparse.ArgumentParser(); ap.add_argument('--decide'); ap.add_argument('--set', nargs=2); ap.add_argument('--write', action='store_true'); A = ap.parse_args()
D = os.path.join(ROOT, 'gen', 'additions'); ADD = {os.path.basename(f)[:-5]: f for f in glob.glob(os.path.join(D, '*.json')) if not os.path.basename(f).startswith('_')}
def setst(i, st):
    a = json.load(open(ADD[i], encoding='utf8')); a['status'] = st; json.dump(a, open(ADD[i], 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(f'{i}: {st}')
if A.set: setst(A.set[0], A.set[1])
if A.decide:
    for line in open(A.decide, encoding='utf8'):
        m = re.match(r'\s*(w\d_[\w]+)\s*:\s*([VX-])', line)
        if m and m[1] in ADD and m[2] != '-': setst(m[1], 'on' if m[2] == 'V' else 'off')
todo = {}
for i, f in sorted(ADD.items()):
    a = json.load(open(f, encoding='utf8'))
    if a['page'] not in ENGINE: print(f'{i}: {a["status"]} · {a["page"]} is hand-built, enters in phase 5'); continue
    todo.setdefault(ENGINE[a['page']][0], []).append(a)
for pid, L in todo.items():
    p = os.path.join(ROOT, 'gen', pid + '.json'); g = json.load(open(p, encoding='utf8')); ids = [s.get('id') for s in g['sections']]; changed = False
    L.sort(key=lambda a: (ORDER.index(a['id']) if a['id'] in ORDER else 99, a['id'])); last = {}
    for a in L:
        sid = a['section']['id']; here = sid in ids
        if a['status'] == 'on' and not here:
            anchor = AFTER.get(a['id'], ENGINE[a['page']][1])
            if anchor not in ids: anchor = ENGINE[a['page']][1]  # its partner section was not added
            k = ids.index(last.get(anchor, anchor)) + 1; last[anchor] = sid  # several sections on one anchor keep ORDER
            sec = {k2: v for k2, v in a['section'].items()}; sec['nav'] = a['section']['title'][:18]
            if sec['type'] == 'map' and MAP_OK is not None and pid not in MAP_OK:  # this page's engine has no map renderer: ship the district table
                sec = {'type': 'table', 'id': sid, 'nav': sec['nav'], 'title': sec['title'], 'sub': re.sub(r'\s*מפת מחוזות.*$', '', sec['sub']) + ' מפת המחוזות תיכנס כשהמנוע של הדף יתמוך במפות.',
                       'cols': [dict(c, pct=False) if c.get('pct') else c for c in sec['cols']], 'rows': [{k3: v3 for k3, v3 in r.items() if k3 != 'k'} for r in sec['rows']], 'total': sec['total'], 'cap': sec['cap'], 'read': sec['read']}
            g['sections'].insert(k, sec); ids.insert(k, sid); changed = True; print(f'{pid}: + {sid} after {anchor}')
        elif a['status'] == 'off' and here:
            g['sections'] = [s for s in g['sections'] if s.get('id') != sid]; ids.remove(sid); changed = True; print(f'{pid}: − {sid}')
        else: print(f'{pid}: {sid} {a["status"]}, no change')
    if changed and A.write: open(p, 'w', encoding='utf8').write(json.dumps(g, ensure_ascii=False, indent=1) + ('\n' if open(p, encoding='utf8').read().endswith('\n') else '')); print(f'{pid}: written')
    elif changed: print(f'{pid}: dry run, not written (--write to apply)')
