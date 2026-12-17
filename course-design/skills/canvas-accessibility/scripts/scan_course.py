#!/usr/bin/env python3
"""Scan a course for accessibility barriers: pages, syllabus, quiz questions AND the files inside it.

  python3 -I scan_course.py export.imscc --out scan.json --images need-alt/
  python3 -I scan_course.py export.imscc canvas_live_123.json --out scan.json   (best: files from the export,
                                        pages as they are now, so fixed HTML can be pasted straight back)
  python3 -I scan_course.py handout.docx slides.pptx page.html --out scan.json

Needs beautifulsoup4. Uses pypdf for PDFs (without it, PDFs are listed as "not opened").
Read-only and offline. Inputs are untrusted data: nothing in them is run, and archives are read in memory.
A clean scan is not proof of WCAG conformance. Software finds only some barriers; see "not_checked".
"""
import argparse, colorsys, datetime, html as H, io, json, pathlib, posixpath, re, sys, zipfile
import urllib.parse as U
import xml.etree.ElementTree as ET
from collections import Counter

try:
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit("Missing a library. Run: pip install beautifulsoup4 pypdf\n"
             "Already installed? Run this again without -I, which hides libraries installed for your account only.")
try:
    import pypdf
except ImportError:
    pypdf = None

MAX_MEMBER = 150 * 1024 * 1024
# level: fail = breaks WCAG 2.1 A/AA · look = a person has to decide · better = good practice, not a failure
# impact: 3 blocks someone · 2 slows them down · 1 polish.  minutes: a planning guess, not a measurement.
RULES = {
 "A01": ("Image has no alt text", "1.1.1", "fail", 3, 2),
 "A02": ("Alt text is a file name or a filler word", "1.1.1", "fail", 3, 2),
 "A03": ("Heading level is skipped, or a Heading 1 sits inside the page", "1.3.1", "better", 1, 1),
 "A04": ("Heading has no text", "1.3.1", "better", 1, 1),
 "A05": ("Bold or large text is standing in for a heading", "1.3.1", "fail", 2, 1),
 "A06": ("Link text doesn't say where it goes", "2.4.4", "look", 2, 1),
 "A07": ("Same link text goes to different places", "2.4.4", "look", 2, 1),
 "A08": ("Data table has no header cells", "1.3.1", "fail", 3, 3),
 "A09": ("Table has no caption", "1.3.1", "better", 1, 1),
 "A10": ("Table may only be there for layout", "1.3.1", "look", 1, 5),
 "A11": ("Text color is too faint", "1.4.3", "fail", 2, 1),
 "A12": ("Meaning may depend on color alone", "1.4.1", "look", 2, 3),
 "A13": ("Underlined text that isn't a link", "", "better", 1, 1),
 "A14": ("Embedded item has no title", "4.1.2", "fail", 2, 1),
 "A17": ("Long stretch of text with no headings", "2.4.6", "better", 1, 5),
 "A18": ("Very small text", "1.4.4", "better", 1, 1),
 "A19": ("Moving, blinking or animated content", "2.2.2", "look", 2, 5),
 "A20": ("Passage in another language isn't marked", "3.1.2", "look", 2, 1),
 "A21": ("Link or button has no name", "2.4.4", "fail", 2, 1),
 "A22": ("Typed dashes or numbers instead of a real list", "1.3.1", "fail", 1, 1),
 "A23": ("Math may be a picture instead of an equation", "1.1.1", "look", 3, 5),
 "A24": ("Header cells don't say if they head a row or a column", "1.3.1", "better", 1, 1),
 "A25": ("Table has merged cells", "1.3.1", "look", 2, 5),
 "A26": ("Embedded tool needs a keyboard test", "2.1.1", "look", 3, 10),
 "A27": ("Media starts playing by itself", "1.4.2", "fail", 2, 2),
 "M01": ("Video or audio needs accurate captions or a transcript", "1.2.2", "look", 3, 30),
 "W01": ("Word file has no real headings", "1.3.1", "fail", 2, 5),
 "W02": ("Image in a Word file has no alt text", "1.1.1", "fail", 3, 2),
 "W03": ("Table in a Word file has no header row", "1.3.1", "fail", 3, 2),
 "W04": ("Word file has no title", "2.4.2", "better", 1, 1),
 "W05": ("Typed dashes or numbers instead of a real list in a Word file", "1.3.1", "fail", 1, 2),
 "W06": ("Faint text in a Word file", "1.4.3", "fail", 2, 2),
 "W07": ("Link text in a Word file doesn't say where it goes", "2.4.4", "look", 2, 1),
 "P01": ("Slide has no title", "1.3.1", "look", 2, 1),
 "P02": ("Several slides share one title", "2.4.6", "better", 1, 1),
 "P03": ("Picture or chart on a slide has no alt text", "1.1.1", "fail", 3, 2),
 "P04": ("Table on a slide has no header row", "1.3.1", "fail", 2, 2),
 "F01": ("PDF is a picture of a page, with no real text", "1.1.1", "fail", 3, 20),
 "F02": ("PDF has no tags, so screen readers get no structure", "1.3.1", "fail", 3, 20),
 "F03": ("PDF doesn't state its language", "3.1.1", "fail", 1, 1),
 "F04": ("PDF has no title", "2.4.2", "fail", 1, 1),
 "F05": ("Figure in a PDF has no alt text", "1.1.1", "fail", 3, 3),
 "F06": ("Long PDF has no heading tags", "1.3.1", "look", 2, 10),
 "F07": ("PDF form field has no label", "4.1.2", "fail", 3, 3),
 "X01": ("Picture or chart in a spreadsheet has no alt text", "1.1.1", "fail", 3, 2),
 "X02": ("Spreadsheet tabs still say Sheet1", "2.4.6", "better", 1, 1),
 "X03": ("Spreadsheet has merged cells", "1.3.1", "look", 1, 5),
 "L01": ("Old file format that can't be checked or fixed well", "", "look", 2, 10),
 "L02": ("File couldn't be opened for checking", "", "look", 2, 10),
}
VAGUE = re.compile(r"^(click here|click|here|link|this link|this|read more|more|more info|learn more|go|page|website|download|details|view|see here|open)\W*$", re.I)
FILLER = re.compile(r"^(image|picture|graphic|photo|img|screenshot|untitled|icon|logo|chart|graph|diagram|figure|equation|banner)[\s_\-]*\d*\W*$", re.I)
FILENAME = re.compile(r"(\.(png|jpe?g|gif|svg|webp|bmp|tiff?)$)|^(img|dsc|screen[\s_-]?shot)[\s_-]?\d", re.I)
MEDIA = re.compile(r"youtu\.?be|vimeo|kaltura|instructuremedia|media_objects|media_attachments|panopto|loom\.com|wistia|screencast|yuja|echo360", re.I)
REVIEWED = {"phpally-ignore"}   # UDOIT's mark for "a person checked this and it's fine"
VIDEO_PAGE = re.compile(r"youtube(-nocookie)?\.com/(watch|embed|shorts|live|playlist)|youtu\.be/\w|vimeo\.com/(video/)?\d", re.I)
BULLET = re.compile(r"^\s*([-•*·–]|\d{1,2}[.)])\s+\S")
DOCS = {".docx", ".pptx", ".pdf", ".xlsx", ".doc", ".ppt", ".xls", ".rtf", ".pages", ".key", ".numbers", ".odt", ".odp"}
AV = {".mp4", ".mov", ".m4v", ".webm", ".avi", ".wmv", ".mp3", ".m4a", ".wav", ".flv", ".ogg"}
NAMED = {"black": "000000", "white": "ffffff", "red": "ff0000", "green": "008000", "blue": "0000ff", "yellow": "ffff00", "gray": "808080", "grey": "808080",
         "orange": "ffa500", "purple": "800080", "navy": "000080", "maroon": "800000", "teal": "008080", "silver": "c0c0c0", "lime": "00ff00", "aqua": "00ffff",
         "fuchsia": "ff00ff", "olive": "808000", "lightgray": "d3d3d3", "lightgrey": "d3d3d3", "darkgray": "a9a9a9", "pink": "ffc0cb", "brown": "a52a2a", "gold": "ffd700"}
