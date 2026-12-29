# -*- coding: utf-8 -*-
"""HTML templates for BD SEO Directory (stdlib string building only)."""
from __future__ import annotations

import html
import json
from urllib.parse import quote

import mdrender

# --------------------------------------------------------------------------
# Constants (mirrored from build.py, kept here so templates are self-contained)
# --------------------------------------------------------------------------
SITE_NAME = "BD SEO Directory"
SITE_URL = "https://aouwalitshikkha.github.io/top-seo-design"
REPO_URL = "https://github.com/aouwalitshikkha/top-seo-design"
ISSUES_NEW = f"{REPO_URL}/issues/new"
UPDATE_ISSUE = f"{ISSUES_NEW}?template=profile-update.yml&title={quote('Profile update: ')}"
NOMINATE_ISSUE = f"{ISSUES_NEW}?template=nominate.yml&title={quote('New specialist: ')}"
INDEXED_LABEL = "December 2026"
LAST_MOD = "2026-12-29"
HOME_DESC = (
    "An independent, A\u2013Z directory of 110 SEO, AI search and digital marketing "
    "specialists connected to Bangladesh. Browse expertise, career history and projects."
)

# --------------------------------------------------------------------------
# Inline SVG icon set (no external requests, no icon fonts)
# --------------------------------------------------------------------------
_STROKE_ICONS = {
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/>',
    "arrow-right": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "arrow-up-right": '<path d="M7 17 17 7M8 7h9v9"/>',
    "chevron-down": '<path d="m6 9 6 6 6-6"/>',
    "chevron-right": '<path d="m9 6 6 6-6 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "pin": '<path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "spark": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3Z"/><path d="M19 15.5l.7 1.8 1.8.7-1.8.7L19 21l-.7-1.8-1.8-.7 1.8-.7L19 15.5Z"/>',
    "code": '<path d="m8 8-4 4 4 4m8-8 4 4-4 4M14 5l-4 14"/>',
    "doc": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/><path d="M3 4h2l2.5 11h10L20 7H6"/>',
    "megaphone": '<path d="m3 11 15-6v14L3 13v-2Z"/><path d="M7 14v4a2 2 0 0 0 2 2h1"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "cap": '<path d="m2 9 10-5 10 5-10 5L2 9Z"/><path d="M6 11.5V16c1.5 1.6 3.6 2.5 6 2.5s4.5-.9 6-2.5v-4.5M22 9v5"/>',
    "chart": '<path d="M4 20h16M7 16v-5m5 5V7m5 9v-3"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "cloud": '<path d="M7 18a4 4 0 0 1-.5-8A5.5 5.5 0 0 1 17 9a4.5 4.5 0 0 1 .5 9H7Z"/>',
    "badge": '<circle cx="12" cy="9" r="5"/><path d="m8.5 13.5-1.5 7 5-2.5 5 2.5-1.5-7"/>',
    "plug": '<path d="M9 3v5m6-5v5M7 8h10v3a5 5 0 0 1-10 0V8Zm5 8v5"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="m10 8.5 5.5 3.5-5.5 3.5v-7Z"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5 5-2Z"/>',
    "shield": '<path d="M12 3 4 6v6c0 4.5 3.3 7.7 8 9 4.7-1.3 8-4.5 8-9V6l-8-3Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "pen": '<path d="M4 20h4L19 9l-4-4L4 16v4Z"/><path d="m13.5 6.5 4 4"/>',
    "network": '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="m10.8 7.2-4.6 8.6m7-8.6 4.6 8.6M7.5 18h9"/>',
    "calc": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 12h.01M12 12h.01M16 12h.01M8 16h.01M12 16h.01M16 16h.01"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9L12 3Z"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 5a3.5 3.5 0 0 1 0 7m2 8a6 6 0 0 0-3-5.2"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
    "sliders": '<path d="M4 6h8m4 0h4M4 12h2m4 0h10M4 18h8m4 0h4"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="15" cy="18" r="2"/>',
    "compass2": '<circle cx="12" cy="12" r="9"/><path d="m15 9-1.7 4.3L9 15l1.7-4.3L15 9Z"/>',
}
_FILL_ICONS = {
    "linkedin": '<path d="M4.98 3.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5ZM3 9h4v12H3V9Zm7 0h3.8v1.7h.1c.5-1 1.8-2 3.7-2 4 0 4.7 2.6 4.7 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21h-4V9Z"/>',
    "facebook": '<path d="M14 8.5V6.8c0-.8.5-1 1-1h2.5V2.2L14.2 2C11 2 10 4.3 10 6.6v1.9H7.5V12H10v10h4V12h2.8l.4-3.5H14Z"/>',
    "github": '<path d="M12 2C6.5 2 2 6.6 2 12.2c0 4.5 2.9 8.3 6.8 9.7.5.1.7-.2.7-.5v-1.8c-2.8.6-3.4-1.2-3.4-1.2-.5-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.6 2.4 1.1 3 .9.1-.7.4-1.1.6-1.4-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.7 0 0 .8-.3 2.8 1a9.6 9.6 0 0 1 5 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7.6.7 1 1.6 1 2.7 0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9v2.8c0 .3.2.6.7.5A10.2 10.2 0 0 0 22 12.2C22 6.6 17.5 2 12 2Z"/>',
}


