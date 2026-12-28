# -*- coding: utf-8 -*-
"""Parsing and safe HTML rendering for the work-history Markdown files.

The source files are hand-normalised LinkedIn captures. They use a small,
predictable subset of Markdown: `###` role/project entries, `####` sub-roles,
bold labels, bullet and numbered lists, plain paragraphs and bare URLs. This
module turns that subset into structured entries and escaped HTML.
"""
from __future__ import annotations

import html
import re
import unicodedata

# ---------------------------------------------------------------------------
# Inline helpers
# ---------------------------------------------------------------------------
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+")
_MEDIA_RE = re.compile(
    r"^[^\n]{1,120}\.(?:png|jpe?g|webp|gif|svg|bmp|pdf|docx?|pptx?|xlsx?)$", re.I
)


def strip_url_punct(url: str) -> str:
    """Trim trailing sentence punctuation from a bare URL."""
    while url and url[-1] in ".,;:!?)]}'\"":
        # keep balanced parentheses inside the URL
        if url[-1] == ")" and url.count("(") >= url.count(")"):
            break
        url = url[:-1]
    return url


def _link(url: str) -> str:
    url = strip_url_punct(url)
    if not url:
        return ""
    href = url if url.lower().startswith("http") else "https://" + url
    label = html.escape(url)
    return (
        f'<a class="inline-link" href="{html.escape(href, quote=True)}" '
        f'target="_blank" rel="noopener nofollow">{label}</a>'
    )


def inline(text: str) -> str:
    """Render inline Markdown (bold, italics, bare URLs) with escaping."""
    text = html.unescape(text)
    # Safety net: never publish an email address, even if one slipped through.
    text = _EMAIL_RE.sub("(contact via website)", text)
    out = html.escape(text, quote=False)

    # **bold**
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    # *italic* (single asterisks that are not part of a bold run)
    out = re.sub(r"(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", out)

    # Bare URLs (escaped text only, so no risk of touching attribute markup).
    def repl(match: "re.Match[str]") -> str:
        raw = match.group(0)
        if "@" in raw.split("/")[0]:
            return raw
        trail = ""
        url = raw
        while url and url[-1] in ".,;:!?)]}":
            if url[-1] == ")" and url.count("(") >= url.count(")"):
                break
            trail = url[-1] + trail
            url = url[:-1]
        return _link(url) + html.escape(trail)

    out = _URL_RE.sub(repl, out)
    return out


def is_meaningful(text: str) -> bool:
    """True if a string has at least one letter or digit."""
    return any(ch.isalnum() for ch in text)


# ---------------------------------------------------------------------------
# Meta-line recognition
# ---------------------------------------------------------------------------
_MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?"
_TENURE = r"\d+\s*(?:yrs?|mos?)(?:\s+\d+\s*mos?)?"
_EMP = (
    r"Full[- ]time|Part[- ]time|Contract|Freelance|Self[- ]employed|Internship|"
    r"Temporary|Volunteer|Apprenticeship|Seasonal|Per[- ]diem|Permanent"
)
_DATE_RANGE_RE = re.compile(
    r"^(?:" + _MONTH + r"\s+)?\d{4}\s*[-–—]\s*(?:(?:" + _MONTH + r"\s+)?\d{4}|Present)"
    r"(?:\s*[·•|]\s*" + _TENURE + r")?$",
    re.I,
)
_TENURE_ONLY_RE = re.compile(r"^" + _TENURE + r"$", re.I)
_TYPE_ONLY_RE = re.compile(r"^" + _EMP + r"$", re.I)
_TYPE_TENURE_RE = re.compile(r"^(" + _EMP + r")\s*[·•|]\s*(" + _TENURE + r")$", re.I)
_ORG_TYPE_RE = re.compile(
    r"^(?P<org>.+?)\s*[·•|]\s*(?P<type>" + _EMP + r")$", re.I
)
_LOC_MODE_RE = re.compile(r"^(?P<loc>.+?)\s*[·•|]\s*(?P<mode>Remote|On-site|Hybrid|Onsite)$", re.I)
_MONTH_YEAR_RE = re.compile(
    r"^" + _MONTH + r"\s+\d{4}(?:\s*[·•|]\s*" + _TENURE + r")?$", re.I
)
_MODES = {"remote", "on-site", "hybrid", "onsite"}
_NON_META_RE = re.compile(r"^(?:Skills:|Associated with\b|Website:|Websites:|LinkedIn:)", re.I)
# Sentence-final periods disqualify an organisation guess, except for common
# company suffixes such as "Ltd." or "Inc.".
_ORG_ABBREV = {
    "ltd", "limited", "inc", "incorporated", "co", "company", "corp", "corporation",
    "llc", "plc", "pvt", "pte", "llp", "lp", "bros", "assoc", "intl", "grp",
    "holdings", "group", "agency", "bd", "bangladesh",
}


