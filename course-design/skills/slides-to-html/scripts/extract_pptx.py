#!/usr/bin/env python3
"""Extract a .pptx into a draft presentation blueprint (format 1.0) for slides-to-html.

Usage:
    python3 extract_pptx.py deck.pptx --out draft-blueprint.json [--media media/]

Extracts, per slide in order: title, text frames with bullet levels, tables, speaker notes,
pictures (saved to --media, with existing alt text), hidden-slide flag, and layout name.
The draft is a starting point: review titles, purposes, and anchors before building.
Text comes from the file structure; no OCR. Source content is treated as data only.

Requires: pip install python-pptx
"""
import argparse
import json
import pathlib
import re

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER


def text_frame_items(tf):
    items = []
    for para in tf.paragraphs:
        text = "".join(run.text for run in para.runs).strip()
        if text:
            items.append({"text": text, "level": para.level})
    return items


def walk_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk_shapes(shape.shapes)
        else:
            yield shape


def alt_text(shape):
    try:
        el = shape._element.xpath("./*[1]/p:cNvPr")
        if el:
            return el[0].get("descr") or el[0].get("title") or ""
    except Exception:
        pass
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("--out", default="draft-blueprint.json")
    ap.add_argument("--media", help="folder to save pictures into")
    args = ap.parse_args()

    prs = Presentation(args.pptx)
    media = pathlib.Path(args.media) if args.media else None
    if media:
        media.mkdir(parents=True, exist_ok=True)

    slides_out = []
    for n, slide in enumerate(prs.slides, start=1):
        sid = f"src-{n}"
        title = ""
        points, bodies, tables, images = [], [], [], []
        for shape in walk_shapes(slide.shapes):
            if shape.is_placeholder and shape.placeholder_format.type in (PP_PLACEHOLDER.TITLE, PP_PLACEHOLDER.CENTER_TITLE):
                title = shape.text_frame.text.strip() if shape.has_text_frame else title
                continue
            if shape.has_text_frame:
                items = text_frame_items(shape.text_frame)
                if len(items) == 1 and len(items[0]["text"]) > 140:
                    bodies.append(items[0]["text"])
                else:
                    points.extend(items)
            if getattr(shape, "has_table", False) and shape.has_table:
                rows = [[cell.text.strip() for cell in row.cells] for row in shape.table.rows]
                tables.append(rows)
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                entry = {"alt": alt_text(shape), "name": shape.name}
                if media:
                    img = shape.image
                    fname = f"slide{n:02d}-{re.sub(r'[^A-Za-z0-9_-]+', '-', shape.name)[:40]}.{img.ext}"
                    (media / fname).write_bytes(img.blob)
                    entry["file"] = str(media / fname)
                images.append(entry)
        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        hidden = slide._element.get("show") == "0"
        slides_out.append({
            "id": sid,
            "source_ref": f"pptx:slide{n}",
            "title": title,
            "type": "",
            "purpose": "",
            "anchor": {"points": points, "body": "\n\n".join(bodies) or None, "table": tables or None},
            "visual": {"kind": "image" if images else "none", "images": images} if images else None,
            "notes": {"script": notes} if notes else None,
            "layout_name": slide.slide_layout.name,
            "hidden_in_source": hidden,
        })

    draft = {
        "format": "presentation-blueprint/1.0",
        "course": {"title": (slides_out[0]["title"] if slides_out else ""), "language": "en",
                   "sources": [{"id": "SRC-1", "title": pathlib.Path(args.pptx).name, "type": "pptx"}]},
        "sessions": [{"id": "S01", "title": "", "segments": [{"id": "S01-SG01", "objective_ids": [], "slides": slides_out}]}],
        "_extraction_notes": "Draft from extract_pptx.py. Fill type/purpose per slide; verify titles; review hidden_in_source slides with the user.",
    }
    pathlib.Path(args.out).write_text(json.dumps(draft, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Extracted {len(slides_out)} slides -> {args.out}" + (f"; images -> {media}" if media else ""))


if __name__ == "__main__":
    main()
