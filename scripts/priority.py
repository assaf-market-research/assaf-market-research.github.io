#!/usr/bin/env python3
"""Phase 3: build the monthly cycle queue from gen/registry.json.

Order (fixed): tier 1 (BoI, CBS) → tier 2 (other official) → companies → research → press.
Inside each part: score = importance × min(dashboards, 3) × overdue, where overdue = days since the
last check / days in the cadence, capped at 2; a source never checked against the source gets 2.
Known-stale and broken sources lead their part.
Overrides: tiers 1 and 2 are checked in full every cycle; a source deferred last cycle goes first and is
never deferred twice; the upgrade queue (headline figures on tier 4–5 or no source) is listed apart;
5 existing figures are re-checked at random (seeded by the cycle date, so a rerun gives the same sample).
Usage: python3 scripts/priority.py [dd.mm.yyyy]  → gen/cycle_queue.json, prints the plan.
"""
import datetime as dt, json, os, random, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GEN = os.path.join(ROOT, 'gen')
CAD_DAYS = {'monthly': 30, 'quarterly': 91, 'annual': 365, 'once': None}
PART = [('T1', 'בנק ישראל והלמ"ס'), ('T2', 'רשמי אחר'), ('CO', 'חברות'), ('RS', 'מחקר'), ('PR', 'עיתונות')]
CAP = {'CO': 80, 'RS': 30, 'PR': 100}   # per-cycle budget; T1/T2 have none (always in full) 🟠 estimate


def part_of(s):
    if s['tier'] == 1: return 'T1'
    if s['tier'] == 2: return 'T2'
    return {'company': 'CO', 'research': 'RS', 'press': 'PR'}.get(s['family'], 'T2' if s['family'] in ('gov', 'api') else 'RS')


def ddate(x):
    try: return dt.datetime.strptime(x, '%d.%m.%Y').date()
    except (TypeError, ValueError): return None


def overdue(s, today):
    last = ddate(s.get('last_checked'))
    days = CAD_DAYS.get(s.get('cadence'))
    if last is None: return 2.0
    if not days: return 0.0
    return min(2.0, (today - last).days / days)


def main():
    cycle = ddate(sys.argv[1]) if len(sys.argv) > 1 else None
    today = dt.date.today()
    if cycle is None:   # next 17th
        cycle = today.replace(day=17) if today.day <= 17 else (today.replace(day=1) + dt.timedelta(days=32)).replace(day=17)
    reg = json.load(open(os.path.join(GEN, 'registry.json'), encoding='utf8'))['sources']
    prev_p = os.path.join(GEN, 'cycle_queue.json')
    prev = json.load(open(prev_p, encoding='utf8')) if os.path.exists(prev_p) else {}
    deferred_before = set(prev.get('deferred', []))
    due, skipped = [], {'closed': 0, 'not_due': 0}
    for s in reg:
        if s['status'] == 'closed': skipped['closed'] += 1; continue
        nd = ddate(s.get('next_due'))
        p = part_of(s)
        if p in ('T1', 'T2') or s['status'] in ('broken', 'stale', 'needs_date') or s['id'] in deferred_before or (nd and nd <= cycle):
            sc = s['importance'] * min(len(s['dashboards']), 3) * overdue(s, cycle)
            due.append({'id': s['id'], 'part': p, 'score': round(sc, 2), 'status': s['status'], 'importance': s['importance'],
                        'carried': s['id'] in deferred_before, 'label': s['label'][:120], 'how': s.get('fetch_status') and 'api' or s['family']})
        else:
            skipped['not_due'] += 1
    queue, deferred = [], []
    for code, name in PART:
        items = sorted([x for x in due if x['part'] == code], key=lambda x: (not x['carried'], x['status'] not in ('broken', 'stale'), -x['score'], x['label']))
        cap = CAP.get(code)
        take = items if cap is None else [x for x in items if x['carried']] + [x for x in items if not x['carried']][:max(0, cap - sum(x['carried'] for x in items))]
        ids = {x['id'] for x in take}
        deferred += [x['id'] for x in items if x['id'] not in ids]
        for i, x in enumerate(take, 1): x['order'] = f'{code}-{i:03d}'
        queue += take
    upg = json.load(open(os.path.join(GEN, 'upgrade_queue.json'), encoding='utf8'))['items']
    rng = random.Random(cycle.isoformat())
    pool = [s for s in reg if s['check_kind'] == 'מול המקור' and s['importance'] >= 2]
    sample = [{'id': s['id'], 'label': s['label'][:120]} for s in rng.sample(pool, min(5, len(pool)))]
    out = {'cycle': cycle.strftime('%d.%m.%Y'), 'built': today.strftime('%d.%m.%Y'), 'queue': queue, 'deferred': deferred,
           'upgrade_queue': upg, 'verification_sample': sample, 'skipped': skipped,
           'counts': {code: sum(1 for x in queue if x['part'] == code) for code, _ in PART}}
    json.dump(out, open(prev_p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('cycle', out['cycle'], 'queue', len(queue), out['counts'], 'deferred', len(deferred), 'skipped', skipped,
          'upgrade', len(upg), 'sample', len(sample))
    for x in queue[:12]: print(' ', x['order'], x['score'], x['status'], x['label'][:70])


if __name__ == '__main__':
    main()
