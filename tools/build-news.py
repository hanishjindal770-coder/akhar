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
  archived (optional: 'yes' for a notice that is out of date or covered by another
    article). An archived page stays online for old links, but gets noindex, no ads,
    an "out of date" banner, and is left out of every list and the sitemap.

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
CAT_ORDER = ['psssb', 'pseb', 'teachers', 'admissions', 'police', 'guides']

TOOLS = {
    'typing': ('akhar/#learn', 'ਮੁਫ਼ਤ ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ ਸਿੱਖੋ (ਰਾਵੀ ਫੌਂਟ)', 'ਘਰ ਬੈਠੇ ਰਾਵੀ ਅਤੇ INSCRIPT ਕੀਬੋਰਡ ਦੇ 57 ਪਾਠ।'),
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
            a['archived'] = a.get('archived', '').lower() in ('yes', 'true', '1')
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


DAYS = ['ਸੋਮਵਾਰ', 'ਮੰਗਲਵਾਰ', 'ਬੁੱਧਵਾਰ', 'ਵੀਰਵਾਰ', 'ਸ਼ੁੱਕਰਵਾਰ', 'ਸ਼ਨੀਵਾਰ', 'ਐਤਵਾਰ']
DESK = 'Hanish Kumar'
DESK_LINK = '../editorial-policy.html'


def pa_day(iso):
    import datetime
    return DAYS[datetime.date.fromisoformat(iso).weekday()]


def strip_html():
    return """<div class="n-strip"><div class="n-wrap">
  <a class="n-home" href="../index.html">ਅੱਖਰ · Punjab Exam Prep</a><a href="../students/">ਵਿਦਿਆਰਥੀ</a><a href="../akhar/#learn">ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ</a><a href="../psssb-typing-test.html">PSSSB ਟੈਸਟ</a><a href="../punjab-gk-mock-test.html">GK ਮੌਕ ਟੈਸਟ</a><a href="../daily-quiz.html">ਰੋਜ਼ਾਨਾ ਕੁਇਜ਼</a><a href="../govt-jobs-punjab.html">ਸਰਕਾਰੀ ਨੌਕਰੀਆਂ</a>
</div></div>"""


def masthead(newest, compact=False):
    cls = 'n-mast compact' if compact else 'n-mast'
    tag = 'h1' if not compact else 'div'
    return f"""<header class="{cls}"><div class="n-wrap">
  <div class="n-date"><b>ਆਖਰੀ ਅੱਪਡੇਟ</b>{pa_date(newest)}</div>
  <{tag} style="margin:0"><a class="n-logo" href="index.html"><b>ਅੱਖਰ ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ</b><span>ਪੰਜਾਬ ਦੀਆਂ ਭਰਤੀ ਅਤੇ ਬੋਰਡ ਪ੍ਰੀਖਿਆਵਾਂ, ਪੰਜਾਬੀ ਵਿੱਚ</span></a></{tag}>
  <div class="n-mast-r"><a href="../daily-quiz.html">ਅੱਜ ਦਾ ਕੁਇਜ਼</a></div>
</div></header>"""


def sections(on=None):
    ON = ' class="on"'
    links = ''.join(f'<a href="index.html#{c}"{ON if c == on else ""}>{esc(CATS[c][0])}</a>' for c in CAT_ORDER)
    return f'<nav class="n-sections" aria-label="ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ ਦੇ ਭਾਗ"><div class="n-wrap"><a href="index.html"{ON if on == "home" else ""}>ਮੁੱਖ ਪੰਨਾ</a>{links}</div></nav>'


FOOTER = """<footer class="n-foot"><div class="n-wrap">
  <a class="n-logo-s" href="index.html">ਅੱਖਰ ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ</a>
  <nav aria-label="Site"><a href="../students/">ਵਿਦਿਆਰਥੀ ਕੋਨਾ</a><a href="../akhar/">ਪੰਜਾਬੀ ਟਾਈਪਿੰਗ ਸਿੱਖੋ</a><a href="../govt-jobs-punjab.html">Punjab govt jobs</a><a href="../psssb-typing-test.html">PSSSB typing test</a><a href="../punjab-gk-mock-test.html">Punjab GK mock test</a><a href="../punjabi-qualifying-test.html">Punjabi qualifying test</a><a href="../daily-quiz.html">Daily quiz</a><a href="../about.html">About</a><a href="../contact.html">Contact</a><a href="../privacy.html">Privacy policy</a><a href="../terms.html">Terms of use</a><a href="../disclaimer.html">Disclaimer</a><a href="../editorial-policy.html">Editorial policy</a></nav>
  <p>ਅੱਖਰ (Akhar) ਇੱਕ ਸੁਤੰਤਰ ਵੈੱਬਸਾਈਟ ਹੈ। ਇਸ ਦਾ PSEB, PSSSB, PPSC, ਸਿੱਖਿਆ ਵਿਭਾਗ, ਪੰਜਾਬ ਪੁਲਿਸ ਜਾਂ ਕਿਸੇ ਵੀ ਭਰਤੀ ਬੋਰਡ ਨਾਲ ਕੋਈ ਸਬੰਧ ਨਹੀਂ। ਹਰ ਖ਼ਬਰ ਉਸ ਦੇ ਸਰੋਤ (ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਜਾਂ ਖ਼ਬਰ ਰਿਪੋਰਟਾਂ) ਪੜ੍ਹ ਕੇ ਆਪਣੇ ਸ਼ਬਦਾਂ ਵਿੱਚ ਲਿਖੀ ਗਈ ਹੈ; ਅੰਤਮ ਜਾਣਕਾਰੀ ਲਈ ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਹੀ ਮੰਨੋ। ਅਸੀਂ ਕਿਸੇ ਸਿਆਸੀ ਦਲ ਦਾ ਸਮਰਥਨ ਨਹੀਂ ਕਰਦੇ।</p>
</div></footer>"""


ADSENSE = '''<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8838962447426224"
     crossorigin="anonymous"></script>
'''


def head(title, desc, url, ld, og_type='article', archived=False):
    robots = '<meta name="robots" content="noindex,follow">\n' if archived else ''
    ads = '' if archived else ADSENSE
    return f"""<!doctype html>
<html lang="pa">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}<link rel="canonical" href="{url}">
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
<meta name="theme-color" content="#0B3D91">
<link rel="icon" href="../icon-192.png">
<link rel="apple-touch-icon" href="../icon-192.png">
<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("../sw.js").catch(()=>{{}}))</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Gurmukhi:wght@400;700;800&family=Noto+Serif:wght@400;700;800&family=Noto+Sans+Gurmukhi:wght@400;600;700&display=swap">
<link rel="stylesheet" href="news.css">
<script>try{{var t=(JSON.parse(localStorage.getItem('akhar.v1'))||{{}}).settings;t=t&&t.theme;if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' + chr(10) for x in ld)}{ads}<script data-cfasync="false" src="https://abscloud.org/1/6210065b5a3cfe25537cf8b257befa41"></script>
</head>
<body>
"""


PUBLISHER = {"@type": "Organization", "name": "ਅੱਖਰ Akhar", "url": SITE + "/",
             "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}}
AUTHOR = {"@type": "Person", "name": "Hanish Kumar", "url": SITE + "/about.html"}


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s)


def live(arts):
    return [x for x in arts if not x['archived']]


def newest_date(arts):
    return max(x.get('modified', x['date']) for x in arts)


def by_recent(arts):
    return sorted(arts, key=lambda x: (x.get('modified', x['date']), x['type'] == 'news'), reverse=True)


def story_meta(x):
    return f'<span class="kicker">{esc(CATS[x["category"]][0])}</span> · <time datetime="{x["date"]}">{pa_date(x.get("modified", x["date"]))}</time>'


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
        "author": AUTHOR,
        "publisher": PUBLISHER,
    }, {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ਅੱਖਰ", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ", "item": SITE + "/news/"},
            {"@type": "ListItem", "position": 3, "name": a['h1'], "item": url},
        ]}]
    if a['faq']:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(ans)}}
            for q, ans in a['faq']]})
    known = {x['slug'] for x in arts}
    if a['archived']:
        ld = ld[:2]  # no FAQ rich results for an out-of-date page
    out = [head(f"{a['title']} | ਅੱਖਰ", a['description'], url, ld, archived=a['archived'])]
    out += [strip_html(), masthead(newest_date(live(arts)), compact=True), sections(a['category'])]
    out.append('<main class="n-wrap"><div class="art"><article>')
    out.append(f'  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">ਅੱਖਰ</a> › <a href="index.html">ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ</a> › <a href="index.html#{a["category"]}">{esc(cat_name)}</a></nav>')
    flag = f'<span class="flag">{esc(a["status"])}</span>' if a.get('status') else ''
    out.append(f'  <div>{flag}<a class="kicker" href="index.html#{a["category"]}">{esc(cat_name)}</a></div>')
    if a['archived']:
        out.append('  <p class="archived-note">ਇਹ ਪੁਰਾਣੀ ਸੂਚਨਾ ਹੈ ਅਤੇ ਹੁਣ ਅੱਪਡੇਟ ਨਹੀਂ ਕੀਤੀ ਜਾਂਦੀ। ਤਾਜ਼ਾ ਜਾਣਕਾਰੀ ਲਈ ਹੇਠਾਂ ਦਿੱਤੇ ਅਧਿਕਾਰਤ ਲਿੰਕ ਜਾਂ <a href="index.html">ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ</a> ਵੇਖੋ।</p>')
    out.append(f'  <h1>{esc(a["h1"])}</h1>')
    out.append(f'  <p class="standfirst">{esc(a["description"])}</p>')
    mod = a.get('modified', a['date'])
    src = 'ਖ਼ਬਰ ਰਿਪੋਰਟਾਂ ਦੇ ਆਧਾਰ ਉੱਤੇ' if a.get('sourced') == 'media' else 'ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਦੇ ਆਧਾਰ ਉੱਤੇ'
    place = f'{esc(a["place"])} · ' if a.get('place') else ''
    when = (f'<time datetime="{a["date"]}">{pa_date(a["date"])}</time>'
            + (f' · ਅੱਪਡੇਟ <time datetime="{mod}">{pa_date(mod)}</time>' if mod != a['date'] else ''))
    share = 'https://wa.me/?text=' + __import__('urllib.parse').parse.quote(f"{a['h1']} {url}")
    out.append(f'  <div class="byline"><span><b><a href="{DESK_LINK}">{DESK}</a></b> · {place}{when} · {src}</span>'
               f'<span class="share"><a href="{share}" rel="noopener" target="_blank">WhatsApp</a></span></div>')
    out.append('  <div class="body">')
    out.append(f'  <p class="drop">{a["lede"]}</p>')
    out.append(link_body(a['body'], known))
    if a['faq']:
        out.append('  <section class="faq"><h2>ਅਕਸਰ ਪੁੱਛੇ ਜਾਂਦੇ ਸਵਾਲ</h2>')
        for q, ans in a['faq']:
            out.append(f'    <h3>{esc(q)}</h3><p>{link_body(ans, known)}</p>')
        out.append('  </section>')
    out.append('  </div>')
    out.append('  <section class="practice"><h2>ਮੁਫ਼ਤ ਅਭਿਆਸ ਕਰੋ</h2><ul>')
    for t in a['tools']:
        href, name, sub = TOOLS[t]
        out.append(f'    <li><a href="../{href}"><b>{name}</b></a>: {sub}</li>')
    out.append('  </ul></section>')
    out.append('  <p class="note">ਤਰੀਕਾਂ ਅਤੇ ਸ਼ਰਤਾਂ ਬਦਲ ਸਕਦੀਆਂ ਹਨ। ਅਰਜ਼ੀ ਭਰਨ, ਫ਼ੀਸ ਦੇਣ ਜਾਂ ਪ੍ਰੀਖਿਆ ਲਈ ਜਾਣ ਤੋਂ ਪਹਿਲਾਂ ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਜ਼ਰੂਰ ਖੋਲ੍ਹ ਕੇ ਵੇਖੋ। ਕੋਈ ਗਲਤੀ ਦਿਸੇ ਤਾਂ <a href="../contact.html">ਸਾਨੂੰ ਦੱਸੋ</a>।</p>')
    if not a['archived']:
        out.append('<div class="ad-slot" hidden></div>')
    out.append('</article>')
    # sidebar: latest + related
    pool = live(arts)
    latest = [x for x in by_recent(pool) if x['type'] == 'news' and x['slug'] != a['slug']][:5]
    rel = [x for x in pool if x['category'] == a['category'] and x['slug'] != a['slug']]
    rel += [x for x in pool if x['category'] != a['category'] and x['type'] != a['type'] and x not in rel]
    rel = [x for x in rel if x not in latest][:5]
    out.append('<aside class="side"><div class="sticky">')
    for title, items in (('ਤਾਜ਼ਾ ਅੱਪਡੇਟ', latest), ('ਇਹ ਵੀ ਪੜ੍ਹੋ', rel)):
        if not items:
            continue
        out.append(f'  <section><h2>{title}</h2><ol>')
        for x in items:
            out.append(f'    <li><div><h3 class="hl"><a href="{x["slug"]}.html">{esc(x["h1"])}</a></h3><div class="meta">{pa_date(x.get("modified", x["date"]))}</div></div></li>')
        out.append('  </ol></section>')
    out.append('</div></aside>')
    out.append('</div></main>')
    out.append(FOOTER)
    out.append(('' if a['archived'] else '<script src="../js/ads.js"></script>\n') + '</body>\n</html>\n')
    return '\n'.join(out)


