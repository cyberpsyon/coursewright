#!/usr/bin/env python3
"""course-architect: normalize a Common Cartridge / Canvas export (.imscc or .zip) into the
course-architect/course-1 JSON schema.

Works best with Canvas exports (uses course_settings/module_meta.xml, assignment_settings.xml,
rubrics.xml, assignment_groups.xml). Falls back to plain IMS CC organizations for Blackboard,
D2L/Brightspace, Moodle, and other cartridges.

Usage:
  python3 -I imscc_extract.py course-export.imscc --out course.json

Read-only. The archive is untrusted data: it's opened with zipfile, never executed, and paths
are not extracted to disk.
"""
import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
        for k in list(el.attrib):
            if "}" in k:
                el.attrib[k.split("}", 1)[1]] = el.attrib.pop(k)
    return root


def read_xml(z, name):
    try:
        return strip_ns(ET.fromstring(z.read(name)))
    except (KeyError, ET.ParseError):
        return None


def read_text(z, name):
    try:
        return z.read(name).decode("utf-8", "replace")
    except KeyError:
        return ""


def body_of(html):
    m = re.search(r"<body[^>]*>(.*)</body>", html, re.S | re.I)
    return m.group(1) if m else html


def meta(html, name):
    m = re.search(r'<meta\s+name="%s"\s+content="([^"]*)"' % re.escape(name), html, re.I)
    return m.group(1) if m else None


