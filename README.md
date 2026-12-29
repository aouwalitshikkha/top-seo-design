# BD SEO Directory

An independent, alphabetical directory of SEO, AI search and digital marketing specialists connected to Bangladesh. Built as a fast, static site with plain HTML, vanilla CSS and a small amount of progressive-enhancement JavaScript.

**Live site:** <https://aouwalitshikkha.github.io/top-seo-design/>

## What is in the directory

| | |
|---|---|
| Specialists | 110 |
| Expertise areas | 53 |
| Specialists with career history | 70 |
| Roles | 394 (plus 102 sub-roles nested inside them) |
| Projects | 92 (across 25 specialists) |
| Countries represented | 6 |
| Locations represented | 24 |
| Portraits | 110 local WebP pairs (288×288 + 144×144) |

Every specialist has a home in the directory and a dedicated profile page with a portrait, an overview, expertise areas and skills, career history and (where public) projects.

### Principles

- **Alphabetical, never ranked.** There are no scores, stars, rankings, awards, verification badges or paid placements.
- **Public sources only.** Profiles are compiled from what each specialist already publishes on their website, LinkedIn profile and other public pages, captured on 26 December 2026. Public professional portraits were collected on 29 December 2026.
- **Private data stays private.** Email addresses and phone numbers are not published anywhere on the site. Contact happens through the links the specialist publishes themselves.
- **Corrections in the open.** Anyone can nominate a specialist or suggest a correction through GitHub issues.
- **A listing is not an endorsement.** The directory is not affiliated with Google, LinkedIn or any listed professional.

> Directory counts are computed by the build from the source data. The totals above reflect the current data set.

## How the site is built

```
design/
├── index.html                 # generated home page (search, filters, A–Z index)
├── profiles/<slug>/index.html # generated profile pages (110)
├── 404.html                   # generated not-found page
├── assets/                    # generated copy of _src/assets + directory.json
├── favicon.ico                # copied to the site root for browsers
├── sitemap.xml, robots.txt, .nojekyll
├── _src/
│   ├── build.py               # static site generator (stdlib only)
│   ├── mdrender.py            # safe Markdown subset parser/renderer for work files
│   ├── site_templates.py      # HTML templates, inline SVG icons, JSON-LD
│   ├── prepare_portraits.py   # authoring helper: crops/optimizes source JPGs to WebP
│   ├── data/                  # cleaned, publishable source data
│   │   ├── people.json        # names, links, locations (no emails/phones)
│   │   ├── portraits.json     # portrait manifest + source page/URL per specialist
│   │   ├── overview/          # 110 overview files (4 paragraphs each)
│   │   ├── short-description/ # 110 one-line summaries
│   │   ├── expertise/         # 110 expertise taxonomy files
│   │   └── work/              # 110 job/project history files
│   └── assets/                # style.css, app.js, icons, og-image.png, portraits/
└── .github/
    ├── workflows/pages.yml    # builds _site and deploys to GitHub Pages
    └── ISSUE_TEMPLATE/        # nominate.yml, profile-update.yml
```

### Design and performance choices

- **Vanilla CSS only.** No Tailwind, no CSS framework, no build step for styles.
- **Black-and-white palette.** A simple monochrome scheme — white paper, black ink and neutral greys — with contrast-checked text, links and focus states.
- **No external requests at runtime.** No web fonts, analytics, trackers, cookies, CDNs or third-party images. Pages use the system serif/sans font stacks and inline SVG icons.
- **Local, optimized portraits.** All 110 portraits are bundled as local WebP files (288×288 full, 144×144 thumbnail) — never hotlinked. Cards use responsive `srcset` and lazy loading; profile hero photos load eagerly. Initials remain underneath as a fallback if an image fails to load.
- **Static by default.** The home page is fully usable without JavaScript: the first 12 profiles and the complete A–Z index are in the HTML. JavaScript only adds client-side search, filtering, sorting and "show more" by lazy-loading `assets/directory.json` on first interaction.
- **Profile pages ship zero JavaScript** beyond a JSON-LD structured-data block.
- **Accessible foundations.** Skip link, semantic landmarks and headings, labelled form controls, visible focus styles, live status messages for filters, reduced-motion support and print styles.
- **Structured data.** `WebSite`, `ItemList` and `SearchAction` on the home page; `ProfilePage`, `Person` (including the profile portrait) and `BreadcrumbList` on profiles — limited to facts visible on the page (no invented ratings or awards).

## Local development

Requires Python 3.10+ (tested on 3.12). The build uses only the Python standard library.

```bash
# Build the site into the repository root (index.html, profiles/, assets/, ...)
python _src/build.py

# Or build into a separate folder, e.g. for previewing / CI
python _src/build.py --out _site

# Preview
python -m http.server 8000 --directory _site
# then open http://localhost:8000/
```