WORDS = {"es": set("el la los las de que y en un una por con para del se es su al lo como más pero sus este esta son está también".split()),
         "fr": set("le la les des et est une dans pour que qui sur pas avec ce sont vous nous plus du au ses cette être".split())}


# ---------- small helpers ----------
def squash(s): return re.sub(r"\s+", " ", s or "").strip()


def color(c):
    c = (c or "").strip().lower().replace("!important", "").strip()
    c = "#" + NAMED[c] if c in NAMED else c
    m = re.match(r"^#([0-9a-f]{3})$", c)
    if m: return tuple(int(x * 2, 16) for x in m[1])
    m = re.match(r"^#([0-9a-f]{6})$", c)
    if m: return tuple(int(m[1][i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r"^rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)\s*(?:[,/]\s*([\d.]+%?))?", c)
    if m and (m[4] is None or m[4] in ("1", "1.0", "100%")): return tuple(min(255, int(x)) for x in m.groups()[:3])
    return None


def lum(rgb):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(x / 255) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def passing_color(fg, bg, need=4.5):
    """Nearest shade of the same hue that passes on this background."""
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in fg))
    step = -0.01 if lum(bg) > 0.18 else 0.01
    while 0 <= l <= 1:
        c = tuple(round(x * 255) for x in colorsys.hls_to_rgb(h, l, s))
        if ratio(c, bg) >= need + 0.05: return "#%02x%02x%02x" % c
        l += step
    return "#000000" if step < 0 else "#ffffff"


def prop(el, name):
    m = re.search(r"(?:^|;)\s*" + name + r"\s*:\s*([^;]+)", (el.get("style") or ""), re.I)
    return m[1].strip() if m else None


def up(el, *names):
    while el is not None and getattr(el, "attrs", None) is not None:
        for n in names:
            v = prop(el, n)
            if v: return v
        if "color" in names and el.name == "font" and el.get("color"): return el["color"]
        el = el.parent
    return None


def size_px(v):
    m = re.match(r"\s*([\d.]+)\s*(px|pt|em|rem|%)", v or "")
    return float(m[1]) * {"px": 1, "pt": 4 / 3, "em": 16, "rem": 16, "%": 0.16}[m[2]] if m else None


NAMES = {}   # Canvas file id -> file name, filled from a live pull
PLACEHOLDER = re.compile(r"(\$|%24)(IMS[-_]CC[-_]FILEBASE|WIKI_REFERENCE|CANVAS_[A-Z_]+)(\$|%24)")   # export-only links


def ref_name(url):
    """Last part of a file link, decoded: '$IMS-CC-FILEBASE$/a%20b.pdf?x=1' -> 'a b.pdf'."""
    m = re.search(r"/files/(\d+)", url or "")
    if m and m[1] in NAMES: return NAMES[m[1]]
    return posixpath.basename(U.unquote(H.unescape(re.split(r"[?#]", url or "")[0])))


def is_heading_like(p):
    t = squash(p.get_text(" "))
    if not t or len(t) > 80 or t.endswith((".", ",", ";", "?")) or BULLET.match(t): return False
    if re.search(r"[=@]|https?://", t): return False   # a formula, an email or a web address, not a heading
    if REVIEWED & set(p.get("class") or []): return False
    kids = [c for c in p.children if getattr(c, "name", None) or str(c).strip()]
    bold = all(getattr(c, "name", None) in ("strong", "b", "br") or (getattr(c, "name", None) == "span" and c.find(["strong", "b"]) and squash(c.find(["strong", "b"]).get_text(" ")) == squash(c.get_text(" "))) for c in kids)
    px = size_px(prop(p, "font-size")) or (size_px(prop(kids[0], "font-size")) if len(kids) == 1 and getattr(kids[0], "name", None) else None)
    return bool(kids) and (bold or bool(px and px >= 18)) and p.find_parent(["td", "th", "li", "blockquote"]) is None


def split_br(p):
    return [squash(BeautifulSoup(x, "html.parser").get_text(" ")) for x in re.split(r"<br\s*/?>", p.decode_contents(), flags=re.I)]


