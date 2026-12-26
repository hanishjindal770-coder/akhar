#!/usr/bin/env python3
"""Build the student section (students/) from tools/student-src/*.txt.

A source file holds one or more pages separated by a line of '====='. Each page is
a header block of 'key: value' lines, a line '---', then the body HTML.

Header keys:
  slug, title (SEO title), description, h1, lede, date (YYYY-MM-DD, last checked),
  section (links | classes | essays | punjabi | formulas | career | tools), card (short name for lists), sub (one line for lists),
  faq (repeatable: 'question || answer'), lang (pa | en, default pa),
  script (optional: a file in js/), ads (optional: 'no' for calculators)
Body shorthand:
  '@/' is the site root, 'page:slug' links another student page.
  [table: Head | Head] ... one 'cell | cell' row per line ... [/table]
      ('[table: # | Head]' numbers the rows)
  [copy: Title] ... plain text ... [/copy]   a sample with a Copy button
  [links] ... one 'url | name | what it is for' per line ... [/links]   large buttons to official websites
  [cards: section]   the list of pages in a section

Run: python3 tools/build-students.py
It writes students/<slug>.html, students/index.html, the students block on the home page,
js/search-index.js and the /students/ entries in sitemap.xml.
"""
import glob, html, json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome import nav_html, foot_html, BRAND, ROOT, THEME_COLOR

SRC = os.path.join(ROOT, 'tools', 'student-src')
OUT = os.path.join(ROOT, 'students')
SITE = 'https://punjabexamprep.in'
SECTIONS = [
    ('links', 'ਅਧਿਕਾਰਤ ਵੈੱਬਸਾਈਟਾਂ', 'The correct government website for results, forms and jobs'),
    ('classes', 'ਆਪਣੀ ਜਮਾਤ ਚੁਣੋ', 'PSEB class 8, 10 and 12: dates, marks and official papers'),
    ('essays', 'ਪੰਜਾਬੀ ਲੇਖ', 'Punjabi essays for class 6 to 12'),
    ('punjabi', 'ਪੰਜਾਬੀ ਵਿਆਕਰਨ ਅਤੇ ਲਿਖਣ ਕਲਾ', 'Letters, muhavare, akhaan and word lists'),
    ('formulas', 'ਗਣਿਤ ਅਤੇ ਸਾਇੰਸ ਫ਼ਾਰਮੂਲੇ', 'Formula sheets in Punjabi and English'),
    ('career', 'ਅੱਗੇ ਕੀ ਕਰੀਏ', 'Courses, admissions and scholarships'),
    ('tools', 'ਵਿਦਿਆਰਥੀ ਟੂਲ', 'Calculators that work on your phone'),
]
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
esc = lambda s: html.escape(s, quote=True)
strip = lambda s: re.sub(r'<[^>]+>', '', s)


def nice(iso):
    y, m, d = iso.split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'


def parse():
    pages = []
    for path in sorted(glob.glob(os.path.join(SRC, '*.txt'))):
        for chunk in re.split(r'^=====\s*$', open(path, encoding='utf-8').read(), flags=re.M):
            if not chunk.strip():
                continue
            head, _, body = chunk.strip().partition('\n---\n')
            p = {'faq': [], 'lang': 'pa', 'ads': 'yes', 'body': body.strip()}
            for line in head.splitlines():
                k, _, v = line.partition(':')
                k, v = k.strip(), v.strip()
                if k == 'faq':
                    p['faq'].append(tuple(x.strip() for x in v.split('||')))
                else:
                    p[k] = v
            for req in ('slug', 'title', 'description', 'h1', 'lede', 'date', 'section', 'card', 'sub'):
                if not p.get(req):
                    sys.exit(f'{path}: page {p.get("slug")} is missing {req}')
            pages.append(p)
    slugs = [p['slug'] for p in pages]
    if len(slugs) != len(set(slugs)):
        sys.exit('duplicate slugs')
    return pages


