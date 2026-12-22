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

// 22.12.2026, Eurostat / BIS: a month that only part of the series has is not a new month; a broken answer stops the read
const D = ['REF_AREA'], ex = 'REF_AREA,TIME_PERIOD,OBS_VALUE\nIL,2026-10,1\nIL,2026-11,2\nUS,2026-10,3\nUS,2026-11,NaN\n';
const sm = c.summary(c.observations(ex, D), D, '');
t('a half-published period is not reported as new', sm.last_period === '2026-10' && sm.top_period === '2026-11');
const throws = f => { try { f(); return false; } catch (e) { return true; } };
t('an empty answer stops the read', throws(() => c.observations('REF_AREA,TIME_PERIOD,OBS_VALUE\n', D)));
t('a missing column stops the read', throws(() => c.observations('X,TIME_PERIOD,OBS_VALUE\n1,2026-10,1\n', D)));
process.exit(fail ? 1 : 0);