def icon(name: str, cls: str = "ico") -> str:
    if name in _FILL_ICONS:
        return (
            f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" '
            f'aria-hidden="true" focusable="false">{_FILL_ICONS[name]}</svg>'
        )
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true" focusable="false">{_STROKE_ICONS.get(name, "")}</svg>'
    )


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def jsonld(obj) -> str:
    data = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return data.replace("</", "<\\/")


def abs_url(path: str = "") -> str:
    return f"{SITE_URL}/{path.lstrip('/')}"


# --------------------------------------------------------------------------
# Document shell
# --------------------------------------------------------------------------
def head(
    title: str,
    desc: str,
    canonical: str,
    home_rel: str,
    og_type: str = "website",
    extra_jsonld: dict | None = None,
    extra_head: str = "",
    robots: str = "index, follow, max-image-preview:large",
) -> str:
    if title.startswith(SITE_NAME):
        full_title = title
    else:
        full_title = f"{title} | {SITE_NAME}"
    og_title = title if len(title) <= 95 else title[:92].rsplit(" ", 1)[0] + "\u2026"
    og_image = abs_url("assets/og-image.png")
    ld = ""
    if extra_jsonld is not None:
        ld = f'\n<script type="application/ld+json">{jsonld(extra_jsonld)}</script>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta name="theme-color" content="#000000">
<meta name="color-scheme" content="light">
<meta name="robots" content="{robots}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="BD SEO Directory \u2014 an independent A\u2013Z directory of SEO and AI search specialists">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og_image}">
<link rel="icon" href="{home_rel}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{home_rel}favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="{home_rel}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{home_rel}assets/style.css">{extra_head}{ld}
</head>"""


# --------------------------------------------------------------------------
# Shared layout pieces
# --------------------------------------------------------------------------
def _home_href(home_rel: str, anchor: str = "") -> str:
    if not home_rel:
        return f"#{anchor}" if anchor else "index.html"
    return f"{home_rel}index.html" + (f"#{anchor}" if anchor else "")


def brand(home_rel: str, light: bool = False) -> str:
    cls = "brand brand-light" if light else "brand"
    return (
        f'<a class="{cls}" href="{home_rel}index.html" aria-label="{SITE_NAME} home">'
        '<span class="brand-mark" aria-hidden="true">BD</span>'
        '<span class="brand-word">BD SEO <em>Directory</em></span>'
        "</a>"
    )


def topbar(home_rel: str) -> str:
    return f"""<div class="topbar">
  <div class="wrap topbar-in">
    <p class="topbar-note">Independent directory <span class="dot" aria-hidden="true">\u00b7</span> Bangladesh &amp; beyond</p>
    <p class="topbar-meta"><span class="topbar-date">Last indexed {INDEXED_LABEL}</span><a href="{_home_href(home_rel, 'how-it-works')}">How this works</a></p>
  </div>
</div>"""


def site_header(home_rel: str) -> str:
    return f"""<header class="site-header">
  <div class="wrap header-in">
    {brand(home_rel)}
    <nav class="site-nav" aria-label="Primary">
      <a href="{_home_href(home_rel, 'directory')}">Directory</a>
      <a href="{_home_href(home_rel, 'expertise')}">Expertise</a>
      <a href="{_home_href(home_rel, 'how-it-works')}">How it works</a>
    </nav>
    <div class="header-actions">
      <a class="btn btn-ghost btn-sm header-gh" href="{REPO_URL}" target="_blank" rel="noopener" aria-label="GitHub repository">{icon("github", "ico ico-sm")}<span aria-hidden="true">GitHub</span></a>
      <a class="btn btn-dark btn-sm" href="{NOMINATE_ISSUE}" target="_blank" rel="noopener">Nominate</a>
    </div>
  </div>
</header>"""


def site_footer(home_rel: str) -> str:
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      {brand(home_rel, light=True)}
      <p>An independent, alphabetised directory of SEO, AI search and digital marketing specialists connected to Bangladesh.</p>
      <p class="footer-small">No rankings. No scores. No paid placements.</p>
    </div>
    <nav class="footer-col" aria-label="Explore">
      <h2 class="footer-h">Explore</h2>
      <ul>
        <li><a href="{_home_href(home_rel, 'directory')}">Directory</a></li>
        <li><a href="{_home_href(home_rel, 'expertise')}">Expertise areas</a></li>
        <li><a href="{_home_href(home_rel, 'all')}">All specialists A\u2013Z</a></li>
        <li><a href="{_home_href(home_rel, 'how-it-works')}">How this works</a></li>
      </ul>
    </nav>
    <nav class="footer-col" aria-label="Contribute">
      <h2 class="footer-h">Contribute</h2>
      <ul>
        <li><a href="{NOMINATE_ISSUE}" target="_blank" rel="noopener">Nominate a specialist</a></li>
        <li><a href="{UPDATE_ISSUE}" target="_blank" rel="noopener">Suggest an edit</a></li>
        <li><a href="{REPO_URL}" target="_blank" rel="noopener">Source on GitHub</a></li>
        <li><a href="{REPO_URL}#readme" target="_blank" rel="noopener">Data &amp; build notes</a></li>
      </ul>
    </nav>
    <div class="footer-col footer-notes">
      <h2 class="footer-h">Data notes</h2>
      <p>Compiled from public websites, LinkedIn profiles and other public sources. Portraits are public professional photos collected 29 December 2026. Last indexed {INDEXED_LABEL}.</p>
      <p>Emails and phone numbers are left out on purpose. A listing is not an endorsement.</p>
    </div>
  </div>
  <div class="wrap footer-base">
    <p>\u00a9 2026 {SITE_NAME}. Independent project \u2014 not affiliated with Google or any listed professional.</p>
    <a class="back-top" href="#top">Back to top \u2191</a>
  </div>
</footer>"""