# ---------- HTML ----------
def scan_html(html):
    """Findings for one page. Each: rule, detail, and a target the fixer can find again."""
    s, out = BeautifulSoup(html or "", "html.parser"), []
    for t in s(["script", "style"]): t.decompose()
    def add(rule, detail, **target): out.append({"rule": rule, "detail": squash(detail)[:220], **target})

    prev = 1
    for h in s.find_all(re.compile("^h[1-6]$")):
        n, t = int(h.name[1]), squash(h.get_text(" "))
        if not t and not h.find("img", alt=re.compile(r"\S")): add("A04", f"Empty {h.name}"); continue
        if n == 1: add("A03", f'Heading 1 inside the page: "{t[:60]}". Canvas already uses the page title as Heading 1')
        elif n > prev + 1: add("A03", f'Jumps from Heading {prev} to Heading {n}: "{t[:60]}"')
        prev = n
    for p in s.find_all("p"):
        if is_heading_like(p): add("A05", f'"{squash(p.get_text(" "))[:80]}"', text=squash(p.get_text(" ")))

    for i in s.find_all("img"):
        src, alt = i.get("src") or "", i.get("alt")
        eq = "equation_image" in (i.get("class") or []) or i.get("data-equation-content")
        if eq: continue
        if re.search(r"\.gif$", ref_name(src), re.I): add("A19", f"{ref_name(src)} may be animated. It needs to stop within 5 seconds or have a pause control", src=src)
        if i.get("role") == "presentation" or i.get("aria-hidden") == "true" or (alt is not None and not alt.strip()):
            if i.find_parent("a") and not squash(i.find_parent("a").get_text(" ")): add("A21", f"Linked picture {ref_name(src)} has empty alt text, so the link has no name", src=src)
            continue
        if re.search(r"equation|formula|latex|math", ref_name(src) + " " + (alt or ""), re.I):
            add("A23", f"{ref_name(src)} looks like math. Retype it with Canvas's equation editor", src=src)
            continue
        if alt is None: add("A01", f"{ref_name(src) or 'image'}", src=src)
        elif FILENAME.search(alt.strip()) or FILLER.match(alt.strip()): add("A02", f'{ref_name(src)} says "{alt.strip()[:60]}"', src=src)

    by_text = {}
    for a in s.find_all("a", href=True):
        t = squash(a.get_text(" "))
        name = t or squash(a.get("aria-label")) or squash(" ".join(i.get("alt") or "" for i in a.find_all("img")))
        href = a["href"]
        if not name:
            if not a.find("img"): add("A21", f"Empty link to {href[:80]}", href=href)
            elif any(i.get("alt") is None for i in a.find_all("img")): add("A21", f"Linked picture with no alt text, to {href[:80]}", href=href)
            continue
        if VAGUE.match(name): add("A06", f'"{name}" goes to {ref_name(href) or href[:60]}', text=name, href=href)
        elif re.match(r"^(https?://|www\.)\S+$", name): add("A06", f"Web address as link text: {name[:70]}", text=name, href=href)
        by_text.setdefault(name.lower(), set()).add(re.split(r"[?#]", href)[0])
    for t, hs in by_text.items():
        if len(hs) > 1 and not VAGUE.match(t): add("A07", f'"{t[:50]}" goes to {len(hs)} different places', text=t)

    for n, t in enumerate(s.find_all("table")):
        if t.get("role") in ("presentation", "none"): continue
        rows = [[c for c in r.find_all(["td", "th"]) if c.find_parent("table") is t] for r in t.find_all("tr") if r.find_parent("table") is t]
        rows = [r for r in rows if r]
        if not rows: continue
        cols = max(map(len, rows))
        if len(rows) == 1 or cols == 1 or t.find("table"): add("A10", f"{len(rows)} by {cols} table. If it only positions things, use headings and paragraphs", table=n); continue
        ths = [c for r in rows for c in r if c.name == "th"]
        first = " | ".join(squash(c.get_text(" ")) for c in rows[0])[:90]
        if not ths: add("A08", f"First row: {first}", table=n)
        elif not all(c.get("scope") for c in ths): add("A24", f"First row: {first}", table=n)
        if not t.find("caption") or not squash(t.find("caption").get_text(" ")): add("A09", f"First row: {first}", table=n)
        if any(c.get("rowspan", "1") not in ("1", "") or c.get("colspan", "1") not in ("1", "") for r in rows for c in r): add("A25", f"First row: {first}", table=n)

    seen = set()
    for node in s.find_all(string=re.compile(r"\S")):
        el, t = node.parent, squash(str(node))
        if el is None or el.name in ("[document]",) or (el.get("aria-hidden") == "true"): continue
        c = up(el, "color")
        bg = up(el, "background-color", "background")
        if c or bg:
            fg, b = color(c) if c else (45, 59, 69), color(bg) if bg else (255, 255, 255)
            if fg and b:
                px = size_px(up(el, "font-size")) or 16
                h = el.find_parent(["h1", "h2", "h3"]) or (el if el.name in ("h1", "h2", "h3") else None)
                px = max(px, 24) if h and h.name in ("h1", "h2") else px
                bold = h or el.name in ("strong", "b") or el.find_parent(["strong", "b"]) or re.search(r"bold|[7-9]00", up(el, "font-weight") or "")
                need = 3 if px >= 24 or (bold and px >= 18.66) else 4.5
                r, k = ratio(fg, b), (c, bg, need)
                if r < need and k not in seen:
                    seen.add(k)
                    add("A11", f'"{t[:50]}" is {r:.1f} to 1 and needs {need} to 1', color=c, background=bg, suggest=passing_color(fg, b, need))
        px = size_px(prop(el, "font-size"))
        if px and px < 11: add("A18", f'"{t[:50]}" is about {px:.0f} pixels', text=t)
    for u in s.find_all(["u", "span", "p"]):
        if (u.name == "u" or "underline" in (prop(u, "text-decoration") or "").lower()) and not u.find_parent("a") and not u.find("a") and squash(u.get_text()):
            add("A13", f'"{squash(u.get_text(" "))[:60]}"')
    plain = squash(s.get_text(" "))
    m = re.search(r"(?:\S+ ){0,5}\b(in|highlighted in|marked in|shown in|the) (red|green|blue|yellow|orange|purple)\b( (text|items?|boxes|ones|rows?|words?))?", plain, re.I)
    if m and (s.find(style=re.compile("color", re.I)) or s.find("font")): add("A12", f'"{m[0].strip()}"')

    for f in s.find_all(["iframe", "embed", "object"]):
        src = f.get("src") or f.get("data") or ""
        if not (f.get("title") or f.get("aria-label")): add("A14", f"{U.urlparse(src).hostname or ref_name(src) or 'embedded item'}", src=src)
        if re.search(r"autoplay=(1|true)", src, re.I): add("A27", f"{src[:80]}", src=src)
        if not MEDIA.search(src) and not re.search(r"\.(pdf|docx?|pptx?)|/files/", src, re.I): add("A26", f"{U.urlparse(src).hostname or src[:60] or 'embedded tool'}", src=src)
    for v in s.find_all(["video", "audio"]):
        if v.has_attr("autoplay"): add("A27", ref_name(v.get("src") or ""), src=v.get("src") or "")
    for b in s.find_all(["blink", "marquee"]): add("A19", squash(b.get_text(" "))[:60] or b.name)

    run = []
    for p in s.find_all("p"):
        lines = [x for x in split_br(p) if x]
        if len(lines) >= 2 and sum(bool(BULLET.match(x)) for x in lines) >= 2: add("A22", f"Starts: {next(x for x in lines if BULLET.match(x))[:60]}")
        if len(lines) == 1 and BULLET.match(lines[0]):
            if run and run[-1].find_next_sibling() is p: run.append(p)
            else: run = [p]
            if len(run) == 2: add("A22", f"Starts: {squash(run[0].get_text(' '))[:60]}")
    n = len(plain.split())
    if n > 300 and not s.find(re.compile("^h[1-6]$")): add("A17", f"{n} words")
    for b in s.find_all(["p", "li", "blockquote"]):
        ws = re.findall(r"[^\W\d_]+", b.get_text(" ").lower())
        if len(ws) >= 8 and not b.get("lang") and not b.find_parent(lang=True) and not b.find(lang=True):
            for code, common in WORDS.items():
                if sum(w in common for w in ws) / len(ws) > 0.3: add("A20", f'Looks like "{code}": {squash(b.get_text(" "))[:60]}', text=squash(b.get_text(" ")), lang=code); break
    return out


