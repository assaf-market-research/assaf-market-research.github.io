/* Assaf Market Research — fetch core (phase 2, 09.12.2026)
 * One file, two runtimes:
 *   - Node 18+ (GitHub Actions or any machine with access):  node scripts/fetch/run.cjs
 *   - the built-in browser, when the cloud is blocked: inject this file's text, then
 *     `await AMRFetch.runAll(config)` and save the returned JSON to gen/fetch_result.json.
 * It only READS public APIs and returns the latest period per series. It never edits a page.
 * Lessons built in: a real CSV parser (quoted commas broke BFR_99), periods validated as dates,
 * one retry, every failure reported with its reason instead of being skipped.
 */
(function (root) {
  const BOI = 'https://edge.boi.gov.il/FusionEdgeServer/sdmx/v2/data/dataflow/BOI.STATISTICS/';
  const CBS_PRICE = 'https://api.cbs.gov.il/index/data/price';
  const CBS_SERIES = 'https://apis.cbs.gov.il/series/data/list';
  const CKAN = 'https://data.gov.il/api/3/action/';

  // RFC 4180 CSV: quotes, doubled quotes, commas and newlines inside quotes
  function parseCSV(text) {
    const rows = []; let row = [], f = '', q = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (q) {
        if (c === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; }
        else f += c;
      } else if (c === '"') q = true;
      else if (c === ',') { row.push(f); f = ''; }
      else if (c === '\n' || c === '\r') {
        if (c === '\r' && text[i + 1] === '\n') i++;
        row.push(f); f = ''; if (row.length > 1 || row[0] !== '') rows.push(row); row = [];
      } else f += c;
    }
    if (f !== '' || row.length) { row.push(f); rows.push(row); }
    if (!rows.length) return [];
    const h = rows[0];
    return rows.slice(1).map(r => Object.fromEntries(h.map((k, j) => [k, r[j]])));
  }

  // a period must look like 2026, 2026-11, 2026-Q3 or 2026-11-30; anything else means a broken read
  const PERIOD = /^(19|20)\d\d(-(0[1-9]|1[0-2])(-\d\d)?|-Q[1-4]|-S[12])?$/;
  const validPeriod = p => PERIOD.test(String(p || '').trim());
  const cmpPeriod = (a, b) => String(a).localeCompare(String(b));

  const TIMEOUT = 60000;
  async function get(url, as) {
    let last;
    for (let k = 0; k < 3; k++) {
      if (k) await new Promise(r => setTimeout(r, 5000 * k));   // edge.boi.gov.il drops a connection now and then: wait, then ask again
      try {
        // 22.12.2026: a server that accepts and never answers held a trial run for 7 minutes; the limit covers the body too
        const r = await fetch(url, { signal: AbortSignal.timeout(TIMEOUT) });
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return as === 'json' ? await r.json() : await r.text();
      } catch (e) { last = e.name === 'TimeoutError' ? new Error('אין תשובה תוך ' + TIMEOUT / 1000 + ' שניות') : new Error(e.message + (e.cause && e.cause.code ? ' (' + e.cause.code + ')' : '')); }
    }
    throw last;
  }

  // ---- Bank of Israel SDMX: last observation of every series in a flow, or of chosen series
  async function boi(s) {
    const url = BOI + s.flow + '/1.0?lastNObservations=' + (s.lastN || 1) + '&format=csv';
    const rows = parseCSV(await get(url, 'text'));
    if (!rows.length) throw new Error('תשובה ריקה');
    const bad = rows.filter(r => !validPeriod(r.TIME_PERIOD));
    if (bad.length) throw new Error(bad.length + ' שורות עם תקופה לא חוקית (קריאת CSV שבורה)');
    let use = rows;
    if (s.series) use = rows.filter(r => s.series.includes(r.SERIES_CODE));
    if (s.prefix) use = use.filter(r => r.SERIES_CODE.startsWith(s.prefix));
    if (s.freq) use = use.filter(r => r.FREQ === s.freq);
    if (!use.length) throw new Error('הסדרות לא נמצאו בזרם: ' + (s.series || [s.freq]).join(', '));
    const top = use.reduce((m, r) => (cmpPeriod(r.TIME_PERIOD, m.TIME_PERIOD) > 0 ? r : m), use[0]);
    const values = {};
    for (const r of use) values[r.SERIES_CODE] = { period: r.TIME_PERIOD, value: Number(r.OBS_VALUE) };
    return { last_period: top.TIME_PERIOD, n_series: use.length, values: s.series ? values : undefined, url };
  }

  // ---- CBS price indices
  async function cbsPrice(s) {
    const out = {};
    let top = '';
    for (const id of s.ids) {
      const url = CBS_PRICE + '?id=' + id + '&format=json&download=false&last=1';
      const j = await get(url, 'json');
      const d = (j.month && j.month[0] && j.month[0].date[0]) || (j.quarter && j.quarter[0] && j.quarter[0].date[0]);
      if (!d) throw new Error('מדד ' + id + ': אין תצפית');
      const p = d.year + '-' + String(d.month || (d.quarter * 3)).padStart(2, '0');
      out[id] = { period: p, value: d.currBase ? d.currBase.value : null };
      if (cmpPeriod(p, top) > 0) top = p;
    }
    return { last_period: top, n_series: s.ids.length, values: out, url: CBS_PRICE };
  }

  // ---- CBS series database (apis.cbs.gov.il)
  // the CBS series API writes every period as YYYY-MM: a year as 2025-01, a quarter as its last month (2026-06 = Q2)
  function cbsPeriod(tp, freq) {
    const m = String(tp).match(/^(\d{4})-?(\d{2})/); if (!m) return String(tp);
    if (freq === 'שנה') return m[1];
    if (freq === 'רבע') return m[1] + '-Q' + Math.ceil(Number(m[2]) / 3);
    return m[1] + '-' + m[2];
  }
  async function cbsSeries(s) {
    // the series API returns at most 10 series per call, silently (18.12.2026: 12 and 28 ids came back short): ask in chunks
    const url = CBS_SERIES + '?id=' + s.ids.join(',') + '&format=json&download=false&last=1';
    const list = [];
    for (let k = 0; k < s.ids.length; k += 10) {
      const ids = s.ids.slice(k, k + 10); let got = [];
      // the server sometimes answers empty, or a series without its observation: retry the chunk (up to 4 tries)
      for (let t = 0; t < 4; t++) {
        let j = null; try { j = await get(CBS_SERIES + '?id=' + ids.join(',') + '&format=json&download=false&last=1', 'json'); } catch (e) { if (t === 3) throw e; }
        got = (j && j.DataSet && j.DataSet.Series) || [];
        const full = ids.every(id => got.some(x => String(x.id) === String(id) && x.obs && x.obs.length));
        if (full) break;
        await new Promise(r => setTimeout(r, 1500 * (t + 1)));
      }
      list.push(...got);
    }
    const out = {}; let top = '', upd = '';
    for (const ser of list) {
      const o = ser.obs && ser.obs[ser.obs.length - 1];
      const p = o ? cbsPeriod(o.TimePeriod, ser.time && ser.time.name) : null;
      out[ser.id] = { period: p, value: o ? Number(o.Value) : null, updated: ser.update };
      if (p && cmpPeriod(p, top) > 0) top = p;
      if (ser.update > upd) upd = ser.update;
    }
    const missing = s.ids.filter(id => !out[id] || !out[id].period);
    if (missing.length) throw new Error('סדרות בלי תצפית: ' + missing.join(', '));
    return { last_period: top, source_updated: upd, n_series: list.length, values: out, url };
  }

  // ---- data.gov.il CKAN: dataset modified date, or the max of a period field in a resource
  const ckanPeriod = v => { const t = String(v).trim(); const m = t.match(/^(\d{4})(\d{2})$/); return m ? m[1] + '-' + m[2] : t; };
  async function ckan(s) {
    if (s.resource && s.sum_field) {   // reproduction check: total of one field under filters
      const url = CKAN + 'datastore_search?resource_id=' + s.resource + '&limit=5000&filters=' + encodeURIComponent(JSON.stringify(s.filters || {}));
      const j = await get(url, 'json');
      if (!j.success) throw new Error('CKAN: ' + JSON.stringify(j.error || {}).slice(0, 120));
      const recs = j.result.records;
      if (j.result.total > recs.length) throw new Error('יותר מ-5000 רשומות, הסכום חלקי');
      const total = recs.reduce((a, r) => a + Number(r[s.sum_field] || 0), 0);
      return { last_period: s.period || null, value: Math.round(total * 10) / 10, n_records: recs.length, url };
    }
    if (s.resource && s.period_field) {
      const url = CKAN + 'datastore_search?resource_id=' + s.resource + '&limit=1&sort=' + encodeURIComponent(s.period_field + ' desc') +
        (s.filters ? '&filters=' + encodeURIComponent(JSON.stringify(s.filters)) : '');
      const j = await get(url, 'json');
      if (!j.success) throw new Error('CKAN: ' + JSON.stringify(j.error || {}).slice(0, 120));
      const r = j.result.records[0];
      if (!r) throw new Error('אין רשומות');
      return { last_period: ckanPeriod(r[s.period_field]), n_records: j.result.total, url };
    }
    const url = CKAN + 'package_show?id=' + s.dataset;
    const j = await get(url, 'json');
    if (!j.success) throw new Error('CKAN: מאגר לא נמצא');
    const res = j.result.resources || [];
    const mod = [j.result.metadata_modified].concat(res.map(r => r.last_modified || r.metadata_modified || r.created)).filter(Boolean).sort().pop();
    // a dataset that adds one file a year (audited reports 2024, 2025 …): the newest year in a resource name is the period
    const years = res.map(r => (String(r.name).match(/20\d\d/g) || []).map(Number)).flat();
    const lp = s.period_from_names && years.length ? String(Math.max(...years)) : null;
    return { last_period: lp, modified: String(mod).slice(0, 10), n_resources: res.length, url };
  }

  // lesson 09.12.2026 (Hof HaSharon): a row with an empty key field may only be assigned through an explicit,
  // reviewed map; any blank that is not in the map stops the run instead of being guessed
  async function ckanBlank(s) {
    const url = CKAN + 'datastore_search?resource_id=' + s.resource + '&limit=5000&fields=' + encodeURIComponent(s.name_field + ',' + s.key_field);
    const j = await get(url, 'json');
    if (!j.success) throw new Error('CKAN: ' + JSON.stringify(j.error || {}).slice(0, 120));
    const blanks = [...new Set(j.result.records.filter(r => !String(r[s.key_field] || '').trim()).map(r => r[s.name_field]))];
    const unmapped = blanks.filter(n => !(n in (s.explicit_map || {})));
    if (unmapped.length) throw new Error('שורות בלי ' + s.key_field + ' שלא במפה המפורשת: ' + unmapped.join(', ') + ' — לשייך ידנית ולאשר');
    return { last_period: null, blanks, mapped: blanks.map(n => n + '→' + s.explicit_map[n]), n_records: j.result.total, url };
  }

  // ---- Eurostat Comext (EU trade in goods, DS-045409) and BIS: last period, the source's own update date, and the
  // values the site shows (22.12.2026). Both bodies revise old periods, so compare.py reports a revision instead of failing.
  const COMEXT = 'https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/';
  const BISAPI = 'https://stats.bis.org/api/v2/data/dataflow/BIS/';
  function observations(text, dims) {
    const rows = parseCSV(text).filter(r => r.OBS_VALUE !== '' && r.OBS_VALUE !== undefined && r.OBS_VALUE !== 'NaN');
    if (!rows.length) throw new Error('תשובה ריקה');
    const miss = dims.concat('TIME_PERIOD').filter(d => !(d in rows[0]));
    if (miss.length) throw new Error('עמודות חסרות בתשובה: ' + miss.join(', '));
    const bad = rows.filter(r => !validPeriod(r.TIME_PERIOD) || !isFinite(Number(r.OBS_VALUE)));
    if (bad.length) throw new Error(bad.length + ' שורות לא חוקיות');
    return rows;
  }
  function summary(rows, dims, url) {
    const values = {}; let top = '';
    for (const r of rows) {
      (values[dims.map(d => r[d]).join('|')] ||= {})[r.TIME_PERIOD] = Number(r.OBS_VALUE);
      if (cmpPeriod(r.TIME_PERIOD, top) > 0) top = r.TIME_PERIOD;
    }
    // a period counts only when every series of the check has it: a half-published month is not a new month
    const lasts = Object.values(values).map(v => Object.keys(v).sort(cmpPeriod).pop()).sort(cmpPeriod);
    return { last_period: lasts[0], top_period: top, n_series: lasts.length, values, url };
  }
  const COMEXT_DIMS = ['freq', 'reporter', 'product', 'flow', 'indicators'];
  async function comext(s) {
    const url = COMEXT + s.key + '?startPeriod=' + s.start + '&format=SDMX-CSV';
    const rows = observations(await get(url, 'text'), COMEXT_DIMS);
    const m = String(rows[0]['LAST UPDATE'] || '').match(/^(\d\d)\/(\d\d)\/(\d\d)/);
    return Object.assign(summary(rows, COMEXT_DIMS, url), m ? { source_updated: '20' + m[3] + '-' + m[2] + '-' + m[1] } : {});
  }
  async function bis(s) {
    const url = BISAPI + s.flow + '/' + s.key + '?startPeriod=' + s.start + '&format=csv';
    return summary(observations(await get(url, 'text'), s.dims), s.dims, url);
  }

  const KINDS = { boi, cbs_price: cbsPrice, cbs_series: cbsSeries, ckan, ckan_blank: ckanBlank, comext, bis };

  async function runOne(s) {
    const t0 = Date.now();
    if (s.status === 'discontinued') return { id: s.id, ok: true, skipped: 'הסדרה הופסקה במקור', ms: 0 };
    try {
      const r = await KINDS[s.kind](s);
      return Object.assign({ id: s.id, ok: true, ms: Date.now() - t0 }, r);
    } catch (e) {
      return { id: s.id, ok: false, error: String(e.message || e), ms: Date.now() - t0 };
    }
  }

  async function runAll(cfg, only) {
    const list = cfg.series.filter(s => !only || only.includes(s.id));
    const results = [];
    for (const s of list) {   // sequential: polite to government servers
      const r = await runOne(s); results.push(r);
      if (typeof window === 'undefined') console.log((r.ok ? 'ok   ' : 'FAIL ') + s.id + ' ' + r.ms + 'ms' + (r.ok ? '' : ' ' + r.error));
    }
    return { ran_at: new Date().toISOString(), runtime: typeof window === 'undefined' ? 'node' : 'browser', results };
  }

  const api = { parseCSV, validPeriod, observations, summary, get, COMEXT, BISAPI, COMEXT_DIMS, runOne, runAll, KINDS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.AMRFetch = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