def _ends_like_sentence(s: str) -> bool:
    if not s.endswith("."):
        return False
    last = s[:-1].rsplit(None, 1)[-1].strip(".,")
    if last.lower() in _ORG_ABBREV or (last.isupper() and last.isalpha() and 1 < len(last) <= 6):
        return False
    return True

# Single-word / short place names that are acceptible without a comma.
_KNOWN_PLACES = {
    "bangladesh", "dhaka", "chattogram", "chittagong", "sylhet", "khulna",
    "rajshahi", "rangpur", "barishal", "barisal", "mymensingh", "comilla",
    "cumilla", "narayanganj", "gazipur", "bogura", "bogra", "kishoreganj",
    "sirajganj", "bagerhat", "sherpur", "satkhira", "kushtia", "faridpur",
    "united states", "usa", "us", "united kingdom", "uk", "england", "london",
    "canada", "toronto", "india", "dublin", "ireland", "australia", "germany",
    "united arab emirates", "uae", "dubai", "saudi arabia", "makkah", "new york",
    "california", "texas", "florida", "ontario", "quebec", "vancouver",
    "singapore", "malaysia", "pakistan", "nepal", "sri lanka", "qatar",
}
_SMALL_PLACE_WORDS = {"of", "the", "and", "de", "la", "el", "al", "da", "di", "van", "von"}


def _clean_meta(s: str) -> str:
    s = s.strip()
    s = s.replace("**", "").strip()
    return s


def _norm_dash(s: str) -> str:
    return s.replace("–", "-").replace("—", "-").replace("•", "·")


def is_date_line(s: str) -> bool:
    s = _norm_dash(_clean_meta(s))
    return bool(
        _DATE_RANGE_RE.match(s) or _TENURE_ONLY_RE.match(s) or _MONTH_YEAR_RE.match(s)
    )


def is_type_line(s: str) -> bool:
    s = _clean_meta(s)
    return bool(_TYPE_ONLY_RE.match(s) or _TYPE_TENURE_RE.match(s))


def is_org_line(s: str) -> bool:
    s = _clean_meta(s)
    m = _ORG_TYPE_RE.match(s)
    if not m:
        return False
    return 0 < len(m.group("org")) <= 110


def is_location_strong(s: str) -> bool:
    s = _clean_meta(s)
    if s.lower() in _MODES:
        return True
    return bool(_LOC_MODE_RE.match(s))


def _plausible_place_part(part: str) -> bool:
    if not part or len(part) > 36 or len(part.split()) > 6:
        return False
    if "+" in part or ":" in part:
        return False
    if not part[0].isupper() and not part[0].isdigit():
        return False
    for word in part.replace(".", " ").split():
        if word.isupper() or word[0].isdigit() or word[0].isupper():
            continue
        if word.lower() in _SMALL_PLACE_WORDS:
            continue
        return False
    return True


def is_location_weak(s: str) -> bool:
    """A place name when it appears in the meta block after org/date/type."""
    s = _clean_meta(s)
    if not s or len(s) > 78 or _NON_META_RE.match(s):
        return False
    if s.endswith(("!", "?", ":")):
        return False
    if s.endswith("."):
        s = s[:-1].rstrip()
    if "·" in s or "•" in s or "|" in s:
        return False
    if _URL_RE.search(s):
        return False
    parts = [p.strip() for p in s.split(",")]
    if len(parts) == 1:
        return s.lower() in _KNOWN_PLACES
    if len(parts) > 4:
        return False
    return all(_plausible_place_part(p) for p in parts)