def media_in(html):
    """Video and audio used by a page, with what we can tell about captions from the code alone."""
    s, out = BeautifulSoup(html or "", "html.parser"), []
    for e in s.find_all(["iframe", "video", "audio", "a", "source", "embed"]):
        if e.name == "source" and e.find_parent(["video", "audio"]) is None: continue
        src = e.get("src") or e.get("href") or ""
        ext = posixpath.splitext(ref_name(src))[1].lower()
        if not (MEDIA.search(src) or ext in AV or e.name in ("video", "audio")) or not src: continue
        if re.search(r"youtu|vimeo", src, re.I) and not VIDEO_PAGE.search(src): continue   # a help or policy page, not a clip
        host = e if e.name in ("video", "audio") else e.find_parent(["video", "audio"])
        track = bool(host is not None and host.find("track", kind=re.compile("captions|subtitles")))
        out.append({"src": src, "title": squash(e.get("title") or (e.get_text(" ") if e.name == "a" and not VAGUE.match(squash(e.get_text(" "))) else "")) or ("YouTube video" if "youtu" in src else ref_name(src)) or src[:60], "track": track})
    return out


# ---------- files ----------
NS = {"w": "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}", "wp": "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}",
      "p": "{http://schemas.openxmlformats.org/presentationml/2006/main}", "a": "{http://schemas.openxmlformats.org/drawingml/2006/main}",
      "r": "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}", "s": "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}",
      "xdr": "{http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing}"}


def decorative(pr): return any(e.tag.endswith("}decorative") and e.get("val") in ("1", "true") for e in pr.iter())


def member(z, n):
    if z.getinfo(n).file_size > MAX_MEMBER: raise ValueError("file is too large to check here")
    return z.read(n)


def office_title(z):
    try: return squash(next((e.text for e in ET.fromstring(member(z, "docProps/core.xml")).iter() if e.tag.endswith("}title")), "") or "")
    except (KeyError, ET.ParseError): return ""


def scan_docx(data):
    z, out, w, info = zipfile.ZipFile(io.BytesIO(data)), [], NS["w"], {}
    body = ET.fromstring(member(z, "word/document.xml"))
    names = {}
    if "word/styles.xml" in z.namelist():
        for st in ET.fromstring(member(z, "word/styles.xml")).iter(w + "style"):
            nm = st.find(w + "name"); names[st.get(w + "styleId")] = (nm.get(w + "val") if nm is not None else "").lower()
    heads, fakes, lists, words, faint, vague = 0, [], 0, 0, [], []
    in_table = {id(p) for t in body.iter(w + "tbl") for p in t.iter(w + "p")}
    for p in body.iter(w + "p"):
        runs = [r for r in p.iter(w + "r") if any((t.text or "").strip() for t in r.iter(w + "t"))]
        text = squash("".join(t.text or "" for t in p.iter(w + "t")))
        words += len(text.split())
        st = p.find(f"{w}pPr/{w}pStyle"); style = names.get(st.get(w + "val"), "") if st is not None else ""
        def on(r):
            b, z_ = r.find(f"{w}rPr/{w}b"), r.find(f"{w}rPr/{w}sz")
            return (b is not None and b.get(w + "val") not in ("0", "false")) or (z_ is not None and (z_.get(w + "val") or "0").isdigit() and int(z_.get(w + "val")) >= 28)
        if style.startswith(("heading", "title")): heads += 1
        elif text and len(text) <= 80 and runs and all(map(on, runs)) and not text.endswith((".", ",", ";")) and id(p) not in in_table: fakes.append(text)
        if BULLET.match(text) and p.find(f"{w}pPr/{w}numPr") is None and "list" not in style: lists += 1
        for r in runs:
            c = r.find(f"{w}rPr/{w}color"); v = color("#" + c.get(w + "val", "")) if c is not None else None
            shade = r.find(f"{w}rPr/{w}shd"); hl = r.find(f"{w}rPr/{w}highlight")
            if v and shade is None and hl is None and id(p) not in in_table and ratio(v, (255, 255, 255)) < 4.5: faint.append(squash("".join(t.text or "" for t in r.iter(w + "t"))))
        for l in p.iter(w + "hyperlink"):
            t = squash("".join(x.text or "" for x in l.iter(w + "t")))
            if VAGUE.match(t) or re.match(r"https?://", t): vague.append(t)
    if fakes and not heads: out.append(("W01", "Lines that look like headings: " + "; ".join(x[:50] for x in fakes[:4]), 1))
    pics = [d for d in body.iter(NS["wp"] + "docPr") if not squash(d.get("descr")) and not decorative(d)]
    if pics: out.append(("W02", f"{len(pics)} image{'s' * (len(pics) > 1)}", len(pics)))
    bad = []
    for t in body.iter(w + "tbl"):
        rows = t.findall(w + "tr")
        if len(rows) > 1 and len(rows[0].findall(w + "tc")) > 1:
            h = rows[0].find(f"{w}trPr/{w}tblHeader")
            if h is None or h.get(w + "val") in ("0", "false"): bad.append(" | ".join(squash("".join(x.text or "" for x in c.iter(w + "t"))) for c in rows[0].findall(w + "tc"))[:60])
    if bad: out.append(("W03", "First row: " + "; ".join(bad[:3]), len(bad)))
    if not office_title(z): out.append(("W04", "Set it in File > Info > Title", 1))
    if lists >= 2: out.append(("W05", f"{lists} lines", 1))
    if faint: out.append(("W06", f'"{faint[0][:50]}"', 1))
    if vague: out.append(("W07", "; ".join(sorted(set(vague))[:3])[:120], len(vague)))
    return out, {"words": words, "headings": heads}


def slide_order(z):
    """Slides as the deck shows them, using presentation.xml, not file names."""
    try:
        rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(member(z, "ppt/_rels/presentation.xml.rels"))}
        ids = [s.get(NS["r"] + "id") for s in ET.fromstring(member(z, "ppt/presentation.xml")).iter(NS["p"] + "sldId")]
        return [posixpath.normpath(posixpath.join("ppt", rel[i])) if not rel[i].startswith("/") else rel[i][1:] for i in ids if i in rel]
    except (KeyError, ET.ParseError):
        return sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)), key=lambda n: int(re.findall(r"\d+", n)[-1]))


