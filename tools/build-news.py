#!/usr/bin/env python3
"""Build the Punjabi news section (news/) from tools/news-src/*.txt.

Each source file holds one or more articles separated by a line of '====='.
An article starts with a header block of 'key: value' lines, then a line '---',
then the body HTML. In the body, '@/' means the site root (e.g. @/psssb-typing-test.html)
and 'news:slug' means another news article.

Header keys:
  slug, title (SEO title), description (meta), h1, lede, date (YYYY-MM-DD),
  category (punjab | pseb | admissions | teachers | psssb | police | guides),
  type (news | guide), faq (repeatable: 'question || answer'),
  sourced (optional: 'media' when the story comes from news reports, not an official notice),
  status (optional badge text). The newest 'punjab' article is featured on news/index.html
  and on the home page (between the <!-- news:start --> and <!-- news:end --> markers).
  tools (comma list of tool keys, see TOOLS)

Run: python3 tools/build-news.py
It writes news/<slug>.html, news/index.html and refreshes the news URLs in sitemap.xml.
"""
import html, json, os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', 'news-src')
OUT = os.path.join(ROOT, 'news')
SITE = 'https://punjabexamprep.in'

CATS = {
    'punjab': ('ਪੰਜਾਬ ਦੀਆਂ ਮੁੱਖ ਖ਼ਬਰਾਂ', 'ਪੰਜਾਬ ਦੀ ਸਿਆਸਤ, ਸਰਕਾਰ ਅਤੇ ਸਮਾਜ ਦੀਆਂ ਦਿਨ ਦੀਆਂ ਅਹਿਮ ਖ਼ਬਰਾਂ, ਪ੍ਰੀਖਿਆ ਲਈ ਮੁੱਖ ਤੱਥਾਂ ਸਮੇਤ।'),
    'pseb': ('PSEB ਬੋਰਡ ਪ੍ਰੀਖਿਆਵਾਂ', 'ਪੰਜਾਬ ਸਕੂਲ ਸਿੱਖਿਆ ਬੋਰਡ ਦੀਆਂ ਪ੍ਰੀਖਿਆਵਾਂ, ਡੇਟਸ਼ੀਟ, ਸਰਕੂਲਰ ਅਤੇ ਸਰਟੀਫਿਕੇਟ।'),
    'admissions': ('ਸਕੂਲ ਦਾਖ਼ਲੇ', 'ਸਕੂਲ ਆਫ਼ ਐਮੀਨੈਂਸ ਅਤੇ ਮੈਰੀਟੋਰੀਅਸ ਸਕੂਲਾਂ ਦੇ ਦਾਖ਼ਲੇ ਅਤੇ ਦਾਖ਼ਲਾ ਪ੍ਰੀਖਿਆ।'),
    'teachers': ('ਅਧਿਆਪਕ ਭਰਤੀ ਅਤੇ PSTET', 'ਲੈਕਚਰਾਰ ਕਾਡਰ, ਅਧਿਆਪਕ ਭਰਤੀ ਅਤੇ PSTET ਨਾਲ ਜੁੜੀਆਂ ਖ਼ਬਰਾਂ।'),
    'psssb': ('PSSSB ਭਰਤੀ ਅਤੇ ਨਤੀਜੇ', 'ਅਧੀਨ ਸੇਵਾਵਾਂ ਚੋਣ ਬੋਰਡ ਦੀਆਂ ਪ੍ਰੀਖਿਆਵਾਂ, ਨਤੀਜੇ, ਕਾਊਂਸਲਿੰਗ ਅਤੇ ਨੋਟਿਸ।'),
    'police': ('ਪੰਜਾਬ ਪੁਲਿਸ ਭਰਤੀ', 'ਪੰਜਾਬ ਪੁਲਿਸ ਕਾਂਸਟੇਬਲ ਭਰਤੀ ਦੇ ਪੜਾਅ ਅਤੇ ਤਿਆਰੀ।'),
    'guides': ('ਤਿਆਰੀ ਗਾਈਡ', 'ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ, ਪੰਜਾਬ GK, ਕੰਪਿਊਟਰ ਅਤੇ ਅਰਜ਼ੀ ਭਰਨ ਦੀਆਂ ਗਾਈਡਾਂ।'),
}
CAT_ORDER = ['punjab', 'psssb', 'pseb', 'teachers', 'admissions', 'police', 'guides']