def avatar(p: dict, size: str = "md", home_rel: str = "", alt: str = "", eager: bool = False) -> str:
    """Portrait avatar with an initials fallback underneath if the image fails."""
    full = f'{home_rel}{p["photo"]}'
    thumb = f'{home_rel}{p["photo_sm"]}'
    if size == "xl":
        img = (
            f'<img class="avatar-img" src="{esc(full)}" width="288" height="288" '
            f'alt="{esc(alt)}" decoding="async"'
            + (' fetchpriority="high"' if eager else ' loading="lazy"')
            + ">"
        )
    else:
        srcset = f"{esc(thumb)} 144w, {esc(full)} 288w"
        img = (
            f'<img class="avatar-img" src="{esc(thumb)}" srcset="{srcset}" sizes="56px" '
            f'width="144" height="144" alt="{esc(alt)}" loading="lazy" decoding="async">'
        )
    return (
        f'<span class="avatar avatar-{size} has-photo" style="--av:{p["color"]}">'
        f'<span class="avatar-ini" aria-hidden="true">{esc(p["initials"])}</span>{img}</span>'
    )


def social_links(p: dict, limit_each: int = 2) -> list[tuple[str, str, str, str]]:
    """Return (kind, url, label, title) for external profile links."""
    out: list[tuple[str, str, str, str]] = []
    out.append(("globe", p["websites"][0], f'{p["name"]} website', p["domain"]))
    for i, w in enumerate(p["websites"][1:limit_each], start=2):
        from urllib.parse import urlparse

        host = urlparse(w).netloc.replace("www.", "")
        out.append(("globe", w, f'{p["name"]} website {i}', host))
    for li in p["linkedin"][:limit_each]:
        out.append(("linkedin", li, f'{p["name"]} on LinkedIn', "LinkedIn"))
    for fb in p["facebook"][:limit_each]:
        out.append(("facebook", fb, f'{p["name"]} on Facebook', "Facebook"))
    return out


def profile_card(p: dict, home_rel: str, show_desc: bool = True, level: int = 3) -> str:
    href = f'{home_rel}{p["url"]}'
    tags = "".join(f"<li>{esc(f)}</li>" for f in p["focus"][:3])
    extra = len(p["focus"]) - 3
    if extra > 0:
        tags += f'<li class="tag-more">+{extra}</li>'
    links = []
    for kind, url, label, title in social_links(p, limit_each=1):
        links.append(
            f'<a class="icon-link" href="{esc(url)}" target="_blank" rel="noopener nofollow" '
            f'aria-label="{esc(label)}" title="{esc(title)}">{icon(kind, "ico ico-sm")}</a>'
        )
    desc_html = f'<p class="card-desc">{esc(p["short"])}</p>' if show_desc else ""
    return f"""<article class="card">
  <div class="card-top">
    {avatar(p, "md", home_rel)}
    <div class="card-id">
      <h{level} class="card-name"><a class="card-link" href="{esc(href)}">{esc(p["name"])}</a></h{level}>
      <p class="card-role">{esc(p["role"])}</p>
    </div>
  </div>
  {desc_html}
  <ul class="card-tags" aria-label="Expertise">{tags}</ul>
  <div class="card-foot">
    <span class="card-loc">{icon("pin", "ico ico-xs")}<span>{esc(p["location"])}</span></span>
    <div class="card-links">{''.join(links)}</div>
  </div>
</article>"""


# --------------------------------------------------------------------------
# Home page
# --------------------------------------------------------------------------
def _focus_href(field: str) -> str:
    return f"?focus={quote(field)}#directory"


def _quick_link(field: str, text: str | None = None, cls: str = "") -> str:
    label = text if text is not None else field
    c = f' class="{cls}"' if cls else ""
    return (
        f'<a{c} href="{esc(_focus_href(field))}" data-quick-focus="{esc(field)}">'
        f"{esc(label)}</a>"
    )


def home_jsonld(site: dict) -> dict:
    items = []
    for i, p in enumerate(site["by_sort"], start=1):
        items.append(
            {
                "@type": "ListItem",
                "position": i,
                "url": abs_url(p["url"]),
                "name": p["name"],
            }
        )
    website_id = abs_url("#website")
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": website_id,
                "url": abs_url(),
                "name": SITE_NAME,
                "description": HOME_DESC,
                "inLanguage": "en",
                "publisher": {
                    "@type": "Organization",
                    "name": SITE_NAME,
                    "url": abs_url(),
                },
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": {
                        "@type": "EntryPoint",
                        "urlTemplate": abs_url("?q={search_term_string}#directory"),
                    },
                    "query-input": "required name=search_term_string",
                },
            },
            {
                "@type": "ItemList",
                "@id": abs_url("#directory"),
                "name": "SEO and AI search specialists \u2014 A to Z",
                "description": "All listed specialists in alphabetical order. Not a ranking.",
                "numberOfItems": len(items),
                "itemListOrder": "https://schema.org/ItemListOrderAscending",
                "isPartOf": {"@id": website_id},
                "itemListElement": items,
            },
        ],
    }


