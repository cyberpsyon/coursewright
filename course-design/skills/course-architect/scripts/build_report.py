#!/usr/bin/env python3
"""course-architect: build the self-contained interactive HTML review report.

Inputs:
  findings.json  - authored by the reviewer (schema in references/report-spec.md)
  [auto.json]    - optional automated findings (course_checks.py output or the in-page analyzer's
                   CA.findings saved as JSON: {"a11y": [...], "structure": [...]})
Usage:
  python3 -I build_report.py findings.json [--auto auto.json] --out report.html

Computes the QM-aligned estimate (points of Met checks, Essentials met; needs all applicable
Essentials and at least 85% of the points possible, rounded up: 86 of 101),
the OSCQR view (worst status of the checks mapped to each standard), priorities, and renders
assets/report-template.html. Standard library only.
"""
import argparse
import html
import json
import math
import os

# check id -> (QM standard number, points, essential, [OSCQR standards])
QM = {
    "CA-1.1": ("1.1", 3, True, [1, 2]), "CA-1.2": ("1.2", 3, True, [2, 3, 7]), "CA-1.3": ("1.3", 2, False, [39]),
    "CA-1.4": ("1.4", 2, False, [5, 44]), "CA-1.5": ("1.5", 2, False, [13]), "CA-1.6": ("1.6", 1, False, [11, 12]),
    "CA-1.7": ("1.7", 1, False, [3]), "CA-1.8": ("1.8", 1, False, [10, 40]), "CA-1.9": ("1.9", 1, False, [41]),
    "CA-2.1": ("2.1", 3, True, [9]), "CA-2.2": ("2.2", 3, True, [9]), "CA-2.3": ("2.3", 3, True, [9, 2]),
    "CA-2.4": ("2.4", 3, True, [9, 19]), "CA-2.5": ("2.5", 3, True, [30]),
    "CA-3.1": ("3.1", 3, True, [45]), "CA-3.2": ("3.2", 3, True, [44]), "CA-3.3": ("3.3", 3, True, [46]),
    "CA-3.4": ("3.4", 2, False, [45, 47]), "CA-3.5": ("3.5", 2, False, [47, 38, 49]), "CA-3.6": ("3.6", 1, False, [5]),
    "CA-4.1": ("4.1", 3, True, [29]), "CA-4.2": ("4.2", 3, True, [19, 2]), "CA-4.3": ("4.3", 2, False, [33]),
    "CA-4.4": ("4.4", 2, False, []), "CA-4.5": ("4.5", 2, False, [29, 32]),
    "CA-5.1": ("5.1", 3, True, [30, 31]), "CA-5.2": ("5.2", 3, True, [39, 42, 43]), "CA-5.3": ("5.3", 3, True, [38, 40]),
    "CA-5.4": ("5.4", 2, False, [39]),
    "CA-6.1": ("6.1", 3, True, [13]), "CA-6.2": ("6.2", 2, False, [29]), "CA-6.3": ("6.3", 1, False, [29]), "CA-6.4": ("6.4", 1, False, [14]),
    "CA-7.1": ("7.1", 3, True, [6]), "CA-7.2": ("7.2", 3, True, [5]), "CA-7.3": ("7.3", 3, True, [6]), "CA-7.4": ("7.4", 1, False, [6]),
    "CA-8.1": ("8.1", 3, True, [16, 13]), "CA-8.2": ("8.2", 3, True, [17, 18, 20, 21, 23]), "CA-8.3": ("8.3", 3, True, [34, 24, 25, 26, 37]),
    "CA-8.4": ("8.4", 2, False, [35, 36]), "CA-8.5": ("8.5", 2, False, [35]), "CA-8.6": ("8.6", 2, False, [22, 27, 28]), "CA-8.7": ("8.7", 1, False, [15]),
}
OSCQR_ONLY = {"CA-1.10": [4], "CA-1.11": [8], "CA-3.7": [48], "CA-5.5": [43], "CA-5.6": [41], "CA-6.5": [12], "CA-9.12": [50]}
OSCQR_TITLES = {1: "Getting started", 2: "Course overview", 3: "Course information area/syllabus", 4: "Printable syllabus", 5: "Campus policies",
                6: "Learner success resources", 7: "Course modality", 8: "Access/participation methods", 9: "Course objectives", 10: "Contact information",
                11: "Requisite technology skills", 12: "Scaffolding of technical skills", 13: "Access to technology", 14: "Privacy policies",
                15: "Accessible technology", 16: "Course navigation", 17: "White space", 18: "Contrast", 19: "Instructions", 20: "Grammar/spelling",
                21: "Text formatting", 22: "Blinking text", 23: "Font and size", 24: "Tables for layout", 25: "Accessibility of tables",
                26: "Header rows/columns", 27: "Slide layout/titles", 28: "Slide transitions", 29: "Variety", 30: "Higher order thinking",
                31: "Authentic activities", 32: "Open educational resources", 33: "Copyright", 34: "Text accessibility", 35: "Text equivalents",
                36: "Graphics/images", 37: "Hyperlink text", 38: "Instructor feedback", 39: "Interaction", 40: "Instructor presence",
                41: "Class community", 42: "Learner to learner interaction", 43: "Learner contributions", 44: "Course grading policies",
                45: "Learner assessment", 46: "Assignment grading criteria", 47: "Formative assessment", 48: "Assessment accommodations",
                49: "Gradebook", 50: "Course feedback"}
