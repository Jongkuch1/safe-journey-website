#!/usr/bin/env python3
"""Build the deployable site with clean addresses (/about, /programmes/ausbildung, ...).

Usage: python3 build_deploy.py <source index.html> <output repo folder>

The master index.html uses #page links (it also runs as a claude.ai artifact).
This script writes, into the output folder:
  - index.html and one <page>/index.html per page, so every clean address
    opens directly on a static host (Render serves folder/index.html);
  - one <page>/<section>/index.html per page section (/about/team), a copy
    of its page, so section links never need a #;
  - 404.html (the home page, used for unknown addresses);
  - i18n/<language>.js (one translation file per language; a visitor only
    downloads the language they choose);
  - img/ (the photos embedded in the master);
  - sitemap.xml and robots.txt.
Each page file carries <meta name="sjp-paths">, which switches the router
to clean addresses, plus its own <title>, description and canonical link.

Search engines and link previews need the logo as real files, so these stay in
the output folder and are added by hand, not generated: favicon.ico,
favicon.png, apple-touch-icon.png, logo.png and share.png. Keep their names,
because Google asks for a favicon address that doesn't change.
"""
import base64, hashlib, html as htm, json, os, re, sys

SITE = 'https://safejourneyprogram.com'
NAME = 'Safe Journey Program'
src, out = sys.argv[1], sys.argv[2]

# The short text search engines and link previews can show under each page title.
DESCRIPTIONS = {
    'home': 'Safe Journey Program (SJP) guides South Sudanese and other African applicants to study, vocational training, conferences and au pair stays in Germany and Europe.',
    'about': 'Who we are, our vision and values, where we work and the team behind Safe Journey Program.',
    'programmes': 'Compare our four programmes: university, vocational training (Ausbildung), conferences and fellowships, and au pair. See who can apply for each one.',
    'university': "Study for a Bachelor's or Master's degree in Germany: who can apply, routes into a university, money, documents and how we help.",
    'ausbildung': 'Vocational training (Ausbildung) in Germany: what it is, who can apply, the key requirements, the two routes and popular fields.',
    'conferences': 'International conferences and fellowships in Europe for African students, graduates and professionals: who can apply, types of funding and how we help.',
    'au-pair': "Live with a host family in Germany as an au pair: Germany's rules, who can apply, how we help and what you can do after your year.",
    'how-it-works': 'The 8 steps every Safe Journey Program applicant follows, from registration onwards, and how long each one takes.',
    'services': 'What Safe Journey Program provides: advice, finding opportunities, and help with applications and documents across our four programmes.',
    'guides': 'Practical guides to learning German, CV templates, costs and proof of money, scholarships, visas and staying safe.',
    'fees': 'How the Safe Journey Program fee works: applying is free, and your fee is agreed with you one-to-one and written into a contract.',
    'privacy': 'What information Safe Journey Program asks for, why we need it, who sees it and what you can ask us to do with it.',
    'faq': 'Answers to common questions about applying to Safe Journey Program, money, programmes, language, visas and safety.',
    'apply': 'Apply for Cohort 1 of Safe Journey Program, open to South Sudanese nationals wherever they live, or join the waitlist for other countries.',
    'contact': 'Contact Safe Journey Program: email addresses for general questions, applications, partnerships and finance.',
    'form': 'The Safe Journey Program application form for Cohort 1, for South Sudanese nationals wherever they live. Applying is free.',
    'waitlist': 'Join the Safe Journey Program waitlist if you are from a country other than South Sudan. We contact you when applications open there.',
}
for f in ('favicon.ico', 'favicon.png', 'apple-touch-icon.png', 'logo.png', 'share.png'):
    assert os.path.exists(os.path.join(out, f)), 'missing logo file in the output folder: ' + f
s = open(src, encoding='utf-8').read()

# The form must know where to send applications, or people would lose their answers.
assert 'const APPLY_URL=' not in s or re.search(r"const APPLY_URL='https://script\.google\.com/macros/s/[\w-]+/exec'", s) or '--test' in sys.argv, 'set APPLY_URL in the page script'

# 1. Move the translation dictionary into one file per language.
m = re.search(r'const D=(\{.*?\});\n', s, re.S)
D = json.loads(m.group(1))
os.makedirs(os.path.join(out, 'i18n'), exist_ok=True)
for lang, words in D.items():
    open(os.path.join(out, 'i18n', lang + '.js'), 'w', encoding='utf-8').write(
        '(window.SJP_D=window.SJP_D||{}).' + lang + '=' + json.dumps(words, ensure_ascii=False) + ';\n')
s = s[:m.start()] + 'const D=window.SJP_D=window.SJP_D||{};\n' + s[m.end():]
# a returning visitor's saved language loads just before the script that uses it
i = s.rfind('<script', 0, m.start())
s = s[:i] + '<script>try{var l=localStorage.getItem("sjp-lang");if(/^(' + '|'.join(D) + ')$/.test(l))document.write(\'<script src="/i18n/\'+l+\'.js"><\\/script>\')}catch(e){}</script>\n' + s[i:]

