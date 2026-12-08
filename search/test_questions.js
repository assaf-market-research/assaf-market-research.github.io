/* Regression gate for the site search. node search/test_questions.js INDEX.json [--baseline FILE] [--write-baseline FILE]
   Hand questions (questions.tsv) + generated ones from KPI labels, plain and with one typo. Exit 1 if any baseline pass now fails. */
const fs = require('fs'), path = require('path');
const { amrSearch } = require('./amr-search.js');
const idx = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const arg = k => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const titles = {}; idx.forEach(i => { if (i.k === 'p') titles[i.p] = i.t; });
const Q = fs.readFileSync(path.join(__dirname, 'questions.tsv'), 'utf8').split('\n').filter(Boolean).map(l => { const [q, p, t] = l.split('\t'); return { q, p: p === '-' ? null : p.split('|').map(x => x + '.html'), t: (t || '').split('|'), src: 'hand' }; });
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const typo = s => { const ws = s.split(' '); const cand = ws.map((w, i) => [w, i]).filter(([w]) => w.length >= 5 && /^[א-ת]+$/.test(w)); if (!cand.length) return null; const [w, i] = cand[Math.floor(rnd() * cand.length)]; const k = 1 + Math.floor(rnd() * (w.length - 2)); ws[i] = w.slice(0, k) + w[k + 1] + w[k] + w.slice(k + 2); return ws.join(' '); };
const byPage = {};
idx.filter(i => i.k === 'k' && /\d/.test(i.v || '') && i.t.length > 6 && !/^(עוגן|גודל השוק)/.test(i.t)).forEach(i => { (byPage[i.p] = byPage[i.p] || []).push(i); });
const head = s => s.replace(/[()]/g, ' ').replace(/,.*$/, '').trim(); const pagesOf = {}; idx.filter(i => i.k === 'k').forEach(i => { (pagesOf[head(i.t)] = pagesOf[head(i.t)] || new Set()).add(i.p); });
Object.keys(byPage).sort().forEach(p => byPage[p].filter(i => pagesOf[head(i.t)].size === 1).slice(0, 3).forEach(i => {
  const q = i.t.replace(/[()]/g, ' ').replace(/,.*$/, ''); Q.push({ q, p: [p], t: [i.t], src: 'kpi' });
  const tq = typo(q); if (tq) Q.push({ q: tq, p: [p], t: [i.t], src: 'typo' });
}));
const res = Q.map(x => {
  const r = amrSearch(idx, x.q, 3); const b = r.best[0];
  let ok;
  if (!x.p) ok = r.none;
  else ok = !!b && x.p.includes(b.it.p) && [b.it.t, b.it.s, b.pick, b.it.v].some(s => s && x.t.some(e => s.includes(e)));
  return { ...x, ok, got: b ? b.it.p.replace('.html', '') + ' | ' + b.it.t : 'NONE' };
});
const by = {}; res.forEach(r => { by[r.src] = by[r.src] || [0, 0]; by[r.src][1]++; if (r.ok) by[r.src][0]++; });
console.log('TOTAL', res.filter(r => r.ok).length + '/' + res.length, JSON.stringify(by));
res.filter(r => !r.ok).forEach(r => console.log('FAIL [' + r.src + '] ' + r.q + '  => expected ' + (r.p || 'NONE') + ' / ' + [].concat(r.t).join('|') + '  got ' + r.got));
const wb = arg('--write-baseline'); if (wb) fs.writeFileSync(wb, JSON.stringify(res.filter(r => r.ok).map(r => r.q), null, 0));
const bl = arg('--baseline'); if (bl && fs.existsSync(bl)) { const pass = new Set(JSON.parse(fs.readFileSync(bl, 'utf8'))); const reg = res.filter(r => pass.has(r.q) && !r.ok); if (reg.length) { console.log('REGRESSIONS', reg.length); reg.forEach(r => console.log('  REG ' + r.q)); process.exit(1); } console.log('no regressions against baseline'); }
