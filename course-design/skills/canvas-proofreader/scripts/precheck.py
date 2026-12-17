#!/usr/bin/env python3
"""Deterministic pre-pass over a course_content_bundle.json.

Usage:
    python3 -I precheck.py course_content_bundle.json [--outdir proofread_work] [--tz America/Chicago]

Produces, in --outdir:
  corpus_NN.txt   reading chunks (~40K chars) for the human-style read. Extraction is
                  structure-aware: table cells are joined with " | " (so a two-cell row
                  never reads as a doubled word), list items start with "- ", images
                  become [img alt: ...], screen-reader-only spans become [sr-only: ...]
                  (hidden text still gets read aloud, so it gets proofread). Long
                  paragraphs repeated across items are replaced after their first
                  occurrence by a [repeat Rn] marker; list items, table rows, and short
                  lines are NEVER collapsed, so the reader always sees every list.
  precheck.json   machine findings: mechanical errors, template leftovers, agreement
                  slips, and cross-item consistency checks. Every finding carries the
                  item, a verbatim quote, a rule id, a tier (red / yellow / gray), and
                  whether it needs confirmation against raw HTML.
  repeats.json    every collapsed repeat block with all of its locations.

Read-only and offline: it reads the bundle and writes local files. No network.
"""
import argparse, datetime, html, json, re, sys
from collections import defaultdict, OrderedDict
from html.parser import HTMLParser
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

BLOCK = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "caption", "summary",
         "details", "section", "article", "header", "footer", "blockquote", "pre", "dt", "dd",
         "figcaption", "ul", "ol", "table", "thead", "tbody"}
HEAD = {"h1", "h2", "h3", "h4", "h5", "h6"}