# 2. Save embedded photos as shared files, so every page stays small.
os.makedirs(os.path.join(out, 'img'), exist_ok=True)
def photo(m):
    data = base64.b64decode(m.group(1))
    name = 'img/' + hashlib.sha1(data).hexdigest()[:10] + '.jpg'
    open(os.path.join(out, name), 'wb').write(data)
    return '"/' + name + '"'
s = re.sub(r'"data:image/jpeg;base64,([^"]+)"', photo, s)

pages = re.findall(r'<main class="page[^"]*" id="p-([^"]+)"', s)
progs = ['university', 'ausbildung', 'conferences', 'au-pair']
path_of = lambda p: '/' if p == 'home' else ('/apply/' + p if p in ('form', 'waitlist') else '/programmes/' + p if p in progs else '/' + p)

missing = [p for p in pages if p not in DESCRIPTIONS]
assert not missing, 'add to DESCRIPTIONS: %s' % missing

# The master's icon is embedded, which Google can't fetch. Point to the files instead.
ICONS = ('<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
         '<link rel="icon" type="image/png" sizes="192x192" href="/favicon.png">\n'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')
s, n = re.subn(r'<link rel="icon"[^>]*href="data:[^"]*"[^>]*>', lambda m: ICONS, s)
assert n == 1, 'expected one embedded icon in the master, found %d' % n

# Tells Google the site's name and logo. Only the home page carries it.
SITE_DATA = {
    '@context': 'https://schema.org',
    '@graph': [
        {'@type': 'WebSite', '@id': SITE + '/#website', 'name': NAME,
         'alternateName': ['SJP', 'safejourneyprogram.com'], 'url': SITE + '/',
         'publisher': {'@id': SITE + '/#organization'}},
        {'@type': 'Organization', '@id': SITE + '/#organization', 'name': NAME,
         'alternateName': 'SJP', 'url': SITE + '/', 'logo': SITE + '/logo.png',
         'description': DESCRIPTIONS['home'], 'email': 'info@safejourneyprogram.com'},
    ],
}

def head_tags(pg, title):
    e = lambda t: htm.escape(t, quote=True)
    tags = ['<meta name="description" content="' + e(DESCRIPTIONS[pg]) + '">']
    for k, v in (('type', 'website'), ('site_name', NAME), ('title', title),
                 ('description', DESCRIPTIONS[pg]), ('url', SITE + path_of(pg)),
                 ('image', SITE + '/share.png'), ('image:width', '1200'),
                 ('image:height', '630'), ('image:alt', NAME + ' logo')):
        tags.append('<meta property="og:' + k + '" content="' + e(v) + '">')
    tags.append('<meta name="twitter:card" content="summary_large_image">')
    if pg == 'home':
        tags.append('<script type="application/ld+json">' + json.dumps(SITE_DATA, ensure_ascii=False) + '</script>')
    return '\n'.join(tags)

# Section addresses come from the SECTIONS table in the page script.
sections = json.loads(re.search(r'const SECTIONS=(\{.*?\});', s).group(1))

def page_html(pg):
    h = s.replace('<head>', '<head>\n<meta name="sjp-paths" content="1">\n<link rel="canonical" href="' + SITE + path_of(pg) + '">', 1)
    # show the right page before the script runs, and give it its own title
    h = h.replace('class="page on"', 'class="page"')
    h = h.replace('<main class="page" id="p-' + pg + '"', '<main class="page on" id="p-' + pg + '"', 1)
    if pg != 'home':
        t = re.search(r'id="p-' + re.escape(pg) + r'".*?<h1>(.*?)</h1>', h, re.S).group(1)
        t = re.sub(r'<[^>]+>', '', t).strip()
        h = re.sub(r'<title>.*?</title>', '<title>' + t + ' · Safe Journey Program</title>', h, count=1, flags=re.S)
    title = htm.unescape(re.search(r'<title>(.*?)</title>', h, re.S).group(1))
    h = h.replace('</title>', '</title>\n' + head_tags(pg, title), 1)
    # Links stay as #page in the HTML, because the translation keys contain them;
    # the script rewrites them to clean addresses once translations are applied.
    return h

for pg in pages:
    d = out if pg == 'home' else os.path.join(out, path_of(pg).strip('/'))
    os.makedirs(d, exist_ok=True)
    html = page_html(pg)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(html)
    body = re.search(r'<main class="page[^"]*" id="p-' + re.escape(pg) + r'".*?</main>', s, re.S).group(0)
    ids = re.findall(r' id="([^"]+)"', body)
    missing = [i for i in re.findall(r'<section id="([^"]+)"', body) if i not in sections]
    assert not missing, 'add to SECTIONS in the page script: %s' % missing
    for sec in (i for i in ids if i in sections):
        sd = os.path.join(d, sections[sec])
        os.makedirs(sd, exist_ok=True)
        open(os.path.join(sd, 'index.html'), 'w', encoding='utf-8').write(html)
open(os.path.join(out, '404.html'), 'w', encoding='utf-8').write(page_html('home'))
open(os.path.join(out, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join('  <url><loc>' + SITE + path_of(p) + '</loc></url>\n' for p in pages) + '</urlset>\n')
open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: ' + SITE + '/sitemap.xml\n')
print('built', len(pages), 'pages')
