#!/usr/bin/env python3
"""Turn scan findings into corrected HTML that can be pasted into Canvas.

1) List what needs a person's answer:
     python3 -I fix_html.py scan.json --questions answers.json
2) Fill in the blanks in answers.json (alt text, link text, table headers, titles).
3) Build the fixes:
     python3 -I fix_html.py scan.json --answers answers.json --out fixes.json

It changes markup and the words you answered, nothing else. Each page is compared with the original
text afterward, and a page whose other words changed is held back. Nothing is sent to Canvas.
"""
import argparse, json, pathlib, re, sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scan_course import BULLET, NAMES, PLACEHOLDER, BeautifulSoup, RULES, color, is_heading_like, passing_color, prop, ratio, ref_name, scan_html, size_px, squash, up, lum  # noqa: E402

LEVEL = re.compile("^h[1-6]$")


def set_style(el, name, value):
    parts = [x.strip() for x in (el.get("style") or "").split(";") if x.strip() and not re.match(rf"{name}\s*:", x.strip(), re.I)]
    if value: parts.append(f"{name}: {value}")
    if parts: el["style"] = "; ".join(parts) + ";"
    elif el.has_attr("style"): del el["style"]


def around(el):
    b = el.find_parent(["p", "td", "li", "div"]) or el.parent
    near = squash(b.get_text(" ")) if b else ""
    if b and len(near) < 25:
        sib = [x for x in (b.find_previous(["p", "li", "td"]), b.find_next(["p", "li", "td"])) if x]
        near = squash(" ".join([near] + [x.get_text(" ") for x in sib]))
    prev = el.find_previous(LEVEL)
    return squash(((prev.get_text(" ") + ": ") if prev else "") + near)[:200]


def table_rows(t):
    rows = [[c for c in r.find_all(["td", "th"]) if c.find_parent("table") is t] for r in t.find_all("tr") if r.find_parent("table") is t]
    return [r for r in rows if r]


def guess_header(rows):
    """row / column / both, judged from bold text and where the numbers are. A guess for a person to confirm."""
    num = lambda c: bool(re.match(r"^[\s$€£]*-?[\d.,:/%]+\s*(%|pts?|points?)?$", squash(c.get_text(" "))))
    bold = lambda c: bool(c.find(["strong", "b"])) or c.name == "th"
    top, left = rows[0], [r[0] for r in rows[1:]]
    row = not any(map(num, top)) and (all(bold(c) for c in top if squash(c.get_text())) or any(num(c) for r in rows[1:] for c in r) or len(rows) > 2)
    col = bool(left) and all(bold(c) for c in left) and not any(map(num, left))
    return "both" if row and col else "row" if row else "column" if col else ""


def questions(scan):
    out = {}
    for it in scan["items"]:
        if not it["published"]: continue
        s, q = BeautifulSoup(it["html"], "html.parser"), {}
        for f in it["findings"]:
            t = f.get("target") or {}
            if f["rule"] in ("A01", "A02"):
                i = next((x for x in s.find_all("img") if (x.get("src") or "") == t["src"]), None)
                q.setdefault("images", []).append({"src": t["src"], "file": ref_name(t["src"]), "near": around(i) if i else "", "alt": None, "decorative": False})
            elif f["rule"] == "A06":
                a = next((x for x in s.find_all("a", href=True) if x["href"] == t["href"]), None)
                q.setdefault("links", []).append({"text": t["text"], "href": t["href"], "near": around(a) if a else "", "new_text": None})
            elif f["rule"] == "A21" and t.get("href"): q.setdefault("empty_links", []).append({"href": t["href"], "remove": None, "new_text": None})
            elif f["rule"] == "A14": q.setdefault("embeds", []).append({"src": t["src"], "title": None})
            elif f["rule"] == "A20": q.setdefault("languages", []).append({"text": t["text"], "lang": t["lang"], "confirm": None})
            elif f["rule"] in ("A08", "A09", "A24"):
                T = q.setdefault("tables", [])
                if not any(x["table"] == t["table"] for x in T):
                    rows = table_rows(s.find_all("table")[t["table"]])
                    T.append({"table": t["table"], "first_row": [squash(c.get_text(" ")) for c in rows[0]], "second_row": [squash(c.get_text(" ")) for c in rows[1]], "header_guess": guess_header(rows), "header": None, "caption": None})
            elif f["rule"] == "A05": q.setdefault("headings", []).append({"text": t["text"], "is_heading": True})
        if q: out[it["key"]] = {"title": it["title"], **q}
    return out