def cards(pages, section, prefix='', skip=None, limit=None):
    items = [p for p in pages if p['section'] == section and p['slug'] != skip][:limit]
    return '<div class="s-cards">' + ''.join(
        f'<a href="{prefix}{p["slug"]}.html"><b>{esc(p["card"])}</b><span>{esc(p["sub"])}</span></a>' for p in items) + '</div>'


def table(m):
    heads = [h.strip() for h in m.group(1).split('|')]
    num = heads[0] == '#'
    rows = []
    for i, line in enumerate([x for x in m.group(2).splitlines() if x.strip()], 1):
        cells = [c.strip() for c in line.split('|')]
        if num:
            cells.insert(0, str(i))
        if len(cells) != len(heads):
            sys.exit(f'table row has {len(cells)} cells, expected {len(heads)}: {line}')
        rows.append('<tr>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>')
    return ('<div class="tbl"><table class="s-table"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in heads)
            + '</tr></thead><tbody>\n' + '\n'.join(rows) + '\n</tbody></table></div>')


def official_links(m):
    out = []
    for line in [x for x in m.group(1).splitlines() if x.strip()]:
        parts = [c.strip() for c in line.split('|')]
        if len(parts) != 3 or not parts[0].startswith('https://'):
            sys.exit(f'bad official link row: {line}')
        host = urllib.parse.urlsplit(parts[0]).hostname.removeprefix('www.')
        out.append(f'<a href="{esc(parts[0])}" rel="noopener"><b>{parts[1]}</b><span class="s-host" lang="en">{host}</span><span>{parts[2]}</span></a>')
    return '<div class="s-links">' + ''.join(out) + '</div>'


LINKS_NOTE = '<p class="note">Punjab Exam Prep ਨਿੱਜੀ ਵੈੱਬਸਾਈਟ ਹੈ, ਸਰਕਾਰੀ ਨਹੀਂ। ਅਸੀਂ ਫਾਰਮ ਜਾਂ ਫ਼ੀਸ ਨਹੀਂ ਲੈਂਦੇ। ਹੇਠਲੇ ਬਟਨ ਸਿੱਧੇ ਅਧਿਕਾਰਤ ਸਾਈਟ ਖੋਲ੍ਹਦੇ ਹਨ।</p>'


def render(body, pages):
    known = {p['slug'] for p in pages}

    def ref(m):
        if m.group(1) not in known:
            sys.exit(f'broken page link: {m.group(1)}')
        return f'href="{m.group(1)}.html"'
    body = re.sub(r'\[table: (.*?)\]\n(.*?)\[/table\]', table, body, flags=re.S)
    body = re.sub(r'\[links\]\n(.*?)\[/links\]', official_links, body, flags=re.S)
    body = re.sub(r'\[copy: (.*?)\]\n(.*?)\n\[/copy\]', lambda m:
                  f'<section class="s-copy"><div class="s-copyhead"><h2>{m.group(1)}</h2><button type="button" class="ghost" data-copy>Copy</button></div><div class="s-sample">{m.group(2)}</div></section>', body, flags=re.S)
    body = re.sub(r'\[cards: (\w+)\]', lambda m: cards(pages, m.group(1)), body)
    body = re.sub(r'href="page:([a-z0-9-]+)"', ref, body)
    body = body.replace('href="@/', 'href="../')
    return re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" rel="noopener">', body)