def split_meta(lines: list[str]) -> tuple[dict, int]:
    """Consume leading meta lines. Returns (meta, index_of_first_body_line)."""
    meta = {
        "org": "",
        "type": "",
        "date": "",
        "location": "",
    }
    i = 0
    n = len(lines)
    while i < n and not lines[i].strip():
        i += 1

    while i < n:
        raw = lines[i].strip()
        if not raw:
            i += 1
            continue
        s = _clean_meta(raw)

        # Never swallow body constructs as meta.
        if _NON_META_RE.match(s) or _is_media_line(s):
            break
        if raw.startswith(("#", "-", "*", "–", "•")) and not raw.startswith("**"):
            break
        if raw.startswith("**") and not (is_date_line(raw) or is_org_line(raw) or raw.endswith("**")):
            break

        if is_org_line(raw):
            m = _ORG_TYPE_RE.match(s)
            assert m is not None
            org_v = m.group("org").strip()
            type_v = m.group("type").strip()
            if org_v.lower() == type_v.lower():
                org_v = ""
            if org_v and not meta["org"]:
                meta["org"] = org_v
            if not meta["type"]:
                meta["type"] = type_v
            i += 1
            continue

        if is_type_line(raw):
            m = _TYPE_ONLY_RE.match(s)
            meta["type"] = meta["type"] or (m.group(0) if m else s.split("·")[0].strip())
            if _TENURE_ONLY_RE.match(s) and not meta["date"]:
                meta["date"] = s
            i += 1
            continue

        if is_date_line(raw):
            if not meta["date"]:
                meta["date"] = s.replace("•", "·")
            i += 1
            continue

        if is_location_strong(raw):
            meta["location"] = meta["location"] or s
            i += 1
            continue

        # A plain organisation line is only accepted when a date or type line
        # follows it (ignoring blank lines).
        if not meta["org"] and not meta["type"] and not meta["date"] and not meta["location"]:
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and (is_date_line(lines[j]) or is_type_line(lines[j])):
                if len(s) <= 110 and not _ends_like_sentence(s):
                    meta["org"] = s
                    i += 1
                    continue

        # Location without an explicit mode, after another meta field.
        if (meta["org"] or meta["date"] or meta["type"]) and not meta["location"]:
            if is_location_weak(raw):
                meta["location"] = s.rstrip(".").rstrip() if s.endswith(".") else s
                i += 1
                continue

        break

    # Do not keep a trailing org guess without any date/type/location context.
    return meta, i


# ---------------------------------------------------------------------------
# Block parsing
# ---------------------------------------------------------------------------
_BULLET_RE = re.compile(r"^\s*[-*•–]\s+(.*\S)\s*$")
_ORDERED_RE = re.compile(r"^\s*(\d{1,3})[.)]\s+(.*\S)\s*$")
# Captured LinkedIn text often uses arrow/emoji glyphs as bullet markers
# ("→ item", "✨ item"). Runs of two or more become a normal list.
_MARKER_RE = re.compile(r"^\s*([\u2190-\u2bff\u2600-\u27bf\U0001F000-\U0001FAFF])\s+(.+?\S)\s*$")
_LABEL_RE = re.compile(r"^\*\*([^*]+?)\*\*:?$")
_SKILLS_RE = re.compile(r"^Skills:\s*(.+)$", re.I)
_SOURCE_RE = re.compile(r"^Source:\s*", re.I)
_ASSOC_RE = re.compile(r"^Associated with\s+(.+)$", re.I)
_MATH_ALPHA_RE = re.compile(r"[\U0001d400-\U0001d7ff]")


def _is_unicode_bold_line(s: str) -> bool:
    letters = [c for c in s if c.isalpha()]
    if len(letters) < 3:
        return False
    math = sum(1 for c in letters if _MATH_ALPHA_RE.match(c))
    return math >= 0.6 * len(letters) and len(s) <= 90


def _is_media_line(s: str) -> bool:
    return bool(_MEDIA_RE.match(s.strip())) and "@" not in s