The build fails loudly if anything looks wrong: a missing specialist, an unparsed expertise file, an unexpected count, an empty link, or an email/phone-like string in any generated page.

`_src/assets/app.js` and `.github/workflows/pages.yml` are copied verbatim into the output, so re-run the build after editing them.

## Editing the data

All content lives in `_src/data/`:

| Path | Contents |
|---|---|
| `people.json` | Array of 110 records: `no`, `name`, `location`, `websites`, `facebook`, `linkedin` |
| `portraits.json` | Portrait manifest: slug, source file, source page, image URL, crop coordinates and confidence flag |
| `overview/NN-slug-profile.md` | Header, headline (`Role — detail`), four overview paragraphs |
| `short-description/NN-slug-profile.md` | One-line summary used on cards and in meta descriptions |
| `expertise/NN-slug-profile.md` | `### NN — Field`, one-line description, numbered skill bullets |
| `work/NN-slug-profile.md` | `## Job history` and optional `## Project history`, each with `### NN — Title` entries, meta lines (org, dates, type, location) and `####` sub-roles |

After editing any file, run `python _src/build.py` again. The slug in the filename becomes the profile URL: `NN-slug-profile.md` → `/profiles/slug/`.

### Rendering rules for work files

`_src/mdrender.py` renders a deliberately small, safe Markdown subset: headings, bold labels, paragraphs, bullet/numbered lists, links, `Skills:` and `Associated with` lines. It drops `Source:` footers and media filenames, collapses long entries behind "Show full details", normalises Unicode math-bold headings and escapes all HTML. Consecutive arrow/emoji-prefixed lines (`→`, `✨`, `❖`, `📈`, `🔗`) are rendered as normal bullet lists.

## Data provenance and privacy

The initial data set was compiled from public professional pages (personal websites, LinkedIn profiles and similar public sources) on 26 December 2026 and organised into four Markdown collections plus a people index.

- **No emails or phone numbers are included.** Contact columns from the original working spreadsheet were dropped before creating `_src/data/people.json`, and any email address or phone number found in work/overview text was removed. The build runs a final check over every generated page and fails if an email-like or phone-like string appears in the output.
- **No private information** such as home addresses, client details, identity documents or payment data is published.
- **Self-reported facts.** Roles, dates, descriptions, client counts and other claims in profiles are reproduced from what the specialist or their organisation publishes. They are not independently audited by this directory.
- **Portraits.** The 110 portraits are publicly posted professional photos, collected on 29 December 2026 from each person's own website, LinkedIn profile or another public page naming them (source page and image URL are recorded per person in `_src/data/portraits.json`). Only the face-centred WebP crops are published; the original JPG folder is not part of this repository. Three matches (serials 12, 75 and 96) are flagged `medium` confidence in the manifest; serial 77 uses an AI-edited portrait the person publishes on their own website. A portrait is illustrative and is not identity verification. These photos remain the property of their respective owners — if reusing the dataset commercially, seek permission from the individuals.
- **Takedown and corrections.** If you are listed and want a correction or removal, including a portrait change or takedown, open a profile-update issue on GitHub. Requests are handled openly against public sources.
- **Regenerating portraits.** `prepare_portraits.py` is an authoring helper (needs Pillow, opencv-python and numpy) that recreates the committed WebP files from the original collected JPG folder; normal builds never need it.

## Contributing

- **Nominate a specialist:** use the [New specialist issue form](https://github.com/aouwalitshikkha/top-seo-design/issues/new?template=nominate.yml&title=New+specialist%3A+).
- **Suggest an edit:** use the [Profile update issue form](https://github.com/aouwalitshikkha/top-seo-design/issues/new?template=profile-update.yml&title=Profile+update%3A+) (also linked from every profile page).
- **Code or data changes:** fork the repository, edit `_src/`, run `python _src/build.py`, and open a pull request describing what changed and why.

Please keep nominations factual and linked to public sources, and never include private contact details in issues.

## Deployment

**One-time setup:** a repository administrator must enable Pages for the repository under **Settings → Pages → Source: GitHub Actions**. The workflow's `GITHUB_TOKEN` cannot enable Pages on its own, so the first run fails at that step until this is done.

After that, every push to `main` triggers the GitHub Actions workflow in `.github/workflows/pages.yml`, which runs `python _src/build.py --out _site` and deploys the `_site` artifact to GitHub Pages. The generated files are committed at the repository root as well, so the site can also be previewed or served directly from a branch if needed.

## Licence and attribution

Original directory structure, code and design © 2026 BD SEO Directory. Individual profile content and portraits remain the property of the respective specialists and are reproduced in summarised/cropped form from public sources with links back to the original pages. Portrait sources are recorded in `_src/data/portraits.json`.