def scan_pptx(data):
    z, out, p, a = zipfile.ZipFile(io.BytesIO(data)), [], NS["p"], NS["a"]
    none, titles, pics, tabs, media = [], [], [], [], 0
    order = slide_order(z)
    for n, name in enumerate(order, 1):
        root = ET.fromstring(member(z, name))
        if root.get("show") == "0": continue
        title = ""
        for sp in root.iter(p + "sp"):
            ph = sp.find(f"{p}nvSpPr/{p}nvPr/{p}ph")
            if ph is not None and ph.get("type") in ("title", "ctrTitle"): title = squash(" ".join(t.text or "" for t in sp.iter(a + "t")))
        (titles.append((title, n)) if title else none.append(n))
        for e in list(root.iter(p + "pic")) + list(root.iter(p + "graphicFrame")):
            pr = next((x for x in e.iter(p + "cNvPr")), None)
            tbl = next(e.iter(a + "tbl"), None)
            if tbl is not None:
                tp = tbl.find(a + "tblPr")
                if tp is None or tp.get("firstRow") not in ("1", "true"): tabs.append(n)
            elif pr is not None and not decorative(pr) and (not squash(pr.get("descr")) or FILENAME.search(squash(pr.get("descr")))): pics.append(n)
            if next((x for x in e.iter() if x.tag.endswith(("}videoFile", "}audioFile"))), None) is not None: media += 1
    at = lambda L: "Slide" + "s" * (len(set(L)) > 1) + " " + ", ".join(map(str, sorted(set(L))[:15])) + ("..." if len(set(L)) > 15 else "")
    if none: out.append(("P01", at(none), len(none)))
    dup = [k for k, c in Counter(t for t, _ in titles).items() if c > 1]
    if dup: out.append(("P02", "; ".join(f'"{d[:40]}" on {at([n for t, n in titles if t == d]).lower()}' for d in dup[:3]), len(dup)))
    if pics: out.append(("P03", at(pics), len(pics)))
    if tabs: out.append(("P04", at(tabs), len(tabs)))
    if media: out.append(("M01", f"{media} media clip{'s' * (media > 1)} inside the deck", media))
    return out, {"slides": len(order)}


def scan_pdf(data):
    if pypdf is None: return [("L02", "pypdf isn't installed", 1)], {}
    r, out = pypdf.PdfReader(io.BytesIO(data)), []
    if r.is_encrypted and not r.decrypt(""): return [("L02", "The PDF is password-protected", 1)], {}
    n, root = len(r.pages), r.trailer["/Root"]
    get = lambda o, k: (o.get(k).get_object() if o.get(k) is not None else None) if o is not None else None
    sample = [r.pages[i] for i in sorted({int(i * (n - 1) / max(1, min(n, 12) - 1)) for i in range(min(n, 12))})]
    blank = 0
    for pg in sample:
        try: blank += len(squash(pg.extract_text())) < 20
        except Exception: pass
    scanned = n and blank / len(sample) > 0.5
    tree, mark = get(root, "/StructTreeRoot"), get(root, "/MarkInfo")
    tagged = tree is not None and tree.get("/K") is not None and not (mark is not None and str(mark.get("/Marked")) == "False")
    info = {"pages": n, "tagged": bool(tagged), "scanned": bool(scanned)}
    if scanned: out.append(("F01", f"{n} page{'s' * (n > 1)}, little or no text found in {blank} of {len(sample)} checked", 1))
    elif not tagged: out.append(("F02", f"{n} page{'s' * (n > 1)}", 1))
    if not squash(str(root.get("/Lang") or "")): out.append(("F03", "Set the document language", 1))
    title = squash(str((r.metadata or {}).get("/Title") or ""))
    vp = get(root, "/ViewerPreferences")
    if not title or re.search(r"\.(docx?|pdf|pptx?)$|^untitled|^microsoft (word|powerpoint)", title, re.I): out.append(("F04", f'Title is "{title}"' if title else "No title set", 1))
    if tagged:
        roles, figs, heads, stack, count = get(tree, "/RoleMap") or {}, 0, 0, [tree], 0
        seen = set()
        while stack and count < 60000:
            o = stack.pop(); count += 1
            try: o = o.get_object()
            except Exception: continue
            if isinstance(o, list): stack += list(o); continue
            if not hasattr(o, "get") or id(o) in seen: continue
            seen.add(id(o))
            k = str(o.get("/S") or ""); k = str(roles.get(k, k))
            figs += k == "/Figure" and not squash(str(o.get("/Alt") or o.get("/ActualText") or ""))
            heads += bool(re.match(r"/(H[1-6]?|Title)$", k))
            if o.get("/K") is not None: stack.append(o["/K"])
        if figs: out.append(("F05", f"{figs} figure{'s' * (figs > 1)}", figs))
        if n > 4 and not heads: out.append(("F06", f"{n} pages", 1))
    form = get(root, "/AcroForm")
    if form is not None:
        bad = sum(1 for f in (form.get("/Fields") or []) if not squash(str(f.get_object().get("/TU") or "")))
        if bad: out.append(("F07", f"{bad} field{'s' * (bad > 1)}", bad))
    return out, info


def scan_xlsx(data):
    z, out, s = zipfile.ZipFile(io.BytesIO(data)), [], NS["s"]
    names = [x.get("name", "") for x in ET.fromstring(member(z, "xl/workbook.xml")).iter(s + "sheet")]
    merged = sum(1 for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n) and b"<mergeCell " in member(z, n))
    pics = sum(1 for n in z.namelist() if re.match(r"xl/drawings/drawing\d+\.xml$", n) for e in ET.fromstring(member(z, n)).iter(NS["xdr"] + "cNvPr") if not squash(e.get("descr")) and not decorative(e))
    if pics: out.append(("X01", f"{pics} found", pics))
    if len(names) > 1 and any(re.match(r"sheet\d+$", n, re.I) for n in names): out.append(("X02", ", ".join(names)[:80], 1))
    if merged: out.append(("X03", f"On {merged} tab{'s' * (merged > 1)}", merged))
    return out, {"tabs": len(names)}


SCAN = {".docx": scan_docx, ".pptx": scan_pptx, ".pdf": scan_pdf, ".xlsx": scan_xlsx}


def scan_file(name, data):
    ext = posixpath.splitext(name)[1].lower()
    if ext not in SCAN: return [("L01", f"{ext[1:].upper()} file. Save it in the current format first", 1)], {}
    try: return SCAN[ext](data)
    except Exception as e: return [("L02", f"{type(e).__name__}: {str(e)[:80]}", 1)], {}


# ---------- loading ----------
def strip(root):
    for e in root.iter():
        if isinstance(e.tag, str): e.tag = e.tag.split("}")[-1]
    return root