def parse_blocks(lines: list[str]) -> list[dict]:
    blocks: list[dict] = []
    para: list[str] = []

    def flush_para() -> None:
        if not para:
            return
        text = " ".join(x.strip() for x in para).strip()
        para.clear()
        if not text:
            return
        if _SOURCE_RE.match(text):
            return
        m = _SKILLS_RE.match(text)
        if m:
            blocks.append({"t": "skills", "html": inline(m.group(1))})
            return
        m = _ASSOC_RE.match(text)
        if m:
            blocks.append({"t": "assoc", "html": inline(m.group(1))})
            return
        m = _LABEL_RE.match(text)
        if m and len(text) <= 110:
            blocks.append({"t": "label", "html": inline(m.group(1))})
            return
        blocks.append({"t": "p", "html": inline(text)})

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            flush_para()
            i += 1
            continue
        if _SOURCE_RE.match(s):
            flush_para()
            i += 1
            continue
        if _is_media_line(s):
            flush_para()
            i += 1
            continue
        if _is_unicode_bold_line(s):
            flush_para()
            text = unicodedata.normalize("NFKC", s).strip(" :")
            blocks.append({"t": "h", "html": html.escape(text)})
            i += 1
            continue

        mm = _MARKER_RE.match(line)
        if mm:
            j = i
            run: list[list] = []
            while j < n and lines[j].strip():
                cur = lines[j]
                m2 = _MARKER_RE.match(cur)
                if m2:
                    run.append([m2.group(1), [m2.group(2)]])
                    j += 1
                    continue
                cs = cur.strip()
                # A plain line directly under a marker item is a wrapped continuation.
                if run and not (
                    _is_media_line(cs)
                    or cs.startswith(("#", "**", "-", "*", "•", "–"))
                    or _SOURCE_RE.match(cs)
                ):
                    run[-1][1].append(cs)
                    j += 1
                    continue
                break
            if len(run) >= 2:
                flush_para()
                items = [inline(" ".join(parts)) for _marker, parts in run]
                blocks.append({"t": "ul", "items": items, "start": 1})
                i = j
                continue
            # A single glyph line is treated as an ordinary paragraph line.

        bm = _BULLET_RE.match(line)
        om = _ORDERED_RE.match(line)
        if bm or om:
            flush_para()
            ordered = bool(om) and not bm
            items: list[str] = []
            start = int(om.group(1)) if ordered and om else 1
            while i < n:
                cur = lines[i]
                cs = cur.strip()
                if not cs:
                    # allow a single blank line when the list continues with
                    # the same list type
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n:
                        nxt = lines[j]
                        same = (
                            (_ORDERED_RE.match(nxt) if ordered else _BULLET_RE.match(nxt))
                            and not (_BULLET_RE.match(nxt) if ordered else _ORDERED_RE.match(nxt))
                        )
                        if same and not _is_media_line(nxt.strip()):
                            i = j
                            continue
                    break
                m2 = _ORDERED_RE.match(cur) if ordered else _BULLET_RE.match(cur)
                if not m2 or _is_media_line(cs):
                    break
                items.append(inline(m2.group(2) if ordered else m2.group(1)))
                i += 1
            if items:
                blocks.append({"t": "ol" if ordered else "ul", "items": items, "start": start})
            continue

        para.append(line)
        i += 1

    flush_para()
    return blocks


# ---------------------------------------------------------------------------
# Entry + section parsing
# ---------------------------------------------------------------------------
_H3_RE = re.compile(r"^###\s+(.*\S)\s*$")
_H4_RE = re.compile(r"^####\s+(.*\S)\s*$")
_NUM_TITLE_RE = re.compile(r"^(?:No\.\s*)?(\d{1,3})\s*[—–-]\s*(.+)$")


def _drop_trailing_source(lines: list[str]) -> list[str]:
    out = list(lines)
    while out and not out[-1].strip():
        out.pop()
    # Footer notes are metadata for the file, not content of the last entry.
    while out and (
        _SOURCE_RE.match(out[-1].strip())
        or re.match(r"^No projects listed on LinkedIn\.?$", out[-1].strip(), re.I)
    ):
        out.pop()
        while out and not out[-1].strip():
            out.pop()
    return out


def parse_entry(heading: str, body_lines: list[str]) -> dict:
    num = ""
    title = heading.strip()
    m = _NUM_TITLE_RE.match(title)
    if m:
        num, title = m.group(1), m.group(2).strip()

    body_lines = _drop_trailing_source(body_lines)
    meta, idx = split_meta(body_lines)
    rest = body_lines[idx:]

    # Separate top-level blocks and #### sub-roles.
    subroles: list[dict] = []
    current_lines: list[str] = []
    current_sub: dict | None = None

    def finish_sub() -> None:
        nonlocal current_sub, current_lines
        if current_sub is not None:
            sub_body = _drop_trailing_source(current_lines)
            sub_meta, sub_idx = split_meta(sub_body)
            current_sub["meta"] = sub_meta
            current_sub["blocks"] = parse_blocks(sub_body[sub_idx:])
            subroles.append(current_sub)
        current_sub = None
        current_lines = []

    top_lines = rest
    for idx_line, line in enumerate(rest):
        hm = _H4_RE.match(line.strip())
        if hm:
            if current_sub is None:
                top_lines = rest[:idx_line]
            finish_sub()
            current_sub = {"title": hm.group(1).strip()}
            current_lines = []
        elif current_sub is not None:
            current_lines.append(line)
    if current_sub is not None:
        finish_sub()

    blocks = parse_blocks(top_lines)
    return {
        "num": num,
        "title": title,
        "meta": meta,
        "blocks": blocks,
        "subroles": subroles,
    }


