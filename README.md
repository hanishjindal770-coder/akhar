# Akhar · ਅੱਖਰ

A free Punjabi typing tutor for the **Raavi font** and the **Gurmukhi INSCRIPT keyboard**. This is the layout and font used in the typing tests for Punjab govt clerk and typist posts.

## What it does

- **57 lessons in seven stages, each with 6 to 8 exercises.** They start with ਕ ਤ ਰ ਚ on the home row and go through the matras, the Shift letters, tippi and bindi, addak (ੱ), pair bindi (਼), pairi rara (੍ਰ) and numerals. Then come themed word lists, sentences and full exam paragraphs. Each drill uses real Punjabi words built only from the keys learned so far.
- **On-screen keyboard.** It highlights the next key and shows which finger presses it. You can tap it on phones.
- **PSSSB mock test** at `psssb-typing-test.html`. It runs Punjabi then English like the real sitting, in a full-screen exam screen with no live error marks, and ends with a printable result sheet.
- **Punjab GK mock test** at `punjab-gk-mock-test.html`: 120 questions in 8 topics on a CBT exam screen (palette, Save & Next, Mark for Review, timer). Students can practise all topics or one (`?topic=` in the URL preselects one).
- **Punjabi grammar mock test** at `punjabi-grammar-mock-test.html`: 133 Gurmukhi questions on the script, opposites, synonyms, gender, number, idioms, proverbs, one-word substitution, parts of speech, tense, punctuation, and spelling and usage.
- **Punjabi qualifying test** at `punjabi-qualifying-test.html`: a full qualifying paper drawn from the grammar bank (50 questions, 60 minutes, 25 to pass) that shows Qualified or Not qualified. The page sets `window.CBT_MODE` to fix the format.
- **Computer and digital literacy mock test** at `computer-digital-literacy-mock-test.html`: 88 questions on computer basics, MS Office, internet, shortcuts, cyber safety, UPI and e-governance.
- **Daily quiz** at `daily-quiz.html`: 10 questions a day (4 Punjab GK, 3 Punjabi grammar, 3 computer), the same for everyone on a date in India time. It gives instant answers and explanations, keeps a streak and a 7-day catch-up list in `localStorage`, and shares the score to WhatsApp as green and red squares. `js/daily.js` walks each bank in a fixed shuffled order, so no question repeats until the bank is used up.
- **Punjab Da Crorepati practice** at `punjab-da-crorepati-quiz.html`: 20 rounds of 20 questions (`js/qbank-pdc.js`), each with a 20-second timer like the contest app (`js/pdc.js`). Every round follows the pattern of the earlier rounds: 5 history and geography, 5 culture and language, 8 government schemes, 2 maths and reasoning. You can change your pick until you press Next; when time runs out the last pick is saved. Answers and explanations come at the end, and best scores (with time, the contest's tie-breaker) are kept in `localStorage`.
- **Questions and answers pages** (`punjab-gk-questions-answers.html`, `punjabi-grammar-questions-answers.html`, `computer-questions-answers.html`): every question with its answer and explanation, as static HTML for search engines.
- **Practice mode.** It has 12 exam-style passages, common words, sentences, and a drill built from the keys you miss most.
- **Timed exam test** (2, 5, 10 or 15 minutes). It is scored the way the board's typing-test notices describe:
  - full mistake: a missed, wrong or extra word, or missing punctuation
  - half mistake: a spacing error
  - error characters = mistakes × 5
  - net WPM = (gross characters − error characters) ÷ 5 ÷ minutes
  - accuracy = net characters ÷ gross characters × 100
  - you qualify at 30 WPM with 92% accuracy (both can be changed)
- **Progress page.** It shows a speed chart, your test history and a heat map of your weak keys. Everything is stored in `localStorage` on your device.

You type on a normal English keyboard and the app converts each key to INSCRIPT, so nothing needs to be installed. If the Windows Punjabi keyboard is already turned on, that works too.

## Run it

This is a static site with no build step. Open `index.html` in a browser, or serve the folder:

```
python3 -m http.server 8000
```

To host it for free, turn on GitHub Pages: go to Settings → Pages, choose Deploy from branch, then select `main` and `/ (root)`.

## Files

- `index.html`: the page markup
- `styles.css`: the theme, with both light and dark modes
- `js/data.js`: the keyboard layout, lessons, word bank and exam passages
- `js/core.js`: shared helpers, key maps, storage, on-screen keyboard and exam scoring
- `js/app.js`: the lesson generator, drill runner, quick exam test and progress tracking
- `js/exam.js` and `psssb-typing-test.html`: the PSSSB mock test with candidate login, instructions, a fixed timer per part (Punjabi, then English), auto submit and a printable result sheet
- `js/cbt.js`, `js/qbank-punjab-gk.js`, `js/qbank-punjabi-grammar.js` and `js/qbank-computer.js`: the CBT mock test and its question banks. Options are shuffled when a test starts.
- `js/daily.js` and `daily-quiz.html`: the daily quiz. Each bank registers itself in `window.QBANKS` so one page can load all three.
- `tools/build-qa.js`: rebuilds the two questions and answers pages from the banks. Run `node tools/build-qa.js` after editing a bank.

## Punjabi news section (`/news/`)

Articles live as plain-text sources in `tools/news-src/*.txt` (one article per block, separated by `=====`). Run `python3 tools/build-news.py` to regenerate `news/*.html`, `news/index.html` and the `/news/` entries in `sitemap.xml`. Each article needs an official source link and a checked date; mark anything not confirmed from an official notice with `class="unv"`.

The news pages use their own newspaper stylesheet, `news/news.css` (white paper, black ink, one red accent, Noto Serif Gurmukhi headlines), not the tutor's theme. The `punjab` category holds the day's top Punjab story (politics, government, society), written from several news reports and tagged `sourced: media`. The newest `punjab` article is featured at the top of `news/index.html` and in the "ਪੰਜਾਬ ਖ਼ਬਰਾਂ" block on the home page, which the build script writes between the `<!-- news:start -->` and `<!-- news:end -->` markers in `index.html`. Every page's main menu links to the news section (ਖ਼ਬਰਾਂ).