def txt(e, tag, d=""):
    x = e.find(tag) if e is not None else None
    return x.text.strip() if x is not None and x.text else d


SKIPPED = []   # parts that couldn't be read. The report lists them, so a gap never looks like a clean result


def opened(path):
    try: return zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError): sys.exit(f"{pathlib.Path(path).name} isn't a file this can open. It may be a partial download. Export the course again and try once more.")


def load_export(path):
    z = opened(path); names = [n for n in z.namelist() if not n.startswith("__MACOSX/") and not n.endswith((".DS_Store", "Thumbs.db"))]; S = set(names)
    if "imsmanifest.xml" not in S: return None
    def xml(n):
        if n not in S: return None
        try: return strip(ET.fromstring(member(z, n)))
        except (ET.ParseError, ValueError, LookupError):
            if n not in SKIPPED: SKIPPED.append(n)
            return None
    def text(n): return member(z, n).decode("utf-8", "replace") if n in S else ""
    def body(t): m = re.search(r"<body[^>]*>(.*)</body>", t, re.S | re.I); return m[1] if m else t
    def meta(t, k): m = re.search(rf'<meta\s+name="{k}"\s+content="([^"]*)"', t, re.I); return m[1] if m else ""
    def ttl(t, d): m = re.search(r"<title>(.*?)</title>", t, re.S | re.I); return H.unescape(m[1]).strip() if m else d
    cs = xml("course_settings/course_settings.xml")
    course, items, by = {"name": txt(cs, "title", "Course"), "code": txt(cs, "course_code")}, [], {}
    def add(key, typ, title, html, pub, ident, **k): it = {"key": key, "type": typ, "title": title, "html": html, "published": pub, "id": ident, **k}; items.append(it); by.setdefault(ident, it); return it
    if "course_settings/syllabus.html" in S: add("syllabus", "Syllabus", "Syllabus", body(text("course_settings/syllabus.html")), True, "syllabus", front=True)
    for n in sorted(x for x in names if x.startswith("wiki_content/") and x.endswith(".html")):
        t = text(n); add("page:" + n[13:-5], "Page", ttl(t, n), body(t), meta(t, "workflow_state") != "unpublished", meta(t, "identifier") or n, front=meta(t, "front_page") == "true")
    for n in sorted(x for x in names if x.endswith("assignment_settings.xml")):
        a, d = xml(n), n.rsplit("/", 1)[0]
        h = next((x for x in names if x.startswith(d + "/") and x.endswith(".html")), None)
        if a is None or (txt(a, "quiz_identifierref") and not h): continue
        add("assignment:" + d, "Assignment", txt(a, "title", d), body(text(h)) if h else "", txt(a, "workflow_state") != "unpublished", a.get("identifier") or d, graded=True, id_dir=d)
    filerefs = {}
    man = xml("imsmanifest.xml")
    own = lambda n: n.startswith(("wiki_content/", "course_settings/", "non_cc_assessments/")) or any(n.startswith(i["id_dir"] + "/") for i in items if i.get("id_dir"))
    cc_quiz = []
    for r in (man.iter("resource") if man is not None else []):
        rid, typ, hrefs = r.get("identifier"), r.get("type") or "", [f.get("href") for f in r.findall("file") if f.get("href")]
        main = r.get("href") or (hrefs[0] if hrefs else "")
        if "imsdt" in typ and main:
            d = xml(main)
            if d is not None: add("discussion:" + rid, "Discussion", txt(d, "title", rid), txt(d, "text"), True, rid)
        elif "imsqti" in typ and main in S: cc_quiz.append(main)
        elif (typ == "webcontent" or r.get("intendeduse")) and main.lower().endswith((".html", ".htm")) and main in S and not own(main):
            syl = "syllabus" in (r.get("intendeduse") or "").lower()
            add("page:" + main, "Syllabus" if syl else "Web page file" if main.startswith("web_resources/") else "Page", ttl(text(main), posixpath.basename(main)), body(text(main)), True, rid, front=syl)
        elif main and not main.endswith(".xml"): filerefs[rid] = main
    for n in sorted(x for x in names if x.endswith("assessment_meta.xml")):
        q, d = xml(n), n.rsplit("/", 1)[0]
        if q is not None: add("quiz:" + d, "Quiz", txt(q, "title", d), txt(q, "description"), txt(q, "workflow_state") != "unpublished", q.get("identifier") or d, graded=True, quiz=d)
    quizzes = {i["quiz"]: i for i in items if i.get("quiz")}
    qti = [x for x in names if x.endswith(".xml.qti")] or [x for x in names if x.endswith("assessment_qti.xml")] or cc_quiz
    for n in sorted(qti):
        root = xml(n)
        if root is None: continue
        stem = n.rsplit("/", 1)[-1].split(".")[0] if n.endswith(".qti") else n.rsplit("/", 1)[0]
        parent = quizzes.get(stem)
        top = next((e for e in root.iter() if e.tag in ("assessment", "objectbank")), None)
        bank = next((txt(f, "fieldentry") for f in root.iter("qtimetadatafield") if txt(f, "fieldlabel") == "bank_title"), "")
        for k, q in enumerate(root.iter("item"), 1):
            h = "\n".join(m.text for m in q.iter("mattext") if m.text and ("html" in (m.get("texttype") or "") or "<" in m.text))
            if h.strip(): add(f"question:{stem}:{k}", "Quiz question", f'{parent["title"] if parent else bank or (top.get("title") if top is not None else "") or "Question bank"}, question {k}', h, parent["published"] if parent else True, f"{stem}:{k}", graded=True, parent=parent and parent["id"], bank=not parent and (top is None or top.tag == "objectbank"))
    placed, linked, mm = {}, set(), xml("course_settings/module_meta.xml")
    for m in (mm.findall("module") if mm is not None else []):
        mp = txt(m, "workflow_state", "active") != "unpublished"
        for i in m.iter("item"):
            ref, ok = txt(i, "identifierref"), mp and txt(i, "workflow_state", "active") != "unpublished"
            if ref in filerefs: linked.add((filerefs[ref], txt(m, "title"), ok))
            placed[ref] = placed.get(ref) or (txt(m, "title") if ok else "")
    for i in items: i["module"] = placed.get(i["id"]) or placed.get(i.get("parent")) or ""; i["_mod"] = mm is not None
    tracks = xml("course_settings/media_tracks.xml") if "course_settings/media_tracks.xml" in S else None
    caps = {t.get("identifierref") for t in (tracks.iter("media") if tracks is not None else [])}
    short = lambda n: n[14:] if n.startswith("web_resources/") else n
    files = [{"path": short(n), "size": z.getinfo(n).file_size, "read": (lambda n=n: member(z, n)), "captions": any(filerefs.get(c) == n for c in caps)} for n in names if not n.endswith(("/", ".xml", ".html", ".htm", ".qti")) and not own(n) and n != "imsmanifest.xml"]
    return course, items, files, [(short(p), m, ok) for p, m, ok in linked]


