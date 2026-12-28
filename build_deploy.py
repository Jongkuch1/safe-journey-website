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
to clean addresses, plus its own <title> and canonical link.
"""
import base64, hashlib, json, os, re, sys

SITE = 'https://safejourneyprogram.com'
src, out = sys.argv[1], sys.argv[2]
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
