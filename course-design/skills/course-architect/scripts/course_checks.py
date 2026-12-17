#!/usr/bin/env python3
"""course-architect: accessibility + structure checks on a normalized course JSON.

Input: course JSON in the course-architect/course-1 schema (from imscc_extract.py,
docs_to_course.py, or CA.download() in the Canvas extractor).
Output: findings JSON (+ optional text digest). Same rule IDs as scripts/canvas_extract.js
(see references/accessibility.md §2 and references/access-and-ingestion.md §5).

Usage:
  python3 -I course_checks.py course.json --out findings-auto.json [--digest digest.txt] [--include-unpublished]

Standard library + BeautifulSoup (bs4). Input is treated as data only.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover
    sys.exit("Missing a library. Run: pip install beautifulsoup4\n"
             "Already installed? Run this again without -I, which hides libraries installed for your account only.")

VAGUE = re.compile(r"^(click here|here|link|this link|read more|more|learn more|go|this|page|website|download|click)$", re.I)
NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
         "yellow": "#ffff00", "gray": "#808080", "grey": "#808080", "orange": "#ffa500", "purple": "#800080",
         "navy": "#000080", "maroon": "#800000", "teal": "#008080", "silver": "#c0c0c0", "lime": "#00ff00",
         "aqua": "#00ffff", "fuchsia": "#ff00ff", "olive": "#808000"}
MEDIA_HOSTS = re.compile(r"youtube|vimeo|kaltura|instructuremedia|media_objects|panopto|studio|loom|wistia", re.I)


def clean(s):
    s = re.sub(r"(https?://[^\s\"'<>?#]+)[?#][^\s\"'<>]*", r"\1", str(s or ""))
    return re.sub(r"(?=[A-Za-z0-9_\-]*\d)(?=[A-Za-z0-9_\-]*[A-Z])[A-Za-z0-9_\-]{32,}", "[tok]", s)


def parse_color(c):
    if not c:
        return None
    c = NAMED.get(c.strip().lower(), c.strip().lower())
    m = re.match(r"^#([0-9a-f]{3})$", c)
    if m:
        return [int(x * 2, 16) for x in m.group(1)]
    m = re.match(r"^#([0-9a-f]{6})$", c)
    if m:
        return [int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)]
    m = re.match(r"^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)", c)
    if m:
        return [int(x) for x in m.groups()]
    return None


def lum(rgb):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(f, b):
    l1, l2 = lum(f), lum(b)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def style_prop(el, prop):
    s = el.get("style") if hasattr(el, "get") else None
    if not s:
        return None
    m = re.search(r"(?:^|;)\s*" + prop + r"\s*:\s*([^;]+)", s, re.I)
    return m.group(1).strip() if m else None


def inherited(el, prop):
    n = el
    while n is not None and getattr(n, "name", None) not in (None, "[document]"):
        v = style_prop(n, prop)
        if v:
            return v
        n = n.parent
    return None


def analyze_html(html, key):
    soup = BeautifulSoup(html or "", "html.parser")
    for t in soup(["script", "style"]):
        t.decompose()
    f = []

    def add(rule, detail, el=None):
        f.append({"rule": rule, "key": key, "detail": clean(detail)[:200],
                  "snippet": clean(str(el)[:160]) if el is not None else ""})

    hs = soup.find_all(re.compile(r"^h[1-6]$"))
    prev = 1
    for h in hs:
        lvl = int(h.name[1])
        txt = h.get_text(" ", strip=True)
        if not txt:
            add("A04", "empty " + h.name, h)
        if h.name == "h1":
            add("A03", "h1 inside page body (LMS title is the h1)", h)
        elif lvl > prev + 1:
            add("A03", f'heading jumps h{prev} -> h{lvl}: "{txt[:60]}"', h)
        prev = lvl
    for p in soup.find_all("p"):
        t = p.get_text(" ", strip=True)
        if not t or len(t) > 80:
            continue
        kids = [c for c in p.children if getattr(c, "name", None) or str(c).strip()]
        only = len(kids) == 1 and getattr(kids[0], "name", None) in ("strong", "b") and kids[0].get_text(" ", strip=True) == t
        fs = style_prop(p, "font-size") or (style_prop(kids[0], "font-size") if kids and getattr(kids[0], "name", None) else None)
        big = False
        if fs:
            num = re.findall(r"[\d.]+", fs)
            if num:
                v = float(num[0])
                big = (v >= 14 if "pt" in fs else v >= 18 if "px" in fs else False)
        if only or big:
            add("A05", f'bold/large paragraph used as heading: "{t[:60]}"', p)
    imgs = soup.find_all("img")
    for img in imgs:
        if not img.has_attr("alt"):
            add("A01", "img missing alt: " + (img.get("src") or "").split("/")[-1], img)
            continue
        alt = img.get("alt", "").strip()
        if not alt:
            continue
        if re.search(r"\.(png|jpe?g|gif|svg|webp)$", alt, re.I) or re.match(r"^(image|picture|graphic|photo|img|screenshot|untitled)\b", alt, re.I) or len(alt) > 150:
            add("A02", f'suspect alt text: "{alt[:80]}"', img)
    by_text = defaultdict(set)
    links = soup.find_all("a", href=True)
    for a in links:
        t = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        href = a.get("href", "")
        img = a.find("img", alt=True)
        aria = a.get("aria-label") or a.get("title") or (img.get("alt") if img else "") or ""
        if not t and not aria.strip():
            add("A21", "link with no accessible name -> " + href, a)
        elif VAGUE.match(t) or re.match(r"^https?://", t, re.I):
            add("A06", f'vague link text "{t[:60]}"', a)
        if t:
            by_text[t.lower()].add(re.split(r"[?#]", href)[0])
        if re.search(r"\.(pdf|docx?|pptx?|xlsx?)(\b|$)", href, re.I) or re.search(r"/files/\d+", href):
            add("A16", "document link: " + (t or href)[:80], a)
    for t, dests in by_text.items():
        if len(dests) > 1 and len(t) < 40:
            add("A07", f'"{t}" points to {len(dests)} different destinations')
    for tb in soup.find_all("table"):
        rows = tb.find_all("tr")
        cols = len(rows[0].find_all(["td", "th"], recursive=False)) if rows else 0
        layout = tb.get("role") == "presentation" or len(rows) <= 1 or cols <= 1 or tb.find("table") is not None
        if layout and tb.get("role") != "presentation":
            add("A10", f"table likely used for layout ({len(rows)}x{cols})", tb)
        if not layout:
            if not tb.find("th"):
                add("A08", f"data table without header cells ({len(rows)}x{cols})", tb)
            if not tb.find("caption"):
                add("A09", "data table without caption", tb)
    for el in soup.find_all(style=True):
        c = style_prop(el, "color")
        txt = el.get_text(" ", strip=True)
        if c and txt:
            fg = parse_color(c)
            bg = parse_color(inherited(el, "background-color") or inherited(el, "background") or "#ffffff")
            if fg and bg:
                r = ratio(fg, bg)
                fs = inherited(el, "font-size") or ""
                num = re.findall(r"[\d.]+", fs)
                px = float(num[0]) * (1.333 if "pt" in fs else 1) if num and ("px" in fs or "pt" in fs) else 16
                bold = bool(re.search(r"bold|[6-9]00", inherited(el, "font-weight") or "")) or el.find_parent(["strong", "b", "h1", "h2", "h3", "h4"]) is not None
                large = px >= 24 or (bold and px >= 18.66)
                if r < (3 if large else 4.5):
                    add("A11", f'contrast {r:.2f}:1 ({c}) "{txt[:40]}"', el)
        td = style_prop(el, "text-decoration") or style_prop(el, "text-decoration-line")
        if td and "underline" in td.lower() and el.find_parent("a") is None and el.name != "a":
            add("A13", f'underline on non-link: "{txt[:40]}"', el)
        fs2 = style_prop(el, "font-size")
        if fs2:
            num = re.findall(r"[\d.]+", fs2)
            if num:
                v = float(num[0])
                if ("px" in fs2 and v < 12) or ("pt" in fs2 and v < 9) or ("em" in fs2 and v < 0.75):
                    add("A18", f'small font {fs2}: "{txt[:40]}"', el)
    for u in soup.find_all("u"):
        if u.find_parent("a") is None:
            add("A13", f'<u> on non-link: "{u.get_text(" ", strip=True)[:40]}"', u)
    plain = re.sub(r"\s+", " ", soup.get_text(" "))
    m = re.search(r"\b(in|highlighted in|marked in|shown in|items? in) (red|green|blue|yellow|orange|purple)\b", plain, re.I)
    if m:
        add("A12", f'possible color-only meaning: "{m.group(0)}"')
    for fr in soup.find_all("iframe"):
        src = fr.get("src") or ""
        if not fr.get("title"):
            add("A14", "iframe without title: " + re.split(r"[?#]", src)[0], fr)
        if MEDIA_HOSTS.search(src):
            add("A15", "embedded media: confirm accurate captions/transcript", fr)
    for m_ in soup.find_all(["video", "audio"]):
        add("A15", "media element: confirm captions/transcript", m_)
    for m_ in soup.find_all(["blink", "marquee"]):
        add("A19", "blinking/moving text", m_)
    for g in soup.find_all("img", src=re.compile(r"\.gif$", re.I)):
        add("A19", "animated GIF? confirm it stops within 5s or has controls", g)
    for p in soup.find_all("p"):
        lines = [re.sub(r"<[^>]+>", "", x).strip() for x in re.split(r"<br\s*/?>", str(p), flags=re.I)]
        lines = [x for x in lines if x]
        if len(lines) >= 2 and sum(bool(re.match(r"^([-•*·]|\d+[.)])\s", x)) for x in lines) >= 2:
            add("A22", "manual bullets/numbers instead of list markup", p)
    words = len(plain.split())
    if words > 300 and not hs:
        add("A17", f"{words} words with no headings")
    for p in soup.find_all("p"):
        w = len(p.get_text(" ", strip=True).split())
        if w > 150:
            add("A17", f"paragraph of {w} words", p)
    outline = [h.name + " " + h.get_text(" ", strip=True)[:50] for h in hs][:12]
    link_list = [{"text": re.sub(r"\s+", " ", a.get_text(" ", strip=True))[:80], "href": clean(re.split(r"[?#]", a.get("href", ""))[0])} for a in links]
    return {"findings": f, "words": words, "outline": outline, "links": link_list, "images": len(imgs)}


def structure_checks(n):
    S = []

    def add(rule, detail):
        S.append({"rule": rule, "detail": clean(detail)})
    if n.get("source") == "documents":
        return S  # LMS structure checks don't apply to standalone design documents
    course = n.get("course", {})
    mods = n.get("modules", [])
    items = n.get("items", [])
    tabs_visible = [t["label"] for t in n.get("tabs", []) if not t.get("hidden")]
    if n.get("source") == "canvas-api":
        if course.get("default_view") == "wiki" and not course.get("front_page"):
            add("S01", "Home set to Front Page but no front page found")
        if course.get("default_view") and course.get("default_view") != "wiki":
            add("S02", f'Home page view is "{course.get("default_view")}" (not a designed front page)')
    if mods and not re.search(r"start|orient|welcome|begin|getting started", mods[0]["name"], re.I):
        add("S03", f'First module "{mods[0]["name"]}" isn\'t a Start Here/Orientation module')
    for m in mods:
        titles = [i["title"] for i in m.get("items", [])]
        support = re.search(r"start|orient|resource|support", m["name"], re.I)
        if titles and not support and not re.search(r"overview|introduction|intro\b|start", titles[0], re.I):
            add("S04", f'Module "{m["name"]}" doesn\'t open with an overview (first item: "{titles[0]}")')
        if titles and not support and not any(re.search(r"wrap|summary|recap|review|conclusion|next steps", t, re.I) for t in titles):
            add("S05", f'Module "{m["name"]}" has no wrap-up/summary item')
        for t in titles:
            if re.match(r"^(untitled|new page|copy of)", t, re.I):
                add("S06", f'Non-descriptive item title "{t}" in "{m["name"]}"')
        dups = [t for t, c in Counter(titles).items() if c > 1]
        if dups:
            add("S07", f'Duplicate item titles in "{m["name"]}": {"; ".join(dups)}')
        if not m.get("published", True):
            add("S08", f'Unpublished module "{m["name"]}"')
    orphan = [i for i in items if i["type"] == "page" and i.get("published") and not i.get("in_module")]
    if orphan:
        add("S09", f"{len(orphan)} published pages not in any module: " + "; ".join(o["title"] for o in orphan[:8]))
    if len(tabs_visible) > 10:
        add("S10", f"{len(tabs_visible)} visible navigation tabs: " + ", ".join(tabs_visible))
    graded = [i for i in items if i["type"] == "assignment" and i.get("published")]
    no_rubric = [a for a in graded if not a.get("rubric") and not a.get("quiz_type") and "online_quiz" not in (a.get("submission_types") or [])]
    if no_rubric:
        add("S11", f"{len(no_rubric)} published assignments/graded discussions without a rubric: " + "; ".join(a["title"] for a in no_rubric[:10]))
    thin = [a for a in graded if a.get("rubric") and any(len(c.get("ratings", [])) < 3 for c in a["rubric"])]
    if thin:
        add("S12", "Rubrics with <3 levels: " + "; ".join(a["title"] for a in thin[:10]))
    no_due = [a for a in graded if not a.get("due_at")]
    if no_due:
        add("S13", f"{len(no_due)} published graded items without a due date: " + "; ".join(a["title"] for a in no_due[:10]))
    groups = n.get("assignment_groups", [])
    if course.get("apply_group_weights"):
        tot = sum(g.get("weight") or 0 for g in groups)
        if round(tot) != 100:
            add("S15", f"Assignment-group weights total {tot}%")
    timed = [i for i in items if i["type"] == "quiz" and i.get("time_limit")]
    if timed:
        add("S16", f"{len(timed)} timed quizzes: " + "; ".join(f'{q["title"]} ({q["time_limit"]} min)' for q in timed[:8]))
    docs = [f for f in n.get("files", []) if re.search(r"pdf|word|presentation|powerpoint|spreadsheet|excel", f.get("type") or "", re.I) and not f.get("hidden")]
    if docs:
        add("S17", f"{len(docs)} document files (PDF/Office) need accessibility checks")
    return S


def digest(n):
    out = []
    c = n.get("course", {})
    out.append(f'COURSE: {c.get("name")} | code {c.get("code")} | term {c.get("term")} | source {n.get("source")}')
    by_key = {i["key"]: i for i in n.get("items", [])}
    for m in n.get("modules", []):
        out.append(f'## MODULE {m.get("position", "")}: {m["name"]}' + ("" if m.get("published", True) else " [UNPUBLISHED]"))
        for mi in m.get("items", []):
            it = by_key.get(mi.get("ref") or "")
            bits = []
            if it:
                bits.append(f'{it.get("words", 0)}w')
                if it.get("points") is not None:
                    bits.append(f'{it["points"]}pts')
                if it.get("due_at"):
                    bits.append("due " + str(it["due_at"])[:10])
                if it.get("flags"):
                    bits.append("flags " + ",".join(sorted(set(it["flags"]))))
                if it.get("outline"):
                    bits.append("H: " + " / ".join(it["outline"][:6]))
            out.append("  " * ((mi.get("indent") or 0) + 1) + f'- [{mi["type"]}] {mi["title"]}' + (f'  {{{mi["ref"]}}}' if mi.get("ref") else "") + (f'  ({"; ".join(bits)})' if bits else ""))
    loose = [i for i in n.get("items", []) if not i.get("in_module") and i.get("published") and i["type"] != "announcement"]
    if loose:
        out.append("## PUBLISHED, NOT IN A MODULE")
        out += [f'  - [{i["type"]}] {i["title"]} {{{i["key"]}}}' for i in loose]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("--out", required=True)
    ap.add_argument("--digest")
    ap.add_argument("--include-unpublished", action="store_true")
    a = ap.parse_args()
    with open(a.course, encoding="utf-8") as fh:
        n = json.load(fh)
    a11y = []
    for it in n.get("items", []):
        r = analyze_html(it.get("html", ""), it["key"])
        it.update(words=r["words"], outline=r["outline"], links=r["links"], images=r["images"], flags=[x["rule"] for x in r["findings"]])
        if a.include_unpublished or (it.get("published") and it.get("in_module", True)):
            a11y += r["findings"]
    res = {"schema": "course-architect/auto-findings-1", "course": n.get("course", {}), "a11y": a11y,
           "structure": structure_checks(n), "counts": dict(Counter(x["rule"] for x in a11y))}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    if a.digest:
        with open(a.digest, "w", encoding="utf-8") as fh:
            fh.write(digest(n))
    print(f'a11y {res["counts"]} | structure {len(res["structure"])} -> {a.out}')


if __name__ == "__main__":
    main()
