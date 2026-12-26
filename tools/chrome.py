#!/usr/bin/env python3
"""Shared site chrome: one main menu and one footer menu for every page.

Edit NAV or FOOT below, then run `python3 tools/chrome.py`. It rewrites the
<nav class="nav"> and <nav class="foot-links"> blocks of every root page and of
akhar/index.html. tools/build-students.py imports the same functions.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_COLOR = '#0B3D91'

# (link from the site root, label, pages that light this item up)
NAV = [
    ('index.html', 'Home', ['index.html']),
    ('students/', 'Students <span lang="pa">ਵਿਦਿਆਰਥੀ</span>', ['students']),
    ('akhar/', 'Punjabi typing', ['akhar', 'typing', 'raavi', 'keyboard']),
    ('index.html#tests', 'Mock tests', ['mock-test', 'qualifying-test', 'crorepati', 'questions-answers']),
    ('daily-quiz.html', 'Daily quiz', ['daily-quiz']),
    ('govt-jobs-punjab.html', 'Govt jobs', ['govt-jobs', 'pspcl', 'ppsc', 'psssb-clerk', 'psssb-group', 'psssb-junior']),
    ('news/index.html', '<span lang="pa">ਅੱਪਡੇਟ</span> News', ['news']),
]

FOOT = [
    ('Students', [
        ('students/', 'Student corner'), ('students/pseb-class-10.html', 'PSEB Class 10'),
        ('students/pseb-class-12.html', 'PSEB Class 12'), ('students/pseb-class-8.html', 'PSEB Class 8'),
        ('students/punjabi-lekh.html', 'Punjabi essays'), ('students/punjabi-muhavare.html', 'Punjabi muhavare'),
        ('students/percentage-calculator.html', 'Percentage calculator')]),
    ('Punjabi typing', [
        ('akhar/', 'Akhar typing tutor'), ('psssb-typing-test.html', 'PSSSB typing test'),
        ('punjabi-typing-test-online.html', 'Punjabi typing test'), ('raavi-font-typing-test.html', 'Raavi font typing test'),
        ('raavi-typing-guide.html', 'Raavi typing guide'), ('punjab-typing-test-tips.html', 'Typing test tips'),
        ('punjabi-keyboard-layout.html', 'Keyboard layout chart')]),
    ('Mock tests', [
        ('daily-quiz.html', 'Daily quiz'), ('punjab-gk-mock-test.html', 'Punjab GK mock test'),
        ('punjab-gk-questions-answers.html', 'Punjab GK questions'), ('punjabi-grammar-mock-test.html', 'Punjabi grammar test'),
        ('punjabi-qualifying-test.html', 'Punjabi qualifying test'), ('computer-digital-literacy-mock-test.html', 'Computer mock test'),
        ('punjab-da-crorepati-quiz.html', 'Crorepati practice')]),
    ('Site', [
        ('students/official-websites-punjab.html', 'Official websites'), ('govt-jobs-punjab.html', 'Govt jobs'), ('news/index.html', 'Exam updates'), ('about.html', 'About'),
        ('contact.html', 'Contact'), ('privacy.html', 'Privacy policy'), ('terms.html', 'Terms of use'),
        ('disclaimer.html', 'Disclaimer'), ('editorial-policy.html', 'Editorial policy')]),
]


def active(page):
    """The NAV entry for a page path such as 'raavi-typing-guide.html' or 'students/index.html'."""
    for href, _, keys in NAV:
        if href == page:
            return href
    # the more specific sections come later in NAV, so look from the end
    for href, _, keys in reversed(NAV[1:]):
        if any(k in page for k in keys):
            return href
    return None


def nav_html(page, prefix=''):
    on = active(page)
    links = ''.join(f'<a href="{prefix}{h}"{" class=" + chr(34) + "on" + chr(34) if h == on else ""}>{t}</a>' for h, t, _ in NAV)
    return f'<nav class="nav" aria-label="Main">{links}</nav>'


def foot_html(prefix=''):
    cols = ''.join('<div><b>' + title + '</b>' + ''.join(f'<a href="{prefix}{h}">{t}</a>' for h, t in links) + '</div>' for title, links in FOOT)
    return f'<nav class="foot-links" aria-label="Site">{cols}</nav>'


BRAND = '<b>ਅੱਖਰ</b><span>Punjab Exam Prep</span>'


def sync(path, page, prefix):
    s = open(path, encoding='utf-8').read()
    n = re.sub(r'<nav class="nav" aria-label="Main">.*?</nav>', lambda m: nav_html(page, prefix), s, count=1, flags=re.S)
    n = re.sub(r'<nav class="foot-links" aria-label="Site">.*?</nav>', lambda m: foot_html(prefix), n, count=1, flags=re.S)
    n = re.sub(r'(<a class="brand"[^>]*>).*?</a>', lambda m: m.group(1) + BRAND + '</a>', n, count=1, flags=re.S)
    n = re.sub(r'<meta name="theme-color" content="[^"]*">', f'<meta name="theme-color" content="{THEME_COLOR}">', n)
    if n != s:
        open(path, 'w', encoding='utf-8').write(n)
        return 1
    return 0


def main():
    changed = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        changed += sync(p, os.path.basename(p), '')
    changed += sync(os.path.join(ROOT, 'akhar', 'index.html'), 'akhar/index.html', '../')
    print(f'menus updated on {changed} pages')


if __name__ == '__main__':
    main()
