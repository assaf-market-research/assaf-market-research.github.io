#!/usr/bin/env node
/* Regression tests for the fetch core. Each test names the lesson it guards (gen/lessons.json).
 * node scripts/fetch/test_core.cjs  → exit 1 on any failure. */
const c = require('./core.cjs');
let fail = 0;
const t = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) fail++; };

// BFR_99, 09.12.2026: a naive split(',') broke on a quoted comment with commas and shifted TIME_PERIOD
const csv = 'SERIES_CODE,COMMENTS,TIME_PERIOD,OBS_VALUE\nA1,"כולל בנקים, חברות כרטיסי אשראי, ""ואחרים""",2026-Q2,12.5\nA2,,2026-Q1,3\n';
const rows = c.parseCSV(csv);
t('quoted commas keep the period in its column', rows.length === 2 && rows[0].TIME_PERIOD === '2026-Q2' && rows[0].OBS_VALUE === '12.5');
t('doubled quotes unescape', rows[0].COMMENTS.endsWith('"ואחרים"'));
const naive = csv.split('\n')[1].split(',');
t('the old naive split would have failed (guard is meaningful)', !c.validPeriod(naive[2]));
t('valid periods accepted', ['2026', '2026-11', '2026-Q3', '2026-12-09', '2026-S1'].every(c.validPeriod));
t('broken periods rejected', ['ש"ח', '2026-13', ' חברות', ''].every(p => !c.validPeriod(p)));
process.exit(fail ? 1 : 0);