def home_page(site: dict) -> str:
    s = site["stats"]
    total = s["specialists"]
    page_size = site["page_size"]
    first_cards = "".join(profile_card(p, "") for p in site["by_sort"][:page_size])
    hero_q = f"?q={quote('Technical SEO')}#directory"

    tiles = []
    for f in site["featured"]:
        tiles.append(
            f"""<a class="tile" href="{esc(_focus_href(f['name']))}" data-quick-focus="{esc(f['name'])}">
      <span class="tile-ico">{icon(f["icon"], "ico")}</span>
      <span class="tile-count">{f["count"]} specialist{"s" if f["count"] != 1 else ""}</span>
      <h3 class="tile-name">{esc(f["name"])}</h3>
      <p class="tile-desc">{esc(f["blurb"])}</p>
      <span class="tile-go">Browse {icon("arrow-right", "ico ico-sm")}</span>
    </a>"""
        )

    all_chips = "".join(
        f'<a class="chip" href="{esc(_focus_href(f["name"]))}" data-quick-focus="{esc(f["name"])}">'
        f'{esc(f["name"])}<span class="chip-n">{f["count"]}</span></a>'
        for f in site["fields"]
    )

    focus_opts = "".join(
        f'<option value="{esc(f["name"])}">{esc(f["name"])} ({f["count"]})</option>'
        for f in site["fields"]
    )
    loc_opts = "".join(
        f'<option value="{esc(l["name"])}">{esc(l["name"])} ({l["count"]})</option>'
        for l in site["locations"]
    )

    top5 = site["featured"][:5]
    max_count = max(f["count"] for f in top5)
    bars = []
    for f in top5:
        pct = round(100 * f["count"] / max_count)
        bars.append(
            f'<li><a href="{esc(_focus_href(f["name"]))}" data-quick-focus="{esc(f["name"])}">'
            f'<span class="bar-label"><span>{esc(f["name"])}</span><span class="bar-count">{f["count"]}</span></span>'
            f'<span class="bar-track" aria-hidden="true"><span class="bar-fill" style="width:{pct}%"></span></span>'
            "</a></li>"
        )

    popular = ["Technical SEO", "AI Search / GEO", "Local SEO", "E-commerce SEO"]
    popular_html = "".join(_quick_link(name) for name in popular)

    az_html = []
    for letter, members in site["az"]:
        links = "".join(
            f'<li><a href="profiles/{esc(p["slug"])}/">{esc(p["name"])}</a></li>'
            for p in members
        )
        az_html.append(
            f'<section class="az-group" aria-labelledby="az-{esc(letter)}">'
            f'<h3 id="az-{esc(letter)}"><span>{esc(letter)}</span><small>{len(members)}</small></h3>'
            f"<ul>{links}</ul></section>"
        )

    remaining = max(total - page_size, 0)
    extra_ld = home_jsonld(site)
    head_html = head(
        title=f"{SITE_NAME} \u2014 {total} SEO & AI Search Specialists",
        desc=HOME_DESC,
        canonical=abs_url(),
        home_rel="",
        extra_jsonld=extra_ld,
    )
    return f"""{head_html}
<body class="home" id="top">
<a class="skip" href="#main">Skip to content</a>
{topbar("")}
{site_header("")}
<main id="main">
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="eyebrow eyebrow-light"><span class="eyebrow-line" aria-hidden="true"></span>Bangladesh \u00b7 Search &amp; AI visibility</p>
        <h1 id="hero-title">Find the SEO specialist <em>behind the results.</em></h1>
        <p class="hero-lead">A hand-checked, alphabetised directory of {total} SEO, AI search and digital marketing professionals connected to Bangladesh. Real expertise, career history and projects \u2014 never a ranking.</p>
        <form class="hero-search" id="hero-form" action="index.html" method="get" role="search" aria-label="Search the directory">
          <label class="sr-only" for="hero-q">Search specialists by name, skill or city</label>
          <span class="search-ico" aria-hidden="true">{icon("search", "ico")}</span>
          <input id="hero-q" name="q" type="search" placeholder="Search by name, skill or city\u2026" autocomplete="off" spellcheck="false">
          <button class="btn btn-gold" type="submit">Search</button>
        </form>
        <p class="hero-pop"><span>Popular:</span> {popular_html}</p>
        <dl class="hero-stats">
          <div class="stat"><dt>Specialists</dt><dd>{total}</dd></div>
          <div class="stat"><dt>Expertise areas</dt><dd>{s["fields"]}</dd></div>
          <div class="stat"><dt>With career history</dt><dd>{s["with_work"]}</dd></div>
          <div class="stat"><dt>Countries represented</dt><dd>{s["countries"]}</dd></div>
        </dl>
      </div>
      <aside class="hero-panel" aria-label="What specialists work on">
        <div class="panel-card">
          <p class="panel-kicker">In the directory</p>
          <h2 class="panel-title">What specialists work on</h2>
          <ul class="bars">
            {''.join(bars)}
          </ul>
          <p class="panel-note">Counts show how many listed specialists work in each area. <a href="#expertise">See all {s["fields"]} expertise areas \u2192</a></p>
        </div>
      </aside>
    </div>
  </section>

  <section class="section sect-expertise" id="expertise" aria-labelledby="expertise-title">
    <div class="wrap">
      <header class="sec-head">
        <div>
          <p class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span>Browse by expertise</p>
          <h2 id="expertise-title">Where do you need <em>help?</em></h2>
        </div>
        <p class="sec-lead">From technical audits to AI search visibility, start with the discipline and see who works in it.</p>
      </header>
      <div class="tiles">
        {''.join(tiles)}
      </div>
      <details class="more-areas">
        <summary><span>Show all {s["fields"]} expertise areas</span>{icon("chevron-down", "ico more-chev")}</summary>
        <div class="chips chips-lg">{all_chips}</div>
      </details>
    </div>
  </section>

  <section class="section sect-directory" id="directory" aria-labelledby="directory-title">
    <div class="wrap">
      <header class="sec-head">
        <div>
          <p class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span>The directory</p>
          <h2 id="directory-title">{total} specialists, listed <em>A to Z.</em></h2>
        </div>
        <p class="sec-lead">Alphabetical, never ranked. Filter by what you need \u2014 no scores, no stars, no paid placements.</p>
      </header>

      <form class="dir-filters" id="dir-form" role="search" aria-label="Filter specialists" action="index.html" method="get">
        <div class="field field-search">
          <label for="dir-q">Search</label>
          <div class="input-wrap">
            <span class="field-ico" aria-hidden="true">{icon("search", "ico ico-sm")}</span>
            <input id="dir-q" name="q" type="search" placeholder="Name, skill or city" autocomplete="off" spellcheck="false">
          </div>
        </div>
        <div class="field">
          <label for="dir-focus">Expertise</label>
          <select id="dir-focus" name="focus">
            <option value="">All expertise areas</option>
            {focus_opts}
          </select>
        </div>
        <div class="field">
          <label for="dir-loc">Location</label>
          <select id="dir-loc" name="location">
            <option value="">All locations</option>
            {loc_opts}
          </select>
        </div>
        <div class="field field-sort">
          <label for="dir-sort">Sort</label>
          <select id="dir-sort" name="sort">
            <option value="az">A to Z</option>
            <option value="za">Z to A</option>
          </select>
        </div>
        <button class="clear-btn" id="dir-clear" type="button" hidden>Clear filters</button>
      </form>

      <div class="dir-statusbar">
        <p class="dir-status" id="dir-status" role="status" aria-live="polite">Showing {min(page_size, total)} of {total} specialists</p>
        <p class="dir-hint">Sorted A to Z <span aria-hidden="true">\u00b7</span> Not a ranking</p>
      </div>

      <div class="cards" id="dir-grid" data-total="{total}">
        {first_cards}
      </div>

      <div class="empty" id="dir-empty" hidden>
        <span class="empty-ico" aria-hidden="true">{icon("search", "ico")}</span>
        <h3>No specialists match those filters</h3>
        <p>Try a shorter search, a different expertise area, or clear the filters to see everyone.</p>
        <button class="btn btn-dark" id="dir-empty-clear" type="button">Clear filters</button>
      </div>

      <div class="dir-morewrap">
        <button class="btn btn-outline" id="dir-more" type="button" hidden>Show more specialists</button>
        <p class="dir-more-note" id="dir-more-note" hidden></p>
        <noscript><p class="nocript-note">Search, filters and \u201cshow more\u201d need JavaScript. Every specialist is listed in the A\u2013Z index below.</p></noscript>
      </div>
    </div>
  </section>

  <section class="section sect-az" id="all" aria-labelledby="all-title">
    <div class="wrap">
      <header class="sec-head">
        <div>
          <p class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span>All specialists</p>
          <h2 id="all-title">The A\u2013Z index</h2>
        </div>
        <p class="sec-lead">Every profile in the directory, listed by name for quick scanning.</p>
      </header>
      <div class="az-grid">
        {''.join(az_html)}
      </div>
    </div>
  </section>

  <section class="section sect-how" id="how-it-works" aria-labelledby="how-title">
    <div class="wrap">
      <div class="how-card">
        <div class="how-intro">
          <p class="eyebrow eyebrow-light"><span class="eyebrow-line" aria-hidden="true"></span>How this directory works</p>
          <h2 id="how-title">Public sources. <em>Human review.</em> No paid placements.</h2>
          <p>Every profile is compiled from what the specialist already publishes on their website, LinkedIn profile and other public pages. Nothing here is bought, sold or scored.</p>
          <ul class="trust-list">
            <li>{icon("check", "ico ico-sm")}No rankings, scores or awards</li>
            <li>{icon("check", "ico ico-sm")}No paid placements or sponsored listings</li>
            <li>{icon("check", "ico ico-sm")}Emails and phone numbers are never published</li>
          </ul>
        </div>
        <ol class="how-steps">
          <li>
            <span class="step-n" aria-hidden="true">01</span>
            <h3>Compiled from public sources</h3>
            <p>Websites, LinkedIn profiles and other public pages, captured 26 December 2026; portraits collected 29 December 2026.</p>
          </li>
          <li>
            <span class="step-n" aria-hidden="true">02</span>
            <h3>Organised for quick reading</h3>
            <p>Expertise, skills, roles and projects turned into one clean, consistent profile.</p>
          </li>
          <li>
            <span class="step-n" aria-hidden="true">03</span>
            <h3>Corrected in the open</h3>
            <p>Anyone can suggest an edit or nominate a specialist through GitHub. Changes stay visible.</p>
          </li>
        </ol>
      </div>
    </div>
  </section>

  <section class="cta" aria-labelledby="cta-title">
    <div class="wrap cta-in">
      <div class="cta-copy">
        <p class="eyebrow eyebrow-light"><span class="eyebrow-line" aria-hidden="true"></span>Contribute</p>
        <h2 id="cta-title">Know someone who <em>belongs here?</em></h2>
        <p>Help keep the directory useful and accurate. Nominations and corrections are handled openly on GitHub.</p>
      </div>
      <div class="cta-actions">
        <a class="btn btn-cream" href="{NOMINATE_ISSUE}" target="_blank" rel="noopener">Nominate a specialist {icon("arrow-right", "ico ico-sm")}</a>
        <a class="btn btn-outline-cream" href="{UPDATE_ISSUE}" target="_blank" rel="noopener">Suggest an edit</a>
      </div>
    </div>
  </section>
</main>
{site_footer("")}
<script src="assets/app.js" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# Profile page
# --------------------------------------------------------------------------
def _clip(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(",.;:")
    return cut + "\u2026"


def _profile_title(p: dict) -> str:
    base = f'{p["name"]} \u2014 {p["role"]}'
    if len(base) > 60:
        room = max(24, 60 - len(p["name"]) - 3)
        short_role = p["role"][:room].rsplit(" ", 1)[0].rstrip(",;:-")
        base = f'{p["name"]} \u2014 {short_role}'
    return base


def profile_jsonld(p: dict) -> dict:
    url = abs_url(p["url"])
    person_id = url + "#person"
    page_id = url + "#page"
    crumbs_id = url + "#breadcrumb"
    same_as = list(p["websites"]) + list(p["linkedin"]) + list(p["facebook"])
    person = {
        "@type": "Person",
        "@id": person_id,
        "name": p["name"],
        "url": url,
        "image": abs_url(p["photo"]),
        "description": p["short"],
        "jobTitle": p["role"],
        "knowsAbout": p["focus"],
        "mainEntityOfPage": {"@id": page_id},
    }
    if same_as:
        person["sameAs"] = same_as
    if p["location"]:
        person["workLocation"] = {"@type": "Place", "name": p["location"]}
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "ProfilePage",
                "@id": page_id,
                "url": url,
                "name": f'{p["name"]} \u2014 {p["role"]}',
                "description": p["short"],
                "inLanguage": "en",
                "dateModified": LAST_MOD,
                "isPartOf": {"@id": abs_url("#website")},
                "mainEntity": {"@id": person_id},
                "breadcrumb": {"@id": crumbs_id},
            },
            person,
            {
                "@type": "BreadcrumbList",
                "@id": crumbs_id,
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": abs_url()},
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": "Directory",
                        "item": abs_url("#directory"),
                    },
                    {"@type": "ListItem", "position": 3, "name": p["name"], "item": url},
                ],
            },
        ],
    }


def _glance_rows(p: dict) -> str:
    rows = []
    rows.append(
        '<li><span class="g-ico">'
        + icon("pin", "ico ico-sm")
        + '</span><div class="g-body"><span class="g-k">Location</span>'
        + f'<span class="g-v">{esc(p["location"])}</span></div></li>'
    )
    for i, w in enumerate(p["websites"]):
        from urllib.parse import urlparse

        host = urlparse(w).netloc.replace("www.", "")
        label = f"Website {i + 1}" if i else "Website"
        rows.append(
            '<li><span class="g-ico">'
            + icon("globe", "ico ico-sm")
            + f'</span><div class="g-body"><span class="g-k">{label}</span>'
            + f'<a class="g-v g-link" href="{esc(w)}" target="_blank" rel="noopener nofollow">{esc(host)}'
            + icon("arrow-up-right", "ico ico-xs")
            + "</a></div></li>"
        )
    for i, li in enumerate(p["linkedin"][:2]):
        label = "LinkedIn" if i == 0 else "LinkedIn (2)"
        rows.append(
            '<li><span class="g-ico">'
            + icon("linkedin", "ico ico-sm")
            + f'</span><div class="g-body"><span class="g-k">{label}</span>'
            + f'<a class="g-v g-link" href="{esc(li)}" target="_blank" rel="noopener nofollow">View LinkedIn profile'
            + icon("arrow-up-right", "ico ico-xs")
            + "</a></div></li>"
        )
    for i, fb in enumerate(p["facebook"][:2]):
        label = "Facebook" if i == 0 else "Facebook (2)"
        rows.append(
            '<li><span class="g-ico">'
            + icon("facebook", "ico ico-sm")
            + f'</span><div class="g-body"><span class="g-k">{label}</span>'
            + f'<a class="g-v g-link" href="{esc(fb)}" target="_blank" rel="noopener nofollow">View Facebook page'
            + icon("arrow-up-right", "ico ico-xs")
            + "</a></div></li>"
        )
    skill_total = sum(len(e["skills"]) for e in p["expertise"])
    rows.append(
        '<li><span class="g-ico">'
        + icon("layers", "ico ico-sm")
        + '</span><div class="g-body"><span class="g-k">Expertise</span>'
        + f'<span class="g-v">{len(p["focus"])} areas \u00b7 {skill_total} skills</span></div></li>'
    )
    return "".join(rows)


def _expertise_section(p: dict) -> str:
    cards = []
    for e in p["expertise"]:
        skills = "".join(f"<li>{esc(s)}</li>" for s in e["skills"])
        cards.append(
            f"""<article class="exp-card">
  <header class="exp-head">
    <span class="exp-ico">{icon(e["icon"], "ico")}</span>
    <div class="exp-title">
      <h3>{esc(e["field"])}</h3>
      <p>{esc(e["desc"])}</p>
    </div>
    <span class="exp-count">{len(e["skills"])} skill{"s" if len(e["skills"]) != 1 else ""}</span>
  </header>
  <ul class="skill-chips" aria-label="{esc(e["field"])} skills">{skills}</ul>