TOOLS = {
    'typing': ('index.html#learn', 'ਮੁਫ਼ਤ ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ ਸਿੱਖੋ (ਰਾਵੀ ਫੌਂਟ)', 'ਘਰ ਬੈਠੇ ਰਾਵੀ ਅਤੇ INSCRIPT ਕੀਬੋਰਡ ਦੇ 57 ਪਾਠ।'),
    'typingtest': ('punjabi-typing-test-online.html', 'ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ ਟੈਸਟ ਆਨਲਾਈਨ', 'ਆਪਣੀ ਸਪੀਡ ਅਤੇ ਸ਼ੁੱਧਤਾ ਹੁਣੇ ਚੈੱਕ ਕਰੋ।'),
    'psssbtest': ('psssb-typing-test.html', 'PSSSB ਟਾਈਪਿੰਗ ਮੌਕ ਟੈਸਟ', 'ਪੰਜਾਬੀ ਅਤੇ ਅੰਗਰੇਜ਼ੀ, ਅਸਲ ਪ੍ਰੀਖਿਆ ਵਾਂਗ।'),
    'qualifying': ('punjabi-qualifying-test.html', 'ਪੰਜਾਬੀ ਕੁਆਲੀਫਾਇੰਗ ਟੈਸਟ', '50 ਸਵਾਲ, 50% ਨਾਲ ਪਾਸ।'),
    'gk': ('punjab-gk-mock-test.html', 'ਪੰਜਾਬ GK ਮੌਕ ਟੈਸਟ', '120 ਸਵਾਲ, CBT ਪ੍ਰੀਖਿਆ ਸਕਰੀਨ।'),
    'grammar': ('punjabi-grammar-mock-test.html', 'ਪੰਜਾਬੀ ਵਿਆਕਰਣ ਮੌਕ ਟੈਸਟ', 'ਮੁਹਾਵਰੇ, ਅਖਾਣ, ਸ਼ੁੱਧ-ਅਸ਼ੁੱਧ ਅਤੇ ਹੋਰ।'),
    'computer': ('computer-digital-literacy-mock-test.html', 'ਕੰਪਿਊਟਰ ਅਤੇ ਡਿਜੀਟਲ ਸਾਖਰਤਾ ਟੈਸਟ', 'MS Office, ਇੰਟਰਨੈੱਟ, ਸ਼ਾਰਟਕੱਟ ਅਤੇ ਸਾਈਬਰ ਸੁਰੱਖਿਆ।'),
    'daily': ('daily-quiz.html', 'ਰੋਜ਼ਾਨਾ ਕੁਇਜ਼', 'ਹਰ ਦਿਨ 10 ਨਵੇਂ ਸਵਾਲ।'),
    'keyboard': ('punjabi-keyboard-layout.html', 'ਪੰਜਾਬੀ ਕੀਬੋਰਡ ਲੇਆਉਟ ਚਾਰਟ', 'ਹਰ ਅੱਖਰ ਕਿਹੜੀ ਕੁੰਜੀ ਉੱਤੇ ਹੈ।'),
    'jobs': ('govt-jobs-punjab.html', 'ਪੰਜਾਬ ਸਰਕਾਰੀ ਨੌਕਰੀਆਂ ਦੀ ਸੂਚੀ', 'ਹੁਣ ਖੁੱਲ੍ਹੀਆਂ ਭਰਤੀਆਂ ਅਤੇ ਆਉਣ ਵਾਲੀਆਂ ਪ੍ਰੀਖਿਆਵਾਂ।'),
}
DEFAULT_TOOLS = ['typing', 'qualifying', 'gk']

MONTHS = ['ਜਨਵਰੀ', 'ਫ਼ਰਵਰੀ', 'ਮਾਰਚ', 'ਅਪ੍ਰੈਲ', 'ਮਈ', 'ਜੂਨ', 'ਜੁਲਾਈ', 'ਅਗਸਤ', 'ਸਤੰਬਰ', 'ਅਕਤੂਬਰ', 'ਨਵੰਬਰ', 'ਦਸੰਬਰ']


def pa_date(iso):
    y, m, d = iso.split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def esc(s):
    return html.escape(s, quote=True)


