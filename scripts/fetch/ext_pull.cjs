#!/usr/bin/env node
/* Full monthly pull of the external sources (22.12.2026): Eurostat Comext, BIS, fuel, customs and exchange rates.
 * node scripts/fetch/ext_pull.cjs  → gen/ext_pull.json, then: python3 scripts/fetch/ext_check.py
 * Read-only. Each part succeeds or fails on its own; a failed part is reported and never filled from the old data. */
const fs = require('fs'), path = require('path');
const c = require('./core.cjs');
const GEN = path.join(__dirname, '..', '..', 'gen');
const IND = { V: 'VALUE_IN_EUROS', Q: 'QUANTITY_IN_100KG' }, IND_BACK = { VALUE_IN_EUROS: 'V', QUANTITY_IN_100KG: 'Q' };
const chapters = Array.from({ length: 97 }, (_, i) => String(i + 1).padStart(2, '0')).filter(x => x !== '77');
const chunks = (a, n) => Array.from({ length: Math.ceil(a.length / n) }, (_, i) => a.slice(i * n, i * n + n));

async function comext(cfg) {
  const out = {}; let updated = '';
  for (const q of cfg.comext) {
    const rep = q.rep === 'E' ? 'EU27_2020' : cfg.ms;
    const ind = q.ind.split('+').map(i => IND[i]).join('+');
    for (const p of chunks(q.products === 'chapters' ? chapters : q.products.split('+'), 24)) {
      const url = c.COMEXT + [q.freq, rep, 'IL', p.join('+'), q.flow, ind].join('.') + '?startPeriod=' + q.start + '&format=SDMX-CSV';
      const rows = c.observations(await c.get(url, 'text'), c.COMEXT_DIMS);
      updated = rows[0]['LAST UPDATE'] || updated;
      for (const r of rows) {
        const k = [r.freq, r.reporter === 'EU27_2020' ? 'E' : r.reporter, r.product, r.flow, IND_BACK[r.indicators]].join('|');
        const s = (out[k] ||= {}), v = Number(r.OBS_VALUE);
        if (r.TIME_PERIOD in s && s[r.TIME_PERIOD] !== v) throw new Error('שני ערכים שונים ל-' + k + ' ' + r.TIME_PERIOD);
        s[r.TIME_PERIOD] = v;
      }
    }
  }
  return { updated, series: out };
}
async function bis(cfg) {
  const out = {};
  for (const [n, q] of Object.entries(cfg.bis)) {
    const rows = c.observations(await c.get(c.BISAPI + q.flow + '/' + q.key + '?startPeriod=' + q.start + '&format=csv', 'text'), q.dims);
    out[n] = rows.map(r => q.dims.map(d => r[d]).concat(r.TIME_PERIOD, r.OBS_VALUE));
  }
  return out;
}
async function ckanRows(id) {
  const rows = [];
  for (;;) {
    const j = await c.get('https://data.gov.il/api/3/action/datastore_search?resource_id=' + id + '&limit=10000&sort=' + encodeURIComponent('_id asc') + '&offset=' + rows.length, 'json');
    if (!j.success) throw new Error('CKAN: ' + JSON.stringify(j.error || {}).slice(0, 120));
    rows.push(...j.result.records);
    if (rows.length >= j.result.total) return rows;
    if (!j.result.records.length) throw new Error('הטבלה נקטעה: ' + rows.length + ' מתוך ' + j.result.total);
  }
}
async function fx(cfg) {
  const out = {};
  for (const [cur, code] of Object.entries(cfg.fx.series)) {
    const url = 'https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/EXR/1.0/' + code + '.D.' + cur + '.ILS.ILS.OF00?startperiod=' + cfg.fx.start + '&format=csv';
    const rows = c.parseCSV(await c.get(url, 'text')).filter(r => r.OBS_VALUE && r.SERIES_CODE === code);
    if (!rows.length || rows.some(r => !c.validPeriod(r.TIME_PERIOD))) throw new Error('שער ' + cur + ': תשובה לא תקינה');
    out[cur] = Object.fromEntries(rows.map(r => [r.TIME_PERIOD, Number(r.OBS_VALUE)]));
  }
  return out;
}
(async () => {
  const cfg = JSON.parse(fs.readFileSync(path.join(GEN, 'ext', 'pull.json'), 'utf8'));
  const res = { pulled: new Date().toISOString().slice(0, 10), errors: {} };
  const parts = { comext, bis, fx };
  for (const [n, id] of Object.entries(cfg.ckan)) parts[n] = () => ckanRows(id);
  for (const [n, f] of Object.entries(parts)) {
    try { res[n] = await f(cfg); console.log('OK  ', n); } catch (e) { res.errors[n] = String(e.message || e); console.log('FAIL', n, res.errors[n]); }
  }
  fs.writeFileSync(path.join(GEN, 'ext_pull.json'), JSON.stringify(res));
  console.log('wrote gen/ext_pull.json · failed parts ' + Object.keys(res.errors).length);
})();
