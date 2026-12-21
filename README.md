# Safe Journey Program website

The website of the Safe Journey Program (SJP), which helps young people from Rwanda and the region study, train and work in Germany: university, Ausbildung, conferences and au pair programmes.

## What is here

- `index.html`: the whole site in one file (HTML, CSS and JavaScript, no build step). Pages are reached with hash links such as `#about`, `#fees` and `#apply`.
- The site is available in English, Kinyarwanda, Kiswahili, French, German and Arabic (right-to-left). The translations live in a dictionary in the script at the end of `index.html`, keyed by the English text. Any new or changed English text needs new entries, or it stays in English. The translations were machine-made and should be checked by native speakers.

## Run it locally

Open `index.html` in a browser, or serve the folder:

```
python3 -m http.server 8000
```

## Hosting

Any static host works, for example Cloudflare Pages, GitHub Pages or Netlify. Point it at the repository root; there is no build command.

## Clean addresses

Pages live at clean addresses such as `/about` and `/programmes/ausbildung`.
`build_deploy.py` builds them from the single master `index.html` (which uses `#page`
links and also runs as a preview elsewhere):

    python3 build_deploy.py path/to/master/index.html .

It writes one `index.html` per page folder, `404.html`, the shared translations in
`i18n-data.js`, `sitemap.xml` and `robots.txt`. Old `/#page` links redirect to the new addresses.