class Extract(HTMLParser):
    """HTML -> list of (kind, text) lines; kind in {p, li, row, h2..h6}. Also records
    structural facts used by the consistency checks."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines, self.buf, self.kind = [], [], "p"
        self.cells, self.in_row = [], False
        self.sr_depth = 0
        self.stack = []
        self.headings, self.iframes, self.imgs, self.hrefs = [], [], [], []
        self._head_text = None

    def flush(self):
        t = re.sub(r"[ \t ​]+", " ", "".join(self.buf)).strip()
        if t:
            self.lines.append((self.kind, t))
        self.buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append((tag, "screenreader-only" in (a.get("class") or "")))
        if self.stack[-1][1]:
            self.sr_depth += 1
            self.buf.append(" [sr-only: ")
        if tag == "tr":
            self.flush(); self.in_row, self.cells = True, []
        elif tag in ("td", "th") and self.in_row:
            self.flush()
        elif tag in BLOCK:
            self.flush()
            self.kind = "li" if tag == "li" else (tag if tag in HEAD else "p")
        if tag in HEAD:
            self._head_text = [tag, "", False]
        if tag == "br":
            self.buf.append(" ")
        if tag == "img":
            alt = a.get("alt")
            self.imgs.append(alt)
            self.buf.append(f" [img alt: {alt}] " if alt is not None else " [img NO-ALT] ")
            if self._head_text is not None:
                self._head_text[2] = True
        if tag == "iframe":
            self.iframes.append(a.get("title") or "")
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])

    def handle_endtag(self, tag):
        while self.stack:
            t, sr = self.stack.pop()
            if sr:
                self.sr_depth -= 1
                self.buf.append("] ")
            if t == tag:
                break
        if tag in ("td", "th") and self.in_row:
            t = re.sub(r"[ \t ​]+", " ", "".join(self.buf)).strip()
            self.buf = []
            self.cells.append(t)
        elif tag == "tr":
            row = " | ".join(c for c in self.cells if c)
            if row:
                self.lines.append(("row", row))
            self.in_row, self.cells = False, []
        elif tag in BLOCK:
            self.flush()
            self.kind = "p"
        if tag in HEAD and self._head_text is not None:
            self.headings.append(tuple(self._head_text))
            self._head_text = None

    def handle_data(self, data):
        self.buf.append(data)
        if self._head_text is not None:
            self._head_text[1] += data


def extract(htmltext):
    e = Extract()
    e.feed(htmltext or "")
    e.flush()
    return e


# ---------------------------------------------------------------- item collection
def items_from_bundle(b):
    """Every proofreadable unit, in course order: (key, label, kind, html, meta)."""
    out = []
    c = b.get("course") or {}
    if c.get("syllabus_body"):
        out.append(("syllabus", "Syllabus", "syllabus", c["syllabus_body"],
                    {"visible": b.get("syllabus_visible", True)}))
    for p in b.get("pages", []):
        out.append((f"page:{p.get('url')}", p.get("title"), "page", p.get("body"), p))
    for a in b.get("assignments", []):
        out.append((f"assignment:{a.get('id')}", a.get("name"), "assignment",
                    a.get("description"), a))
    for d in b.get("discussions", []):
        if d.get("assignment_id"):
            continue  # graded discussions are checked once, under Assignments
        out.append((f"discussion:{d.get('id')}", d.get("title"), "discussion",
                    d.get("message"), d))
    for d in b.get("announcements", []):
        out.append((f"announcement:{d.get('id')}", d.get("title"), "announcement",
                    d.get("message"), d))
    for q in b.get("quizzes", []):
        if not q.get("assignment_id"):  # practice / ungraded quizzes: description lives here
            out.append((f"quiz:{q.get('id')}", q.get("title"), "quiz (ungraded)",
                        q.get("description"), q))
        parts = []
        for x in q.get("questions") or []:
            parts.append(f"<h4>Question {x.get('position')}</h4>{x.get('question_text') or ''}")
            for i, ans in enumerate(x.get("answers") or [], 1):
                parts.append(f"<li>Answer {i}: {ans.get('text') or ''}</li>")
                if ans.get("comments"):
                    parts.append(f"<p>Answer {i} feedback: {ans['comments']}</p>")
            for k in ("correct_comments_html", "incorrect_comments_html", "neutral_comments_html"):
                if x.get(k):
                    parts.append(f"<p>{k.split('_')[0].title()} feedback: {x[k]}</p>")
        if parts:
            out.append((f"quizq:{q.get('id')}", f"{q.get('title')} (questions)",
                        "quiz questions", "\n".join(parts), q))
    for nq in b.get("new_quizzes", []):
        txt = []
        for raw in nq.get("items") or []:
            for m in re.finditer(r'"(?:item_body|itemBody|body|feedback|text)"\s*:\s*"((?:[^"\\]|\\.)*)"', raw):
                txt.append("<p>" + json.loads('"' + m.group(1) + '"') + "</p>")
        if txt:
            out.append((f"newquiz:{nq.get('assignment_id')}", f"{nq.get('title')} (questions)",
                        "quiz questions", "\n".join(txt), nq))
    for r in b.get("rubrics", []):
        parts = []
        for c_ in r.get("criteria") or []:
            parts.append(f"<h4>{html.escape(c_.get('description') or '')}</h4>"
                         f"<p>{html.escape(c_.get('long_description') or '')}</p>")
            for rt in c_.get("ratings") or []:
                parts.append(f"<li>{rt.get('points')}: {html.escape(rt.get('description') or '')}"
                             f" | {html.escape(rt.get('long_description') or '')}</li>")
        out.append((f"rubric:{r.get('assignment')}", f"{r.get('assignment')} (rubric)", "rubric",
                    "\n".join(parts), r))
    if b.get("titles"):
        out.append(("titles", "Module, SubHeader, and item titles", "titles",
                    "\n".join(f"<li>{html.escape(t.get('kind') or '')}: "
                              f"{html.escape(t.get('text') or '')}</li>" for t in b["titles"]),
                    {"visible": True}))
    return out


# ---------------------------------------------------------------- rules
TEMPLATE_LEFTOVERS = [
    (r"note to (the )?instructor", "Instructor-only note visible to students"),
    (r"add (a )?(definition|description|content|text) here", "Template placeholder"),
    (r"\[(insert|add|your|enter)[^\]]*\]", "Bracketed placeholder"),
    (r"lorem ipsum", "Lorem ipsum filler"),
    (r"duplicate as many", "Template instruction left in"),
    (r"delete this (note|statement|text|page)", "Template instruction left in"),
    (r"\bTBD\b|\bTBA\b|\bXX+\b", "Unfilled placeholder"),
    (r"\(links to an external site\.?\)?", "Canvas link label pasted as visible text"),
    (r"\{\{[^}]+\}\}", "Unfilled template variable"),
    (r"^(untitled|title)$|[-:]\s*title$", "Placeholder title"),
]
GENERIC_IFRAME = {"", "embedded content", "youtube video player", "video", "iframe", "embed"}
NUMWORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten "
                                        "eleven twelve thirteen fourteen fifteen".split())}


def F(out, item, tier, rule, quote, why, fix=None, confirm=False):
    out.append({"item": item, "tier": tier, "rule": rule, "quote": quote[:300], "why": why,
                "fix": fix, "confirm_in_html": confirm})


def line_rules(label, kind, lines, out):
    for lk, t in lines:
        low = t.lower()
        for pat, why in TEMPLATE_LEFTOVERS:
            if re.search(pat, low if pat.startswith("^") is False else low.strip()):
                F(out, label, "red", "template-leftover", t, why)
        if "[sr-only:" in t and re.search(r"\[sr-only:[^\]]*[A-Za-z]{3,}[^\]]*\]", t):
            m = re.search(r"\[sr-only:([^\]]*)\]", t)
            if m and not re.fullmatch(r"\s*(links? to an external site\.?|opens in a new tab\.?)\s*",
                                      m.group(1).strip().lower()):
                F(out, label, "yellow", "hidden-text", t,
                  "Screen-reader-only text is read aloud; make sure it is intentional and correct",
                  confirm=True)
        if lk == "row":
            cells = [c.strip() for c in t.split("|")]
            for c in cells:
                if re.match(r"^[;,.:]\s", c):
                    F(out, label, "red", "stray-leading-punct", c, "Cell starts with stray punctuation",
                      confirm=True)
            continue
        if re.match(r"^[;,.:]\s+\w", t):
            F(out, label, "red", "stray-leading-punct", t, "Line starts with stray punctuation",
              confirm=True)
        for m in re.finditer(r"\b(\w+)\s+\1\b", t, re.I):
            if m.group(1).lower() in {"had", "that", "is", "bye", "very", "ha", "so"}:
                continue
            F(out, label, "red", "doubled-word", t[max(0, m.start()-40):m.end()+40],
              f"Doubled word \"{m.group(1)}\"", confirm=True)
        for m in re.finditer(r"\w\s+(?:[,;:!?]|\.(?=\s|$))", t):
            F(out, label, "red", "space-before-punct", t[max(0, m.start()-40):m.end()+30],
              "Space before punctuation", confirm=True)
        for m in re.finditer(r"\b[a-z]{2,}[.!?][A-Z][a-z]{2,}", t):
            if re.search(r"https?://|www\.|\.(com|edu|org|gov|net)", t[max(0, m.start()-30):m.end()+5]):
                continue
            F(out, label, "red", "missing-space", t[max(0, m.start()-40):m.end()+30],
              "No space after sentence end", confirm=True)
        if re.search(r"[a-z]\.\.\.?[a-z]", t) and "..." in t:
            F(out, label, "yellow", "ellipsis-join", t, "Ellipsis used to join two sentences")
        if t.count("(") != t.count(")"):
            F(out, label, "red", "unbalanced-paren", t, "Parentheses do not balance on this line",
              confirm=True)
        if re.search(r",,|;;|\s\.\s*$", t):
            F(out, label, "red", "doubled-punct", t, "Doubled or detached punctuation", confirm=True)
        for m in re.finditer(r"\b(MLO|CLO|SLO)\s+\d+(\.\d+)?[a-z]?(?:,|\s+and|\s+to|\s+through|\s*[–-]\s*\d)", t):
            F(out, label, "red", "objective-agreement", t[max(0, m.start()-30):m.end()+20],
              f"Singular \"{m.group(1)}\" before more than one objective",
              re.sub(r"\b(MLO|CLO|SLO)\s", r"\1s ", t[m.start():m.end()], count=1))
        for m in re.finditer(r"\b(MLO|CLO|SLO)s\s+\d+(\.\d+)?[a-z]?\s*\)", t):
            F(out, label, "red", "objective-agreement", t[max(0, m.start()-30):m.end()+5],
              f"Plural \"{m.group(1)}s\" before one objective",
              re.sub(r"\b(MLO|CLO|SLO)s\s", r"\1 ", t[m.start():m.end()], count=1))
        for m in re.finditer(r"\b(a|an)\s+([A-Za-z]+)", t):
            art, w = m.group(1).lower(), m.group(2)
            wl = w.lower()
            if w.isupper() and len(w) > 1:
                continue  # acronyms (a SAN / an SSD) depend on pronunciation - leave to the reader
            else:
                vowel_sound = wl[0] in "aeiou" and not re.match(r"(u[bcfhjkqrstn][aeiou]|uni|use|usu|eu|one|once)", wl)
                vowel_sound = vowel_sound or re.match(r"(hour|honest|honor|heir)", wl) is not None
            if art == "a" and vowel_sound and len(w) > 1 and not re.fullmatch(r"[A-Z]", w):
                F(out, label, "yellow", "article", t[max(0, m.start()-30):m.end()+30],
                  f"\"a {w}\" - check the article", confirm=True)
            if art == "an" and not vowel_sound:
                F(out, label, "yellow", "article", t[max(0, m.start()-30):m.end()+30],
                  f"\"an {w}\" - check the article", confirm=True)


def spelling_candidates(units, out):
    """Optional: flag words a dictionary does not know. Words used 3+ times across the
    course are treated as course vocabulary (product names, acronyms, jargon), so the
    list stays short. Every hit is a candidate for the reader to confirm, never a
    finding on its own."""
    try:
        from spellchecker import SpellChecker
    except ImportError:
        return False
    sp = SpellChecker()
    freq, where = defaultdict(int), defaultdict(list)
    for key, label, kind, body, meta in units:
        for _, t in extract(body).lines:
            t = re.sub(r"https?://\S+|\S+@\S+|\[img alt:[^\]]*\]", " ", t)
            for w in re.findall(r"(?<![\w'’-])[A-Za-z][a-z]{2,}(?![\w'’-])", t):
                freq[w.lower()] += 1
                if len(where[w.lower()]) < 3:
                    where[w.lower()].append((label, t))
    unknown = sp.unknown([w for w, n in freq.items() if n < 3])
    for w in sorted(unknown):
        for label, t in where[w][:2]:
            i = t.lower().find(w)
            F(out, label, "yellow", "spelling-candidate", t[max(0, i-40):i+len(w)+40],
              f"\"{w}\" is not in the dictionary - confirm or fix"
              + (f" (did you mean \"{sp.correction(w)}\"?)" if sp.correction(w) not in (None, w) else ""),
              confirm=True)
    return True


def structure_rules(label, ex, out):
    last = 1
    for tag, text, has_img in ex.headings:
        lvl = int(tag[1])
        if lvl == 1:
            F(out, label, "gray", "a11y-h1", text or "(h1)", "H1 inside content (Canvas uses H1 for the page title)")
        if lvl > last + 1:
            F(out, label, "gray", "a11y-heading-skip", text or f"({tag})", f"Heading jumps to {tag.upper()}")
        if not text.strip():
            F(out, label, "gray", "a11y-empty-heading", f"({tag})",
              "Heading with an image only" if has_img else "Empty heading")
        last = lvl
    for t in ex.iframes:
        if t.strip().lower() in GENERIC_IFRAME:
            F(out, label, "gray", "a11y-iframe-title", t or "(no title)",
              "Embed title does not say what it is; screen readers announce this title")
    for alt in ex.imgs:
        if alt is None:
            F(out, label, "gray", "a11y-img-alt", "(image without alt)", "Image has no alt attribute")
        elif re.search(r"\.(png|jpe?g|gif|svg)$", alt or "", re.I):
            F(out, label, "gray", "a11y-img-alt", alt, "Alt text is a file name")


# ---------------------------------------------------------------- consistency (deterministic)
def consistency(b, out, tz):
    pages = {p.get("url"): p for p in b.get("pages", [])}
    all_page_urls = set(b.get("all_page_urls") or pages.keys())
    asg = {str(a.get("id")): a for a in b.get("assignments", [])}
    quizzes = {str(q.get("id")): q for q in b.get("quizzes", [])}
    titles = {(p.get("title") or "").strip().lower() for p in b.get("pages", [])}
    titles |= {(a.get("name") or "").strip().lower() for a in b.get("assignments", [])}
    zone = ZoneInfo(tz) if (ZoneInfo and tz) else None
    course_codes = defaultdict(set)

    for key, label, kind, body, meta in items_from_bundle(b):
        text = " ".join(t for _, t in extract(body).lines)
        # 1. stated points vs Canvas points
        if kind == "assignment":
            for m in re.finditer(r"worth\s+(\d+(?:\.\d+)?)\s+points?", text, re.I):
                pp = meta.get("points_possible")
                if pp is not None and float(m.group(1)) != float(pp):
                    F(out, label, "red", "points-mismatch", m.group(0),
                      f"Text says {m.group(1)} points; Canvas is set to {pp:g}")
            # 2. stated due date vs Canvas due date (date part only, course time zone)
            due = meta.get("due_at")
            if due and zone:
                d_local = datetime.datetime.fromisoformat(due.replace("Z", "+00:00")).astimezone(zone)
                first = re.search(r"Due Dates?\s*:?\s*(\w+day),\s+([A-Z][a-z]+ \d{1,2}, \d{4})", text)
                if first:
                    stated = datetime.datetime.strptime(first.group(2), "%B %d, %Y").date()
                    if stated != d_local.date():
                        F(out, label, "red", "due-mismatch", first.group(0),
                          f"Text says {stated:%b %d}; Canvas due date is {d_local:%a %b %d, %I:%M %p} ({tz})")
        for m in re.finditer(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\s+"
                             r"([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})", text):
            try:
                dt = datetime.datetime.strptime(f"{m.group(2)} {m.group(3)} {m.group(4)}", "%B %d %Y")
            except ValueError:
                continue
            if dt.strftime("%A") != m.group(1):
                F(out, label, "red", "weekday-mismatch", m.group(0),
                  f"{m.group(2)} {m.group(3)}, {m.group(4)} is a {dt.strftime('%A')}")
        # 3. stated question count vs actual
        qid = str(meta.get("quiz_id") or (meta.get("id") if kind.startswith("quiz") else ""))
        q = quizzes.get(qid)
        if q and q.get("question_count") is not None:
            for m in re.finditer(r"\b(\d+|" + "|".join(NUMWORDS) + r")[- ](?:question|item|prompt)s?\b"
                                 r"|expect\s+(\d+|" + "|".join(NUMWORDS) + r")\s+(?:\w+\s+)?(?:questions|items|prompts)",
                                 text, re.I):
                n = (m.group(1) or m.group(2) or "").lower()
                n = int(n) if n.isdigit() else NUMWORDS.get(n)
                if n is not None and n != q["question_count"]:
                    F(out, label, "red", "count-mismatch", m.group(0),
                      f"Text says {n}; the quiz has {q['question_count']} questions")
        # 4. internal links to missing or unpublished content
        for href in extract(body).hrefs:
            m = re.search(r"/courses/\d+/pages/([^/?#\"]+)", href)
            if m:
                slug = m.group(1)
                if slug not in all_page_urls:
                    F(out, label, "red", "broken-internal-link", href.split("?")[0],
                      "Links to a course page that does not exist")
                elif slug not in pages:
                    F(out, label, "yellow", "link-to-unpublished", href.split("?")[0],
                      "Links to an unpublished page (students get an error)")
            m = re.search(r"/courses/\d+/assignments/(\d+)", href)
            if m and m.group(1) not in asg:
                F(out, label, "red", "broken-internal-link", href.split("?")[0],
                  "Links to an assignment that does not exist or is unpublished")
        # 5. referenced titles ("Module 3 Content: X") must exist
        for m in re.finditer(r"(Module \d+ [A-Z][A-Za-z ]{2,39}:\s+"
                             r"[A-Z][^.;\n]{3,80}?)(?=[.;,]\s|\s+(?:has|and|covers|explains|for|before|first|"
                             r"if|is|to|with|alongside)\b|$)", text):
            ref = m.group(1).strip()
            short = re.sub(r"^Module (\d+) ", r"M\1 ", ref).lower()
            if ref.lower() not in titles and short not in titles and \
                    not any(t.startswith(short) or t.startswith(ref.lower()) for t in titles):
                F(out, label, "yellow", "title-reference", ref,
                  "Refers to an item title that does not match any page or assignment", confirm=True)
        # 6. identifier variants (course code written more than one way)
        for m in re.finditer(r"\b([A-Z]{4})\s?(\d{4})([.\-\s]?)(\d{3})?\b", text):
            course_codes[f"{m.group(1)} {m.group(2)}"].add(m.group(0))
    for base_code, forms in course_codes.items():
        if len({f for f in forms if re.search(r"\d{4}[.\-\s]\d{3}", f)}) > 1:
            F(out, "Course-wide", "red", "identifier-variant", " / ".join(sorted(forms)),
              f"{base_code} section number is written more than one way")


# ---------------------------------------------------------------- corpus
def build_corpus(units, outdir, chunk=40000):
    seen, repeats = {}, OrderedDict()
    blocks = []
    for n, (key, label, kind, body, meta) in enumerate(units):
        ex = extract(body)
        vis = "" if meta.get("visible", True) else " [PUBLISHED BUT UNREACHABLE]"
        origin = " [TEMPLATE]" if meta.get("origin") == "template" else ""
        lines = [f"### [{n}] {kind}: {label}{vis}{origin}"]
        for lk, t in ex.lines:
            collapsible = lk == "p" and len(t) >= 160
            if collapsible and t in seen:
                rid = seen[t]
                repeats[rid]["locations"].append(label)
                lines.append(f"[repeat {rid}: same paragraph as in \"{repeats[rid]['first']}\"]")
                continue
            if collapsible:
                rid = f"R{len(seen)+1}"
                seen[t] = rid
                repeats[rid] = {"text": t, "first": label, "locations": [label]}
            prefix = {"li": "- ", "row": "| "}.get(lk, "## " if lk.startswith("h") else "")
            lines.append(prefix + t)
        blocks.append("\n".join(lines))
    chunks, cur = [], ""
    for blk in blocks:
        if cur and len(cur) + len(blk) > chunk:
            chunks.append(cur); cur = ""
        cur += ("\n\n" if cur else "") + blk
    if cur:
        chunks.append(cur)
    for i, c in enumerate(chunks, 1):
        (outdir / f"corpus_{i:02d}.txt").write_text(c, encoding="utf-8")
    (outdir / "repeats.json").write_text(json.dumps(
        {k: v for k, v in repeats.items() if len(v["locations"]) > 1}, indent=1), encoding="utf-8")
    return len(chunks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("--outdir", default="proofread_work")
    ap.add_argument("--tz", default=None, help="Course time zone, e.g. America/Chicago "
                    "(defaults to the course's time_zone field)")
    a = ap.parse_args()
    b = json.loads(Path(a.bundle).read_text(encoding="utf-8"))
    tz = a.tz or (b.get("course") or {}).get("time_zone") or "America/Chicago"
    outdir = Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    units = items_from_bundle(b)
    findings = []
    for key, label, kind, body, meta in units:
        ex = extract(body)
        line_rules(label, kind, ex.lines, findings)
        if kind not in ("rubric", "titles", "quiz questions"):
            structure_rules(label, ex, findings)
    consistency(b, findings, tz)
    if not spelling_candidates(units, findings):
        print("note: pyspellchecker not installed - spelling candidates skipped "
              "(pip install --break-system-packages pyspellchecker)", file=sys.stderr)
    # de-duplicate identical findings
    uniq, seen = [], set()
    for f in findings:
        k = (f["item"], f["rule"], f["quote"])
        if k not in seen:
            seen.add(k); uniq.append(f)
    (outdir / "precheck.json").write_text(json.dumps(uniq, indent=1), encoding="utf-8")
    n = build_corpus(units, outdir)
    tiers = defaultdict(int)
    for f in uniq:
        tiers[f["tier"]] += 1
    print(f"{len(units)} units -> {n} corpus chunks; precheck findings: "
          f"{tiers['red']} red, {tiers['yellow']} yellow, {tiers['gray']} gray "
          f"({sum(1 for f in uniq if f['confirm_in_html'])} need HTML confirmation)", file=sys.stderr)


if __name__ == "__main__":
    main()
