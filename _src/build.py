#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static site builder for BD SEO Directory.

Reads the cleaned source data in ./data, then generates the home page, one
static profile page per specialist, sitemap.xml, robots.txt, a custom 404 page
and the shared assets. Only the Python standard library is required.

Usage:
    python3 _src/build.py                 # writes the site to the repository root
    python3 _src/build.py --out _site     # writes the site to ./_site (CI / preview)
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import mdrender
import site_templates as T

# --------------------------------------------------------------------------
# Site configuration
# --------------------------------------------------------------------------
SRC = Path(__file__).resolve().parent
DEFAULT_OUT = SRC.parent
DATA_DIR = SRC / "data"
ASSET_SRC = SRC / "assets"

SITE_NAME = "BD SEO Directory"
SITE_TAGLINE = "Find the SEO specialist behind the results."
SITE_DESC = (
    "An independent, A\u2013Z directory of 110 SEO, AI search and digital marketing "
    "specialists connected to Bangladesh. Browse expertise, career history and projects."
)
SITE_URL = "https://aouwalitshikkha.github.io/top-seo-design"
REPO_URL = "https://github.com/aouwalitshikkha/top-seo-design"
ISSUES_NEW = f"{REPO_URL}/issues/new"
UPDATE_ISSUE = f"{ISSUES_NEW}?template=profile-update.yml&title={quote('Profile update: ')}"
NOMINATE_ISSUE = f"{ISSUES_NEW}?template=nominate.yml&title={quote('New specialist: ')}"
GITHUB_URL = REPO_URL

INDEXED_LABEL = "December 2026"
LAST_MOD = "2026-12-29"
PAGE_SIZE = 12

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?880|01[3-9])\d[\d\s\-]{7,}\d")
TAG_RE = re.compile(r"<[^>]+>")

# Home-page expertise tiles: icon mapping is keyword based.
FIELD_ICON_RULES = [
    ("ai", "spark"),
    ("geo", "spark"),
    ("automation", "spark"),
    ("local", "pin"),
    ("google business", "pin"),
    ("maps", "pin"),
    ("technical", "code"),
    ("web", "code"),
    ("software", "code"),
    ("engineering", "code"),
    ("content", "doc"),
    ("semantic", "layers"),
    ("topical", "layers"),
    ("e-commerce", "cart"),
    ("ecommerce", "cart"),
    ("shopify", "cart"),
    ("amazon", "cart"),
    ("marketplace", "cart"),
    ("dropshipping", "cart"),
    ("paid", "megaphone"),
    ("advertising", "megaphone"),
    ("media", "megaphone"),
    ("link", "link"),
    ("digital pr", "link"),
    ("outreach", "link"),
    ("training", "cap"),
    ("mentor", "cap"),
    ("analytics", "chart"),
    ("research", "chart"),
    ("international", "globe"),
    ("conversion", "target"),
    ("saas", "cloud"),
    ("brand", "badge"),
    ("wordpress", "plug"),
    ("youtube", "play"),
    ("b2b", "briefcase"),
    ("enterprise", "briefcase"),
    ("strategy", "compass"),
    ("consulting", "compass"),
    ("project management", "compass"),
    ("reputation", "shield"),
    ("accessibility", "shield"),
    ("ux", "pen"),
    ("design", "pen"),
    ("affiliate", "network"),
    ("lead", "target"),
    ("account", "calc"),
    ("bookkeeping", "calc"),
    ("financial", "calc"),
    ("tax", "calc"),
    ("cpa", "calc"),
    ("compliance", "shield"),
]

# Featured tiles on the home page (order = editorial priority, counts computed).
FEATURED_FIELDS = [
    "Technical SEO",
    "AI Search / GEO",
    "Local SEO",
    "Content SEO",
    "E-commerce SEO",
    "Paid Media",
    "Link Building & Digital PR",
    "Web Development",
]
FIELD_BLURBS = {
    "Technical SEO": "Crawlability, indexing, site speed and clean architecture.",
    "AI Search / GEO": "Get cited by ChatGPT, Gemini, Perplexity and AI Overviews.",
    "Local SEO": "Google Business Profile, maps and city-level visibility.",
    "Content SEO": "Keyword research, on-page work and topic-led content strategy.",
    "E-commerce SEO": "Category pages, product feeds and Shopify or WooCommerce growth.",
    "Paid Media": "Google Ads, Meta Ads and performance campaigns alongside SEO.",
    "Link Building & Digital PR": "Digital PR, outreach and authority-building campaigns.",
    "Web Development": "WordPress, front-end builds and search-friendly engineering.",
}

