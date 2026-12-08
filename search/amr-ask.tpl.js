/* amr-ask v0.2 (prototype): one script for every page. Puts the question bar under the page header,
   a floating "שאל" button when the bar is out of view, and resolves ?go= deep links on arrival. */
__ENGINE__
(function () {
  'use strict';
  if (window.__amrAsk) return; window.__amrAsk = 1;
  let IDX = null, LOADING = null;
  const loadIdx = () => LOADING || (LOADING = fetch('amr-index.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(j => (IDX = j)));
  const PAGES = __PAGES__;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const KIND = { f: 'כרטיס', k: 'מדד', r: 'שורה בטבלה', h: 'סעיף' };
  const CSS = `
.amr-ask{direction:rtl;margin:12px auto 14px;max-width:1240px;padding:12px 14px;border:1px solid var(--bd,rgba(255,255,255,.14));border-radius:12px;background:var(--card3,var(--card,rgba(255,255,255,.04)));font-family:inherit;box-sizing:border-box;width:calc(100% - 24px)}
.amr-ask form{display:flex;gap:8px;align-items:center}
.amr-ask label{font-weight:600;font-size:14px;color:var(--ink,#eee);white-space:nowrap}
.amr-ask input{flex:1;min-width:0;height:40px;padding:0 12px;border-radius:9px;border:1px solid var(--bd-control,rgba(255,255,255,.22));background:var(--bg2,rgba(0,0,0,.25));color:var(--ink,#eee);font:inherit;font-size:15px}
.amr-ask input:focus{outline:2px solid #d2af7c;outline-offset:1px}
.amr-ask button[type=submit]{height:40px;padding:0 16px;border-radius:9px;border:0;background:#d2af7c;color:#1b1f27;font:inherit;font-weight:600;cursor:pointer}
.amr-ask-scope{font-size:11.5px;color:var(--mut,#9aa3b2);margin-top:6px}
.amr-ask-out:empty{display:none}.amr-ask-out{margin-top:10px}
.amr-ask-best{display:block;padding:12px 14px;border:1px solid #d2af7c;border-radius:10px;background:rgba(210,175,124,.08);color:var(--ink,#eee);text-decoration:none}
.amr-ask-best:hover,.amr-ask-more a:hover{background:rgba(210,175,124,.16)}
.amr-ask-lbl{font-size:12px;color:#d2af7c}.amr-ask-t{font-size:15px;font-weight:600;margin-top:2px}
.amr-ask-v{font-size:14px;margin-top:3px}.amr-ask-v b{font-size:20px;color:#d2af7c}
.amr-ask-w{font-size:12px;color:var(--mut,#9aa3b2);margin-top:4px}
.amr-ask-more{display:grid;gap:5px;margin-top:6px}
.amr-ask-more a{display:block;padding:8px 12px;border:1px solid var(--bd,rgba(255,255,255,.14));border-radius:9px;color:var(--ink2,#cfd5de);text-decoration:none;font-size:13px}
.amr-ask-none{padding:12px 14px;border:1px solid #e06c6c;border-radius:10px;background:rgba(224,108,108,.1);color:var(--ink,#eee);font-size:14px}
.amr-ask-x{background:none;border:0;color:var(--mut,#9aa3b2);cursor:pointer;font:inherit;font-size:12px;margin-top:6px;padding:0}
.amr-ask-fab{position:fixed;left:16px;bottom:16px;z-index:9999;height:46px;padding:0 16px;border-radius:23px;border:0;background:#d2af7c;color:#1b1f27;font:inherit;font-weight:700;font-size:14px;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.35);display:none}
.amr-ask-fab.on{display:block}
@media (max-width:600px){.amr-ask form{flex-wrap:wrap}.amr-ask label{width:100%}.amr-ask button[type=submit]{flex:0 0 auto}}`;
  function href(it) { const u = new URLSearchParams(); if (it.tab) u.set('tab', it.tab); u.set('go', it.k + ':' + it.t); if (it.s) u.set('in', it.s); return it.p + '?' + u.toString(); }
  function valHtml(v, pick) { if (!v) return ''; const parts = String(v).split(' · '); if (!pick) pick = parts.find(x => /\d/.test(x)) || ''; if (pick) { const rest = parts.filter(x => x !== pick); parts.length = 0; parts.push(pick, ...rest); } return esc(parts[0]).replace(/(₪?[\d.,]+%?(?:\s*(?:מיליארד|מיליון|אלף))?)/, '<b>$1</b>') + (parts.length > 1 ? ' · ' + esc(parts.slice(1).join(' · ')) : ''); }
  const fmtN = n => Number(n).toLocaleString('en-US', { maximumFractionDigits: 1 });
  function render(out, q) {
    q = (q || '').trim(); if (!q) { out.innerHTML = ''; return; }
    if (!IDX) { out.innerHTML = '<div class="amr-ask-w">טוען את מאגר הנתונים…</div>'; loadIdx().then(() => render(out, q)).catch(() => { out.innerHTML = '<div class="amr-ask-none" role="alert">לא הצלחתי לטעון את מאגר החיפוש. נסה לרענן את הדף.</div>'; }); return; }
    const r = amrSearch(IDX, q, 5);
    if (r.none) { logMiss(q); out.innerHTML = '<div class="amr-ask-none" role="status"><b>אין בידי תשובה על הנושא שנשאל.</b> לא מצאתי באתר נתון שעונה על "' + esc(q) + '".</div><button type="button" class="amr-ask-x">סגור</button>'; return; }
    const b = r.best[0];
    let h = '<a class="amr-ask-best" href="' + esc(href(b.it)) + '"><div class="amr-ask-lbl">התשובה הכי קרובה · ' + KIND[b.it.k] + '</div><div class="amr-ask-t">' + esc(b.it.t) + '</div>' + (b.calc ? '<div class="amr-ask-v"><b>' + fmtN(b.calc.a) + '</b> מתוך ' + fmtN(b.calc.b) + ' · <b>' + b.calc.pct.toFixed(1) + '%</b></div><div class="amr-ask-w">חישוב: ' + esc(b.calc.key) + ' של ' + esc(b.it.t) + ' ÷ ' + esc(b.calc.totL) + ' בטבלה "' + esc(b.it.s || '') + '". הסך הוא סך השורות בטבלה הזו, לא בהכרח כל השוק.</div>' : b.it.v ? '<div class="amr-ask-v">' + valHtml(b.it.v, b.pick) + '</div>' : '') + '<div class="amr-ask-w">' + esc(b.page) + (b.it.s ? ' · ' + esc(b.it.s) : '') + ' · פתח ←</div></a>';
    if (r.best.length > 1) h += '<div class="amr-ask-lbl" style="margin-top:8px">אולי התכוונת ל:</div><div class="amr-ask-more">' + r.best.slice(1).map(x => '<a href="' + esc(href(x.it)) + '">' + esc(x.it.t) + (x.it.v ? ' · ' + esc(x.pick || String(x.it.v).split(' · ')[0]) : '') + ' · ' + esc(x.page) + '</a>').join('') + '</div>';
    out.innerHTML = h + '<button type="button" class="amr-ask-x">סגור</button>';
  }
  const MK = 'amr.ask.miss.v1';
  function misses() { try { return JSON.parse(localStorage.getItem(MK) || '[]'); } catch (e) { return []; } }
  function logMiss(q) { try { const a = misses(); a.push({ q, d: new Date().toISOString().slice(0, 16), p: location.pathname.split('/').pop() }); localStorage.setItem(MK, JSON.stringify(a.slice(-300))); } catch (e) {} updMiss(); }
  function updMiss() { const el = document.getElementById('amrMiss'); if (!el) return; const n = misses().length; el.hidden = !n; el.textContent = 'שאלות שלא נענו במכשיר הזה: ' + n + ' · העתק את הרשימה'; }
  function copyMiss(el) {
    const txt = misses().map(m => m.d.replace('T', ' ') + ' | ' + m.p + ' | ' + m.q).join('\n');
    const done = ok => { el.textContent = ok ? 'הרשימה הועתקה. הדבק אותה לי בשיחה.' : 'ההעתקה נחסמה בדפדפן. הרשימה מוצגת מתחת, סמן והעתק.'; if (!ok) { const ta = document.createElement('textarea'); ta.value = txt; ta.rows = 6; ta.style.cssText = 'width:100%;margin-top:6px;direction:rtl'; el.after(ta); ta.select(); } setTimeout(updMiss, 4000); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(() => done(true), () => done(false)); else done(false);
  }
  function mount() {
    const st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    const box = document.createElement('section'); box.className = 'amr-ask'; box.setAttribute('aria-label', 'שאל שאלה על המשק');
    box.innerHTML = '<form role="search"><label for="amrAskQ">שאל שאלה על המשק</label><input id="amrAskQ" type="search" autocomplete="off" placeholder="למשל: כמה מוציאה משפחה על מזון בחודש?"><button type="submit">שאל</button></form><div class="amr-ask-out" aria-live="polite"></div><div class="amr-ask-scope">מחפש בכל ' + PAGES.length + ' הדפים של האתר. התשובה רק מנתוני האתר, בלי ניחוש. <button type="button" id="amrMiss" class="amr-ask-x" hidden></button></div>';
    const head = document.querySelector('body > header, header.top, .top');
    if (head && head.parentNode) head.parentNode.insertBefore(box, head.nextSibling); else document.body.insertBefore(box, document.body.firstChild);
    const f = box.querySelector('form'), q = box.querySelector('input'), out = box.querySelector('.amr-ask-out');
    f.addEventListener('submit', e => { e.preventDefault(); render(out, q.value); });
    q.addEventListener('focus', () => { loadIdx().catch(() => {}); }, { once: true });
    out.addEventListener('click', e => { if (e.target.classList.contains('amr-ask-x')) { out.innerHTML = ''; } });
    box.querySelector('#amrMiss').addEventListener('click', e => copyMiss(e.currentTarget)); updMiss();
    const fab = document.createElement('button'); fab.type = 'button'; fab.className = 'amr-ask-fab'; fab.textContent = 'שאל שאלה'; fab.setAttribute('aria-label', 'שאל שאלה על המשק');
    fab.addEventListener('click', () => { box.scrollIntoView({ block: 'center', behavior: 'smooth' }); setTimeout(() => q.focus({ preventScroll: true }), 350); });
    document.body.appendChild(fab);
    if ('IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(en => fab.classList.toggle('on', !en.isIntersecting))).observe(box);
  }
  /* deep link resolver: ?go=<kind>:<label>&in=<section>&tab=<tabId> */
  function golink() {
    const P = new URLSearchParams(location.search), GO = P.get('go'); if (!GO) return;
    const kind = GO.slice(0, 1), label = GO.slice(2), IN = P.get('in') || '', TAB = P.get('tab') || '';
    const N = s => (s || '').replace(/\s+/g, ' ').trim();
    const LT = el => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); const a = []; let n; while (n = w.nextNode()) { const x = N(n.nodeValue); if (x) a.push(x); } return N(a.join(' ')); };
    const HN = e => N(e.textContent).replace(/^\d+\s*/, '');
    const secOf = el => { let s = ''; document.querySelectorAll('h2,h3,h4').forEach(h => { if (h.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) s = HN(h); }); return s; };
    const cands = () => {
      if (kind === 'f') return [...document.querySelectorAll('.famc')].filter(e => { const b = e.querySelector('.fh b'); return b && N(b.textContent) === label; });
      if (kind === 'k') return [...document.querySelectorAll('.kpi')].filter(e => N((e.innerText || '').split('\n').find(x => N(x)) || '') === label);
      if (kind === 'h') return [...document.querySelectorAll('h2,h3,h4')].filter(e => HN(e) === label);
      if (kind === 'r') return [...document.querySelectorAll('tbody tr')].filter(tr => tr.cells[0] && LT(tr.cells[0]) === label);
      return [];
    };
    const reveal = el => {
      for (let a = el; a && a !== document.body; a = a.parentElement) {
        if (a.tagName === 'DETAILS' && !a.open) a.open = true;
        if (a.hidden || getComputedStyle(a).display === 'none') {
          if (a.getAttribute('role') === 'tabpanel' && a.id) { const t = document.querySelector('[role=tab][aria-controls="' + a.id + '"]'); if (t) { t.click(); continue; } }
          if (a.id) { const c = document.querySelector('[aria-controls="' + a.id + '"]:not([role=tab])'); if (c && c.getAttribute('aria-expanded') !== 'true') { c.click(); continue; } }
          a.hidden = false; if (getComputedStyle(a).display === 'none') a.style.display = 'block';
        }
      }
    };
    const mark = el => { el.style.outline = '3px solid #d2af7c'; el.style.outlineOffset = '3px'; if (el.tagName === 'TR') [...el.cells].forEach(c => c.style.background = 'rgba(210,175,124,.22)');
      setTimeout(() => { el.style.outline = ''; if (el.tagName === 'TR') [...el.cells].forEach(c => c.style.background = ''); }, 4000); };
    let tries = 0;
    (function go() {
      if (TAB) { const t = TAB.startsWith('i:') ? document.querySelectorAll('[role=tab]')[+TAB.slice(2)] : document.getElementById(TAB); if (t && t.getAttribute('aria-selected') !== 'true' && !t.classList.contains('on') && !t.classList.contains('active')) t.click(); }
      let c = cands(); if (IN && c.length > 1) { const m = c.filter(e => secOf(e) === IN); if (m.length) c = m; }
      if (!c.length) { if (++tries < 8) setTimeout(go, 500); return; }
      const el = c[0]; reveal(el); setTimeout(() => { el.scrollIntoView({ block: 'center', behavior: 'smooth' }); mark(el); }, 350);
    })();
  }
  const start = () => { mount(); setTimeout(golink, 600); };
  if (document.readyState === 'complete') start(); else addEventListener('load', start);
})();
