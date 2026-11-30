// Builds the static "questions and answers" study pages from the question banks.
// Run from the repo root after editing a bank:  node tools/build-qa.js
const fs = require('fs'), vm = require('vm');
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const slug = s => s.toLowerCase().replace(/\(.*?\)/g, '').trim().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

function bank(file) {
  const ctx = {}; vm.runInNewContext(fs.readFileSync(file, 'utf8') + ';this.QBANK = QBANK;', ctx); return ctx.QBANK;
}

// Reuse the <head>, header and footer of the GK mock test page so every page stays consistent.
const tpl = fs.readFileSync('punjab-gk-mock-test.html', 'utf8');
const HEAD = tpl.slice(0, tpl.indexOf('<main')).replace(' class="on"', '');
const FOOT = tpl.slice(tpl.indexOf('<div class="ad-slot" hidden></div>')).replace(/<script src="js\/(qbank-[^"]+|cbt)\.js"><\/script>\n/g, '');

function page(p) {
  const B = bank(p.bank), topics = {};
  B.questions.forEach(q => (topics[q.t] = topics[q.t] || []).push(q));
  const head = HEAD
    .replace(/<title>.*?<\/title>/, `<title>${esc(p.title)}</title>`)
    .replace(/<meta name="description" content=".*?">/, `<meta name="description" content="${esc(p.desc)}">`)
    .replace(/<link rel="canonical" href=".*?">/, `<link rel="canonical" href="https://punjabexamprep.in/${p.file}">`);
  const sections = Object.entries(topics).map(([t, qs]) => `  <h2 id="${slug(t)}">${esc(t)} <small class="muted">(${qs.length})</small></h2>
  <ol class="qa-list${B.lang ? ' qa-' + B.lang : ''}"${B.lang ? ` lang="${B.lang}"` : ''}>
${qs.map(q => `    <li><div class="qa-q">${esc(q.q)}</div><div class="qa-a">${p.ans}: <b>${esc(q.o[q.a])}</b></div><div class="qa-e">${esc(q.e)}</div></li>`).join('\n')}
  </ol>
  <p><a href="${p.test}?topic=${encodeURIComponent(t)}">Take a timed test on ${esc(t.replace(/ \(.*\)$/, ''))}</a></p>`).join('\n');
  const html = `${head}<main class="wrap article">
  <div class="eyebrow">${p.eyebrow}</div>
  <h1>${p.h1}</h1>
  <p class="lede">${p.lede}</p>
  <div class="row"><a class="btn" href="${p.test}">Take the timed mock test</a></div>
  <ul class="qa-toc">
${Object.entries(topics).map(([t, qs]) => `    <li><a href="#${slug(t)}">${esc(t)} (${qs.length})</a></li>`).join('\n')}
  </ul>
${sections}
  <p class="note">${p.note}</p>

${FOOT}`;
  fs.writeFileSync(p.file, html);
  console.log(`${p.file}: ${B.questions.length} questions in ${Object.keys(topics).length} topics`);
}

page({
  bank: 'js/qbank-punjab-gk.js', file: 'punjab-gk-questions-answers.html', test: 'punjab-gk-mock-test.html', ans: 'Answer',
  title: 'Punjab GK Questions and Answers for PSSSB and Punjab Exams · Akhar',
  desc: 'Punjab GK questions with answers and short explanations, grouped by topic: history, geography, culture, polity, economy, Census 2011, education and sports. Free revision for PSSSB, Punjab Police and other Punjab govt exams.',
  eyebrow: 'Study notes · General knowledge', h1: 'Punjab GK questions and answers',
  lede: 'Every question from our Punjab GK mock test, with the answer and a one-line explanation, grouped by topic. Read through a topic, then take a timed test on it to check what you remember.',
  note: 'Facts such as the number of districts, seats or office holders can change. Always confirm with current sources before your exam.'
});
page({
  bank: 'js/qbank-punjabi-grammar.js', file: 'punjabi-grammar-questions-answers.html', test: 'punjabi-grammar-mock-test.html', ans: 'ਉੱਤਰ',
  title: 'Punjabi Grammar Questions and Answers (ਪੰਜਾਬੀ ਵਿਆਕਰਨ) for Punjab Exams · Akhar',
  desc: 'Punjabi grammar questions with answers (ਪੰਜਾਬੀ ਵਿਆਕਰਨ ਪ੍ਰਸ਼ਨ ਉੱਤਰ): Gurmukhi script, opposites, synonyms, gender, number, idioms, one-word substitution and parts of speech. Free revision for PSSSB and Punjab govt exams.',
  eyebrow: 'Study notes · Punjabi language', h1: 'Punjabi grammar questions and answers <span class="g">(ਪੰਜਾਬੀ ਵਿਆਕਰਨ)</span>',
  lede: 'Every question from our Punjabi grammar mock test, with the answer and a short explanation in Punjabi and English, grouped by topic. Useful for the Punjabi language paper in PSSSB and other Punjab government exams.',
  note: 'Grammar terms and some spellings vary slightly between textbooks. These follow the forms most commonly taught in Punjab School Education Board books.'
});
page({
  bank: 'js/qbank-computer.js', file: 'computer-questions-answers.html', test: 'computer-digital-literacy-mock-test.html', ans: 'Answer',
  title: 'Computer Knowledge Questions and Answers for Punjab Police and PSSSB · Akhar',
  desc: 'Computer knowledge and digital literacy questions with answers and explanations: computer basics, memory, MS Word, Excel, internet, shortcuts, cyber safety, UPI and e-governance. Free revision for Punjab Police, PSSSB and other Punjab exams.',
  eyebrow: 'Study notes · Computer knowledge', h1: 'Computer knowledge questions and answers',
  lede: 'Every question from our computer and digital literacy mock test, with the answer and a one-line explanation, grouped by topic. Useful for the digital literacy section in Punjab Police and the ICT section in PSSSB exams.',
  note: 'App names, helpline numbers and software versions change over time. Confirm current details before your exam.'
});