# Deterministic avatar palette (all pass 4.5:1 with cream text).
AVATAR_COLORS = ["#111111", "#333333", "#555555", "#222222", "#444444", "#606060"]

BD_MARKERS = (
    "bangladesh", "dhaka", "sylhet", "chattogram", "chittagong", "khulna",
    "rajshahi", "rangpur", "mymensingh", "bogura", "bogra", "sirajganj",
    "kishoreganj", "bagerhat", "sherpur", "satkhira", "kushtia", "faridpur",
    "kurigram", "mirpur", "comilla", "gazipur", "narayanganj",
)
OUTSIDE_BD = {
    "london, england, united kingdom": "United Kingdom",
    "county dublin, ireland": "Ireland",
    "makkah, saudi arabia": "Saudi Arabia",
    "new york, new york, united states": "United States",
    "state college, pennsylvania, united states": "United States",
    "toronto, ontario, canada": "Canada",
}


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------
def clean_space(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def strip_tags(s: str) -> str:
    return html.unescape(TAG_RE.sub("", s))


def truncate(s: str, limit: int) -> str:
    s = clean_space(s)
    if len(s) <= limit:
        return s
    cut = s[: limit - 1].rsplit(" ", 1)[0].rstrip(",.;:")
    return cut + "\u2026"


def sort_key(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    s = s.lower().replace("md.", "md ").replace("md ", "md")
    s = re.sub(r"[^a-z0-9 ]+", "", s)
    return re.sub(r"\s+", " ", s).strip()


def initials_for(name: str) -> str:
    primary = re.sub(r"\([^)]*\)", " ", name)
    tokens = [t.strip(".,") for t in primary.split() if t.strip(".,")]
    honor = {"md", "mohammad", "mohammed", "muhammad", "mst", "mst.", "sk", "sheikh"}
    useful = [t for t in tokens if t.lower() not in honor] or tokens
    if len(useful) >= 2:
        return (useful[0][0] + useful[-1][0]).upper()
    if useful:
        t = useful[0]
        return (t[:2] if len(t) > 1 else t).upper()
    return "BD"


def domain_of(url: str) -> str:
    from urllib.parse import urlparse

    if not url.lower().startswith("http"):
        url = "https://" + url
    net = urlparse(url).netloc.lower()
    return net[4:] if net.startswith("www.") else net


def icon_for_field(field: str) -> str:
    f = field.lower()
    for kw, icon in FIELD_ICON_RULES:
        if kw in f:
            return icon
    return "star"


def country_of(location: str) -> str:
    loc = location.strip().lower()
    if loc in OUTSIDE_BD:
        return OUTSIDE_BD[loc]
    if any(m in loc for m in BD_MARKERS):
        return "Bangladesh"
    return location.split(",")[-1].strip()


# --------------------------------------------------------------------------
# Source parsers
# --------------------------------------------------------------------------
def find_file(folder: str, no: int) -> Path:
    matches = sorted((DATA_DIR / folder).glob(f"{no:02d}-*-profile.md"))
    if len(matches) != 1:
        raise SystemExit(f"Expected one file for #{no} in {folder}, found {matches}")
    return matches[0]


def parse_slug(path: Path, no: int) -> str:
    stem = path.name[: -len("-profile.md")]
    prefix = f"{no:02d}-"
    if not stem.startswith(prefix):
        raise SystemExit(f"Unexpected file name: {path.name}")
    return stem[len(prefix):]


def parse_overview(text: str) -> dict:
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    header = blocks[0].splitlines()
    if len(header) < 2:
        raise ValueError("Overview header is missing a headline")
    headline = clean_space(header[1])
    tag = header[0].strip()
    if "\u2014" in tag:
        name = tag.split("\u2014", 1)[1].strip()
    elif " - " in tag:
        name = tag.split(" - ", 1)[1].strip()
    else:
        name = tag
    if " \u2014 " in headline:
        role, rest = headline.split(" \u2014 ", 1)
    else:
        role, rest = headline, ""
    return {
        "name": name,
        "headline": headline,
        "role": role.strip(),
        "headline_tail": rest.strip(),
        "paragraphs": blocks[1:],
    }


def parse_expertise(text: str) -> tuple[list[dict], str]:
    lines = text.replace("\r\n", "\n").split("\n")
    intro = ""
    sections: list[dict] = []
    i = 0
    # intro = first descriptive paragraph after the H2
    while i < len(lines):
        s = lines[i].strip()
        if s == "## Area of expertise":
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            if i < len(lines) and not lines[i].startswith(("#", "**")):
                intro = lines[i].strip()
            break
        i += 1

    cur: dict | None = None
    mode = ""
    for line in lines:
        s = line.strip()
        if s.startswith("### "):
            heading = s[4:].strip()
            m = re.match(r"^\d+\s*[\u2014\u2013-]\s*(.+)$", heading)
            field = (m.group(1) if m else heading).strip()
            cur = {"field": field, "desc": "", "skills": []}
            mode = "desc"
            continue
        if cur is None:
            continue
        if not s:
            continue
        if s.startswith("## "):
            cur = None
            continue
        if re.match(r"^\*\*\d+\s+skills?\*\*$", s, re.I):
            mode = "skills"
            continue
        if mode == "desc" and not cur["desc"]:
            cur["desc"] = s
            continue
        if mode == "skills":
            m = re.match(r"^[-*\u2022\u2013]\s+(.+)$", s)
            if m:
                cur["skills"].append(m.group(1).strip())
                if len(cur["skills"]) == 1:
                    sections.append(cur)
            continue
    return sections, intro


def parse_short(text: str) -> str:
    return clean_space(text)


# --------------------------------------------------------------------------
# Assemble dataset
# --------------------------------------------------------------------------
def load_portraits() -> dict[int, dict]:
    """Load the committed portrait manifest and check every optimized file exists."""
    path = DATA_DIR / "portraits.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or len(raw) != 110:
        raise SystemExit(f"Expected 110 portrait records in {path.name}")
    portraits: dict[int, dict] = {}
    for item in raw:
        no = int(item["no"])
        if no in portraits:
            raise SystemExit(f"Duplicate portrait record for #{no}")
        for key in ("image", "thumb"):
            rel = item.get(key, "")
            if not rel.startswith("assets/portraits/") or not rel.endswith(".webp"):
                raise SystemExit(f"Bad portrait path for #{no}: {rel!r}")
            if not (ASSET_SRC / rel[len("assets/"):]).is_file():
                raise SystemExit(f"Missing optimized portrait asset: {rel}")
        portraits[no] = item
    if sorted(portraits) != list(range(1, 111)):
        raise SystemExit("Portrait records must cover serials 1-110")
    return portraits


def load_people() -> list[dict]:
    raw_people = json.loads((DATA_DIR / "people.json").read_text(encoding="utf-8"))
    portraits = load_portraits()
    people: list[dict] = []

    for raw in raw_people:
        no = int(raw["no"])
        ov_path = find_file("overview", no)
        slug = parse_slug(ov_path, no)
        portrait = portraits[no]
        if portrait["slug"] != slug or portrait["name"].strip().lower() != raw["name"].strip().lower():
            raise SystemExit(f"Portrait record does not match person #{no}: {portrait['name']} / {raw['name']}")
        ov = parse_overview(ov_path.read_text(encoding="utf-8"))
        short = parse_short(find_file("short-description", no).read_text(encoding="utf-8"))
        exp_text = find_file("expertise", no).read_text(encoding="utf-8")
        expertise, exp_intro = parse_expertise(exp_text)
        work = mdrender.parse_work(find_file("work", no).read_text(encoding="utf-8"))

        if not expertise:
            raise SystemExit(f"No expertise parsed for #{no}")

        name = raw["name"]
        websites = [w for w in raw["websites"] if w.lower().startswith("http")]
        if not websites:
            raise SystemExit(f"No website for #{no}")
        person = {
            "no": no,
            "name": name,
            "slug": slug,
            "url": f"profiles/{slug}/",
            "sort_key": sort_key(name),
            "initials": initials_for(name),
            "color": AVATAR_COLORS[(no - 1) % len(AVATAR_COLORS)],
            "photo": portrait["image"],
            "photo_sm": portrait["thumb"],
            "role": ov["role"],
            "headline": ov["headline"],
            "headline_tail": ov["headline_tail"],
            "short": short,
            "overview": ov["paragraphs"],
            "websites": websites,
            "domain": domain_of(websites[0]),
            "facebook": raw["facebook"],
            "linkedin": raw["linkedin"],
            "location": raw["location"],
            "country": country_of(raw["location"]),
            "focus": [e["field"] for e in expertise],
            "expertise": [
                {
                    "field": e["field"],
                    "desc": e["desc"],
                    "skills": e["skills"],
                    "icon": icon_for_field(e["field"]),
                }
                for e in expertise
            ],
            "exp_intro": exp_intro,
            "work": work,
            "has_work": bool(work["jobs"]),
            "job_count": len(work["jobs"]),
            "project_count": len(work["projects"]),
        }
        people.append(person)

    if len(people) != 110:
        raise SystemExit(f"Expected 110 people, found {len(people)}")
    return people


def pick_related(person: dict, everyone: list[dict], n: int = 3) -> list[dict]:
    a = set(person["focus"])
    scored = []
    for other in everyone:
        if other["slug"] == person["slug"]:
            continue
        b = set(other["focus"])
        inter = len(a & b)
        union = len(a | b) or 1
        score = inter / union
        bonus = 0.05 if other["location"] == person["location"] else 0
        scored.append((-(score + bonus), -inter, other["sort_key"], other))
    scored.sort(key=lambda x: (x[0], x[1], x[2]))
    return [x[3] for x in scored[:n]]


def build_site_data() -> dict:
    people = load_people()
    by_sort = sorted(people, key=lambda p: (p["sort_key"], p["no"]))
    field_counts = Counter(f for p in people for f in p["focus"])
    loc_counts = Counter(p["location"] for p in people)
    countries = Counter(p["country"] for p in people)

    featured = []
    for name in FEATURED_FIELDS:
        if name not in field_counts:
            raise SystemExit(f"Featured field missing: {name}")
        featured.append(
            {
                "name": name,
                "count": field_counts[name],
                "blurb": FIELD_BLURBS[name],
                "icon": icon_for_field(name),
            }
        )
    all_fields = [
        {"name": n, "count": c, "icon": icon_for_field(n)}
        for n, c in sorted(field_counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    ]
    locations = [
        {"name": n, "count": c}
        for n, c in sorted(loc_counts.items(), key=lambda kv: kv[0].lower())
    ]
    stats = {
        "specialists": len(people),
        "fields": len(field_counts),
        "locations": len(loc_counts),
        "countries": len(countries),
        "with_work": sum(1 for p in people if p["has_work"]),
        "jobs": sum(p["job_count"] for p in people),
        "projects": sum(p["project_count"] for p in people),
        "with_projects": sum(1 for p in people if p["project_count"] > 0),
    }

    # A-Z groups for the static index
    letters: dict[str, list[dict]] = {}
    for p in by_sort:
        letter = p["sort_key"][:1].upper()
        if not letter.isalpha():
            letter = "#"
        letters.setdefault(letter, []).append(p)
    az = [(k, letters[k]) for k in sorted(letters, key=lambda c: (c == "#", c))]

    for p in people:
        p["related"] = pick_related(p, people)

    site = {
        "people": people,
        "by_sort": by_sort,
        "fields": all_fields,
        "field_counts": field_counts,
        "featured": featured,
        "locations": locations,
        "loc_counts": loc_counts,
        "stats": stats,
        "az": az,
        "page_size": PAGE_SIZE,
    }

    # Directory payload for client-side filtering (lazy-loaded by app.js).
    directory = [
        {
            "n": p["name"],
            "s": p["slug"],
            "k": p["sort_key"],
            "r": p["role"],
            "d": p["short"],
            "l": p["location"],
            "f": p["focus"],
            "i": p["initials"],
            "c": AVATAR_COLORS.index(p["color"]),
            "w": p["websites"][0],
            "dom": p["domain"],
            "lu": p["linkedin"][0] if p["linkedin"] else "",
            "fu": p["facebook"][0] if p["facebook"] else "",
            "hw": 1 if p["has_work"] else 0,
        }
        for p in by_sort
    ]
    site["directory"] = directory
    return site


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def check_output(out: Path, site: dict) -> None:
    """Fail the build on accidental private data or obvious template bugs."""
    problems: list[str] = []
    html_files = [out / "index.html", out / "404.html"] + sorted(
        (out / "profiles").glob("*/index.html")
    )
    expected = 111
    if len(html_files) - 1 != expected:
        problems.append(f"Expected {expected} profile pages, found {len(html_files) - 1}")
    for f in html_files:
        text = f.read_text(encoding="utf-8")
        if EMAIL_RE.search(text):
            problems.append(f"Email-like string in {f.relative_to(out)}")
        if PHONE_RE.search(text):
            problems.append(f"Phone-like string in {f.relative_to(out)}")
        # Scripts/styles are excluded: JSON-LD legitimately contains adjacent braces.
        markup = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
        if "{{" in markup or "}}" in markup:
            problems.append(f"Unrendered template token in {f.relative_to(out)}")
        if 'href=""' in markup:
            problems.append(f"Empty href in {f.relative_to(out)}")
        if re.search(r"\bNone\b", re.sub(r"<[^>]+>", " ", markup)):
            problems.append(f"Literal None in {f.relative_to(out)}")
    dir_json = json.loads((out / "assets" / "directory.json").read_text(encoding="utf-8"))
    if len(dir_json) != 110:
        problems.append(f"directory.json has {len(dir_json)} entries")
    portrait_dir = out / "assets" / "portraits"
    webp_files = list(portrait_dir.glob("*.webp")) if portrait_dir.is_dir() else []
    if len(webp_files) != 220:
        problems.append(f"Expected 220 portrait WebP files, found {len(webp_files)}")
    for item in dir_json:
        for suffix in ("-sm.webp", ".webp"):
            if not (portrait_dir / f"{item['s']}{suffix}").is_file():
                problems.append(f"Missing portrait asset for {item['s']}: {item['s']}{suffix}")
    if problems:
        raise SystemExit("Output checks failed:\n - " + "\n - ".join(problems[:30]))


def build(out_dir: Path, quiet: bool = False) -> dict:
    site = build_site_data()

    if out_dir.exists():
        # Only clear generated surfaces so the source tree can live in the same folder.
        for name in ("profiles", "assets"):
            target = out_dir / name
            if target.exists():
                shutil.rmtree(target)
        for name in ("index.html", "404.html", "sitemap.xml", "robots.txt", "favicon.ico"):
            target = out_dir / name
            if target.exists():
                target.unlink()
    out_dir.mkdir(parents=True, exist_ok=True)

    # Static assets + generated data/icons
    assets_out = out_dir / "assets"
    shutil.copytree(ASSET_SRC, assets_out)
    write_text(
        assets_out / "directory.json",
        json.dumps(site["directory"], ensure_ascii=False, separators=(",", ":")),
    )
    # Browsers also request /favicon.ico directly; keep a copy at the site root.
    shutil.copyfile(ASSET_SRC / "favicon.ico", out_dir / "favicon.ico")

    # Home
    write_text(out_dir / "index.html", T.home_page(site))
    # Profiles
    for p in site["people"]:
        page = T.profile_page(p, site)
        write_text(out_dir / p["url"] / "index.html", page)
    # 404
    write_text(out_dir / "404.html", T.not_found_page(site))
    # sitemap + robots
    write_text(out_dir / "sitemap.xml", T.sitemap_xml(site))
    write_text(out_dir / "robots.txt", T.robots_txt())
    # .nojekyll for GitHub Pages (serve files starting with underscores as-is)
    write_text(out_dir / ".nojekyll", "")

    check_output(out_dir, site)
    if not quiet:
        s = site["stats"]
        print(
            f"Built {s['specialists']} profiles, {s['fields']} expertise areas, "
            f"{s['jobs']} roles and {s['projects']} projects into {out_dir}"
        )
    return site


def main() -> None:
    ap = argparse.ArgumentParser(description="Build the BD SEO Directory static site")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output directory (default: repo root)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    build(Path(args.out).resolve(), quiet=args.quiet)


if __name__ == "__main__":
    main()