def parse():
    arts = []
    for path in sorted(glob.glob(os.path.join(SRC, '*.txt'))):
        text = open(path, encoding='utf-8').read()
        for chunk in re.split(r'^=====\s*$', text, flags=re.M):
            if not chunk.strip():
                continue
            head, _, body = chunk.strip().partition('\n---\n')
            a = {'faq': [], 'file': os.path.basename(path)}
            for line in head.splitlines():
                if not line.strip():
                    continue
                k, _, v = line.partition(':')
                k, v = k.strip(), v.strip()
                if k == 'faq':
                    q, _, ans = v.partition('||')
                    a['faq'].append((q.strip(), ans.strip()))
                else:
                    a[k] = v
            for req in ('slug', 'title', 'description', 'h1', 'lede', 'date', 'category'):
                if not a.get(req):
                    sys.exit(f'{path}: article {a.get("slug")} is missing {req}')
            if a['category'] not in CATS:
                sys.exit(f'{path}: unknown category {a["category"]}')
            if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a['slug']):
                sys.exit(f'bad slug {a["slug"]}')
            a['body'] = body.strip()
            a.setdefault('type', 'news')
            a['tools'] = [t.strip() for t in a.get('tools', '').split(',') if t.strip()] or DEFAULT_TOOLS
            arts.append(a)
    slugs = [a['slug'] for a in arts]
    dup = {s for s in slugs if slugs.count(s) > 1}
    if dup:
        sys.exit(f'duplicate slugs: {dup}')
    return arts


def link_body(body, known):
    def news_ref(m):
        s = m.group(1)
        if s not in known:
            sys.exit(f'broken news link: {s}')
        return f'{s}.html'
    body = re.sub(r'news:([a-z0-9-]+)', news_ref, body)
    body = body.replace('href="@/', 'href="../')
    # official links open as normal links but carry rel=noopener
    body = re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" rel="noopener">', body)
    return body


HEAD_STYLE = """<style>[hidden]{display:none!important}body{margin:0}
.article .tbl{overflow-x:auto;-webkit-overflow-scrolling:touch}
.article .tbl table{min-width:420px}
.article .tbl td,.article .tbl th{vertical-align:top}
.article .updated{color:var(--muted);font-size:.9rem;margin:0}
.article .crumbs{font-size:.88rem;color:var(--muted)}
.article .crumbs a{color:inherit}
.article .status{display:inline-block;font-size:.85rem;font-weight:700;border-radius:999px;padding:3px 12px;background:var(--surface-2);border:1px solid var(--line)}
.article .status.hot{background:var(--accent);color:var(--accent-ink);border-color:transparent}
.article .unv{font-size:.88em;color:var(--muted)}
.article .job-list{list-style:none;padding:0;gap:12px}
.article .job-list li{border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--surface)}
.article .job-list b a{color:inherit}
.article .job-list p{margin:6px 0 0;color:var(--muted);font-size:.95rem}
.article .practice{border:1px solid var(--line);border-radius:14px;padding:14px 16px;background:var(--surface)}
.article .practice h2{margin-top:0}
.article .faq h3{margin-top:12px}
.article .faq p{margin:4px 0 0}
.article .top-story{border:2px solid var(--accent);border-radius:14px;padding:14px 16px;background:var(--accent-soft);margin:18px 0}
.article .top-story h2{margin:6px 0}
.article .top-story h2 a{color:inherit}
</style>"""

HEADER = """<header class="top"><div class="wrap">
  <a class="brand" href="../index.html"><b>ਅੱਖਰ</b><span>Akhar</span></a>
  <nav class="nav" aria-label="Main"><a href="../index.html#learn">Lessons</a><a href="../psssb-typing-test.html">PSSSB test</a><a href="../punjab-gk-mock-test.html">GK mock test</a><a href="../punjabi-qualifying-test.html">Punjabi test</a><a href="../govt-jobs-punjab.html">Govt jobs</a><a href="index.html" class="on">ਖ਼ਬਰਾਂ</a></nav>
</div></header>"""