# LinkedIn sometimes stores an employer's full street address as the job
# location. Those are reduced to city / region level so no building or street
# address is published, and a stray maps URL is dropped entirely.
_LOCATION_FIXES = {
    "117 Hewitt Ave Buffalo, NY 14215, USA": "Buffalo, New York, United States",
    "28J/Segun Bagicha, Dhaka-1000": "Dhaka, Bangladesh",
    "306-7-301 NISHIZUKA HIGASHI KU, HAMAMATSU, SHIZUOKA, JAPAN": "Hamamatsu, Shizuoka, Japan",
    "32-Dhanmondi, Dhaka": "Dhanmondi, Dhaka, Bangladesh",
    "43, Shilpacharya Zainul Abedin Sarak (old 16 Shantinagar), 1217": "Dhaka, Bangladesh",
    "5530 Wisconsin Ave., Ste. 1125, Chevy Chase": "Chevy Chase, Maryland, United States",
    "99. Forest Ave Paramus, NJ 07652 USA": "Paramus, New Jersey, United States",
    "Bahela Tower, 72, Gulshan Avenue Gulshan-1, Dhaka-1212, Bangladesh": "Gulshan, Dhaka, Bangladesh",
    "Banani Dhaka, Bangladesh": "Banani, Dhaka, Bangladesh",
    "Begum Rokeya Sarani, Dhaka": "Dhaka, Bangladesh",
    "Chittagong University, Chittagong": "Chattogram, Bangladesh",
    "Dreams Bhawan, South Dhopa Dighi, Sylhet": "Sylhet, Bangladesh",
    "Gartenstr. 49, 70839 Gerlingen": "Gerlingen, Germany",
    "Georgia, Tbilisi, Krtsanisi District Nino and Ilia Nakashidze Street, N1 Building N3, Apartment N3": "Tbilisi, Georgia",
    "Gulsan 1, Dhaka": "Gulshan, Dhaka, Bangladesh",
    "Hazi Villa, Road-06, Washpur Garden City, Varkuta, Savar, Dhaka": "Savar, Dhaka, Bangladesh",
    "KawranBazar, Dhaka-1206, Bangladesh": "Kawran Bazar, Dhaka, Bangladesh",
    "Memberbari, Gazipur Sadar, Gazipur-1740": "Gazipur, Bangladesh",
    "Mohammadia Housing Ltd, 123 Road No. 7, Dhaka 1207": "Dhaka, Bangladesh",
    "Road 11 1213 Banani Model Town, Dhaka, Bangladesh": "Banani, Dhaka, Bangladesh",
    "Sirampur Bypass, Pir Habib Chattor, Sylhet, Bangladesh": "Sylhet, Bangladesh",
    "Zunftstraße 26, 77694 Kehl, Germany": "Kehl, Germany",
}
_MODE_LABEL = {"remote": "Remote", "on-site": "On-site", "onsite": "On-site", "hybrid": "Hybrid"}


def normalize_location(loc: str) -> str:
    raw = _clean_meta(loc or "")
    if not raw:
        return ""
    base, mode = raw, ""
    m = _LOC_MODE_RE.match(raw)
    if m:
        base = m.group("loc")
        mode = _MODE_LABEL.get(m.group("mode").lower(), m.group("mode"))
    elif raw.lower() in _MODES:
        base, mode = "", _MODE_LABEL.get(raw.lower(), raw)
    base = re.sub(r"\s+", " ", base).strip()
    base = re.sub(r"\s*,\s*", ", ", base).strip(", ")
    base = base.rstrip(".").strip()
    if _URL_RE.match(base):
        base = ""
    base = _LOCATION_FIXES.get(base, base)
    parts: list[str] = []
    for part in base.split(","):
        part = part.strip()
        if part and (not parts or parts[-1].lower() != part.lower()):
            parts.append(part)
    base = ", ".join(parts)
    base = _LOCATION_FIXES.get(base, base)
    if not base:
        return mode
    if not mode or base.lower() == mode.lower():
        return base
    return f"{base} · {mode}"


