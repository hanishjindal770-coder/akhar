/* Home page search over every page title and description. The index is loaded on first use. */
(function () {
  const box = document.getElementById('site-search'), list = document.getElementById('search-results');
  if (!box) return;
  // Romanised words students type for Punjabi pages.
  const ALSO = {lekh: 'essay', essays: 'essay', essay: 'lekh', muhavre: 'muhavare', muhavara: 'muhavare', idioms: 'muhavare', idiom: 'muhavare', akhan: 'akhaan', proverbs: 'akhaan', application: 'benti', letter: 'chithi', '10th': 'class 10', '12th': 'class 12', '8th': 'class 8', math: 'maths', marks: 'percentage', opposite: 'virodhi', opposites: 'virodhi', counting: 'ginti', baisakhi: 'vaisakhi', job: 'jobs'};
  let index = null, loading = null;
  const load = () => loading = loading || new Promise((ok, no) => {
    const s = document.createElement('script');
    s.src = 'js/search-index.js';
    s.onload = () => { index = window.SEARCH_INDEX.map(([t, u, d]) => ({t, u, d, tl: (t + ' ' + u.replace(/[-/.]/g, ' ')).toLowerCase(), dl: d.toLowerCase()})); ok(); };
    s.onerror = () => { loading = null; no(); };
    document.head.append(s);
  });
  const find = q => {
    const phrase = q.toLowerCase(), words = phrase.split(/\s+/).filter(Boolean);
    return index.map(p => {
      let score = p.tl.includes(phrase) ? 2 : 0;
      for (const w of words) {
        const alt = ALSO[w];
        const s = p.tl.includes(w) ? 3 : alt && p.tl.includes(alt) ? 2 : p.dl.includes(w) || (alt && p.dl.includes(alt)) ? 1 : 0;
        if (!s) return null;
        score += s;
      }
      return {p, score};
    }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 8).map(x => x.p);
  };
  const render = async () => {
    const q = box.value.trim();
    if (q.length < 2) { list.hidden = true; return; }
    try { await load(); } catch (e) { list.hidden = false; list.textContent = 'Search could not load. Check your connection.'; return; }
    if (q !== box.value.trim()) return;
    const hits = find(q);
    list.replaceChildren(...hits.map(p => {
      const a = document.createElement('a'), b = document.createElement('b'), s = document.createElement('span');
      a.href = p.u; b.textContent = p.t; s.textContent = p.d; a.append(b, s);
      return a;
    }));
    if (!hits.length) list.textContent = 'Nothing found. Try one word, such as lekh, muhavare or class 10.';
    list.hidden = false;
  };
  box.addEventListener('focus', () => load().catch(() => {}));
  box.addEventListener('input', render);
  box.form.addEventListener('submit', async e => {
    e.preventDefault();
    await render();
    const first = list.querySelector('a');
    if (first && !list.hidden) location.href = first.href;
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') list.hidden = true; });
  // /?q=words opens the results directly.
  const q = new URLSearchParams(location.search).get('q');
  if (q) { box.value = q; render(); }
})();