FOOTER = """<footer><div class="wrap foot">
  <nav class="foot-links" aria-label="Site"><a href="../about.html">About</a> · <a href="index.html">ਪੰਜਾਬੀ ਖ਼ਬਰਾਂ</a> · <a href="../govt-jobs-punjab.html">Punjab govt jobs</a> · <a href="../index.html">ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ ਸਿੱਖੋ</a> · <a href="../psssb-typing-test.html">PSSSB typing test</a> · <a href="../punjabi-typing-test-online.html">Punjabi typing test</a> · <a href="../punjab-gk-mock-test.html">Punjab GK mock test</a> · <a href="../punjabi-grammar-mock-test.html">Punjabi grammar test</a> · <a href="../punjabi-qualifying-test.html">Punjabi qualifying test</a> · <a href="../computer-digital-literacy-mock-test.html">Computer mock test</a> · <a href="../daily-quiz.html">Daily quiz</a> · <a href="../contact.html">Contact</a> · <a href="../privacy.html">Privacy policy</a> · <a href="../terms.html">Terms of use</a> · <a href="../disclaimer.html">Disclaimer</a></nav>
  <p>ਅੱਖਰ (Akhar) ਇੱਕ ਸੁਤੰਤਰ ਅਭਿਆਸ ਵੈੱਬਸਾਈਟ ਹੈ। ਇਸ ਦਾ PSEB, PSSSB, PPSC, ਸਿੱਖਿਆ ਵਿਭਾਗ, ਪੰਜਾਬ ਪੁਲਿਸ ਜਾਂ ਕਿਸੇ ਵੀ ਭਰਤੀ ਬੋਰਡ ਨਾਲ ਕੋਈ ਸਬੰਧ ਨਹੀਂ। ਹਰ ਖ਼ਬਰ ਉਸ ਦੇ ਸਰੋਤ (ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਜਾਂ ਖ਼ਬਰ ਰਿਪੋਰਟਾਂ) ਪੜ੍ਹ ਕੇ ਆਪਣੇ ਸ਼ਬਦਾਂ ਵਿੱਚ ਲਿਖੀ ਗਈ ਹੈ; ਅੰਤਮ ਜਾਣਕਾਰੀ ਲਈ ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਹੀ ਮੰਨੋ। ਅਸੀਂ ਕਿਸੇ ਸਿਆਸੀ ਦਲ ਦਾ ਸਮਰਥਨ ਨਹੀਂ ਕਰਦੇ।</p>
</div></footer>"""


def head(title, desc, url, ld, og_type='article'):
    return f"""<!doctype html>
<html lang="pa">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="pa_IN">
<meta property="og:site_name" content="ਅੱਖਰ Akhar">
<meta property="og:image" content="{SITE}/icon-512.png">
<meta name="twitter:card" content="summary">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-R6NYJXQGZ3"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","G-R6NYJXQGZ3")</script>
<link rel="manifest" href="../manifest.json">
<meta name="theme-color" content="#A61E57">
<link rel="icon" href="../icon-192.png">
<link rel="apple-touch-icon" href="../icon-192.png">
<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("../sw.js").catch(()=>{{}}))</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+Paaji+2:wght@500;600;700;800&family=Mukta+Mahee:wght@400;500;600;700&family=Noto+Sans+Gurmukhi:wght@400;500;600&display=swap">
<link rel="stylesheet" href="../styles.css">
{HEAD_STYLE}
<script>try{{var t=(JSON.parse(localStorage.getItem('akhar.v1'))||{{}}).settings;t=t&&t.theme;if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' + chr(10) for x in ld)}<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8838962447426224"
     crossorigin="anonymous"></script>
</head>
<body>
{HEADER}
"""


PUBLISHER = {"@type": "Organization", "name": "ਅੱਖਰ Akhar", "url": SITE + "/",
             "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}}


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s)


