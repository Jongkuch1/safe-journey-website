# Safe Journey Program website

The website of the Safe Journey Program (SJP), a guidance and application-support business connecting Africa and Europe. SJP helps people prepare for university, vocational training (Ausbildung), conferences and fellowships, and au pair stays, mainly in Germany.

Live site: https://safejourneyprogram.com

![Home page](docs/screenshots/home.png)

## Contents

- [What the site does](#what-the-site-does)
- [Pages](#pages)
- [Built with](#built-with)
- [Project structure](#project-structure)
- [Run it locally](#run-it-locally)
- [How the site is built](#how-the-site-is-built)
- [Change the content](#change-the-content)
- [Languages](#languages)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

## What the site does

Visitors can compare the four programmes, see what each one asks for, read practical guides (German levels, costs, scholarships, visas) and then apply. The site has no accounts and no database of its own. Applications come in through two forms:

- [Cohort 1 application form](https://safejourneyprogram.com/apply), the site's own form, open to South Sudanese applicants wherever they live. It works in all six languages and takes photos or PDFs of certificates and transcripts. A Google Apps Script saves the answers in a private Google Sheet and the files in a private Drive folder
- [Waitlist form](https://safejourneyprogram.com/apply/waitlist), for applicants from other countries, which are coming soon. The same script saves it in its own tab. Anyone who chooses South Sudan is sent to the application instead

The [Contact page](https://safejourneyprogram.com/contact) lists the official WhatsApp number and the email addresses for general questions, applications, partnerships and finance.

Main features:

- 17 pages, each with its own address and browser title
- Six languages, including Arabic with a right-to-left layout
- Layouts for phones, tablets and computers
- A programme comparison table that turns into stacked rows on small screens
- An "Apply now" button that stays in reach on phones and tablets, and long step lists that fold on phones
- Keyboard-friendly menus, a skip link, visible focus outlines and support for the reduced-motion setting

| Ausbildung page | Phone |
| --- | --- |
| <img src="docs/screenshots/ausbildung.png" width="560" alt="Ausbildung page"> | <img src="docs/screenshots/phone-home.png" width="220" alt="Home page on a phone"> |

## Pages

| Address | What is on it |
| --- | --- |
| `/` | Introduction, the four pathways and quick links |
| `/about` | Who SJP is, vision, where it works, values, the team |
| `/programmes` | Side-by-side comparison and help choosing, eligibility criteria |
| `/programmes/university` | Bachelor's and Master's routes, documents and money |
| `/programmes/ausbildung` | Vocational training, visa requirements and example fields |
| `/programmes/conferences` | Conferences and fellowships, who can apply, funding types |
| `/programmes/au-pair` | Au pair rules in Germany and how SJP helps |
| `/how-it-works` | The 8 steps every applicant follows, with rough timings |
| `/services` | What SJP provides |
| `/guides` | Learning German, CV templates, costs, scholarships, visas, staying safe |
| `/fees` | How the fee is agreed, plus the disclaimer |
| `/privacy` | What information SJP collects, how it is used and how long it is kept |
| `/faq` | Common questions in four groups: applying, money, programmes and language, visas and safety |
| `/contact` | The official email addresses, by topic |
| `/apply` | The Cohort 1 application form, in 8 short steps, with a list of what to prepare. `/apply/form` opens it too |
| `/apply/waitlist` | The waitlist form for applicants from other countries. `/waitlist` opens it too |

Unknown addresses get `404.html`, which shows the home page.

## Built with

Plain HTML, CSS and JavaScript, with no framework and no packages to install. The build script uses only Python's standard library. The font is Josefin Sans, loaded from Google Fonts.

## Project structure

```
index.html              built home page (generated)
about/ apply/ faq/ ...  one folder per page, each with an index.html (generated)
programmes/             comparison page plus one folder per programme (generated)
404.html                shown for unknown addresses (generated)
about/team/ ...         one folder per page section, a copy of its page (generated)
i18n/                   translations, one file per language (generated)
img/                    photos taken out of the master (generated)
sitemap.xml, robots.txt for search engines (generated)
email/                  Logo and Facebook and LinkedIn icons used in the automatic emails (added by hand)
favicon.ico, favicon.png, apple-touch-icon.png
                        the logo in browser tabs, on Google and on phones (added by hand)
logo.png, share.png     the logo for Google and the picture shown when a link is shared (added by hand)
build_deploy.py         the script that writes all the files above
docs/screenshots/       images used in this README
```

## Run it locally

You need Python 3 and a browser. From the repository folder:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. Use a server instead of double-clicking `index.html`, because the pages load the translations from `/i18n/`, at the root of the site.

Python's simple server doesn't use `404.html`, so unknown addresses show its own error page locally.

## How the site is built

All the text, styles, scripts and translations are written in one **master file**. `build_deploy.py` turns that file into the pages in this repository.

> The master file is **not in this repository**. It is kept in the project's shared files as `website/index.html`. The `index.html` in this repository is already built, and the script can't use it as its input.

To build:

```bash
python3 build_deploy.py path/to/master/index.html .
```

It should print `built 17 pages`. The script does this:

1. Moves the translation dictionary out of the master into one file per language in `i18n/`, so visitors download only the language they choose.
2. Writes one HTML file per page. Every file holds the full site, but opens on its own page with its own title and canonical link.
3. Adds a `sjp-paths` meta tag, which tells the page script to use clean addresses like `/about` instead of `#about`.
4. Writes a folder for each page section, so `/about/team` opens the About page at the team. Addresses never contain a `#`.
5. Saves the photos embedded in the master as files in `img/`.
6. Adds a description and link preview tags to every page, and the site name and logo details for Google to the home page.
7. Writes `404.html`, `sitemap.xml` and `robots.txt`.

After the first load, moving between pages happens in the browser with no full reload. Old links such as `/#about` or `/about#about-team` are sent to the new address.

## Change the content

1. Edit the master file, not the built pages. Edits made to the built pages are lost at the next build.
2. If you changed English text, update its translations too (see below).
3. Run the build command.
4. Check the pages locally, on a narrow phone width as well.
5. Commit everything and push to `main`.

To add a page, add a `<main class="page" id="p-name">` block with an `<h1>` to the master and link to it with `#name`. The build picks it up and creates `/name`. A new page under `/programmes/` also has to be added to `progs` in `build_deploy.py` and to the programme list in the master's script.

Every page also needs a short description in `DESCRIPTIONS` in `build_deploy.py`. Google can show it under the page title.

To add a section with its own address, give it an `id` and add that `id` with its address name to the `SECTIONS` table in the master's script. The build stops with a message if one is missing.

If the site moves to a new domain, change `SITE` at the top of `build_deploy.py` and build again. The canonical links and sitemap use it.

## Languages

| Code | Language |
| --- | --- |
| `en` | English (the source text) |
| `rw` | Kinyarwanda |
| `sw` | Kiswahili |
| `fr` | French |
| `de` | German |
| `ar` | Arabic, right to left, with Arabic-Indic digits |

The dictionary is in the master file and is keyed by the exact English text, including any HTML inside it. When a key is missing, that piece of text stays in English. So if you change even one word of the English, change the key in all five dictionaries as well. Links inside keys must stay in the `#page` form.

The visitor's choice is remembered in the browser (`localStorage`, key `sjp-lang`).

The translations are machine-made. A native speaker should check them, Kinyarwanda especially.

## Deployment

The site is a free static site on [Render](https://render.com). Every push to `main` deploys automatically.

| Setting | Value |
| --- | --- |
| Branch | `main` |
| Build command | none |
| Publish directory | `.` (the repository root) |

Everything in the repository is published, so never commit private files here.

Another static host works too if it serves `folder/index.html` for `/folder` and `404.html` for unknown addresses. The site has to sit at the root of its domain.

## Troubleshooting

| Problem | Likely cause |
| --- | --- |
| Some text stays in English | The English text changed and no longer matches its translation key |
| `AttributeError: 'NoneType' object has no attribute 'group'` when building | The script was given the built `index.html` instead of the master file |
| A change disappeared | It was made in a built page and the next build replaced it |
| Google shows an old logo or none | Google updates it by itself, days to weeks after it visits the home page again. Keep the name `favicon.ico` unchanged |
| Only English works locally | The page was opened as a file, so the files in `/i18n/` could not load |