RSI = {2, 3, 29, 38, 39, 41, 43}
RULE_NAMES = {"A01": "Image missing alt", "A02": "Suspect alt text", "A03": "Heading order", "A04": "Empty heading", "A05": "Fake heading",
              "A06": "Vague link text", "A07": "Same text, different links", "A08": "Table without headers", "A09": "Table without caption",
              "A10": "Layout table", "A11": "Low contrast", "A12": "Color-only meaning", "A13": "Underline on non-link", "A14": "Iframe without title",
              "A15": "Media: confirm captions", "A16": "Document: check accessibility", "A17": "Long text block", "A18": "Small font",
              "A19": "Blinking/animated", "A20": "Language change", "A21": "Link with no name", "A22": "Fake list"}
LEGAL = {"A01", "A03", "A04", "A06", "A08", "A11", "A12", "A14", "A15", "A19", "A21", "A22"}
SIZE_ORDER = {"minor": 1, "moderate": 2, "major": 3}
E = html.escape


def pill(status):
    cls = {"met": "ok", "not_met": "fix", "na": "draft", "cant_verify": "check", "strength": "ok", "opportunity": "check", "concern": "fix"}.get(status, "draft")
    label = {"met": "Met", "not_met": "Not Met", "na": "N/A", "cant_verify": "Can't verify"}.get(status, status.title())
    return f'<span class="pill {cls}">{E(label)}</span>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("findings")
    ap.add_argument("--auto")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    F = json.load(open(a.findings, encoding="utf-8"))
    auto = json.load(open(a.auto, encoding="utf-8")) if a.auto else {"a11y": F.get("a11y_auto", []), "structure": F.get("structure_auto", [])}
    checks = {c["id"]: c for c in F.get("checks", [])}

    # QM estimate
    pts = sum(QM[i][1] for i, c in checks.items() if i in QM and c["status"] == "met")
    na_pts = sum(QM[i][1] for i, c in checks.items() if i in QM and c["status"] == "na")
    possible = 101 - na_pts
    ess = [i for i in QM if QM[i][2]]
    ess_met = [i for i in ess if checks.get(i, {}).get("status") == "met"]
    ess_unknown = [i for i in ess if i not in checks or checks[i]["status"] == "cant_verify"]
    ess_na = [i for i in ess if checks.get(i, {}).get("status") == "na"]
    ess_needed = len(ess) - len(ess_na)
    threshold = math.ceil(0.85 * possible)
    meets = len(ess_met) == ess_needed and pts >= threshold
    verdict = ("Would likely meet QM expectations" if meets else
               "Not yet: essential standards or points short" if not ess_unknown else
               "Incomplete: some Essentials couldn't be verified")

    # OSCQR view
    rank = {"met": 0, "na": -1, "cant_verify": 1, "minor": 2, "moderate": 3, "major": 4}
    osc = {n: None for n in range(1, 51)}
    mapping = {i: v[3] for i, v in QM.items()}
    mapping.update(OSCQR_ONLY)
    for cid, stds in mapping.items():
        c = checks.get(cid)
        if not c:
            continue
        st = c["status"]
        key = (c.get("fix_size") or "moderate") if st == "not_met" else st
        for s in stds:
            if osc[s] is None or rank.get(key, 0) > rank.get(osc[s], 0):
                osc[s] = key
    osc_label = {"met": "Sufficiently Present", "minor": "Minor Revision", "moderate": "Moderate Revision", "major": "Major Revision",
                 "na": "Not Applicable", "cant_verify": "Can't verify", None: "Not reviewed"}

    # priorities
    nm = [c for c in checks.values() if c["status"] == "not_met"]

    def prio(c):
        q = QM.get(c["id"])
        return (0 if q and q[2] else 1, -(q[1] if q else 0), SIZE_ORDER.get(c.get("fix_size", "moderate"), 2))
    nm.sort(key=prio)

    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "report-template.html"), encoding="utf-8").read()
    R = F.get("review", {})
    course = F.get("course", {})
    parts = []

    # summary cards
    a11y = auto.get("a11y", [])
    legal = [x for x in a11y if x["rule"] in LEGAL]
    parts.append(f'''<section id="summary"><h2>Summary</h2>
<div class="cards">
<div class="card"><div class="big">{pts}<small>/{possible}</small></div><div>QM-aligned points</div></div>
<div class="card"><div class="big">{len(ess_met)}<small>/{ess_needed}</small></div><div>Essential standards met</div></div>
<div class="card"><div class="big">{len(nm)}</div><div>Standards to fix</div></div>
<div class="card"><div class="big">{len(legal)}</div><div>Accessibility legal-floor flags</div></div>
</div>
<p class="verdict {'ok' if meets else 'fix'}"><strong>{E(verdict)}.</strong> Threshold: every applicable Essential and at least {threshold} of {possible} points (85%, rounded up). This is an internal estimate, not an official QM review or certification.</p>
{"<p><strong>RSI:</strong> " + E(F["rsi_summary"]) + "</p>" if F.get("rsi_summary") else ""}
{"<h3>Strengths</h3><ul>" + "".join(f"<li>{E(s)}</li>" for s in F.get("strengths", [])) + "</ul>" if F.get("strengths") else ""}
</section>''')

    # priority fixes
    rows = []
    for c in nm:
        q = QM.get(c["id"])
        tag = f'QM {q[0]} ({q[1]} pts{", Essential" if q[2] else ""})' if q else "OSCQR " + ", ".join(map(str, OSCQR_ONLY.get(c["id"], [])))
        rows.append(f'<tr><td><a href="#{E(c["id"])}">{E(c["id"])}</a></td><td>{E(tag)}</td><td>{E(c.get("title", ""))}</td><td>{E((c.get("fix_size") or "moderate").title())}</td><td>{E(c.get("fix", ""))}</td></tr>')
    parts.append('<section id="priorities"><h2>Priority fixes</h2><p>Order: Essential standards first, then by points, then quickest fixes.</p>'
                 '<table class="summary"><thead><tr><th>Check</th><th>Standard</th><th>Issue</th><th>Fix size</th><th>Action</th></tr></thead><tbody>'
                 + ("".join(rows) or '<tr><td colspan="5">No standards Not Met.</td></tr>') + '</tbody></table></section>')

    # detailed checks grouped by area
    areas = [("1", "Course overview and getting started"), ("2", "Objectives and alignment"), ("3", "Assessment and measurement"),
             ("4", "Instructional materials"), ("5", "Activities and interaction (RSI)"), ("6", "Course technology"),
             ("7", "Learner support"), ("8", "Accessibility and usability")]
    det = ['<section id="details"><h2>Standard-by-standard</h2><p><label><input type="checkbox" id="onlyfix"> Show only Not Met / Can\'t verify</label></p>']
    for num, name in areas:
        det.append(f'<h3>{num}. {E(name)}</h3>')
        for cid in sorted([k for k in checks if k.startswith(f"CA-{num}.")], key=lambda k: [int(x) for x in k[3:].split(".")]):
            c = checks[cid]
            q = QM.get(cid)
            osc_list = ", ".join(f"{s} {OSCQR_TITLES[s]}" + (" (RSI)" if s in RSI else "") for s in (q[3] if q else OSCQR_ONLY.get(cid, [])))
            ev = "".join(f'<li><span class="where">{E(e.get("where", ""))}</span> <span class="quote">{E(e.get("quote", ""))}</span></li>' for e in c.get("evidence", []))
            fixhtml = f'<div class="fixbox"><button class="copybtn" type="button">Copy</button><pre>{E(c["fix_html"])}</pre></div>' if c.get("fix_html") else ""
            ver = {True: '<span class="ver ok">verified</span>', False: '<span class="ver fix">revised after verification</span>'}.get(c.get("verified"), "")
            det.append(f'''<div class="item st-{E(c["status"])}" id="{E(cid)}"><div class="itemhead">{pill(c["status"])} <strong>{E(cid)}</strong> {E(c.get("title", ""))}
<span class="tags">{E("QM " + q[0] + " · " + str(q[1]) + " pts" + (" · Essential" if q[2] else "")) if q else "OSCQR only"} · OSCQR {E(osc_list) or "—"} {ver}</span></div>
{"<p>" + E(c.get("note", "")) + "</p>" if c.get("note") else ""}{"<ul class='evidence'>" + ev + "</ul>" if ev else ""}
{"<p class='action'><strong>Fix (" + E((c.get("fix_size") or "").title()) + "):</strong> " + E(c.get("fix", "")) + "</p>" if c.get("fix") else ""}{fixhtml}</div>''')
    det.append("</section>")
    parts.append("".join(det))

    # beyond rubric
    if F.get("beyond"):
        b = ['<section id="beyond"><h2>Learning-science and experience checks</h2><p>Not part of the QM score.</p>']
        for x in F["beyond"]:
            ev = "".join(f'<li><span class="where">{E(e.get("where", ""))}</span> <span class="quote">{E(e.get("quote", ""))}</span></li>' for e in x.get("evidence", []))
            b.append(f'<div class="item"><div class="itemhead">{pill(x.get("rating", "opportunity"))} <strong>{E(x["id"])}</strong> {E(x.get("title", ""))}</div>'
                     f'{"<p>" + E(x.get("note", "")) + "</p>" if x.get("note") else ""}{"<ul class=evidence>" + ev + "</ul>" if ev else ""}'
                     f'{"<p class=action><strong>Recommendation:</strong> " + E(x.get("recommendation", "")) + "</p>" if x.get("recommendation") else ""}</div>')
        b.append("</section>")
        parts.append("".join(b))

    # workload
    if F.get("workload"):
        w = F["workload"]
        rows = "".join(f'<tr><td>{E(str(r.get("week")))}</td><td>{E(r.get("label", ""))}</td><td>{r.get("hours")}</td><td>{r.get("pct_target")}%</td><td>{E(", ".join(r.get("flags", [])) or "—")}</td><td>{E("; ".join(r.get("needs_input", [])) or "—")}</td></tr>' for r in w.get("weeks", []))
        parts.append(f'<section id="workload"><h2>Workload estimate</h2><p>Target ≈ {w.get("target_hours_per_week")} h/week. {E(w.get("assumptions", ""))}</p>'
                     f'<table class="summary"><thead><tr><th>Week</th><th>Module</th><th>Est. h</th><th>% target</th><th>Flags</th><th>Needs input</th></tr></thead><tbody>{rows}</tbody></table></section>')

    # institution readiness checklist (optional)
    ready = F.get("readiness") or {}
    if ready.get("rows"):
        rows = "".join(f'<tr><td>{E(o["id"])}</td><td>{E(o.get("deliverable", ""))}</td><td>{pill(o["status"])}</td><td>{E(o.get("note", ""))}</td></tr>' for o in ready["rows"])
        parts.append(f'<section id="readiness"><h2>{E(ready.get("title", "Readiness checklist"))}</h2><table class="summary"><thead><tr><th>#</th><th>Deliverable</th><th>Status</th><th>Note</th></tr></thead><tbody>{rows}</tbody></table></section>')

    # automated accessibility + structure
    by = {}
    for x in a11y:
        by.setdefault(x["rule"], []).append(x)
    acc = ['<section id="auto"><h2>Automated scan</h2><p>Automated checks catch only some accessibility issues. Confirm with your institution\'s tools, plus the manual checks in the review. <strong>Legal floor</strong> = WCAG 2.1 AA; <strong>best practice</strong> = WCAG 2.2 AA / usability.</p>']
    if auto.get("structure"):
        acc.append("<h3>Structure</h3><ul class='findings'>"
                   + "".join(f'<li class="warn">{E(s["rule"])} {E(s["detail"])}</li>' for s in auto["structure"]) + "</ul>")
    acc.append("<h3>Accessibility</h3>")
    for r in sorted(by):
        lst = by[r]
        acc.append(f'<details><summary>{E(r)} {E(RULE_NAMES.get(r, ""))} · {len(lst)} · {"legal floor" if r in LEGAL else "best practice"}</summary><ul class="findings">'
                   + "".join(f'<li class="{"error" if r in LEGAL else "warn"}"><span class="where">{E(x["key"])}</span> {E(x["detail"])}</li>' for x in lst[:200]) + "</ul></details>")
    acc.append("</section>")
    parts.append("".join(acc))

    # OSCQR table
    rows = "".join(f'<tr><td>{n}</td><td>{E(OSCQR_TITLES[n])}{" (RSI)" if n in RSI else ""}</td><td>{E(osc_label[osc[n]])}</td></tr>' for n in range(1, 51))
    parts.append(f'<section id="oscqr"><h2>OSCQR 4.0 view</h2><p>Each OSCQR standard shows the most serious status among the checks mapped to it. OSCQR Rubric © SUNY Online, CC BY 4.0.</p><table class="summary"><thead><tr><th>#</th><th>Standard</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></section>')

    if F.get("research_notes"):
        parts.append("<section id='notes'><h2>Research notes</h2><ul>" + "".join(f"<li>{E(n)}</li>" for n in F["research_notes"]) + "</ul></section>")
    if F.get("limitations"):
        parts.append("<section id='limits'><h2>What this review couldn't check</h2><ul>" + "".join(f"<li>{E(n)}</li>" for n in F["limitations"]) + "</ul></section>")

    out = (tpl.replace("{{COURSE_NAME}}", E(course.get("name", "Course")))
              .replace("{{META}}", E(" · ".join(x for x in [course.get("code"), R.get("modality"), "profile: " + R.get("profile", "generic"), R.get("mode", "full") + " review", "source: " + R.get("source", ""), R.get("date", "")] if x)))
              .replace("{{BODY}}", "\n".join(parts)))
    open(a.out, "w", encoding="utf-8").write(out)
    print(f"QM estimate {pts}/{possible}, threshold {threshold}, essentials {len(ess_met)}/{ess_needed}, not met {len(nm)} -> {a.out}")


if __name__ == "__main__":
    main()