def build_article(a, arts):
    url = f"{SITE}/news/{a['slug']}.html"
    cat_name = CATS[a['category']][0]
    ld = [{
        "@context": "https://schema.org",
        "@type": "NewsArticle" if a['type'] == 'news' else "Article",
        "headline": a['h1'][:110],
        "description": a['description'],
        "inLanguage": "pa",
        "datePublished": a['date'],
        "dateModified": a.get('modified', a['date']),
        "articleSection": cat_name,
        "image": [SITE + "/icon-512.png"],
        "mainEntityOfPage": url,
        "author": PUBLISHER,
        "publisher": PUBLISHER,
    }, {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ਅੱਖਰ", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "ਪੰਜਾਬੀ ਖ਼ਬਰਾਂ", "item": SITE + "/news/"},
            {"@type": "ListItem", "position": 3, "name": a['h1'], "item": url},
        ]}]
    if a['faq']:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(ans)}}
            for q, ans in a['faq']]})
    known = {x['slug'] for x in arts}
    out = [head(f"{a['title']} | ਅੱਖਰ", a['description'], url, ld)]
    out.append('<main class="wrap article">')
    out.append(f'  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">ਅੱਖਰ</a> › <a href="index.html">ਪੰਜਾਬੀ ਖ਼ਬਰਾਂ</a> › <a href="index.html#{a["category"]}">{esc(cat_name)}</a></nav>')
    out.append(f'  <div class="eyebrow">{esc(cat_name)}</div>')
    out.append(f'  <h1>{esc(a["h1"])}</h1>')
    mod = a.get('modified', a['date'])
    out.append(f'  <p class="updated">ਪ੍ਰਕਾਸ਼ਿਤ: <time datetime="{a["date"]}">{pa_date(a["date"])}</time>'
               + (f' · ਅੱਪਡੇਟ: <time datetime="{mod}">{pa_date(mod)}</time>' if mod != a['date'] else '')
               + ('. ਹੇਠਾਂ ਦਿੱਤੀਆਂ ਖ਼ਬਰ ਰਿਪੋਰਟਾਂ ਨੂੰ ਆਪਸ ਵਿੱਚ ਮਿਲਾ ਕੇ ਲਿਖਿਆ ਗਿਆ।</p>' if a.get('sourced') == 'media'
                  else '. ਹੇਠਾਂ ਦਿੱਤੇ ਅਧਿਕਾਰਤ ਲਿੰਕਾਂ ਨਾਲ ਮਿਲਾ ਕੇ ਲਿਖਿਆ ਗਿਆ।</p>'))
    if a.get('status'):
        out.append(f'  <p><span class="status hot">{esc(a["status"])}</span></p>')
    out.append(f'  <p class="lede">{a["lede"]}</p>')
    out.append(link_body(a['body'], known))
    if a['faq']:
        out.append('  <section class="faq"><h2>ਅਕਸਰ ਪੁੱਛੇ ਜਾਂਦੇ ਸਵਾਲ</h2>')
        for q, ans in a['faq']:
            out.append(f'    <h3>{esc(q)}</h3><p>{link_body(ans, known)}</p>')
        out.append('  </section>')
    out.append('  <section class="practice"><h2>ਮੁਫ਼ਤ ਅਭਿਆਸ ਕਰੋ</h2><ul>')
    for t in a['tools']:
        href, name, sub = TOOLS[t]
        out.append(f'    <li><a href="../{href}"><b>{name}</b></a>: {sub}</li>')
    out.append('  </ul>')
    first = TOOLS[a['tools'][0]]
    out.append(f'  <p class="cta-row"><a class="btn" href="../{first[0]}">{first[1]}</a> <a class="btn alt" href="index.html">ਸਾਰੀਆਂ ਖ਼ਬਰਾਂ</a></p></section>')
    rel = [x for x in arts if x['category'] == a['category'] and x['slug'] != a['slug']]
    rel += [x for x in arts if x['category'] != a['category'] and x['type'] != a['type'] and x not in rel]
    rel = rel[:5]
    out.append('  <h2>ਇਹ ਵੀ ਪੜ੍ਹੋ</h2><ul>')
    for x in rel:
        out.append(f'    <li><a href="{x["slug"]}.html">{esc(x["h1"])}</a></li>')
    out.append('  </ul>')
    out.append('  <p class="note">ਤਰੀਕਾਂ ਅਤੇ ਸ਼ਰਤਾਂ ਬਦਲ ਸਕਦੀਆਂ ਹਨ। ਅਰਜ਼ੀ ਭਰਨ, ਫ਼ੀਸ ਦੇਣ ਜਾਂ ਪ੍ਰੀਖਿਆ ਲਈ ਜਾਣ ਤੋਂ ਪਹਿਲਾਂ ਉੱਪਰ ਦਿੱਤਾ ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਜ਼ਰੂਰ ਖੋਲ੍ਹ ਕੇ ਵੇਖੋ। ਕੋਈ ਗਲਤੀ ਦਿਸੇ ਤਾਂ <a href="../contact.html">ਸਾਨੂੰ ਦੱਸੋ</a>।</p>')
    out.append('<div class="ad-slot" hidden></div>\n</main>')
    out.append(FOOTER)
    out.append('<script src="../js/ads.js"></script>\n</body>\n</html>\n')
    return '\n'.join(out)