def fix(html, ans):
    s, done, left = BeautifulSoup(html, "html.parser"), [], []
    words = [squash(s.get_text(" "))]           # text we expect to survive, edited as we go

    for i in s.find_all("img"):
        for a in ans.get("images", []):
            if (i.get("src") or "") != a["src"]: continue
            if a.get("decorative"): i["alt"] = ""; i["role"] = "presentation"; done.append(f"Marked {a['file']} as decorative")
            elif a.get("alt"): i["alt"] = squash(a["alt"]); done.append(f'Alt text for {a["file"]}: "{i["alt"]}"')
            else: left.append(f"Alt text for {a['file']}")
            break
    swapped = []
    for a in s.find_all("a", href=True):
        for q in ans.get("links", []):
            if a["href"] == q["href"] and squash(a.get_text(" ")).lower() == q["text"].lower():
                if q.get("new_text"):
                    swapped.append((squash(a.get_text(" ")), squash(q["new_text"]))); a.string = squash(q["new_text"]); done.append(f'Link "{q["text"]}" now says "{a.get_text()}"')
                else: left.append(f'New text for the "{q["text"]}" link to {ref_name(q["href"]) or q["href"][:50]}')
                break
    for q in ans.get("empty_links", []):
        for a in [x for x in s.find_all("a", href=q["href"]) if not squash(x.get_text(" ")) and not x.find("img")]:
            if q.get("remove"): a.decompose(); done.append(f"Removed an empty link to {q['href'][:60]}")
            elif q.get("new_text"): a.string = squash(q["new_text"]); swapped.append(("", a.get_text())); done.append(f'Named an empty link "{a.get_text()}"')
            else: left.append(f"Remove or name the empty link to {q['href'][:60]}")
    for q in ans.get("embeds", []):
        for f in [x for x in s.find_all(["iframe", "embed", "object"]) if (x.get("src") or x.get("data") or "") == q["src"] and not x.get("title")]:
            if q.get("title"): f["title"] = squash(q["title"]); done.append(f'Titled an embed "{f["title"]}"')
            else: left.append(f"Title for the embed from {q['src'][:60]}")
    for q in ans.get("languages", []):
        for b in [x for x in s.find_all(["p", "li", "blockquote"]) if squash(x.get_text(" ")) == q["text"]]:
            if q.get("confirm"): b["lang"] = q["lang"]; done.append(f'Marked a passage as "{q["lang"]}"')
            elif q.get("confirm") is None: left.append(f'Is this passage "{q["lang"]}"? {q["text"][:50]}')

    tables = s.find_all("table")
    for q in ans.get("tables", []):
        t, rows = tables[q["table"]], table_rows(tables[q["table"]])
        h = q.get("header")
        if h in ("row", "column", "both"):
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    top, side = r == 0 and h in ("row", "both"), c == 0 and h in ("column", "both")
                    if top or side: cell.name = "th"; cell["scope"] = "col" if top else "row"
            if h in ("row", "both") and not t.find("thead"):
                tr = rows[0][0].find_parent("tr"); head = s.new_tag("thead"); body = tr.parent
                if body.name == "tbody": body.insert_before(head)
                else: tr.insert_before(head)
                head.append(tr.extract())
            done.append(f"Table {q['table'] + 1}: marked the {'first row' if h == 'row' else 'first column' if h == 'column' else 'first row and column'} as headers")
        elif h != "none" and any(c.name == "td" for c in rows[0]): left.append(f"Which cells are headers in the table starting {' | '.join(q['first_row'])[:60]}")
        if q.get("caption"):
            c = t.find("caption") or s.new_tag("caption")
            if c.parent is None: t.insert(0, c)
            c.string = squash(q["caption"]); swapped.append(("", c.get_text())); done.append(f'Table {q["table"] + 1}: caption "{c.get_text()}"')

    # Real lists from typed dashes and numbers
    def make(lines, at):
        ol = bool(re.match(r"^\s*\d", lines[0][0])); L = s.new_tag("ol" if ol else "ul")
        first = re.match(r"^\s*(\d+)", lines[0][0])
        if ol and first and first[1] != "1": L["start"] = first[1]
        for text, frag in lines:
            li = s.new_tag("li"); inner = BeautifulSoup(frag, "html.parser")
            node = next((n for n in inner.find_all(string=True) if n.strip()), None)
            node.replace_with(re.sub(r"^\s*([-•*·–]|\d{1,2}[.)])\s+", "", str(node)))
            for n in list(inner.contents): li.append(n.extract())
            L.append(li)
        at.insert_before(L); done.append(f"Turned {len(lines)} typed lines into a real {'numbered' if ol else 'bulleted'} list")
    marks = lambda t: re.match(r"^\s*([-•*·–]|\d{1,2}[.)])\s+", t)
    safe = lambda frag: (n := next((x for x in BeautifulSoup(frag, "html.parser").find_all(string=True) if x.strip()), None)) is not None and bool(marks(str(n)))
    for p in s.find_all("p"):
        parts = [x for x in re.split(r"<br\s*/?>", p.decode_contents(), flags=re.I) if squash(BeautifulSoup(x, "html.parser").get_text(" "))]
        L = [(squash(BeautifulSoup(x, "html.parser").get_text(" ")), x) for x in parts]
        hits = [bool(BULLET.match(t)) and safe(x) for t, x in L]
        if len(L) >= 2 and sum(hits) >= 2:
            a, b = hits.index(True), len(hits) - hits[::-1].index(True)
            if not all(hits[a:b]): left.append(f"Make a real list by hand: {L[a][0][:50]}"); continue
            if a: n = BeautifulSoup("<p>" + "<br>".join(x for _, x in L[:a]) + "</p>", "html.parser").p; p.insert_before(n.extract())
            make(L[a:b], p)
            if b < len(L): n = BeautifulSoup("<p>" + "<br>".join(x for _, x in L[b:]) + "</p>", "html.parser").p; p.insert_before(n.extract())
            p.decompose()
    group = []
    def flush():
        if len(group) >= 2:
            make([(squash(x.get_text(" ")), x.decode_contents()) for x in group], group[0])
            for x in group: x.decompose()
        group.clear()
    for p in s.find_all("p"):
        if p.decomposed or p.parent is None: continue
        t = squash(p.get_text(" "))
        if BULLET.match(t) and not p.find("br") and safe(p.decode_contents()):
            if group and group[-1].find_next_sibling() is not p: flush()
            group.append(p)
        else: flush()
    flush()

    # Headings: promote stand-ins, then repair the order without skipping
    wanted = {h["text"]: h.get("is_heading", True) for h in ans.get("headings", [])}
    new = []
    for p in s.find_all("p"):
        t = squash(p.get_text(" "))
        if is_heading_like(p) and wanted.get(t, False):
            for b in p.find_all(["strong", "b", "span"]): b.unwrap()
            set_style(p, "font-size", None); set_style(p, "font-weight", None)
            p.name = "h2"; new.append(p); done.append(f'Made "{t[:60]}" a heading')
    for h in s.find_all(LEVEL):
        if not squash(h.get_text(" ")) and not h.find("img"): h.decompose(); done.append("Removed an empty heading")
    prev, orig_prev, sect = 1, None, 2
    moved = 0
    for h in s.find_all(LEVEL):
        was = int(h.name[1])
        if any(h is x for x in new): lvl = min(sect + 1, prev + 1) if sect_open(s, h, new) else 2
        else: lvl = max(2, was); lvl = min(lvl, prev + 1)
        if not any(h is x for x in new): sect = lvl
        if lvl != was and not any(h is x for x in new): moved += 1
        h.name = f"h{lvl}"; prev = lvl
    if moved: done.append(f"Corrected the level of {moved} heading{'s' * (moved > 1)}")

    # Faint text: nearest passing shade of the same color
    fixed = set()
    for node in s.find_all(string=re.compile(r"\S")):
        el = node.parent
        holder = next((x for x in [el, *el.parents] if getattr(x, "attrs", None) is not None and (prop(x, "color") or (x.name == "font" and x.get("color")))), None)
        if holder is None: continue
        fg = color(prop(holder, "color") or holder.get("color")); raw = up(el, "background-color", "background"); bg = color(raw) if raw else (255, 255, 255)
        if not fg or not bg: continue
        if ratio(fg, bg) < 4.5 and any(f["rule"] == "A11" for f in scan_html(str(holder) if not raw else f'<div style="background-color:{raw}">{holder}</div>')):
            c = passing_color(fg, bg)
            if holder.name == "font" and not prop(holder, "color"): holder["color"] = c
            else: set_style(holder, "color", c)
            if (fg, c) not in fixed: fixed.add((fg, c)); done.append(f"Darkened text color #{'%02x%02x%02x' % fg} to {c}" if lum(bg) > 0.18 else f"Lightened text color #{'%02x%02x%02x' % fg} to {c}")
    for el in s.find_all(style=re.compile("font-size", re.I)):
        px = size_px(prop(el, "font-size"))
        if px and px < 11: set_style(el, "font-size", None); done.append("Put very small text back to normal size")
    for b in s.find_all(["blink", "marquee"]): b.unwrap(); done.append("Stopped blinking or scrolling text")
    for f in s.find_all(["iframe", "embed", "video", "audio"]):
        if re.search(r"autoplay=(1|true)", f.get("src") or "", re.I): f["src"] = re.sub(r"autoplay=(1|true)", "autoplay=0", f["src"], flags=re.I); done.append("Turned off autoplay")
        if f.has_attr("autoplay"): del f["autoplay"]; done.append("Turned off autoplay")

    out = s.decode(formatter="minimal").strip()
    return out, done, left, swapped