def parse_work(text: str) -> dict:
    """Parse a work file into {'jobs': [...], 'projects': [...]} plus flags."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")

    # Locate H2 sections (## Job history / ## Project history).
    sections: dict[str, list[str]] = {}
    order: list[str] = []
    cur_key: str | None = None
    cur_lines: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if cur_key is not None:
                sections[cur_key] = cur_lines
            key = line[3:].strip().lower()
            cur_key = key
            cur_lines = []
            order.append(key)
        elif cur_key is not None:
            cur_lines.append(line)
    if cur_key is not None:
        sections[cur_key] = cur_lines

    def parse_section(key: str) -> list[dict]:
        sec = sections.get(key)
        if not sec:
            return []
        # Only text after the first ### belongs to entries.
        entries: list[dict] = []
        heading: str | None = None
        buf: list[str] = []
        for line in sec:
            hm = _H3_RE.match(line.strip())
            if hm:
                if heading is not None:
                    entries.append(parse_entry(heading, buf))
                heading = hm.group(1)
                buf = []
            elif heading is not None:
                buf.append(line)
        if heading is not None:
            entries.append(parse_entry(heading, buf))
        # Drop entries whose body was only the "No projects listed" note.
        clean: list[dict] = []
        for e in entries:
            if not e["blocks"] and not e["subroles"] and not any(e["meta"].values()):
                continue
            clean.append(e)
        return clean

    jobs = parse_section("job history")
    projects = parse_section("project history")
    for entry in jobs + projects:
        entry["meta"]["location"] = normalize_location(entry["meta"].get("location", ""))
        for sub in entry["subroles"]:
            sub["meta"]["location"] = normalize_location(sub["meta"].get("location", ""))
    return {
        "has_section": "job history" in sections,
        "jobs": jobs,
        "projects": projects,
    }


# ---------------------------------------------------------------------------
# HTML rendering
# ---------------------------------------------------------------------------
def _block_text_len(b: dict) -> int:
    if b["t"] in ("ul", "ol"):
        return sum(len(re.sub(r"<[^>]+>", "", it)) for it in b["items"]) + 2 * len(b["items"])
    return len(re.sub(r"<[^>]+>", "", b.get("html", "")))


def _block_html(b: dict) -> str:
    t = b["t"]
    if t == "p":
        classes = []
        if b["html"].startswith('<a class="inline-link"') and b["html"].count("<a ") == 1 and "</a>" in b["html"]:
            # URL-first paragraphs read better as a quiet link line
            stripped = re.sub(r"<[^>]+>", "", b["html"]).strip()
            if stripped == b["html"].split(">", 2)[2].split("</a>")[0]:
                classes.append("link-line")
        cls = f' class="{" ".join(classes)}"' if classes else ""
        return f"<p{cls}>{b['html']}</p>"
    if t == "label":
        return f'<p class="block-label"><strong>{b["html"]}</strong></p>'
    if t == "h":
        return f'<h4 class="block-heading">{b["html"]}</h4>'
    if t == "skills":
        return (
            '<p class="skill-note"><span class="skill-note-k">Skills</span> '
            f'<span>{b["html"]}</span></p>'
        )
    if t == "assoc":
        return f'<p class="assoc-note">Associated with <strong>{b["html"]}</strong></p>'
    if t == "ul":
        lis = "".join(f"<li>{it}</li>" for it in b["items"])
        return f'<ul class="bullets">{lis}</ul>'
    if t == "ol":
        start = f' start="{b["start"]}"' if b.get("start", 1) != 1 else ""
        lis = "".join(f"<li>{it}</li>" for it in b["items"])
        return f'<ol class="numbered"{start}>{lis}</ol>'
    return ""


def blocks_html(blocks: list[dict]) -> str:
    return "".join(_block_html(b) for b in blocks)


def split_lead(blocks: list[dict]) -> tuple[list[dict], list[dict]]:
    """Keep the first block (or a short opening pair) visible; collapse the rest."""
    if not blocks:
        return [], []
    lead = blocks[:1]
    if (
        len(blocks) > 1
        and lead[0]["t"] == "p"
        and _block_text_len(lead[0]) < 95
        and blocks[1]["t"] == "p"
    ):
        lead = blocks[:2]
    rest = blocks[len(lead):]
    if not rest:
        return blocks, []
    if len(rest) == 1 and _block_text_len(rest[0]) < 130:
        return blocks, []
    return lead, rest


def _icon_svg(name: str, cls: str = "ico") -> str:
    """Tiny local icon set (kept in sync with templates.icon)."""
    paths = {
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "pin": '<path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
        "chev": '<path d="m6 9 6 6 6-6"/>',
    }
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true" focusable="false">{paths.get(name, "")}</svg>'
    )


def meta_row(meta: dict, include_org: bool = True) -> str:
    """Render the date / type / location row for an entry or sub-role."""
    date = html.escape(meta.get("date", ""))
    typ = html.escape(meta.get("type", ""))
    loc = html.escape(meta.get("location", ""))
    bits: list[str] = []
    if date:
        bits.append(f'<span class="meta-date">{_icon_svg("clock", "ico ico-xs")}{date}</span>')
    if typ:
        bits.append(f'<span class="meta-type">{typ}</span>')
    if loc:
        bits.append(f'<span class="meta-loc">{_icon_svg("pin", "ico ico-xs")}{loc}</span>')
    if not bits:
        return ""
    return f'<p class="entry-meta">{"".join(bits)}</p>'


def _more(inner: str, label: str = "Show full details") -> str:
    return (
        '<details class="more">'
        f'<summary><span>{label}</span>{_icon_svg("chev", "ico ico-xs more-chev")}</summary>'
        f'<div class="more-body">{inner}</div>'
        "</details>"
    )


def _subrole_html(sub: dict, collapse_rest: bool) -> str:
    lead, rest = split_lead(sub["blocks"]) if collapse_rest else (sub["blocks"], [])
    body = blocks_html(lead)
    if rest:
        body += _more(blocks_html(rest), "Show more detail")
    mrow = meta_row(sub.get("meta", {}))
    return (
        '<section class="subrole">'
        f'<h4>{inline(sub["title"])}</h4>'
        f"{mrow}"
        f"{body}"
        "</section>"
    )


def render_entry(entry: dict, kind: str = "job") -> str:
    meta = entry["meta"]
    blocks = entry["blocks"]
    subroles = entry["subroles"]

    num = html.escape(entry["num"]) if entry["num"] else ""
    num_html = f'<span class="entry-num" aria-hidden="true">{num}</span>' if num else ""
    title_html = f'<h3 class="entry-title">{inline(entry["title"])}</h3>'
    org = html.escape(meta.get("org", ""))
    org_html = f'<p class="entry-org">{org}</p>' if org else ""
    mrow = meta_row(meta)

    # Build content: either plain blocks or a sequence of blocks + sub-roles.
    segments: list[tuple[str, str, int]] = []  # (html, text, length)
    if blocks:
        lead, rest = split_lead(blocks)
        html_lead = blocks_html(lead)
        if rest:
            html_lead += _more(blocks_html(rest), "Show full details")
        segments.append(("blocks", html_lead, sum(_block_text_len(b) for b in blocks)))
    for i, sub in enumerate(subroles):
        first = (not blocks) and i == 0
        html_sub = _subrole_html(sub, collapse_rest=True)  # collapse inside first visible
        if not first:
            # when this sub-role ends up collapsed inside an outer <details>, we
            # don't want a nested details element; rebuild without the inner one.
            html_sub = _subrole_html(sub, collapse_rest=False)
        text_len = sum(_block_text_len(b) for b in sub["blocks"])
        segments.append(("subrole", html_sub, text_len))

    body_html = ""
    if segments:
        visible = segments[0][1]
        remainder = segments[1:]
        rest_html = "".join(seg[1] for seg in remainder)
        # Short trailing sub-roles don't need a disclosure.
        if remainder and sum(seg[2] for seg in remainder) < 150 and len(remainder) == 1:
            body_html = visible + rest_html
        elif remainder:
            body_html = visible + _more(rest_html, "Show full role details")
        else:
            body_html = visible

    cls = "entry entry--project" if kind == "project" else "entry"
    return (
        f'<article class="{cls}">'
        '<header class="entry-head">'
        f"{num_html}"
        "<div class=\"entry-headmain\">"
        f"{title_html}{org_html}{mrow}"
        "</div>"
        "</header>"
        f'<div class="entry-body">{body_html}</div>'
        "</article>"
    )