def build_index(arts):
    url = f"{SITE}/news/"
    title = 'ਪੰਜਾਬ ਖ਼ਬਰਾਂ ਪੰਜਾਬੀ ਵਿੱਚ: ਅੱਜ ਦੀ ਮੁੱਖ ਖ਼ਬਰ, ਸਿੱਖਿਆ ਅਤੇ ਸਰਕਾਰੀ ਨੌਕਰੀਆਂ | ਅੱਖਰ'
    desc = 'ਪੰਜਾਬ ਦੀ ਅੱਜ ਦੀ ਮੁੱਖ ਖ਼ਬਰ, PSEB ਡੇਟਸ਼ੀਟ 2027, PSSSB ਨਤੀਜੇ ਅਤੇ ਕਾਊਂਸਲਿੰਗ, ਲੈਕਚਰਾਰ ਭਰਤੀ, PSTET, ਪੰਜਾਬ ਪੁਲਿਸ ਅਤੇ ਸਕੂਲ ਦਾਖ਼ਲਿਆਂ ਦੀਆਂ ਤਾਜ਼ਾ ਖ਼ਬਰਾਂ ਪੰਜਾਬੀ ਵਿੱਚ, ਅਧਿਕਾਰਤ ਲਿੰਕਾਂ ਸਮੇਤ।'
    srt = sorted(arts, key=lambda x: (x.get('modified', x['date']), x['type'] == 'news'), reverse=True)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": 'ਪੰਜਾਬੀ ਖ਼ਬਰਾਂ', "inLanguage": "pa",
           "url": url, "description": desc, "publisher": PUBLISHER,
           "mainEntity": {"@type": "ItemList", "itemListElement": [
               {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/news/{x['slug']}.html", "name": x['h1']}
               for i, x in enumerate(srt)]}}]
    out = [head(title, desc, url, ld, og_type='website')]
    out.append('<main class="wrap article">')
    out.append('  <div class="eyebrow">ਪੰਜਾਬੀ ਖ਼ਬਰਾਂ</div>')
    out.append('  <h1>ਪੰਜਾਬ ਖ਼ਬਰਾਂ: ਅੱਜ ਦੀ ਮੁੱਖ ਖ਼ਬਰ, ਸਿੱਖਿਆ ਅਤੇ ਸਰਕਾਰੀ ਨੌਕਰੀਆਂ</h1>')
    newest = max(x.get('modified', x['date']) for x in arts)
    out.append(f'  <p class="updated">ਆਖਰੀ ਅੱਪਡੇਟ: <time datetime="{newest}">{pa_date(newest)}')
    out.append('</time></p>')
    out.append('  <p class="lede">ਪ੍ਰੀਖਿਆਵਾਂ, ਨਤੀਜੇ, ਭਰਤੀਆਂ ਅਤੇ ਦਾਖ਼ਲਿਆਂ ਦੀ ਜਾਣਕਾਰੀ ਸਿੱਧੀ ਪੰਜਾਬੀ ਵਿੱਚ। ਨਾਲ ਹੀ ਪੰਜਾਬ ਦੀ ਦਿਨ ਦੀ ਸਭ ਤੋਂ ਅਹਿਮ ਖ਼ਬਰ, ਪ੍ਰੀਖਿਆ ਲਈ ਮੁੱਖ ਤੱਥਾਂ ਸਮੇਤ। ਹਰ ਖ਼ਬਰ ਨਾਲ ਉਸ ਦੇ ਸਰੋਤ (ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਜਾਂ ਖ਼ਬਰ ਰਿਪੋਰਟਾਂ) ਦੇ ਲਿੰਕ ਦਿੱਤੇ ਗਏ ਹਨ।</p>')
    out.append('  <p class="cta-row"><a class="btn" href="../index.html#learn">ਮੁਫ਼ਤ ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ ਸਿੱਖੋ</a> <a class="btn alt" href="../psssb-typing-test.html">PSSSB ਟਾਈਪਿੰਗ ਮੌਕ ਟੈਸਟ</a></p>')
    top = featured(arts)
    if top:
        out.append(f'  <section class="top-story"><div class="eyebrow">ਅੱਜ ਦੀ ਮੁੱਖ ਖ਼ਬਰ · {pa_date(top["date"])}</div>'
                   f'<h2><a href="{top["slug"]}.html">{esc(top["h1"])}</a></h2><p>{esc(top["description"])}</p>'
                   f'<p><a class="btn" href="{top["slug"]}.html">ਪੂਰੀ ਖ਼ਬਰ ਪੜ੍ਹੋ</a></p></section>')
    out.append('  <h2>ਤਾਜ਼ਾ ਖ਼ਬਰਾਂ</h2><ul class="job-list">')
    for x in [y for y in srt if y['type'] == 'news' and y is not top][:6]:
        out.append(f'    <li><b><a href="{x["slug"]}.html">{esc(x["h1"])}</a></b><p>{esc(x["description"])}</p></li>')
    out.append('  </ul>')
    for c in CAT_ORDER:
        items = [x for x in srt if x['category'] == c]
        if not items:
            continue
        name, sub = CATS[c]
        out.append(f'  <h2 id="{c}">{esc(name)}</h2><p class="unv">{esc(sub)}</p><ul class="job-list">')
        for x in items:
            out.append(f'    <li><b><a href="{x["slug"]}.html">{esc(x["h1"])}</a></b><p>{esc(x["description"])}</p></li>')
        out.append('  </ul>')
    out.append('<div class="ad-slot" hidden></div>\n</main>')
    out.append(FOOTER)
    out.append('<script src="../js/ads.js"></script>\n</body>\n</html>\n')
    return '\n'.join(out)


