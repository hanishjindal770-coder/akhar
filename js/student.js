/* Student pages: copy a sample, print the page, and count down to the board exam. */
(function () {
  document.addEventListener('click', async e => {
    const c = e.target.closest('[data-copy]'), p = e.target.closest('[data-print]');
    if (p) window.print();
    if (!c) return;
    const box = c.closest('.s-copy').querySelector('.s-sample');
    let ok = true;
    try { await navigator.clipboard.writeText(box.innerText); }
    catch (err) {
      // Older browsers: select the text so the student can copy it by hand.
      const r = document.createRange(), s = getSelection();
      r.selectNodeContents(box); s.removeAllRanges(); s.addRange(r);
      ok = document.execCommand('copy');
    }
    c.textContent = ok ? 'Copied ✓' : 'Press Ctrl+C';
    setTimeout(() => { c.textContent = 'Copy'; }, 1800);
  });

  // PSEB 2027 dates from the board's press note. Update them here each year.
  const PRACTICAL = '2027-01-08', WRITTEN = {8: '2027-03-05', 10: '2027-03-19', 12: '2027-03-05'};
  const NAMES = {8: '8ਵੀਂ', 10: '10ਵੀਂ', 12: '12ਵੀਂ'};
  const nice = iso => +iso.slice(8) + (iso.slice(5, 7) === '01' ? ' ਜਨਵਰੀ ' : ' ਮਾਰਚ ') + iso.slice(0, 4);
  const today = new Date(Date.now() + 5.5 * 3600e3).toISOString().slice(0, 10); // India date
  const days = iso => Math.round((Date.parse(iso) - Date.parse(today)) / 864e5);
  const cell = (iso, label) => {
    const n = days(iso);
    return n < 0 ? '' : '<div><b>' + (n || 'ਅੱਜ') + '</b><span>' + (n ? 'ਦਿਨ ਬਾਕੀ' : '') + '</span><small>' + label + '<br>' + nice(iso) + '</small></div>';
  };
  document.querySelectorAll('[data-countdown]').forEach(el => {
    const cls = el.dataset.countdown.split(',');
    const html = cell(PRACTICAL, 'ਪ੍ਰੈਕਟੀਕਲ') + cls.map(c => cell(WRITTEN[c], NAMES[c] + ' ਲਿਖਤੀ ਪ੍ਰੀਖਿਆ')).join('');
    el.className = 'countdown'; el.lang = 'pa';
    if (html) el.innerHTML = html; else el.hidden = true;
  });
})();
