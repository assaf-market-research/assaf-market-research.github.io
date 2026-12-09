#!/usr/bin/env node
/* Node runner (GitHub Actions or any machine that reaches the government APIs).
 * node scripts/fetch/run.cjs [id ...]  → gen/fetch_result.json, then: python3 scripts/fetch/compare.py
 * Read-only: it never edits a page and never commits. */
const fs = require('fs'), path = require('path');
const core = require('./core.cjs');
const GEN = path.join(__dirname, '..', '..', 'gen');
(async () => {
  const cfg = JSON.parse(fs.readFileSync(path.join(GEN, 'api_series.json'), 'utf8'));
  const only = process.argv.slice(2);
  const res = await core.runAll(cfg, only.length ? only : null);
  const bad = res.results.filter(r => !r.ok);
  // a partial or fully failed run never overwrites the last good result (lesson 09.12.2026: a blocked
  // cloud run replaced the browser run's file); it is written beside it for the report
  const target = (only.length || bad.length === res.results.length) ? 'fetch_result.partial.json' : 'fetch_result.json';
  fs.writeFileSync(path.join(GEN, target), JSON.stringify(res, null, 1));
  console.log('wrote gen/' + target);
  console.log(`ran ${res.results.length} · failed ${bad.length}`);
  for (const b of bad) console.log('FAIL', b.id, b.error);
  // network failures from outside Israel are reported, not fatal: the report says "לא אומת"
})();