def featured(arts):
    ps = [x for x in arts if x['category'] == 'punjab']
    return max(ps, key=lambda x: x['date']) if ps else None


def update_home(arts):
    path = os.path.join(ROOT, 'index.html')
    page = open(path, encoding='utf-8').read()
    top = featured(arts)
    srt = sorted([x for x in arts if x['type'] == 'news' and x is not top],
                 key=lambda x: x.get('modified', x['date']), reverse=True)[:3]
    out = ['<!-- news:start (written by tools/build-news.py) -->', '  <section class="home-news" aria-labelledby="home-news-h">',
           '    <div class="home-news-head"><h2 id="home-news-h">ਪੰਜਾਬ ਖ਼ਬਰਾਂ <span class="muted">Punjab news</span></h2><a href="news/index.html">ਸਾਰੀਆਂ ਖ਼ਬਰਾਂ →</a></div>']
    if top:
        out.append(f'    <a class="home-top" href="news/{top["slug"]}.html"><span class="eyebrow">ਅੱਜ ਦੀ ਮੁੱਖ ਖ਼ਬਰ · {pa_date(top["date"])}</span>'
                   f'<b>{esc(top["h1"])}</b><span>{esc(top["description"])}</span></a>')
    out.append('    <ul>')
    for x in srt:
        out.append(f'      <li><a href="news/{x["slug"]}.html">{esc(x["h1"])}</a></li>')
    out.append('    </ul>\n  </section>\n  <!-- news:end -->')
    new, n = re.subn(r'<!-- news:start.*?<!-- news:end -->', lambda m: '\n'.join(out), page, flags=re.S)
    if n != 1:
        sys.exit('index.html: news markers not found')
    open(path, 'w', encoding='utf-8').write(new)


def update_sitemap(arts):
    path = os.path.join(ROOT, 'sitemap.xml')
    xml = open(path, encoding='utf-8').read()
    xml = re.sub(r'  <url><loc>https://punjabexamprep\.in/news/[^<]*</loc>.*?</url>\n', '', xml)
    newest = max(x.get('modified', x['date']) for x in arts)
    lines = [f'  <url><loc>{SITE}/news/</loc><lastmod>{newest}</lastmod></url>']
    for x in sorted(arts, key=lambda x: x['slug']):
        lines.append(f'  <url><loc>{SITE}/news/{x["slug"]}.html</loc><lastmod>{x.get("modified", x["date"])}</lastmod></url>')
    xml = xml.replace('</urlset>', '\n'.join(lines) + '\n</urlset>')
    open(path, 'w', encoding='utf-8').write(xml)


def main():
    arts = parse()
    os.makedirs(OUT, exist_ok=True)
    for a in arts:
        for t in a['tools']:
            if t not in TOOLS:
                sys.exit(f'{a["slug"]}: unknown tool {t}')
        open(os.path.join(OUT, a['slug'] + '.html'), 'w', encoding='utf-8').write(build_article(a, arts))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(build_index(arts))
    update_sitemap(arts)
    update_home(arts)
    print(f'built {len(arts)} articles')


if __name__ == '__main__':
    main()
