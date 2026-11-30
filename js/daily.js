/* Daily quiz: 10 questions a day (4 Punjab GK, 3 Punjabi grammar, 3 computer), the same set for everyone on a given date in India.
   Each bank is walked through in a fixed shuffled order, so questions do not repeat until the whole bank has been used.
   Results, the streak and the history are kept in localStorage on this device only. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const LETTERS = ['A', 'B', 'C', 'D'];
  const MIX = [['punjab-gk', 4, 'Punjab GK'], ['punjabi-grammar', 3, 'Punjabi'], ['computer-digital-literacy', 3, 'Computer']];
  const EPOCH = Date.UTC(2026, 11, 1); // quiz no. 1 is 1 December 2026
  const STORE = 'pep.daily';
  const load = () => { try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { return {}; } };
  const DB = Object.assign({days: {}}, load());
  const save = () => { try { localStorage.setItem(STORE, JSON.stringify(DB)); } catch (e) {} };

  /* ---------- dates, in India time ---------- */
  const IST = 330 * 60000;
  const todayKey = () => new Date(Date.now() + IST).toISOString().slice(0, 10);
  const dayNo = key => Math.round((Date.parse(key) - EPOCH) / 86400000) + 1;
  const addDays = (key, n) => new Date(Date.parse(key) + n * 86400000).toISOString().slice(0, 10);
  const nice = key => new Date(key + 'T00:00:00Z').toLocaleDateString('en-IN', {weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC'});

  /* ---------- a small seeded random generator, so every visitor gets the same quiz ---------- */
  function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function shuffle(a, r) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

  function quizFor(key) {
    const d = Math.max(0, dayNo(key) - 1), r = rng(hash('q' + key)), qs = [];
    MIX.forEach(([id, k, label]) => {
      const B = window.QBANKS[id], len = B.questions.length;
      // each cycle through the bank gets its own order; within a cycle no question repeats
      let pos = d * k;
      for (let i = 0; i < k; i++, pos++) {
        const cycle = Math.floor(pos / len), order = shuffle(B.questions.map((_, n) => n), rng(hash(id + ':' + cycle)));
        const q = B.questions[order[pos % len]], ord = shuffle(q.o.map((_, n) => n), r);
        qs.push(Object.assign({}, q, {o: ord.map(n => q.o[n]), a: ord.indexOf(q.a), label, lang: B.lang || ''}));
      }
    });
    return qs;
  }

  /* ---------- streak ---------- */
  function streak() {
    const t = todayKey();
    let k = DB.days[t] && !DB.days[t].late ? t : addDays(t, -1), n = 0;
    while (DB.days[k] && !DB.days[k].late) { n++; k = addDays(k, -1); }
    return n;
  }
  function best() {
    const keys = Object.keys(DB.days).filter(k => !DB.days[k].late).sort();
    let b = 0, run = 0, prev = null;
    keys.forEach(k => { run = prev && addDays(prev, 1) === k ? run + 1 : 1; b = Math.max(b, run); prev = k; });
    return b;
  }

  /* ---------- running a quiz ---------- */
  let Q = null; // {key, qs, cur, ans}
  function open(key) {
    const done = DB.days[key];
    Q = {key, qs: quizFor(key), cur: 0, ans: done ? done.ans.slice() : []};
    $('#d-qtitle').textContent = `Daily quiz #${dayNo(key)} · ${nice(key)}`;
    if (done) return result();
    show('run'); ask();
  }
  function ask() {
    const q = Q.qs[Q.cur];
    $('#d-step').textContent = `Question ${Q.cur + 1} of ${Q.qs.length}`;
    $('#d-tag').textContent = q.label;
    $('#d-bar').style.width = (100 * Q.cur / Q.qs.length) + '%';
    const card = $('#d-card');
    card.lang = q.lang || 'en'; card.classList.toggle('c-guru', !!q.lang);
    $('#d-q').textContent = q.q;
    $('#d-opts').innerHTML = q.o.map((o, k) => `<button type="button" class="d-opt" data-k="${k}"><span class="c-let">${LETTERS[k]}</span><span>${esc(o)}</span></button>`).join('');
    $('#d-fb').hidden = true;
    $('#d-next').hidden = true;
    $('#d-opts').querySelector('button').focus({preventScroll: true});
  }
  function pick(k) {
    if (Q.ans[Q.cur] !== undefined) return;
    const q = Q.qs[Q.cur], ok = k === q.a;
    Q.ans[Q.cur] = k;
    [...$('#d-opts').children].forEach((b, n) => { b.disabled = true; if (n === q.a) b.classList.add('right'); else if (n === k) b.classList.add('wrong'); });
    $('#d-fb').hidden = false;
    $('#d-fb').className = 'd-fb ' + (ok ? 'ok' : 'no');
    $('#d-fb').innerHTML = `<b>${ok ? 'Correct' : 'Not quite. The answer is ' + LETTERS[q.a]}</b><p>${esc(q.e)}</p>`;
    $('#d-next').hidden = false;
    $('#d-next').textContent = Q.cur < Q.qs.length - 1 ? 'Next question' : 'See my score';
    $('#d-next').focus({preventScroll: true});
  }
  function next() {
    if (Q.cur < Q.qs.length - 1) { Q.cur++; ask(); return; }
    const score = Q.qs.filter((q, i) => Q.ans[i] === q.a).length;
    if (!DB.days[Q.key]) {
      DB.days[Q.key] = {score, n: Q.qs.length, ans: Q.ans, late: Q.key !== todayKey()};
      const keys = Object.keys(DB.days).sort();
      while (keys.length > 120) delete DB.days[keys.shift()];
      save();
    }
    result();
  }

  /* ---------- result ---------- */
  function shareText() {
    const d = DB.days[Q.key];
    const marks = Q.qs.map((q, i) => d.ans[i] === q.a ? '🟩' : '🟥').join('');
    const s = streak();
    return `Akhar daily quiz #${dayNo(Q.key)}: ${d.score}/${d.n}\n${marks}${s > 1 && !d.late ? `\n🔥 ${s}-day streak` : ''}\nPunjab GK, Punjabi and computer for PSSSB and Punjab Police. Try today's 10 questions:`;
  }
  function result() {
    const d = DB.days[Q.key];
    $('#d-score').innerHTML = `${d.score} <small>/ ${d.n}</small>`;
    $('#d-score').className = 'verdict ' + (d.score >= 7 ? 'good' : d.score < 5 ? 'bad' : '');
    const msg = d.score === d.n ? 'Full marks.' : d.score >= 7 ? 'Good score.' : d.score >= 5 ? 'Read the explanations below and try tomorrow\'s.' : 'Go through each explanation below. That is where the marks come from.';
    $('#d-line').textContent = `${msg}${d.late ? ' This was a past quiz, so it does not count towards your streak.' : ''}`;
    const byLabel = {};
    Q.qs.forEach((q, i) => { const b = byLabel[q.label] = byLabel[q.label] || [0, 0]; b[1]++; if (d.ans[i] === q.a) b[0]++; });
    $('#d-split').innerHTML = Object.entries(byLabel).map(([l, [c, n]]) => `<span class="pill${c === n ? ' good' : c === 0 ? ' bad' : ''}">${esc(l)} ${c}/${n}</span>`).join(' ');
    $('#d-review').innerHTML = Q.qs.map((q, i) => {
      const a = d.ans[i], ok = a === q.a;
      return `<li class="c-rev${q.lang ? ' c-guru' : ''}"${q.lang ? ` lang="${q.lang}"` : ''}><div class="c-revq"><b>${i + 1}.</b> ${esc(q.q)} <span class="c-tag ${ok ? 'ok">Correct' : 'no">Wrong'}</span></div>
        <ul>${q.o.map((o, k) => `<li class="${k === q.a ? 'right' : k === a ? 'mine' : ''}"><span class="c-let">${LETTERS[k]}</span>${esc(o)}${k === a ? ' <small>(your answer)</small>' : ''}</li>`).join('')}</ul>
        <p class="c-exp">${esc(q.e)}</p></li>`;
    }).join('');
    show('result');
    home();
  }
  async function share() {
    const text = shareText(), url = location.origin + location.pathname;
    if (navigator.share) { try { await navigator.share({text, url}); return; } catch (e) { if (e.name === 'AbortError') return; } }
    window.open('https://wa.me/?text=' + encodeURIComponent(text + ' ' + url), '_blank', 'noopener');
  }
  async function copy() {
    const text = shareText() + ' ' + location.origin + location.pathname;
    try { await navigator.clipboard.writeText(text); $('#d-copy').textContent = 'Copied'; setTimeout(() => { $('#d-copy').textContent = 'Copy result'; }, 1500); } catch (e) {}
  }

  /* ---------- home: today, streak, past week ---------- */
  function home() {
    const t = todayKey(), done = DB.days[t], s = streak(), all = Object.values(DB.days);
    $('#d-today').textContent = `Quiz #${dayNo(t)} · ${nice(t)}`;
    $('#d-start').textContent = done ? `See today's result (${done.score}/${done.n})` : "Start today's quiz";
    const avg = all.length ? (all.reduce((a, d) => a + d.score, 0) / all.length).toFixed(1) : '0';
    $('#d-stats').innerHTML = [['Current streak', s + (s === 1 ? ' day' : ' days')], ['Best streak', best() + (best() === 1 ? ' day' : ' days')], ['Quizzes done', all.length], ['Average score', avg + ' / 10']]
      .map(([a, b]) => `<div class="cell"><span class="c-l">${a}</span><span class="c-v">${b}</span></div>`).join('');
    $('#d-streaknote').textContent = done ? 'Come back tomorrow to keep your streak going. A new quiz opens at midnight India time.' : s ? `Finish today's quiz to make it ${s + 1} days in a row.` : 'Take the quiz on consecutive days to build a streak.';
    const days = [];
    for (let i = 1; i <= 7; i++) { const k = addDays(t, -i); if (dayNo(k) >= 1) days.push(k); }
    $('#d-past').innerHTML = days.length ? days.map(k => { const d = DB.days[k]; return `<button type="button" class="d-day${d ? ' done' : ''}" data-key="${k}"><b>#${dayNo(k)}</b><span>${nice(k)}</span><small>${d ? d.score + '/' + d.n : 'Not taken'}</small></button>`; }).join('') : '<p class="muted" style="grid-column:1/-1;margin:0">Past quizzes will appear here from tomorrow.</p>';
  }

  function show(name) {
    $('#d-home').hidden = name !== 'home';
    $('#d-run').hidden = name !== 'run';
    $('#d-result').hidden = name !== 'result';
    if (name !== 'home') window.scrollTo(0, $('#d-app').offsetTop - 100);
  }

  /* ---------- wiring ---------- */
  $('#d-start').addEventListener('click', () => open(todayKey()));
  $('#d-past').addEventListener('click', e => { const b = e.target.closest('.d-day'); if (b) open(b.dataset.key); });
  $('#d-opts').addEventListener('click', e => { const b = e.target.closest('.d-opt'); if (b) pick(+b.dataset.k); });
  document.addEventListener('keydown', e => {
    if ($('#d-run').hidden || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = 'abcd'.indexOf(e.key.toLowerCase());
    if (k >= 0 && k < Q.qs[Q.cur].o.length && Q.ans[Q.cur] === undefined) pick(k);
  });
  $('#d-next').addEventListener('click', next);
  $('#d-share').addEventListener('click', share);
  $('#d-copy').addEventListener('click', copy);
  $('#d-back').addEventListener('click', () => { show('home'); home(); });
  home();
  show('home');
  if (new URLSearchParams(location.search).get('start') === '1') open(todayKey());
})();