def head(title, desc, url, lang, ld, ads=True):
    ads = '' if not ads else '''<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8838962447426224"
     crossorigin="anonymous"></script>
'''
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/icon-512.png">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-R6NYJXQGZ3"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","G-R6NYJXQGZ3")</script>
<link rel="manifest" href="../manifest.json">
<meta name="theme-color" content="{THEME_COLOR}">
<link rel="icon" href="../icon-192.png">
<link rel="apple-touch-icon" href="../icon-192.png">
<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("../sw.js").catch(()=>{{}}))</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+Paaji+2:wght@500;600;700;800&family=Mukta+Mahee:wght@400;500;600;700&family=Noto+Sans+Gurmukhi:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="../styles.css">
<style>[hidden]{{display:none!important}}body{{margin:0}}</style>
<script>try{{var t=(JSON.parse(localStorage.getItem('akhar.v1'))||{{}}).settings;t=t&&t.theme;if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
{lds}{ads}</head>
<body>
'''


def top(page):
    return f'''<header class="top"><div class="wrap">
  <a class="brand" href="../index.html">{BRAND}</a>
  {nav_html(page, '../')}
</div></header>
'''


def foot(scripts):
    s = ''.join(f'<script src="../js/{x}"></script>\n' for x in scripts)
    return f'''<footer><div class="wrap foot">
  {foot_html('../')}
  <p>Punjab Exam Prep is an independent website and is not affiliated with the Punjab School Education Board or any government department. Always confirm dates, marks and rules on the official website.</p>
</div></footer>
{s}</body>
</html>
'''


ORG = {"@type": "Organization", "name": "Punjab Exam Prep", "url": SITE + "/"}


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def build_page(p, pages):
    url = f'{SITE}/students/{p["slug"]}.html'
    ads = p['ads'] != 'no'
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": strip(p['h1'])[:110], "description": p['description'],
           "inLanguage": p['lang'], "dateModified": p['date'], "datePublished": p.get('published', p['date']), "mainEntityOfPage": url,
           "author": {"@type": "Person", "name": "Hanish Kumar", "url": SITE + "/about.html"}, "publisher": ORG},
          crumbs_ld([('Home', SITE + '/'), ('Students', SITE + '/students/'), (p['card'], url)])]
    if p['faq']:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in p['faq']]})
    share = 'https://wa.me/?text=' + urllib.parse.quote(f'{strip(p["h1"])} {url}')
    name = dict((k, n) for k, n, _ in SECTIONS)[p['section']]
    out = [head(p['title'], p['description'], url, p['lang'], ld, ads), top('students/' + p['slug']),
           '<main class="wrap article s-page">',
           f'  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> › <a href="index.html">Students</a> › {esc(p["card"])}</nav>',
           f'  <h1>{p["h1"]}</h1>',
           f'  <div class="s-meta no-print"><span class="muted">Updated {nice(p["date"])}</span><a class="ghost" href="{share}" rel="noopener" target="_blank">WhatsApp</a><button type="button" class="ghost" data-print>Print / PDF</button></div>',
           f'  <p class="lede">{p["lede"]}</p>' + (LINKS_NOTE if p['section'] == 'links' else ''), render(p['body'], pages)]
    if p['faq']:
        out.append('  <h2>' + ('ਅਕਸਰ ਪੁੱਛੇ ਜਾਂਦੇ ਸਵਾਲ' if p['lang'] == 'pa' else 'Common questions') + '</h2>')
        out += [f'  <h3>{esc(q)}</h3><p>{render(a, pages)}</p>' for q, a in p['faq']]
    if ads:
        out.append('<div class="ad-slot" hidden></div>')
    out.append(f'  <h2 class="no-print">{esc(name)}</h2>\n  <div class="no-print">{cards(pages, p["section"], skip=p["slug"])}</div>')
    out.append('</main>')
    out.append(foot(['student.js'] + [x.strip() for x in p.get('script', '').split(',') if x.strip()] + (['ads.js'] if ads else [])))
    return '\n'.join(out)


def section_blocks(pages, prefix=''):
    return '\n'.join(f'<section class="s-sec" id="{k}"><div class="s-sechead"><h2 lang="pa">{n}</h2><span>{s}</span></div>{cards(pages, k, prefix)}</section>' for k, n, s in SECTIONS)


def build_index(pages):
    url = SITE + '/students/'
    title = 'Student Corner: PSEB Class 8, 10, 12, Punjabi Essays, Grammar and Formulas'
    desc = 'Free study material for Punjab students: PSEB class 8, 10 and 12 exam dates and marks, Punjabi essays, applications, muhavare, word lists, maths and science formulas, scholarships and calculators.'
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "description": desc, "url": url, "publisher": ORG,
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{SITE}/students/{p["slug"]}.html', "name": p['card']} for i, p in enumerate(pages)]}},
          crumbs_ld([('Home', SITE + '/'), ('Students', url)])]
    return '\n'.join([head(title, desc, url, 'en-IN', ld), top('students/'), '<main class="wrap s-hub">',
        '<div><h1><span lang="pa">ਵਿਦਿਆਰਥੀ ਕੋਨਾ</span>: study material for Punjab students</h1><p class="lede">Board exam dates, ready-to-learn Punjabi essays and letters, grammar lists, formula sheets, official website links and calculators. Everything is free, needs no login and can be printed or saved as PDF.</p></div>',
        section_blocks(pages), '<div class="ad-slot" hidden></div>', '</main>', foot(['ads.js'])])


def update_home(pages):
    path = os.path.join(ROOT, 'index.html')
    s = open(path, encoding='utf-8').read()
    block = '<!-- students:start (written by tools/build-students.py) -->\n' + '\n'.join(
        f'<section class="s-sec"><div class="s-sechead"><h2 lang="pa">{n}</h2><span>{sub}</span></div>{cards(pages, k, "students/", limit=8)}</section>'
        for k, n, sub in SECTIONS if k != 'classes') + '\n<!-- students:end -->'
    s, n = re.subn(r'<!-- students:start.*?<!-- students:end -->', lambda m: block, s, flags=re.S)
    if n != 1:
        sys.exit('index.html: students markers not found')
    open(path, 'w', encoding='utf-8').write(s)


def update_sitemap(pages):
    path = os.path.join(ROOT, 'sitemap.xml')
    x = re.sub(r'  <url><loc>https://punjabexamprep\.in/students/[^<]*</loc>.*?</url>\n', '', open(path, encoding='utf-8').read())
    rows = [f'  <url><loc>{SITE}/students/</loc><lastmod>{max(p["date"] for p in pages)}</lastmod></url>']
    rows += [f'  <url><loc>{SITE}/students/{p["slug"]}.html</loc><lastmod>{p["date"]}</lastmod></url>' for p in pages]
    open(path, 'w', encoding='utf-8').write(x.replace('</urlset>', '\n'.join(rows) + '\n</urlset>'))


def search_index():
    """Title and description of every indexable page, for the search box on the home page."""
    items = []
    for f in ['akhar/index.html'] + sorted(os.path.relpath(x, ROOT) for g in ('students/*.html', '*.html', 'news/*.html') for x in glob.glob(os.path.join(ROOT, g))):
        s = open(os.path.join(ROOT, f), encoding='utf-8').read()
        if f in ('index.html', 'news/index.html') or 'name="robots" content="noindex' in s:
            continue
        t = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
        d = html.unescape(re.search(r'<meta name="description" content="(.*?)"', s, re.S).group(1))
        items.append([re.sub(r'\s*[|·]\s*(ਅੱਖਰ|Akhar)\s*$', '', t), re.sub(r'(^|/)index\.html$', r'\1', f), d])
    with open(os.path.join(ROOT, 'js', 'search-index.js'), 'w', encoding='utf-8') as o:
        o.write('// Written by tools/build-students.py. [title, link, description]\nwindow.SEARCH_INDEX = [\n' + ',\n'.join(json.dumps(i, ensure_ascii=False) for i in items) + '\n];\n')
    return len(items)


def main():
    pages = parse()
    os.makedirs(OUT, exist_ok=True)
    for p in pages:
        open(os.path.join(OUT, p['slug'] + '.html'), 'w', encoding='utf-8').write(build_page(p, pages))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(build_index(pages))
    update_home(pages)
    update_sitemap(pages)
    print(f'built {len(pages)} student pages, {search_index()} pages in the search index')


if __name__ == '__main__':
    main()