</article>"""
        )
    lead = p.get("exp_intro") or "Specialisations and specific capabilities listed for this profile."
    return f"""<section class="p-section" id="expertise-p" aria-labelledby="exp-h">
  <header class="p-sec-head">
    <p class="eyebrow">Expertise &amp; capabilities</p>
    <h2 id="exp-h">{len(p["focus"])} areas of expertise</h2>
    <p class="p-sec-lead">{esc(lead)}</p>
  </header>
  <div class="exp-list">
    {''.join(cards)}
  </div>
</section>"""


def _work_section(p: dict, entries: list[dict], kind: str) -> str:
    if kind == "project":
        sec_id, eyebrow, title = "projects", "Selected work", "Projects"
        lead = (
            f"{len(entries)} project{'s' if len(entries) != 1 else ''} from the public LinkedIn "
            "profile, captured 26 December 2026."
        )
    else:
        sec_id, eyebrow, title = "experience", "Career", "Experience"
        lead = (
            f"{len(entries)} role{'s' if len(entries) != 1 else ''} from the public LinkedIn "
            "profile, captured 26 December 2026. Titles, dates and descriptions are reproduced as published."
        )
    rendered = "".join(mdrender.render_entry(e, kind) for e in entries)
    return f"""<section class="p-section" id="{sec_id}" aria-labelledby="{sec_id}-h">
  <header class="p-sec-head">
    <p class="eyebrow">{eyebrow}</p>
    <h2 id="{sec_id}-h">{title}</h2>
    <p class="p-sec-lead">{esc(lead)}</p>
  </header>
  <div class="timeline timeline-{kind}">
    {rendered}
  </div>