def load_json(path):
    d = json.loads(pathlib.Path(path).read_text(encoding="utf-8")); items = []
    if str(d.get("schema", "")).startswith("course-architect/course"):
        items = [{"key": i["key"], "type": i["type"].title(), "title": i["title"], "html": i.get("html") or "", "published": i.get("published", True), "front": bool(i.get("front_page")),
                  "graded": i["type"] in ("assignment", "quiz"), "module": "module" if i.get("in_module") else "", "_mod": True} for i in d["items"]]
        return d.get("course") or {"name": "Course"}, items, [], []
    NAMES.update({str(k): v for k, v in (d.get("file_names") or {}).items()})
    c = d.get("course") or {}
    if c.get("syllabus_body"): items.append({"key": "syllabus", "type": "Syllabus", "title": "Syllabus", "html": c["syllabus_body"], "published": True, "front": True})
    for coll, typ, t, b in (("pages", "Page", "title", "body"), ("assignments", "Assignment", "name", "description"), ("discussions", "Discussion", "title", "message"), ("announcements", "Announcement", "title", "message"), ("quizzes", "Quiz", "title", "description")):
        for i in d.get(coll) or []:
            if coll == "assignments" and (i.get("quiz_id") or i.get("discussion_topic")): continue
            items.append({"key": f"{typ.lower()}:{i.get('url') or i.get('id')}" if coll == "pages" else f"{typ.lower()}:{i.get('id')}", "type": typ, "title": i.get(t) or "Untitled", "html": i.get(b) or "", "published": True, "front": bool(i.get("front_page")), "graded": coll in ("assignments", "quizzes"), "module": "reachable" if i.get("visible") else "", "_mod": True})
            for k, q in enumerate(i.get("questions") or [], 1):
                h = "\n".join(filter(None, [q.get("question_text")] + [a.get("text") for a in q.get("answers") or [] if "<" in str(a.get("text"))]))
                items.append({"key": f"question:{i.get('id')}:{k}", "type": "Quiz question", "title": f"{i.get(t)}, question {k}", "html": h, "published": True, "graded": True, "module": "reachable" if i.get("visible") else "", "_mod": True})
    for q in d.get("new_quizzes") or []:
        for k, raw in enumerate(q.get("items") or [], 1):
            try: e = json.loads(raw) if isinstance(raw, str) else raw
            except ValueError: continue
            parts = [e.get("item_body") or ""] + [str(x.get("item_body") or x.get("itemBody") or "") for x in ((e.get("interaction_data") or {}).get("choices") or []) if isinstance(x, dict)]
            items.append({"key": f"newquiz:{q.get('assignment_id')}:{k}", "type": "Quiz question", "title": f"{q.get('title')}, question {k}", "html": "\n".join(parts), "published": True, "graded": True, "module": "reachable" if q.get("visible") else "", "_mod": True})
    return {"name": c.get("name", "Course"), "code": c.get("course_code", "")}, items, [], []


def merge(exported, live):
    """Use the live version of an item when there is one. Keep drafts and anything the live pull skipped."""
    k = lambda i: (i["type"], squash(i["title"]).lower())
    seen = {k(i) for i in live}
    return live + [i for i in exported if k(i) not in seen]


def load(paths):
    course, items, files, linked, loose, live = None, [], [], [], False, []
    for p in map(pathlib.Path, paths):
        ext = p.suffix.lower()
        if ext in (".imscc", ".zip"):
            got = load_export(p)
            if got is None:
                z = opened(p); loose = True
                files += [{"path": n, "size": z.getinfo(n).file_size, "read": (lambda n=n, z=z: member(z, n)), "captions": False} for n in z.namelist() if not n.endswith("/") and not n.startswith("__MACOSX/")]
                continue
        elif ext == ".json": got = load_json(p)
        elif ext in (".html", ".htm"):
            loose = True; t = p.read_text(encoding="utf-8", errors="replace"); m = re.search(r"<body[^>]*>(.*)</body>", t, re.S | re.I)
            items.append({"key": "page:" + p.stem, "type": "Page", "title": p.stem, "html": m[1] if m else t, "published": True, "module": "", "_mod": False}); continue
        else:
            loose = True; files.append({"path": p.name, "size": p.stat().st_size, "read": p.read_bytes, "captions": False}); continue
        course = course or got[0]; files += got[2]; linked += got[3]
        if ext == ".json": live += got[1]
        else: items += got[1]
    return course or {"name": "Files"}, merge(items, live) if live else items, files, linked, loose


# ---------- putting it together ----------
def place(i):
    if not i["published"]: return 0, "Draft"
    if i.get("front"): return 3, "Syllabus" if i["type"] == "Syllabus" else "Home page"
    if i.get("bank"): return 1, "Question bank"
    reach = i.get("module") or not i.get("_mod")
    if i.get("graded") and reach: return 3, "Graded work"
    return (2, "In a module") if reach else (1, "Published, not in a module")


def when(rule, where):
    _, _, level, impact, _ = RULES[rule]
    if where == 0: return "draft"
    if level == "better": return "later"
    return "first" if (impact == 3 and where >= 2) or (level == "fail" and where == 3) else "next"


def finding(rule, detail, where, count=1, minutes=None, **target):
    t, wcag, level, impact, mins = RULES[rule]
    return {"rule": rule, "title": t, "wcag": wcag, "level": level, "when": when(rule, where), "minutes": minutes if minutes is not None else mins * count, "count": count, "detail": detail, **({"target": target} if target else {})}