def build_index(arts):
    url = f"{SITE}/news/"
    title = 'ਪੰਜਾਬ ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ ਪੰਜਾਬੀ ਵਿੱਚ: PSEB, PSSSB, ਅਧਿਆਪਕ ਭਰਤੀ ਅਤੇ ਤਿਆਰੀ ਗਾਈਡ | ਅੱਖਰ'
    desc = 'PSEB ਪ੍ਰੀਖਿਆਵਾਂ 2027, PSSSB ਭਰਤੀ, ਲੈਕਚਰਾਰ ਭਰਤੀ, PSTET, ਪੰਜਾਬ ਪੁਲਿਸ ਅਤੇ ਸਕੂਲ ਦਾਖ਼ਲਿਆਂ ਦੀ ਜਾਣਕਾਰੀ ਅਤੇ ਤਿਆਰੀ ਗਾਈਡਾਂ ਪੰਜਾਬੀ ਵਿੱਚ, ਹਰ ਲੇਖ ਵਿੱਚ ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਦੇ ਲਿੰਕ ਸਮੇਤ।'
    arts = live(arts)
    srt = by_recent(arts)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": 'ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ', "inLanguage": "pa",
           "url": url, "description": desc, "publisher": PUBLISHER,
           "mainEntity": {"@type": "ItemList", "itemListElement": [
               {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/news/{x['slug']}.html", "name": x['h1']}
               for i, x in enumerate(srt)]}}]
    out = [head(title, desc, url, ld, og_type='website')]
    out += [strip_html(), masthead(newest_date(arts)), sections('home')]
    out.append('<main class="n-wrap">')
    top = featured(arts) or srt[0]
    latest = [y for y in srt if y['type'] == 'news' and y is not top][:6]
    flag = f'<span class="flag">{esc(top["status"])}</span>' if top.get('status') else ''
    out.append('<p class="n-about">ਇੱਥੇ ਪੰਜਾਬ ਦੀਆਂ ਭਰਤੀ ਅਤੇ ਬੋਰਡ ਪ੍ਰੀਖਿਆਵਾਂ ਦੇ ਅਹਿਮ ਨੋਟਿਸ ਆਸਾਨ ਪੰਜਾਬੀ ਵਿੱਚ ਸਮਝਾਏ ਜਾਂਦੇ ਹਨ। ਹਰ ਲੇਖ ਅਧਿਕਾਰਤ ਨੋਟਿਸ ਨਾਲ ਮਿਲਾ ਕੇ ਲਿਖਿਆ ਜਾਂਦਾ ਹੈ ਅਤੇ ਉਸ ਦਾ ਲਿੰਕ ਦਿੰਦਾ ਹੈ। ਪੁਰਾਣੀਆਂ ਸੂਚਨਾਵਾਂ ਹਟਾ ਦਿੱਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ। ਵੇਰਵਾ: <a href="../editorial-policy.html">ਸੰਪਾਦਕੀ ਨੀਤੀ</a>।</p>')
    out.append('<div class="front">')
    out.append(f'  <article class="lead"><div>{flag}{story_meta(top)}</div>'
               f'<h2 class="hl"><a href="{top["slug"]}.html">{esc(top["h1"])}</a></h2>'
               f'<p class="dek">{top["lede"]}</p>'
               f'<p class="meta">{DESK} · {pa_date(top["date"])}</p>'
               f'<a class="readmore" href="{top["slug"]}.html">ਪੂਰਾ ਲੇਖ ਪੜ੍ਹੋ →</a></article>')
    out.append('  <section class="latest"><h2>ਤਾਜ਼ਾ ਅੱਪਡੇਟ</h2><ol>')
    for x in latest:
        out.append(f'    <li><div><h3 class="hl"><a href="{x["slug"]}.html">{esc(x["h1"])}</a></h3><div class="meta">{story_meta(x)}</div></div></li>')
    out.append('  </ol></section>\n</div>')
    out.append('<div class="ad-slot" hidden></div>')
    for c in CAT_ORDER:
        items = [x for x in srt if x['category'] == c and x is not top]
        if not items:
            continue
        name, sub = CATS[c]
        out.append(f'<section class="sec" id="{c}"><div class="sec-head"><h2>{esc(name)}</h2><p>{esc(sub)}</p></div><div class="grid">')
        for i, x in enumerate(items):
            big = ' big' if i == 0 and len(items) >= 4 else ''
            out.append(f'  <article class="story{big}"><h3 class="hl"><a href="{x["slug"]}.html">{esc(x["h1"])}</a></h3>'
                       f'<p class="dek">{esc(x["description"])}</p><div class="meta">{pa_date(x.get("modified", x["date"]))}</div></article>')
        out.append('</div></section>')
    out.append('</main>')
    out.append(FOOTER)
    out.append('<script src="../js/ads.js"></script>\n</body>\n</html>\n')
    return '\n'.join(out)