def t(el, tag, default=None):
    x = el.find(tag) if el is not None else None
    return x.text.strip() if x is not None and x.text else default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archive")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    z = zipfile.ZipFile(a.archive)
    names = set(z.namelist())
    man = read_xml(z, "imsmanifest.xml")
    if man is None:
        sys.exit("imsmanifest.xml not found: not a Common Cartridge export")

    resources = {}
    for r in man.iter("resource"):
        files = [f.get("href") for f in r.findall("file") if f.get("href")]
        resources[r.get("identifier")] = {"type": r.get("type", ""), "href": r.get("href") or (files[0] if files else None), "files": files}

    course = {"name": None, "code": None, "term": None, "default_view": None, "apply_group_weights": False, "front_page": None}
    cs = read_xml(z, "course_settings/course_settings.xml")
    if cs is not None:
        course.update(name=t(cs, "title"), code=t(cs, "course_code"), default_view=t(cs, "default_view"),
                      apply_group_weights=(t(cs, "group_weighting_scheme") == "percent"))
    if not course["name"]:
        course["name"] = t(man.find(".//metadata//lom//general//title"), "string") or "Imported course"

    # rubrics
    rubrics = {}
    rx = read_xml(z, "course_settings/rubrics.xml")
    if rx is not None:
        for rb in rx.findall("rubric"):
            crit = []
            for c in rb.iter("criterion"):
                ratings = [{"description": t(r, "description", ""), "points": float(t(r, "points", "0") or 0), "long": t(r, "long_description", "")} for r in c.iter("rating")]
                crit.append({"description": t(c, "description", ""), "points": float(t(c, "points", "0") or 0), "long": t(c, "long_description", ""), "ratings": ratings})
            rubrics[rb.get("identifier")] = {"title": t(rb, "title"), "criteria": crit}

    groups = []
    gx = read_xml(z, "course_settings/assignment_groups.xml")
    if gx is not None:
        for g in gx.findall("assignmentGroup"):
            groups.append({"id": g.get("identifier"), "name": t(g, "title"), "weight": float(t(g, "group_weight", "0") or 0)})

    items, by_res = [], {}

    def add_item(key, typ, ident, title, html, **extra):
        it = {"key": key, "type": typ, "id": ident, "title": title or ident, "html": html or "", "published": True}
        it.update(extra)
        items.append(it)
        return it

    # pages (wiki_content)
    for name in sorted(n for n in names if n.startswith("wiki_content/") and n.endswith(".html")):
        html = read_text(z, name)
        ident = meta(html, "identifier") or name
        title = (re.search(r"<title>(.*?)</title>", html, re.S | re.I) or [None, name])[1]
        state = meta(html, "workflow_state") or "active"
        it = add_item("page:" + name.split("/")[-1][:-5], "page", name, title.strip(), body_of(html), published=(state != "unpublished"),
                      front_page=(meta(html, "front_page") == "true"))
        by_res[ident] = it
        if it["front_page"]:
            course["front_page"] = it["key"]

    # syllabus (its own file in a Canvas export)
    if "course_settings/syllabus.html" in names:
        add_item("syllabus", "syllabus", "syllabus", "Syllabus", body_of(read_text(z, "course_settings/syllabus.html")))

    # canvas assignments
    for name in sorted(n for n in names if n.endswith("assignment_settings.xml")):
        ax = read_xml(z, name)
        folder = name.rsplit("/", 1)[0]
        ident = ax.get("identifier") if ax is not None else folder
        htmls = [n for n in names if n.startswith(folder + "/") and n.endswith(".html")]
        html = body_of(read_text(z, htmls[0])) if htmls else ""
        rub = rubrics.get(t(ax, "rubric_identifierref") or "", {})
        it = add_item("assignment:" + ident, "assignment", ident, t(ax, "title"), html,
                      published=(t(ax, "workflow_state", "published") != "unpublished"),
                      points=float(t(ax, "points_possible", "0") or 0), due_at=t(ax, "due_at"),
                      submission_types=(t(ax, "submission_types", "") or "").split(","),
                      group_id=t(ax, "assignment_group_identifierref"), rubric=rub.get("criteria", []), rubric_title=rub.get("title"),
                      quiz_type="classic" if t(ax, "quiz_identifierref") else None)
        by_res[ident] = it
        if folder in resources:
            by_res[folder] = it

    # resources not yet covered: discussions, quizzes, generic webcontent, weblinks
    for rid, r in resources.items():
        if rid in by_res:
            continue
        typ, href = r["type"], r["href"]
        if "imsdt" in typ and href:
            dx = read_xml(z, href)
            it = add_item("discussion:" + rid, "discussion", rid, t(dx, "title"), t(dx, "text", ""))
            by_res[rid] = it
        elif "assessment" in typ or "qti" in typ:
            qxml = read_text(z, href) if href else ""
            title = (re.search(r'title="([^"]+)"', qxml) or [None, rid])[1]
            meta_x = None
            for f in r["files"]:
                if f.endswith("assessment_meta.xml"):
                    meta_x = read_xml(z, f)
            it = add_item("quiz:" + rid, "quiz", rid, t(meta_x, "title", title), t(meta_x, "description", ""),
                          points=float(t(meta_x, "points_possible", "0") or 0), time_limit=(int(t(meta_x, "time_limit")) if t(meta_x, "time_limit", "").isdigit() else None),
                          allowed_attempts=t(meta_x, "allowed_attempts"), question_count=len(re.findall(r"<item ", qxml)))
            by_res[rid] = it
        elif "weblink" in typ and href:
            wx = read_xml(z, href)
            url = wx.find("url").get("href") if wx is not None and wx.find("url") is not None else ""
            by_res[rid] = {"key": "url:" + re.split(r"[?#]", url)[0], "type": "url", "title": t(wx, "title", url)}
        elif typ == "webcontent" and href and href.lower().endswith((".html", ".htm")) and not href.startswith("wiki_content/"):
            html = read_text(z, href)
            title = (re.search(r"<title>(.*?)</title>", html, re.S | re.I) or [None, href])[1]
            by_res[rid] = add_item("page:" + rid, "page", rid, title.strip(), body_of(html))
        elif typ == "webcontent" and href:
            by_res[rid] = {"key": "file:" + href, "type": "file", "title": href.split("/")[-1]}

    # modules
    modules = []
    mm = read_xml(z, "course_settings/module_meta.xml")
    type_map = {"WikiPage": "Page", "Assignment": "Assignment", "DiscussionTopic": "Discussion", "Quizzes::Quiz": "Quiz",
                "Attachment": "File", "ExternalUrl": "ExternalUrl", "ContextExternalTool": "ExternalTool", "ContextModuleSubHeader": "SubHeader"}
    if mm is not None:
        for pos, m in enumerate(mm.findall("module"), 1):
            mitems = []
            for it in m.iter("item"):
                ref = it.find("identifierref").text if it.find("identifierref") is not None else None
                target = by_res.get(ref)
                mitems.append({"type": type_map.get(t(it, "content_type"), t(it, "content_type")), "title": t(it, "title", ""),
                               "indent": int(t(it, "indent", "0") or 0), "published": t(it, "workflow_state", "active") != "unpublished",
                               "ref": target["key"] if target else (("url:" + t(it, "url", "")) if t(it, "url") else None)})
            modules.append({"id": m.get("identifier"), "name": t(m, "title", f"Module {pos}"), "position": pos,
                            "published": t(m, "workflow_state", "active") != "unpublished", "items": mitems})
    else:
        org = man.find(".//organizations/organization")
        top = org.find("item") if org is not None else None
        groups_el = top.findall("item") if top is not None else []
        for pos, m in enumerate(groups_el, 1):
            mitems = []
            for it in m.iter("item"):
                if it is m:
                    continue
                ref = it.get("identifierref")
                target = by_res.get(ref)
                mitems.append({"type": (target or {}).get("type", "SubHeader" if not ref else "Item").title(), "title": t(it, "title", ""),
                               "indent": 0, "published": True, "ref": target["key"] if target else None})
            modules.append({"id": m.get("identifier"), "name": t(m, "title", f"Module {pos}"), "position": pos, "published": True, "items": mitems})

    in_mod = {i["ref"] for m in modules for i in m["items"] if i.get("ref")}
    for it in items:
        it["in_module"] = it["key"] in in_mod or it["type"] == "syllabus" or bool(it.get("front_page"))
    files = [{"id": n, "name": n.split("/")[-1], "type": ("application/pdf" if n.lower().endswith(".pdf") else "application/msword" if n.lower().endswith((".doc", ".docx")) else "application/vnd.ms-powerpoint" if n.lower().endswith((".ppt", ".pptx")) else ""), "hidden": False}
             for n in names if n.startswith("web_resources/") and not n.endswith("/")]
    out = {"schema": "course-architect/course-1", "source": "imscc", "course": course, "tabs": [], "assignment_groups": groups,
           "files": files, "external_tools": [], "modules": modules, "items": items, "errors": []}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f'{course["name"]}: {len(modules)} modules, {len(items)} items, {len(files)} files -> {a.out}')


if __name__ == "__main__":
    main()