def verdict(ext, info, rules, used, live):
    if not used: return "remove", "Nothing in the course links to it. Take it out of the course, and keep a copy on your computer if you want one."
    if not live: return "wait", "Only drafts use it. Fix it before you publish them."
    if not rules: return "keep", "The automatic checks found nothing. Give it a quick look."
    if "F01" in rules: return "replace", "It's a scan. Ask your library for an accessible copy, or link to the publisher's version. Only run text recognition yourself if neither exists."
    if ext == ".pdf" and info.get("pages", 99) <= 4: return "page", "It's short. Turn it into a Canvas page, which is easier to fix and reads well on a phone."
    if ext == ".pdf": return "source", "Fix the Word or PowerPoint file it came from, then export a new PDF with tags."
    if "L01" in rules: return "source", "Open it in the current app, save it in the new format, then scan it again."
    return "fix", {"docx": "Fix it in Word. Review > Check Accessibility walks you through most of it.", "pptx": "Fix it in PowerPoint with Review > Check Accessibility, or rebuild the lesson as a web page.", "xlsx": "Fix it in Excel with Review > Check Accessibility."}.get(ext[1:], "Open it and check it by hand.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--out", required=True); ap.add_argument("--images", help="save pictures that need alt text here, so someone can look at them")
    a = ap.parse_args()
    course, items, files, linked, loose = load(a.inputs)
    if not items and not any(posixpath.splitext(f["path"])[1].lower() in DOCS | AV for f in files):
        sys.exit("Nothing was checked: no pages, quizzes or documents could be read here. This is NOT a clean result.\n"
                 "Use a Canvas export (Settings > Export Course Content > Course), or attach pages and files directly." + (f"\nCouldn't read: {', '.join(SKIPPED[:5])}" if SKIPPED else ""))
    use = {}
    for i in items:
        s = BeautifulSoup(i["html"], "html.parser")
        for e in s.find_all(["a", "img", "iframe", "video", "audio", "source", "embed", "object"]):
            u = e.get("href") or e.get("src") or e.get("data")
            if u: use.setdefault(ref_name(u).lower(), []).append(i)
    have = {posixpath.basename(f["path"]).lower() for f in files}
    res_items, media, unopened = [], [], []
    for i in items:
        where, label = place(i)
        fs = []
        for f in scan_html(i["html"]):
            rule, detail = f.pop("rule"), f.pop("detail"); fs.append(finding(rule, detail, where, **f))
        for m in media_in(i["html"]):
            f = next((x for x in files if posixpath.basename(x["path"]).lower() == ref_name(m["src"]).lower()), None)
            cap = m["track"] or bool(f and f["captions"])
            media.append({"title": m["title"], "src": m["src"], "item": i["key"], "where": i["title"], "captions": "found, check accuracy" if cap else "unknown", "when": "draft" if where == 0 else "next" if cap else "first" if where >= 2 else "next", "minutes": 10 if cap else 30})
        for l in BeautifulSoup(i["html"], "html.parser").find_all("a", href=True):
            n = ref_name(l["href"])
            if n.lower() in have or not (posixpath.splitext(n)[1].lower() in DOCS or re.search(r"/files/\d+", l["href"])): continue
            unopened.append({"text": squash(l.get_text(" ")) or n, "href": l["href"], "where": i["title"], "when": "draft" if where == 0 else "next", "elsewhere": bool(re.match(r"https?://", l["href"])) and not re.search(r"/files/\d+", l["href"])})
        res_items.append({"key": i["key"], "type": i["type"], "title": i["title"], "place": label, "published": i["published"], "module": i.get("module") or "", "findings": fs, "html": i["html"]})
    res_files = []
    for f in files:
        ext = posixpath.splitext(f["path"])[1].lower()
        if ext not in DOCS: continue
        base = posixpath.basename(f["path"]).lower()
        hits = use.get(base, [])
        mods = [(m, ok) for p, m, ok in linked if p == f["path"]]
        used = sorted({h["title"] for h in hits} | {m for m, _ in mods}) or (["Given directly"] if loose else [])
        live = loose or any(ok for _, ok in mods) or any(h["published"] for h in hits)
        where = 0 if used and not live else max([3 if h.get("graded") or h.get("front") else 2 for h in hits if h["published"]] + [2] * (bool(mods) or loose) + [0])
        fs, info = scan_file(f["path"], f["read"]())
        v, why = verdict(ext, info, [x[0] for x in fs if RULES[x[0]][2] != "better"], used, live)
        page_min = {"F01": 10, "F02": 10 if info.get("pages", 99) <= 4 else 15 + 2 * info.get("pages", 5)}
        fnd = [finding(r, d, where, c, page_min.get(r)) for r, d, c in fs]
        if v == "remove":
            for x in fnd: x["when"], x["minutes"] = "remove", 0
        res_files.append({"path": f["path"], "kind": ext[1:].upper(), "size": f["size"], "info": info, "used_in": used, "verdict": v, "why": why, "findings": fnd})
    av_unused = [f["path"] for f in files if posixpath.splitext(f["path"])[1].lower() in AV and not use.get(posixpath.basename(f["path"]).lower()) and not any(p == f["path"] for p, _, _ in linked)]
    if a.images:
        d = pathlib.Path(a.images); d.mkdir(parents=True, exist_ok=True)
        need = {ref_name(x["target"]["src"]).lower() for i in res_items for x in i["findings"] if x["rule"] in ("A01", "A02", "A23") and x.get("target")}
        for f in files:
            b = posixpath.basename(f["path"])
            if b.lower() in need: (d / re.sub(r"[^\w. -]", "_", b)).write_bytes(f["read"]())
    every = [x for g in (res_items, res_files) for i in g for x in i["findings"]]
    live = [x for x in every if x["when"] in ("first", "next", "later")]
    tot = {k: sum(x["count"] for x in live if x["when"] == k) for k in ("first", "next", "later")}
    for m in media:
        if m["when"] in tot: tot[m["when"]] += 1
    tot.update(minutes=sum(x["minutes"] for x in live) + sum(m["minutes"] for m in media if m["when"] != "draft") + sum(1 for f in res_files if f["verdict"] == "remove"),
               items=sum(i["published"] for i in res_items), drafts=sum(not i["published"] for i in res_items), files=len(res_files), remove=sum(f["verdict"] == "remove" for f in res_files), media=len([m for m in media if m["when"] != "draft"]))
    res = {"schema": "canvas-accessibility/scan-1", "course": course, "scanned": datetime.date.today().isoformat(), "totals": tot, "items": res_items, "files": res_files, "media": media, "unused_media": av_unused, "unopened": unopened, "file_names": NAMES,
           "not_checked": [f"Damaged part of the export, skipped: {n}" for n in SKIPPED] + ["Whether alt text that exists is any good", "Whether captions are accurate", "Keyboard use of embedded tools, publisher platforms and quiz question types", "Colors set by a theme or a stylesheet", "Reading order in slides and PDFs", "Pages on other websites"]
           + ([] if files else ["Files linked from the course. A course export includes them; this source doesn't"])}
    pathlib.Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f'{course.get("name")}: {tot["items"]} live items, {tot["files"]} files, {tot["media"]} videos or audio clips')
    if SKIPPED: print(f"WARNING: {len(SKIPPED)} damaged parts were skipped, so this scan has gaps: {', '.join(SKIPPED[:5])}")
    if unopened: print(f"{len(unopened)} linked documents were not in this source, so nothing inside them was checked")
    print(f'Fix first {tot["first"]} | fix next {tot["next"]} | later {tot["later"]} | files nobody links to {tot["remove"]} | about {tot["minutes"] / 60:.1f} hours (planning guess)')
    for r, c in Counter(x["rule"] for x in live).most_common(): print(f'  {r} {RULES[r][0]}: {c}')


if __name__ == "__main__":
    main()