def featured(arts):
    ps = [x for x in live(arts) if x['category'] == 'punjab']
    return max(ps, key=lambda x: x['date']) if ps else None


def update_home(arts):
    path = os.path.join(ROOT, 'index.html')
    page = open(path, encoding='utf-8').read()
    arts = live(arts)
    top = featured(arts)
    srt = sorted([x for x in arts if x['type'] == 'news' and x is not top],
                 key=lambda x: x.get('modified', x['date']), reverse=True)[:5]
    out = ['<!-- news:start (written by tools/build-news.py) -->', '  <section class="home-news" aria-labelledby="home-news-h">',
           '    <div class="hn-head"><h2 id="home-news-h"><a href="news/index.html">ਪ੍ਰੀਖਿਆ ਅੱਪਡੇਟ</a></h2><span class="hn-date">ਆਖਰੀ ਅੱਪਡੇਟ ' + pa_date(newest_date(arts)) + '</span><a class="hn-all" href="news/index.html">ਸਾਰੇ ਅੱਪਡੇਟ →</a></div>',
           '    <div class="hn-body">']
    if top:
        flag = f'<span class="hn-flag">{esc(top["status"])}</span>' if top.get('status') else ''
        out.append(f'    <article class="hn-lead">{flag}<span class="hn-kicker">{esc(CATS[top["category"]][0])}</span>'
                   f'<h3><a href="news/{top["slug"]}.html">{esc(top["h1"])}</a></h3><p>{esc(top["description"])}</p></article>')
    out.append('    <ul class="hn-list">')
    for x in srt:
        out.append(f'      <li><span class="hn-kicker">{esc(CATS[x["category"]][0])}</span><a href="news/{x["slug"]}.html">{esc(x["h1"])}</a></li>')
    out.append('    </ul>\n    </div>\n  </section>\n  <!-- news:end -->')
    new, n = re.subn(r'<!-- news:start.*?<!-- news:end -->', lambda m: '\n'.join(out), page, flags=re.S)
    if n != 1:
        sys.exit('index.html: news markers not found')
    open(path, 'w', encoding='utf-8').write(new)


def update_sitemap(arts):
    path = os.path.join(ROOT, 'sitemap.xml')
    xml = open(path, encoding='utf-8').read()
    xml = re.sub(r'  <url><loc>https://punjabexamprep\.in/news/[^<]*</loc>.*?</url>\n', '', xml)
    arts = live(arts)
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
