/* Punjab Da Crorepati practice: 20 quizzes of 20 questions, 20 seconds a question, played like the app.
   Pick an option (you can change it), then press Next. When the timer runs out, the last option you picked is saved
   and the quiz moves on; no pick scores zero. Answers are shown at the end. Best scores stay in localStorage only. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const LETTERS = ['A', 'B', 'C', 'D'];
  const SECS = 20;
  const STORE = 'pep.pdc';
  const SETS = window.PDC_SETS;
  const load = () => { try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { return {}; } };
  const DB = Object.assign({best: {}}, load());
  const save = () => { try { localStorage.setItem(STORE, JSON.stringify(DB)); } catch (e) {} };

  let Q = null; // {n, qs, cur, ans, used, sel, t0, timer}

  function home() {
    $('#p-sets').innerHTML = SETS.map((s, i) => {
      const b = DB.best[i + 1];
      return `<button type="button" class="d-day${b ? ' done' : ''}" data-n="${i + 1}"><b>Quiz ${i + 1}</b><span>20 questions</span><small>${b ? 'Best ' + b.score + '/20 · ' + b.secs + 's' : 'Not taken'}</small></button>`;
    }).join('');
    const done = Object.keys(DB.best).length;
    $('#p-progress').textContent = done ? `You have taken ${done} of 20 quizzes.` : 'Start with Quiz 1, or pick any quiz.';
  }

  function open(n) {
    Q = {n, qs: SETS[n - 1], cur: 0, ans: [], used: [], sel: null, timer: null};
    $('#p-qtitle').textContent = `Quiz ${n} of 20`;
    show('run');
    ask();
  }

  function ask() {
    const q = Q.qs[Q.cur];
    Q.sel = null;
    $('#p-step').textContent = `Question ${Q.cur + 1} of ${Q.qs.length}`;
    $('#p-tag').textContent = q.t;
    $('#d-bar').style.width = (100 * Q.cur / Q.qs.length) + '%';
    const card = $('#p-card');
    card.lang = q.g ? 'pa' : 'en'; card.classList.toggle('c-guru', !!q.g);
    $('#p-q').textContent = q.q;
    $('#p-opts').innerHTML = q.o.map((o, k) => `<button type="button" class="d-opt" data-k="${k}" aria-pressed="false"><span class="c-let">${LETTERS[k]}</span><span>${esc(o)}</span></button>`).join('');
    $('#p-next').textContent = Q.cur < Q.qs.length - 1 ? 'Next' : 'Finish';
    $('#p-next').disabled = true;
    startTimer();
  }

  function startTimer() {
    clearInterval(Q.timer);
    Q.t0 = performance.now();
    tick();
    Q.timer = setInterval(tick, 100);
  }
  function tick() {
    const left = Math.max(0, SECS - (performance.now() - Q.t0) / 1000);
    $('#p-time').textContent = Math.ceil(left);
    $('#p-timebar').style.width = (100 * left / SECS) + '%';
    $('#p-timer').classList.toggle('low', left <= 5);
    if (left <= 0) next(true);
  }

  function pick(k) {
    Q.sel = k;
    [...$('#p-opts').children].forEach((b, n) => { b.classList.toggle('sel', n === k); b.setAttribute('aria-pressed', n === k); });
    $('#p-next').disabled = false;
  }

  function next(timeUp) {
    clearInterval(Q.timer);
    Q.ans[Q.cur] = Q.sel;
    Q.used[Q.cur] = timeUp ? SECS : Math.min(SECS, (performance.now() - Q.t0) / 1000);
    if (Q.cur < Q.qs.length - 1) { Q.cur++; ask(); return; }
    finish();
  }

  function finish() {
    const score = Q.qs.filter((q, i) => Q.ans[i] === q.a).length;
    const secs = Math.round(Q.used.reduce((a, b) => a + b, 0));
    const prev = DB.best[Q.n];
    // like the contest, a higher score wins and ties are broken by less time
    if (!prev || score > prev.score || (score === prev.score && secs < prev.secs)) { DB.best[Q.n] = {score, secs}; save(); }
    $('#p-score').innerHTML = `${score} <small>/ 20</small>`;
    $('#p-score').className = 'verdict ' + (score >= 16 ? 'good' : score < 10 ? 'bad' : '');
    const by = {};
    Q.qs.forEach((q, i) => { const b = by[q.t] = by[q.t] || [0, 0]; b[1]++; if (Q.ans[i] === q.a) b[0]++; });
    $('#p-split').innerHTML = Object.entries(by).map(([l, [c, n]]) => `<span class="pill${c === n ? ' good' : c === 0 ? ' bad' : ''}">${esc(l)} ${c}/${n}</span>`).join(' ');
    const missed = Q.ans.filter(a => a === null || a === undefined).length;
    $('#p-line').textContent = `Time used: ${secs} seconds of 400.${missed ? ` ${missed} question${missed > 1 ? 's' : ''} ran out of time with no answer.` : ''} ${score === 20 ? 'Full marks.' : score >= 16 ? 'Strong score. Read the explanations for the ones you missed.' : 'Go through the explanations below, then try the next quiz.'}`;
    $('#p-review').innerHTML = Q.qs.map((q, i) => {
      const a = Q.ans[i], ok = a === q.a, none = a === null || a === undefined;
      return `<li class="c-rev${q.g ? ' c-guru' : ''}"${q.g ? ' lang="pa"' : ''}><div class="c-revq"><b>${i + 1}.</b> ${esc(q.q)} <span class="c-tag ${ok ? 'ok">Correct' : none ? 'skip">No answer' : 'no">Wrong'}</span></div>
        <ul>${q.o.map((o, k) => `<li class="${k === q.a ? 'right' : k === a ? 'mine' : ''}"><span class="c-let">${LETTERS[k]}</span>${esc(o)}${k === a ? ' <small>(your answer)</small>' : ''}</li>`).join('')}</ul>
        <p class="c-exp">${esc(q.e)}</p></li>`;
    }).join('');
    $('#p-again').dataset.n = Q.n;
    $('#p-nextquiz').hidden = Q.n >= SETS.length;
    $('#p-nextquiz').dataset.n = Q.n + 1;
    show('result');
    home();
  }

  function show(name) {
    $('#p-home').hidden = name !== 'home';
    $('#p-run').hidden = name !== 'run';
    $('#p-result').hidden = name !== 'result';
    window.scrollTo(0, $('#p-app').offsetTop - 100);
  }

  function quit() { if (Q) clearInterval(Q.timer); show('home'); home(); }

  $('#p-sets').addEventListener('click', e => { const b = e.target.closest('.d-day'); if (b) open(+b.dataset.n); });
  $('#p-opts').addEventListener('click', e => { const b = e.target.closest('.d-opt'); if (b) pick(+b.dataset.k); });
  $('#p-next').addEventListener('click', () => { if (Q.sel !== null) next(false); });
  $('#p-quit').addEventListener('click', quit);
  $('#p-again').addEventListener('click', e => open(+e.target.dataset.n));
  $('#p-nextquiz').addEventListener('click', e => open(+e.target.dataset.n));
  $('#p-back').addEventListener('click', quit);
  document.addEventListener('keydown', e => {
    if ($('#p-run').hidden || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = 'abcd'.indexOf(e.key.toLowerCase());
    if (k >= 0 && k < Q.qs[Q.cur].o.length) pick(k);
  });
  home();
  const n = +new URLSearchParams(location.search).get('quiz');
  if (n >= 1 && n <= SETS.length) open(n);
})();
