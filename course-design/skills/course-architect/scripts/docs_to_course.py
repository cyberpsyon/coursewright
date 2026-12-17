#!/usr/bin/env python3
"""course-architect: wrap design documents (syllabus, course map, schedule, exported pages) as a
course-architect/course-1 JSON so the same checks and digest work without LMS access.

Supports .docx (pandoc), .pdf (pdftotext -layout), .html/.htm, .md/.txt.
Each file becomes one item of type "document" in a single "Documents" module.

Usage:
  python3 -I docs_to_course.py syllabus.docx coursemap.docx --title "CIS 101" --out course.json
"""
import argparse
import html
import json
import os
import re
import subprocess


def to_html(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return subprocess.run(["pandoc", path, "-t", "html"], capture_output=True, text=True, check=True).stdout
    if ext == ".pdf":
        txt = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout
        paras = [p.strip() for p in re.split(r"\n\s*\n", txt) if p.strip()]
        return "\n".join("<p>" + html.escape(re.sub(r"\s+", " ", p)) + "</p>" for p in paras)
    if ext in (".html", ".htm"):
        return open(path, encoding="utf-8", errors="replace").read()
    if ext == ".md":
        return subprocess.run(["pandoc", path, "-f", "markdown", "-t", "html"], capture_output=True, text=True, check=True).stdout
    txt = open(path, encoding="utf-8", errors="replace").read()
    return "\n".join("<p>" + html.escape(p) + "</p>" for p in txt.split("\n\n"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--title", default="Course documents")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items, mitems = [], []
    for i, f in enumerate(a.files, 1):
        key = f"document:{i}"
        items.append({"key": key, "type": "document", "id": i, "title": os.path.basename(f), "html": to_html(f), "published": True, "in_module": True})
        mitems.append({"type": "Document", "title": os.path.basename(f), "indent": 0, "published": True, "ref": key})
    out = {"schema": "course-architect/course-1", "source": "documents", "course": {"name": a.title}, "tabs": [], "assignment_groups": [],
           "files": [], "external_tools": [], "modules": [{"id": "docs", "name": "Documents", "position": 1, "published": True, "items": mitems}],
           "items": items, "errors": []}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"{len(items)} documents -> {a.out}")


if __name__ == "__main__":
    main()
