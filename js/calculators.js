/* Percentage calculator (#pc-app) and age calculator (#ac-app). Each page has one of them. */
(function () {
  const $ = id => document.getElementById(id);

  if ($('pc-app')) {
    const same = (names, max) => names.map(n => [n, max]);
    const PRESETS = {
      10: [['Punjabi A', 75], ['Punjabi B', 75], ...same(['English', 'Hindi', 'Maths', 'Science', 'Social science'], 100)],
      '12s': same(['General Punjabi', 'General English', 'Physics', 'Chemistry', 'Maths or Biology'], 100),
      '12c': same(['General Punjabi', 'General English', 'Accountancy', 'Business studies', 'Economics'], 100),
      '12a': same(['General Punjabi', 'General English', 'Elective 1', 'Elective 2', 'Elective 3'], 100),
      blank: same(['', '', '', '', ''], 100)
    };
    const rows = $('pc-rows'), out = $('pc-out');
    const addRow = (name, max) => {
      const tr = document.createElement('tr');
      tr.innerHTML = '<td><input type="text" aria-label="Subject"></td><td><input type="number" min="0" step="any" inputmode="decimal" aria-label="Marks"></td><td><input type="number" min="1" step="any" inputmode="decimal" aria-label="Out of"></td><td class="num"></td>';
      const i = tr.querySelectorAll('input');
      i[0].value = name; i[2].value = max;
      rows.append(tr);
    };
    const calc = () => {
      let got = 0, max = 0, n = 0, bad = '';
      const low = [];
      [...rows.children].forEach((tr, k) => {
        const [s, m, o] = tr.querySelectorAll('input'), cell = tr.lastElementChild;
        const name = s.value.trim() || 'Subject ' + (k + 1);
        cell.textContent = ''; tr.className = '';
        if (m.value === '') return;
        const a = +m.value, b = +o.value;
        if (!(b > 0) || a < 0 || a > b) { bad = name + ': marks must be between 0 and the maximum.'; tr.className = 'low'; return; }
        got += a; max += b; n++;
        cell.textContent = (a / b * 100).toFixed(1);
        if (a / b < 0.33) { low.push(name); tr.className = 'low'; }
      });
      if (bad) { out.textContent = bad; return; }
      if (!n) { out.textContent = 'Enter your marks to see the percentage.'; return; }
      const line = document.createElement('span');
      line.textContent = +got.toFixed(2) + ' out of ' + max + ' in ' + n + (n === 1 ? ' subject. ' : ' subjects. ') + (low.length ? 'Below 33%: ' + low.join(', ') + '.' : 'Every subject entered is at 33% or above.');
      const big = document.createElement('b');
      big.textContent = (got / max * 100).toFixed(2) + '%';
      out.replaceChildren(big, line);
    };
    const load = () => { rows.textContent = ''; PRESETS[$('pc-preset').value].forEach(r => addRow(...r)); calc(); };
    $('pc-preset').addEventListener('change', load);
    $('pc-add').addEventListener('click', () => { addRow('', 100); calc(); });
    $('pc-clear').addEventListener('click', () => { rows.querySelectorAll('tr td:nth-child(2) input').forEach(i => { i.value = ''; }); calc(); });
    rows.addEventListener('input', calc);
    load();
  }

  if ($('ac-app')) {
    const parse = v => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(v); return m && {y: +m[1], m: +m[2], d: +m[3]}; };
    const daysIn = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate();
    const calc = () => {
      const a = parse($('ac-dob').value), b = parse($('ac-on').value), out = $('ac-out');
      if (!a) { out.textContent = 'Enter your date of birth.'; return; }
      if (!b) { out.textContent = 'Enter the cut-off date.'; return; }
      if ($('ac-dob').value > $('ac-on').value) { out.textContent = 'The date of birth is after the cut-off date.'; return; }
      // Whole months completed, then the days since the last monthly anniversary (the month's last day if it is short).
      let months = (b.y - a.y) * 12 + b.m - a.m;
      if (b.d < Math.min(a.d, daysIn(b.y, b.m))) months--;
      const t = a.y * 12 + a.m - 1 + months, ay = Math.floor(t / 12), am = t % 12 + 1;
      const days = Math.round((Date.UTC(b.y, b.m - 1, b.d) - Date.UTC(ay, am - 1, Math.min(a.d, daysIn(ay, am)))) / 864e5);
      const y = Math.floor(months / 12), m = months % 12;
      const min = $('ac-min').value, max = $('ac-max').value;
      let msg = '';
      if (min !== '' && y < +min) msg = 'Below the minimum age of ' + min + '.';
      else if (max !== '' && (y > +max || (y === +max && (m || days)))) msg = 'Over the maximum age of ' + max + ', unless a relaxation applies to you.';
      else if (min !== '' || max !== '') msg = 'Within the age limit you entered.';
      const big = document.createElement('b'), line = document.createElement('span');
      const of = (n, unit) => n + ' ' + unit + (n === 1 ? '' : 's');
      big.textContent = of(y, 'year') + ', ' + of(m, 'month') + ', ' + of(days, 'day');
      line.textContent = msg;
      out.replaceChildren(big, line);
    };
    if (!$('ac-on').value) $('ac-on').value = new Date(Date.now() + 5.5 * 3600e3).toISOString().slice(0, 4) + '-01-01';
    $('ac-app').addEventListener('input', calc);
    calc();
  }
})();