</section>"""


def profile_page(p: dict, site: dict) -> str:
    home_rel = "../../"
    update_url = (
        f"{ISSUES_NEW}?template=profile-update.yml&title={quote('Profile update: ' + p['name'])}"
    )
    canonical = abs_url(p["url"])
    desc = _clip(p["short"], 157)
    title = _profile_title(p)

    # Hero actions: website + socials
    actions = [
        f'<a class="btn btn-gold" href="{esc(p["websites"][0])}" target="_blank" rel="noopener nofollow">'
        f'{icon("globe", "ico ico-sm")}Visit website {icon("arrow-up-right", "ico ico-sm")}</a>'
    ]
    if p["linkedin"]:
        actions.append(
            f'<a class="btn btn-outline-cream" href="{esc(p["linkedin"][0])}" target="_blank" rel="noopener nofollow">'
            f'{icon("linkedin", "ico ico-sm")}LinkedIn</a>'
        )
    if p["facebook"]:
        actions.append(
            f'<a class="btn btn-outline-cream" href="{esc(p["facebook"][0])}" target="_blank" rel="noopener nofollow">'
            f'{icon("facebook", "ico ico-sm")}Facebook</a>'
        )

    jump = ['<a href="#about">About</a>']
    if p["focus"]:
        jump.append(f'<a href="#expertise-p">Expertise <span>{len(p["focus"])}</span></a>')
    if p["work"]["jobs"]:
        jump.append(f'<a href="#experience">Experience <span>{len(p["work"]["jobs"])}</span></a>')
    if p["work"]["projects"]:
        jump.append(f'<a href="#projects">Projects <span>{len(p["work"]["projects"])}</span></a>')

    headline_html = f'<strong>{esc(p["role"])}</strong>'
    if p["headline_tail"]:
        headline_html += f' <span class="p-headline-sep" aria-hidden="true">\u2014</span> {esc(p["headline_tail"])}'

    overview_ps = "".join(f"<p>{esc(par)}</p>" for par in p["overview"])

    career_rows = ""
    if p["work"]["jobs"] or p["work"]["projects"]:
        bits = []
        if p["work"]["jobs"]:
            bits.append(f'{len(p["work"]["jobs"])} role{"s" if len(p["work"]["jobs"]) != 1 else ""}')
        if p["work"]["projects"]:
            bits.append(
                f'{len(p["work"]["projects"])} project{"s" if len(p["work"]["projects"]) != 1 else ""}'
            )
        career_rows = (
            '<li><span class="g-ico">'
            + icon("briefcase", "ico ico-sm")
            + '</span><div class="g-body"><span class="g-k">Career history</span>'
            + f'<span class="g-v">{" \u00b7 ".join(bits)}</span></div></li>'
        )

    work_sections = ""
    if p["work"]["jobs"]:
        work_sections += _work_section(p, p["work"]["jobs"], "job")
    if p["work"]["projects"]:
        work_sections += _work_section(p, p["work"]["projects"], "project")
    if not p["work"]["jobs"]:
        work_sections += f"""<section class="p-section" aria-labelledby="no-work-h">
  <div class="mini-note">
    <span class="mini-ico">{icon("briefcase", "ico")}</span>
    <div>
      <h2 id="no-work-h">Career history not added yet</h2>
      <p>Roles and projects for this profile have not been transcribed yet. If you know this specialist, you can help fill the gap.</p>
      <a class="text-link" href="{esc(update_url)}" target="_blank" rel="noopener">Add career details {icon("arrow-right", "ico ico-xs")}</a>
    </div>
  </div>
