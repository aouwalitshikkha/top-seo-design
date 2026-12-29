#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prepare the directory portraits from the collected source images.

This is a one-off authoring helper, not part of the normal site build. The
generated WebP files and _src/data/portraits.json are committed, so building
and deploying the site only needs the Python standard library.

The source folder is expected to contain the 110 JPGs plus
"00 - Source list.csv" (Serial, Name, File, Source page, Image URL, Note).
Each portrait is centre-cropped around the largest detected face, keeping
some headroom and shoulders, then exported as a 288px full image and a 144px
thumbnail in WebP format.

Usage:
    python _src/prepare_portraits.py --source "E:/path/to/110 SEO Specialists Bangladesh - Images"

Requirements: Pillow, opencv-python and numpy.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent
DATA_DIR = SRC / "data"
DEFAULT_SOURCE = SRC.parent.parent / "110 SEO Specialists Bangladesh - Images"
DEFAULT_OUT = SRC / "assets" / "portraits"
DEFAULT_META = DATA_DIR / "portraits.json"

FULL_SIZE = 288
THUMB_SIZE = 144
WEBP_QUALITY = 78

# The source README flags these three matches as medium confidence. Kept in
# the metadata (not shown on the public profile) for transparency.
MEDIUM_CONFIDENCE_SERIALS = {12, 75, 96}


def load_slugs() -> dict[int, str]:
    slugs: dict[int, str] = {}
    for path in sorted((DATA_DIR / "overview").glob("*-profile.md")):
        m = re.match(r"^(\d+)-(.+)-profile\.md$", path.name)
        if not m:
            raise SystemExit(f"Unexpected overview filename: {path.name}")
        slugs[int(m.group(1))] = m.group(2)
    if len(slugs) != 110:
        raise SystemExit(f"Expected 110 overview slugs, found {len(slugs)}")
    return slugs


def detect_face(im, cv2, np):
    """Return the most likely main face box (x, y, w, h) or None."""
    arr = cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
    w_img, h_img = im.size
    boxes: list[tuple[int, int, int, int]] = []
    cascade_names = (
        "haarcascade_frontalface_default.xml",
        "haarcascade_frontalface_alt.xml",
        "haarcascade_frontalface_alt2.xml",
    )
    for name in cascade_names:
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + name)
        found = cascade.detectMultiScale(
            gray, scaleFactor=1.05, minNeighbors=5, minSize=(28, 28)
        )
        for x, y, w, h in found:
            boxes.append((int(x), int(y), int(w), int(h)))
    if not boxes:
        return None

    # Merge near-duplicate boxes from different cascades, keeping the largest.
    boxes.sort(key=lambda b: -(b[2] * b[3]))
    kept: list[tuple[int, int, int, int]] = []
    for box in boxes:
        x, y, w, h = box
        cx, cy = x + w / 2, y + h / 2
        if any(
            abs(cx - (kx + kw / 2)) < 0.35 * max(w, kw)
            and abs(cy - (ky + kh / 2)) < 0.35 * max(h, kh)
            for kx, ky, kw, kh in kept
        ):
            continue
        kept.append(box)

    def score(box):
        x, y, w, h = box
        cx = (x + w / 2) / w_img
        cy = (y + h / 2) / h_img
        return (w * h) * (1.0 - 0.5 * abs(cx - 0.5)) * (1.0 - 0.15 * abs(cy - 0.42))

    return max(kept, key=score)


def square_crop(size: tuple[int, int], face: tuple[int, int, int, int] | None) -> tuple[int, int, int, int]:
    w_img, h_img = size
    if face is None:
        side = min(w_img, h_img)
        return (0, 0, side, side)
    x, y, w, h = face
    side = min(w_img, h_img, max(max(w, h) * 2.65, 120))
    top = max(0.0, min(y - 0.72 * h, h_img - side))
    left = max(0.0, min(x + w / 2 - side / 2, w_img - side))
    return (
        int(round(left)),
        int(round(top)),
        int(round(left + side)),
        int(round(top + side)),
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare optimized WebP portraits")
    ap.add_argument("--source", default=str(DEFAULT_SOURCE), help="folder with JPGs and 00 - Source list.csv")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output folder for WebP portraits")
    ap.add_argument("--meta", default=str(DEFAULT_META), help="output JSON metadata path")
    args = ap.parse_args()

    try:
        import cv2
        import numpy as np
        from PIL import Image, ImageOps
    except ImportError as exc:  # pragma: no cover - authoring helper only
        raise SystemExit(
            "prepare_portraits.py needs Pillow, opencv-python and numpy "
            f"({exc}). The committed WebP files do not need regeneration for builds."
        )

    source = Path(args.source)
    out_dir = Path(args.out)
    meta_path = Path(args.meta)
    csv_path = source / "00 - Source list.csv"
    if not csv_path.exists():
        raise SystemExit(f"Source list not found: {csv_path}")

    slugs = load_slugs()
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
    if len(rows) != 110:
        raise SystemExit(f"Expected 110 source rows, found {len(rows)}")

    out_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for row in rows:
        no = int(row["Serial"])
        slug = slugs[no]
        src_path = source / row["File"]
        if not src_path.exists():
            raise SystemExit(f"Missing source image: {src_path}")

        with Image.open(src_path) as raw:
            im = ImageOps.exif_transpose(raw).convert("RGB")
            size = im.size
            face = detect_face(im, cv2, np)
            crop = square_crop(size, face)
            cropped = im.crop(crop)
            full = cropped.resize((FULL_SIZE, FULL_SIZE), Image.LANCZOS)
            thumb = cropped.resize((THUMB_SIZE, THUMB_SIZE), Image.LANCZOS)
            full.save(out_dir / f"{slug}.webp", "WEBP", quality=WEBP_QUALITY, method=6)
            thumb.save(out_dir / f"{slug}-sm.webp", "WEBP", quality=WEBP_QUALITY, method=6)

        records.append(
            {
                "no": no,
                "slug": slug,
                "name": row["Name"],
                "source_file": row["File"],
                "source_page": row["Source page"],
                "image_url": row["Image URL"],
                "note": row["Note"],
                "confidence": "medium" if no in MEDIUM_CONFIDENCE_SERIALS else "standard",
                "crop": list(crop),
                "source_size": list(size),
                "image": f"assets/portraits/{slug}.webp",
                "thumb": f"assets/portraits/{slug}-sm.webp",
            }
        )
        print(f"[{no:03d}] {row['Name']} -> {slug}.webp")

    meta_path.parent.mkdir(parents=True, exist_ok=True)
    with open(meta_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(records, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(f"Wrote {len(records)} portraits to {out_dir} and metadata to {meta_path}")


if __name__ == "__main__":
    main()
