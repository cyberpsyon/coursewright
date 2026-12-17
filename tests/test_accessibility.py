#!/usr/bin/env python3
"""Scans and fixes the made-up course, and checks that planted barriers are found and clean controls stay clean.

  pip install beautifulsoup4 pypdf python-docx python-pptx reportlab Pillow pikepdf
  python3 tests/test_accessibility.py
"""
import json, pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent / "course-design/skills/canvas-accessibility/scripts"
WANT = {"syllabus": {"A05", "A08", "A09", "A18", "A21"}, "page:welcome": {"A01", "A03", "A05", "A06", "A11", "A22"},
        "page:module-1-sampling": {"A02", "A03", "A08", "A09", "A11", "A12", "A14", "A23"}, "page:clean-page": set(), "page:old-draft": {"A01", "A06"},
        "assignment:glab": {"A02", "A06"}, "question:gquiz:1": {"A01"}, "discussion:gdisc": {"A13"}}
FILES = {"Field Lab 1.docx": ("fix", {"W01", "W02", "W03", "W04", "W05", "W06"}), "Safety rules.docx": ("keep", set()), "Week1.pptx": ("fix", {"P01", "P02", "P03"}),
         "Chapter 3 scan.pdf": ("replace", {"F01", "F03", "F04"}), "Schedule.pdf": ("page", {"F02", "F03", "F04"}), "Schedule (tagged).pdf": ("remove", set()),
         "old/Handout 2019.doc": ("remove", {"L01"}), "old/Unused notes.pdf": ("remove", {"F02", "F03", "F04"})}


def run(*a): r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True); assert r.returncode == 0, r.stderr; return r.stdout


def main():
    d = pathlib.Path(tempfile.mkdtemp())
    run(HERE / "make_sample_course.py", d / "c.imscc"); run("-I", S / "scan_course.py", d / "c.imscc", "--out", d / "scan.json", "--images", d / "img")
    scan = json.loads((d / "scan.json").read_text())
    got = {i["key"]: {f["rule"] for f in i["findings"]} for i in scan["items"]}
    for k, w in WANT.items(): assert got[k] == w, (k, "missed", w - got[k], "extra", got[k] - w)
    for f in scan["files"]: assert (f["verdict"], {x["rule"] for x in f["findings"]}) == FILES[f["path"]], f["path"]
    assert len(scan["media"]) == 4 and {p.name for p in (d / "img").iterdir()} == {"banner.png", "chart1.png", "equation.png"}
    run("-I", S / "fix_html.py", d / "scan.json", "--questions", d / "q.json")
    q = json.loads((d / "q.json").read_text())
    for it in q.values():
        for i in it.get("images", []): i["alt"] = "Bar chart of pH at three sites"
        for n, l in enumerate(it.get("links", []), 1): l["new_text"] = f"Named destination {n}"
        for l in it.get("empty_links", []): l["remove"] = True
        for e in it.get("embeds", []): e["title"] = "Video: taking a sample"
        for t in it.get("tables", []): t["header"], t["caption"] = t["header_guess"], "A caption"
    (d / "a.json").write_text(json.dumps(q))
    run("-I", S / "fix_html.py", d / "scan.json", "--answers", d / "a.json", "--out", d / "fixes.json")
    fx = json.loads((d / "fixes.json").read_text())["items"]
    left = {k: {r["rule"] for r in v["remaining"]} for k, v in fx.items()}
    assert not any(v["held"] for v in fx.values()), {k: v["held"] for k, v in fx.items()}
    assert left == {"syllabus": set(), "page:welcome": set(), "page:module-1-sampling": {"A12", "A23"}, "assignment:glab": set(), "question:gquiz:1": set(), "discussion:gdisc": {"A13"}}, left
    # a file with nothing readable must never look like a clean result
    import zipfile
    with zipfile.ZipFile(d / "empty.imscc", "w") as z: z.writestr("imsmanifest.xml", "<manifest/>")
    (d / "broken.imscc").write_bytes(b"PK not really")
    for n, say in (("empty.imscc", "NOT a clean result"), ("broken.imscc", "partial download")):
        r = subprocess.run([sys.executable, "-I", str(S / "scan_course.py"), str(d / n), "--out", str(d / "x.json")], capture_output=True, text=True)
        assert r.returncode and say in r.stderr, (n, r.stderr)
    # plans: fits, doesn't fit, and progress since an earlier scan
    rep = lambda *a: run("-I", S / "build_report.py", d / "scan.json", "--fixes", d / "fixes.json", "--out", d / "r.html", *a)
    assert "Fits before" in rep("--hours", 2, "--start", "2027-01-18", "--skip", "2027-03-15") and "doesn't fit" in rep("--hours", 0.25, "--start", "2027-03-25", "--compare", d / "scan.json")
    assert "{{" not in (d / "r.html").read_text()
    print(f"{len(WANT)} pages and {len(FILES)} files scanned as expected; fixes cleared everything except what needs a person")
    return fx


if __name__ == "__main__":
    main()