</section>"""

    related_cards = "".join(profile_card(r, home_rel, show_desc=True) for r in p["related"])
    related = f"""<section class="p-section p-related" id="related" aria-labelledby="related-h">
  <header class="p-sec-head">
    <p class="eyebrow">Keep exploring</p>
    <h2 id="related-h">Similar specialists</h2>
    <p class="p-sec-lead">Alphabetical picks with overlapping expertise \u2014 not a ranking.</p>
  </header>
  <div class="cards cards-related">
    {related_cards}
  </div>
</section>"""

    portrait_alt = f'Portrait of {p["name"]}'
    head_html = head(
        title=title,
        desc=desc,
        canonical=canonical,
        home_rel=home_rel,
        og_type="profile",
        extra_jsonld=profile_jsonld(p),
    )
    return f"""{head_html}
<body class="profile-page" id="top">
<a class="skip" href="#main">Skip to content</a>
{topbar(home_rel)}
{site_header(home_rel)}
<main id="main">
  <nav class="crumbs" aria-label="Breadcrumb">
    <div class="wrap">
      <ol>
        <li><a href="{home_rel}index.html">Home</a></li>
        <li><a href="{home_rel}index.html#directory">Directory</a></li>
        <li aria-current="page">{esc(p["name"])}</li>
      </ol>
    </div>
  </nav>

  <section class="p-hero" aria-labelledby="p-name">
    <div class="wrap p-hero-in">
      <div class="p-hero-top">
        {avatar(p, "xl", home_rel, alt=portrait_alt, eager=True)}
        <div class="p-hero-id">
          <p class="eyebrow eyebrow-light"><span class="eyebrow-line" aria-hidden="true"></span>Specialist profile \u00b7 {esc(p["location"])}</p>
          <h1 id="p-name">{esc(p["name"])}</h1>
          <p class="p-headline">{headline_html}</p>
          <p class="p-short">{esc(p["short"])}</p>
        </div>
      </div>
      <div class="p-hero-bottom">
        <div class="p-hero-actions">
          {''.join(actions)}
        </div>
        <nav class="p-jump" aria-label="On this page">
          {''.join(jump)}
        </nav>
      </div>
    </div>
  </section>

  <div class="wrap p-layout">
    <aside class="p-aside" aria-label="Profile at a glance">
      <div class="aside-card">
        <h2 class="aside-title">At a glance</h2>
        <ul class="glance">
          {_glance_rows(p)}
          {career_rows}
        </ul>
        <a class="btn btn-dark btn-block btn-sm" href="{esc(update_url)}" target="_blank" rel="noopener">Suggest an edit {icon("arrow-up-right", "ico ico-xs")}</a>
        <p class="aside-indexed">Last indexed {INDEXED_LABEL}</p>
      </div>
      <div class="aside-card aside-note">
        <h2 class="aside-title">{icon("shield", "ico ico-sm")} Independent listing</h2>
        <p>Compiled from public sources. A listing is not an endorsement, and profiles are never ranked or scored.</p>
        <p>Emails and phone numbers are left out on purpose. <a href="{home_rel}index.html#how-it-works">How this works</a></p>
      </div>
    </aside>

    <div class="p-main">
      <section class="p-section" id="about" aria-labelledby="about-h">
        <header class="p-sec-head">
          <p class="eyebrow">About</p>
          <h2 id="about-h">Overview</h2>
        </header>
        <div class="prose-card">
          {overview_ps}
        </div>
      </section>

      {_expertise_section(p)}
      {work_sections}
      {related}
    </div>
  </div>
