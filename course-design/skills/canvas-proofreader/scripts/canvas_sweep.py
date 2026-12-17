#!/usr/bin/env python3
"""Pull the student-visible published content from a Canvas course into one JSON bundle.

Usage:
    python3 canvas_sweep.py COURSE_ID [--base-url https://school.instructure.com] [--out course_content_bundle.json]

Covers: pages (with bodies), syllabus, assignment descriptions, discussion/announcement
prompts, quiz descriptions AND quiz questions/answers/feedback (classic quizzes, practice
quizzes included; New Quizzes items via the quiz API), rubric criteria and rating text,
module/SubHeader/item titles, modules (incl. items), and navigation tabs. Computes real
student reachability for every item: published AND (in a published module item, or its
nav tab is student-visible, or it is the course front page). Unpublished drafts are
dropped; published-but-unreachable items are kept with visible=false so the report can
list them in their own section (they are still proofread).

Also extracts every external URL (a/img/iframe src+href, and module external-URL
items) from STUDENT-VISIBLE content, deduplicated with the list of items each appears
in, into bundle["external_links"] - input for the report's manual link checklist.
Links are extracted and located only, never fetched or verified.

Reads CANVAS_TOKEN and CANVAS_BASE_URL from the environment, or from a .env / .env.txt
file in the current directory or next to this skill. The token is used only as a bearer
header. It is never printed, and it is redacted from error output. Read-only: this
script performs GET requests exclusively (to the Canvas API only - external links are
never requested).

A content type that errors (404, no permission) is recorded in the bundle's
"skipped" list instead of killing the run.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

STDERR = sys.stderr


def load_dotenv_candidates():
    here = Path(__file__).resolve()
    dirs = [Path.cwd(), here.parent, here.parent.parent]
    for d in dirs:
        for name in (".env", ".env.txt"):
            p = d / name
            if p.is_file():
                yield p


def load_env():
    env = dict(os.environ)
    for p in load_dotenv_candidates():
        try:
            for line in p.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, _, v = line.partition("=")
                env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
        except OSError:
            continue
    return env.get("CANVAS_TOKEN"), env.get("CANVAS_BASE_URL")


class Redactor:
    def __init__(self, token):
        self.token = token

    def clean(self, text):
        return text.replace(self.token, "[REDACTED]") if self.token else text


class CanvasError(Exception):
    pass


def get_json(url, token, redact, tries=6):
    for t in range(tries):
        try:
            return _get_json_once(url, token, redact)
        except CanvasError as e:
            if ("HTTP 403" in str(e) and "Rate Limit" in str(e)) or "HTTP 429" in str(e):
                time.sleep(2 * (t + 1))
                continue
            raise
    raise CanvasError(redact.clean(f"Throttled on {url}"))


def _get_json_once(url, token, redact):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8")), resp.headers.get("Link", "")
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")[:300]
        except Exception:
            pass
        raise CanvasError(redact.clean(f"HTTP {e.code} on {url}: {body}")) from None
    except urllib.error.URLError as e:
        raise CanvasError(redact.clean(f"Network error on {url}: {e.reason}")) from None


def next_link(link_header):
    for part in link_header.split(","):
        m = re.search(r'<([^>]+)>;\s*rel="next"', part)
        if m:
            return m.group(1)
    return None


def get_paginated(url, token, redact):
    items = []
    while url:
        data, link = get_json(url, token, redact)
        if not isinstance(data, list):
            return data
        items.extend(data)
        url = next_link(link)
    return items


URL_ATTR_RE = re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)


def extract_links(html, base_host):
    """External http(s) URLs in an HTML body (skips the Canvas host itself)."""
    urls = []
    for u in URL_ATTR_RE.findall(html or ""):
        if not re.match(r"^https?://", u, re.I):
            continue
        try:
            host = urllib.parse.urlparse(u).hostname or ""
        except ValueError:
            continue
        if base_host and host.lower() == base_host.lower():
            continue
        urls.append(u)
    return urls


def tab_visible(tabs, tab_id):
    """A nav tab is student-visible when it exists, is not hidden, and its
    visibility is public/members."""
    for t in tabs or []:
        if t.get("id") == tab_id:
            if t.get("hidden") is True:
                return False
            vis = t.get("visibility")
            if vis and vis not in ("public", "members"):
                return False
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("course_id")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--out", default="course_content_bundle.json")
    ap.add_argument("--template-modules", default="",
                    help="Comma-separated module names that came from an institutional "
                         "template (e.g. 'Student Resources'); their findings are routed "
                         "to the report's 'Send upstream' section.")
    args = ap.parse_args()

    token, env_base = load_env()
    base = (args.base_url or env_base or "").rstrip("/")
    if not token:
        raise SystemExit(
            "No Canvas token found. Set CANVAS_TOKEN in the environment or in a "
            ".env / .env.txt file. Do not paste the token into chat."
        )
    if not base:
        raise SystemExit("No base URL. Set CANVAS_BASE_URL or pass --base-url.")

    redact = Redactor(token)
    api = f"{base}/api/v1/courses/{args.course_id}"
    bundle = {"course": None, "pages": [], "assignments": [], "discussions": [],
              "announcements": [], "quizzes": [], "modules": [], "tabs": [],
              "tab_visibility": {}, "unreachable_published": [], "skipped": []}

    def attempt(label, fn):
        print(f"Fetching {label}...", file=STDERR)
        try:
            return fn()
        except CanvasError as e:
            print(f"  SKIPPED {label}: {e}", file=STDERR)
            bundle["skipped"].append({"what": label, "why": str(e)[:200]})
            return None

    # Course metadata + syllabus body.
    bundle["course"] = attempt(
        "course + syllabus",
        lambda: get_json(f"{api}?include[]=syllabus_body", token, redact)[0],
    )

    # Navigation tabs -> student visibility per content type.
    tabs = attempt("navigation tabs",
                   lambda: get_paginated(f"{api}/tabs?per_page=100", token, redact)) or []
    bundle["tabs"] = tabs
    tv = {tid: tab_visible(tabs, tid)
          for tid in ("pages", "assignments", "discussions", "quizzes",
                      "announcements", "syllabus", "modules")}
    bundle["tab_visibility"] = tv

    # Modules (with items) -> which content is reachable through published modules.
    m = attempt("modules (with items)",
                lambda: get_paginated(f"{api}/modules?include[]=items&per_page=100",
                                      token, redact))
    if m is not None:
        bundle["modules"] = m
    mod_page_urls, mod_content_ids = set(), set()
    for mod in bundle["modules"]:
        if not mod.get("published"):
            continue
        for it in mod.get("items") or []:
            if not it.get("published"):
                continue
            if it.get("type") == "Page" and it.get("page_url"):
                mod_page_urls.add(it["page_url"])
            elif it.get("content_id") is not None:
                mod_content_ids.add(str(it["content_id"]))

    course = bundle["course"] or {}
    front_page_url = None
    if course.get("default_view") == "wiki":
        # front page slug is found among pages below

        pass

    # Pages: list, then each body (the list endpoint omits bodies).
    # One paginated request returns every page WITH its body (include[]=body); fall back
    # to single GETs only for pages whose body did not come back.
    pages = attempt(
        "page list",
        lambda: get_paginated(f"{api}/pages?per_page=100&include[]=body", token, redact),
    ) or []
    # The list endpoint does not always flag the front page; ask for it directly.
    fp = attempt("front page", lambda: get_json(f"{api}/front_page", token, redact)[0])
    if fp and fp.get("url"):
        front_page_url = fp["url"]
    bundle["all_page_urls"] = [p.get("url") for p in pages]  # incl. drafts, for link checks
    for p in pages:
        if p.get("front_page"):
            front_page_url = p.get("url")
    for p in pages:
        if not p.get("published"):
            continue  # drafts are out of scope entirely
        full = p
        if full.get("body") is None:
            slug = urllib.parse.quote(str(p.get("url", "")), safe="")
            full = attempt(
                f"page '{p.get('title', slug)}'",
                lambda s=slug: get_json(f"{api}/pages/{s}", token, redact)[0],
            )
            time.sleep(0.25)
        if full:
            in_mod = tv.get("modules") and full.get("url") in mod_page_urls
            is_front = (course.get("default_view") == "wiki"
                        and full.get("url") == front_page_url)
            full["visible"] = bool(in_mod or tv.get("pages") or is_front)
            bundle["pages"].append(full)

    def mark(items, tab_id, id_key="id"):
        kept = []
        for it in items or []:
            if not it.get("published"):
                continue
            in_mod = tv.get("modules") and str(it.get(id_key)) in mod_content_ids
            it["visible"] = bool(in_mod or tv.get(tab_id))
            kept.append(it)
        return kept

    a = attempt("assignments",
                lambda: get_paginated(f"{api}/assignments?per_page=100", token, redact))
    if a is not None:
        bundle["assignments"] = mark(a, "assignments")

    d = attempt("discussion topics",
                lambda: get_paginated(f"{api}/discussion_topics?per_page=100", token, redact))
    if d is not None:
        bundle["discussions"] = mark(d, "discussions")

    ann = attempt("announcements",
                  lambda: get_paginated(
                      f"{api}/discussion_topics?only_announcements=true&per_page=100",
                      token, redact))
    if ann is not None:
        bundle["announcements"] = mark(ann, "announcements")

    q = attempt("quizzes",
                lambda: get_paginated(f"{api}/quizzes?per_page=100", token, redact))
    if q is not None:
        bundle["quizzes"] = mark(q, "quizzes")

    # Quiz QUESTIONS (classic quizzes): question text, answer text, and every feedback
    # comment students see. Practice quizzes are included - they are published and
    # student-facing even though they are not assignments. Needs teacher-level read.
    for qz in bundle["quizzes"]:
        qs = attempt(f"questions for quiz '{qz.get('title')}'",
                     lambda i=qz.get("id"): get_paginated(
                         f"{api}/quizzes/{i}/questions?per_page=100", token, redact))
        qz["questions"] = [{
            "position": x.get("position"),
            "question_name": x.get("question_name"),
            "question_text": x.get("question_text"),
            "correct_comments_html": x.get("correct_comments_html") or x.get("correct_comments"),
            "incorrect_comments_html": x.get("incorrect_comments_html") or x.get("incorrect_comments"),
            "neutral_comments_html": x.get("neutral_comments_html") or x.get("neutral_comments"),
            "answers": [{"text": a.get("html") or a.get("text"),
                         "comments": a.get("comments_html") or a.get("comments")}
                        for a in (x.get("answers") or [])],
        } for x in (qs or [])]

    # New Quizzes live in a separate API keyed by the assignment id. Items carry the
    # stem (item_body), choices, and feedback inside entry.*; keep them as raw JSON
    # strings so nothing is silently dropped, and let the reading pass extract text.
    new_quiz_assignments = [a for a in bundle["assignments"]
                            if "external_tool" in (a.get("submission_types") or [])
                            and a.get("is_quiz_lti_assignment")]
    bundle["new_quizzes"] = []
    for a in new_quiz_assignments:
        items = attempt(f"New Quiz items for '{a.get('name')}'",
                        lambda i=a.get("id"): get_paginated(
                            f"{base}/api/quiz/v1/courses/{args.course_id}/quizzes/{i}/items",
                            token, redact))
        bundle["new_quizzes"].append({"assignment_id": a.get("id"), "title": a.get("name"),
                                      "visible": a.get("visible"),
                                      "items": [json.dumps(it.get("entry", it))[:20000]
                                                for it in (items or [])]})

    # Rubric text students read: criterion names, long descriptions, and every rating
    # label and description. Comes embedded in the assignment objects.
    bundle["rubrics"] = []
    for a in bundle["assignments"]:
        if a.get("rubric"):
            bundle["rubrics"].append({
                "assignment": a.get("name"), "visible": a.get("visible"),
                "criteria": [{"description": c.get("description"),
                              "long_description": c.get("long_description"),
                              "ratings": [{"points": r.get("points"),
                                           "description": r.get("description"),
                                           "long_description": r.get("long_description")}
                                          for r in (c.get("ratings") or [])]}
                             for c in a["rubric"]]})

    # Titles are student-visible text too: module names, SubHeaders, item titles.
    bundle["titles"] = []
    for mod in bundle["modules"]:
        if not mod.get("published"):
            continue
        bundle["titles"].append({"kind": "Module", "text": mod.get("name")})
        for it in mod.get("items") or []:
            if it.get("published"):
                bundle["titles"].append({"kind": it.get("type"), "text": it.get("title"),
                                         "module": mod.get("name")})

    # Provenance: mark items that came from an institutional template so their
    # findings can be routed upstream (the template owner fixes them once for everyone).
    tmpl_mods = {s.strip().lower() for s in (args.template_modules or "").split(",") if s.strip()}
    tmpl_pages, tmpl_ids = set(), set()
    for mod in bundle["modules"]:
        if (mod.get("name") or "").strip().lower() in tmpl_mods:
            for it in mod.get("items") or []:
                if it.get("page_url"):
                    tmpl_pages.add(it["page_url"])
                if it.get("content_id") is not None:
                    tmpl_ids.add(str(it["content_id"]))
    for p in bundle["pages"]:
        p["origin"] = "template" if p.get("url") in tmpl_pages else "course"
    for coll in ("assignments", "discussions", "quizzes"):
        for it in bundle[coll]:
            it["origin"] = "template" if str(it.get("id")) in tmpl_ids else "course"

    # Syllabus visibility: the Syllabus nav tab.
    if course.get("syllabus_body") is not None:
        bundle["syllabus_visible"] = bool(tv.get("syllabus"))

    # External links from student-visible content -> manual link checklist.
    # url -> sorted unique list of "Type: Title" locations. Never fetched.
    base_host = urllib.parse.urlparse(base).hostname or ""
    linkmap = {}

    def collect(html, location):
        for u in extract_links(html, base_host):
            linkmap.setdefault(u, set()).add(location)

    if course.get("syllabus_body") is not None and bundle.get("syllabus_visible"):
        collect(course.get("syllabus_body"), "Syllabus: Course Syllabus")
    for p in bundle["pages"]:
        if p.get("visible"):
            collect(p.get("body"), f"Page: {p.get('title')}")
    for coll, typ, key, body_key in (
            ("assignments", "Assignment", "name", "description"),
            ("discussions", "Discussion", "title", "message"),
            ("announcements", "Announcement", "title", "message"),
            ("quizzes", "Quiz", "title", "description")):
        for it in bundle[coll]:
            if it.get("visible"):
                collect(it.get(body_key), f"{typ}: {it.get(key)}")
    if tv.get("modules"):
        for mod in bundle["modules"]:
            if not mod.get("published"):
                continue
            for it in mod.get("items") or []:
                if it.get("published") and it.get("external_url"):
                    collect(f'<a href="{it["external_url"]}"></a>',
                            f"Module: {mod.get('name')} > {it.get('title')}")
    bundle["external_links"] = [
        {"url": u, "found_in": sorted(locs)} for u, locs in sorted(linkmap.items())
    ]

    # Convenience list for the report's "published but unreachable" section.
    for coll, typ, key in (("pages", "Page", "title"), ("assignments", "Assignment", "name"),
                           ("discussions", "Discussion", "title"), ("quizzes", "Quiz", "title"),
                           ("announcements", "Announcement", "title")):
        for it in bundle[coll]:
            if not it.get("visible"):
                bundle["unreachable_published"].append({"type": typ, "title": it.get(key)})
    if course.get("syllabus_body") is not None and not bundle.get("syllabus_visible"):
        bundle["unreachable_published"].append({"type": "Syllabus", "title": "Course Syllabus"})

    out = Path(args.out)
    out.write_text(json.dumps(bundle, indent=1))

    n_vis = sum(1 for c in ("pages", "assignments", "discussions", "announcements", "quizzes")
                for it in bundle[c] if it.get("visible"))
    print(
        f"Wrote {out} - {len(bundle['pages'])} pages, {len(bundle['assignments'])} "
        f"assignments, {len(bundle['discussions'])} discussions, "
        f"{len(bundle['announcements'])} announcements, {len(bundle['quizzes'])} quizzes "
        f"(all published; {n_vis} student-visible, "
        f"{len(bundle['unreachable_published'])} published-but-unreachable), "
        f"{len(bundle['modules'])} modules, "
        f"{len(bundle['external_links'])} unique external links (listed, not checked), "
        f"{len(bundle['skipped'])} skipped",
        file=STDERR,
    )
    print(
        "Reminder: delete this bundle after the report passes its self-check.",
        file=STDERR,
    )


if __name__ == "__main__":
    main()