def sect_open(s, h, new):
    """A stand-in heading nests under a real heading above it; on a page with none, it's a top-level section."""
    p = h.find_previous(LEVEL)
    while p is not None and any(p is x for x in new): p = p.find_previous(LEVEL)
    return p is not None and int(p.name[1]) >= 2


def bag(html):
    s = BeautifulSoup(html, "html.parser")
    t = re.sub(r"(^|\s)([-•*·–]|\d{1,2}[.)])(?=\s)", " ", s.get_text(" "))
    return Counter(re.findall(r"\w+", t.lower()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scan"); ap.add_argument("--questions"); ap.add_argument("--answers"); ap.add_argument("--out")
    a = ap.parse_args()
    scan = json.loads(pathlib.Path(a.scan).read_text(encoding="utf-8")); NAMES.update(scan.get("file_names") or {})
    if a.questions:
        q = questions(scan); pathlib.Path(a.questions).write_text(json.dumps(q, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{len(q)} items need answers -> {a.questions}"); return
    if not a.out: ap.error("use --questions, or --out with --answers")
    ans = json.loads(pathlib.Path(a.answers).read_text(encoding="utf-8")) if a.answers else {}
    res, held = {}, 0
    for it in scan["items"]:
        if not it["published"] or not it["findings"]: continue
        html, done, left, swapped = fix(it["html"], ans.get(it["key"], {}))
        expect, got = bag(it["html"]), bag(html)
        for old, new in swapped: expect -= bag(old); expect += bag(new)
        ok = expect == got
        after = scan_html(html)
        gone = Counter(f["rule"] for f in it["findings"]); gone.subtract(f["rule"] for f in after)
        worse = [r for r, n in gone.items() if n < 0]
        if not ok or worse: held += 1
        res[it["key"]] = {"title": it["title"], "type": it["type"], "changes": list(dict.fromkeys(done)), "needs_answer": left, "held": ("words changed" if not ok else "new problems: " + ", ".join(worse)) if not ok or worse else "",
                          "before": len(it["findings"]), "after": len(after), "remaining": [{"rule": f["rule"], "title": RULES[f["rule"]][0], "detail": f["detail"]} for f in after], "html": html if done and ok and not worse else "", "paste": not PLACEHOLDER.search(html), "original": it["html"]}
    pathlib.Path(a.out).write_text(json.dumps({"schema": "canvas-accessibility/fixes-1", "course": scan["course"], "items": res}, indent=1, ensure_ascii=False), encoding="utf-8")
    b, c = sum(x["before"] for x in res.values()), sum(x["after"] if not x["held"] else x["before"] for x in res.values())
    print(f"{len(res)} items: {b} findings before, {c} after. {sum(bool(x['needs_answer']) for x in res.values())} still need an answer, {held} held back -> {a.out}")
    n = sum(bool(x["html"]) and not x["paste"] for x in res.values())
    if n: print(f"  {n} came from a course export and hold placeholder links. Don't paste those whole pages into Canvas: pictures and files would break. Make the listed changes one by one, or scan a live pull")
    for k, x in res.items():
        if x["held"]: print(f"  HELD {k}: {x['held']}")


if __name__ == "__main__":
    main()