</main>
{site_footer(home_rel)}
</body>
</html>
"""


# --------------------------------------------------------------------------
# 404 / sitemap / robots
# --------------------------------------------------------------------------
def not_found_page(site: dict) -> str:
    base = SITE_URL + "/"
    head_html = head(
        title="Page not found",
        desc="The page you were looking for is not in the BD SEO Directory. Browse the A\u2013Z directory of SEO and AI search specialists instead.",
        canonical=base + "404.html",
        home_rel=base,
        robots="noindex, follow",
    )
    return f"""{head_html}
<body class="error-page" id="top">
<a class="skip" href="#main">Skip to content</a>
{topbar(base)}
{site_header(base)}
<main id="main" class="notfound">
  <div class="wrap notfound-in">
    <p class="eyebrow eyebrow-light"><span class="eyebrow-line" aria-hidden="true"></span>Error 404</p>
    <h1>This page slipped <em>out of the index.</em></h1>
    <p>The address may have changed or the page may no longer exist. Every specialist is still easy to find from the directory.</p>
    <div class="notfound-actions">
      <a class="btn btn-gold" href="{base}">Back to the directory {icon("arrow-right", "ico ico-sm")}</a>
      <a class="btn btn-outline-cream" href="{base}#all">Browse all {site["stats"]["specialists"]} specialists A\u2013Z</a>
    </div>
  </div>
</main>
{site_footer(base)}
</body>
</html>
"""


def sitemap_xml(site: dict) -> str:
    rows = [
        f"  <url>\n    <loc>{SITE_URL}/</loc>\n    <lastmod>{LAST_MOD}</lastmod>\n"
        f"    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>"
    ]
    for p in site["people"]:
        rows.append(
            f"  <url>\n    <loc>{abs_url(p['url'])}</loc>\n    <lastmod>{LAST_MOD}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>"
        )
    body = "\n".join(rows)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}\n</urlset>\n"
    )


def robots_txt() -> str:
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"
