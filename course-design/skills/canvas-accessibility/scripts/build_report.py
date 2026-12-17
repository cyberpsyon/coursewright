#!/usr/bin/env python3
"""Build the accessibility work list: what to fix, ready-made fixes, and a week-by-week plan.

  python3 -I build_report.py scan.json --fixes fixes.json --out report.html \
      --deadline 2027-04-26 --hours 3 --start 2027-01-18 --skip 2027-03-15

--hours   hours a week the person can give this    --skip   Mondays of weeks off, separated by commas
--compare an earlier scan.json, to show progress since then
"""
import argparse, datetime as D, hashlib, html as H, json, math, pathlib, re

ORDER = {"first": 0, "next": 1, "later": 2}
SAY = {"first": "Fix first", "next": "Fix next", "later": "Later"}
LEVEL = {"fail": "Fails WCAG 2.1 AA", "look": "Needs a person to decide", "better": "Good practice"}
VERB = {"remove": "Take out", "replace": "Replace", "page": "Turn into a page", "source": "Fix the original", "fix": "Fix", "keep": "Keep", "wait": "Wait"}
PLACE = {"Syllabus": 0, "Home page": 1, "Graded work": 2, "In a module": 3, "Published, not in a module": 4, "Question bank": 5, "Draft": 9}
e = lambda s: H.escape(str(s), quote=True)
s_ = lambda n, w: f"{n:,} {w}{'' if n == 1 else 's'}"
day = lambda d: f"{d:%B} {d.day}, {d.year}"
tid = lambda k: "t" + hashlib.sha1(k.encode()).hexdigest()[:10]


def mins(m): return f"{round(m)} min" if m < 60 else f"{m / 60:.1f} hours".replace(".0 hours", " hours").replace("1 hours", "1 hour") if m != 60 else "1 hour"


def tasks(scan):
    T = []
    gone = [f for f in scan["files"] if f["verdict"] == "remove"]
    if gone: T.append(dict(id=tid("remove"), bucket="first", rank=-1, what=f"Take out {s_(len(gone), 'file')} nobody links to", minutes=max(5, len(gone))))
    groups = {}
    for i in scan["items"]:
        for f in i["findings"]:
            if f["when"] not in ORDER: continue
            # questions from one quiz travel together, so a 40-question bank isn't 40 rows
            k = i["key"].rsplit(":", 1)[0] if i["type"] == "Quiz question" else i["key"]
            name = re.sub(r", question \d+$", "", i["title"]) + " questions" if i["type"] == "Quiz question" else i["title"]
            # one job per page: open it once and fix everything on it
            g = groups.setdefault(k, dict(id=tid(k), bucket="later", rank=PLACE.get(i["place"], 5), what=name, minutes=0, n=0)); g["bucket"] = min(g["bucket"], f["when"], key=ORDER.get); g["minutes"] += f["minutes"]; g["n"] += f["count"]
    for g in groups.values(): g["what"] += f": {s_(g.pop('n'), 'fix').replace('fixs', 'fixes')}"; T.append(g)
    for f in scan["files"]:
        if f["verdict"] in ("remove", "keep", "wait"): continue
        live = [x for x in f["findings"] if x["when"] in ORDER]
        if live: T.append(dict(id=tid("file" + f["path"]), bucket=min((x["when"] for x in live), key=ORDER.get), rank=3.5, what=f"{VERB[f['verdict']]}: {f['path']}", minutes=sum(x["minutes"] for x in live)))
    for m in scan["media"]:
        if m["when"] in ORDER: T.append(dict(id=tid("media" + m["src"] + m["item"]), bucket=m["when"], rank=3.2, what=f"Captions: {m['title']} ({m['where']})", minutes=m["minutes"]))
    return sorted(T, key=lambda t: (ORDER[t["bucket"]], t["rank"], t["what"]))


def plan(T, start, deadline, hours, skip):
    """Fill weeks in priority order. The last two weeks stay free for a recheck. Only a job too big for one week is split."""
    mon = start - D.timedelta(days=start.weekday()); weeks, cap = [], hours * 60
    while mon < deadline:
        weeks.append(dict(start=mon, off=mon in skip, check=(deadline - mon).days <= 14, used=0, tasks=[])); mon += D.timedelta(days=7)
    work, over = [w for w in weeks if not w["off"] and not w["check"]], []
    put = lambda w, t, m, part: (w["tasks"].append({**t, "minutes": m, "part": part}), w.update(used=w["used"] + m))
    for t in T:
        if t["minutes"] <= cap:   # fits in one sitting: first week with room
            w = next((w for w in work if cap - w["used"] >= t["minutes"] - 0.01), None)
            put(w, t, t["minutes"], False) if w else over.append(t)
            continue
        rest = t["minutes"]
        for w in work:
            use = min(rest, cap - w["used"])
            if use >= min(10, rest): put(w, t, use, True); rest -= use
            if rest < 0.01: break
        if rest > 0.01: over.append({**t, "minutes": rest})
    return weeks, over, len(work)


def box(i, label): return f'<label class="done"><input type="checkbox" data-id="{i}"><span>{label}</span></label>'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scan"); ap.add_argument("--fixes"); ap.add_argument("--compare"); ap.add_argument("--out", required=True)
    ap.add_argument("--deadline", default="2027-04-26"); ap.add_argument("--hours", type=float, default=2); ap.add_argument("--start"); ap.add_argument("--skip", default="")
    a = ap.parse_args()
    if a.hours <= 0: ap.error("--hours must be more than 0")
    rd = lambda p: json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    scan, fixes = rd(a.scan), rd(a.fixes)["items"] if a.fixes else {}
    start = D.date.fromisoformat(a.start) if a.start else D.date.today(); dl = D.date.fromisoformat(a.deadline)
    skip = {x - D.timedelta(days=x.weekday()) for x in (D.date.fromisoformat(v.strip()) for v in a.skip.split(",") if v.strip())}
    T = tasks(scan); total = sum(t["minutes"] for t in T); weeks, over, nwork = plan(T, start, dl, a.hours, skip)
    name, t, days = scan["course"].get("name") or "Course", scan["totals"], (dl - D.date.today()).days
    firsts = [x for x in T if x["bucket"] == "first"]
    head = f"{s_(len(firsts), 'job')} to do first" if firsts else "Nothing urgent left to fix" if T else "The automatic checks found nothing"
    intro = [f"<p><strong>{e(name)}</strong>. Scanned {day(D.date.fromisoformat(scan['scanned']))}: {s_(t['items'], 'live page').replace('pages', 'pages, quizzes and posts')}, {s_(t['files'], 'file')} and {s_(t['media'], 'video or audio clip')}.</p>" if t["items"] != 1 else f"<p><strong>{e(name)}</strong>. Scanned {day(D.date.fromisoformat(scan['scanned']))}.</p>"]
    when = f"{s_(days, 'day')} from now" if days > 0 else "today" if days == 0 else f"{s_(-days, 'day')} ago"
    intro.append(f"<p>All of it comes to about <strong>{mins(total)}</strong> of work. The target date is <strong>{day(dl)}</strong>, {when}. Times are planning guesses, not measurements.</p>")
    if a.compare:
        o = rd(a.compare); c = lambda s: sum(s["totals"][k] for k in ORDER)
        intro.append(f"<p class=note>Since {day(D.date.fromisoformat(o['scanned']))}: <strong>{c(o)} findings then, {c(scan)} now.</strong> About {mins(o['totals']['minutes'])} of work then, {mins(scan['totals']['minutes'])} now.</p>")
    strip = ""
    if T and weeks:
        bars = []
        for w in weeks:
            k = "check" if w["check"] else "free" if not w["tasks"] else min((x["bucket"] for x in w["tasks"]), key=ORDER.get)
            bars.append(f'<i class="{k}" style="height:{max(4, round(100 * w["used"] / (a.hours * 60)))}%"></i>' if not w["check"] else '<i class="check" style="height:30%"></i>')
        strip = f'<div class="weeks" aria-hidden="true">{"".join(bars)}</div><ul class="key"><li><b style="background:var(--brick)"></b>Weeks on fix-first jobs</li><li><b style="background:var(--gold)"></b>Fix next</li><li><b style="background:var(--forest)"></b>Later</li><li><b style="background:var(--cobalt)"></b>Recheck</li><li><b style="background:var(--line)"></b>Free</li></ul>'
    B = []
    if T:
        B.append(f'<h2 id="plan">Your plan at {a.hours:g} hour{"" if a.hours == 1 else "s"} a week</h2><p><strong id="progress"></strong></p>')
        if over:
            need = total / 60 / max(1, nwork)
            B.append(f'<p class="note"><strong>This doesn\'t fit.</strong> {mins(sum(x["minutes"] for x in over))} is left over. Finishing in time takes about {math.ceil(need * 2) / 2:g} hours a week, or some help. Cutting content you don\'t need is the fastest way to shrink it.</p>')
        rows = []
        for w in weeks:
            if w["off"] or (not w["tasks"] and not w["check"]): continue
            if w["check"]: jobs = "Scan again, test with a keyboard, and fix what's left"
            else: jobs = "<br>".join(box(x["id"], f'{e(x["what"])}{" (part)" if x["part"] else ""}, {mins(x["minutes"])}') for x in w["tasks"])
            rows.append(f'<tr><th scope="row">{w["start"]:%b} {w["start"].day}</th><td>{jobs}</td><td>{mins(w["used"]) if w["used"] else ""}</td></tr>')
        B.append(f'<div class="scroll" tabindex="0" role="region" aria-label="Weekly plan"><table><caption>The most important jobs come first. Check one off and this browser remembers it.</caption><thead><tr><th scope="col">Week of</th><th scope="col">Jobs</th><th scope="col">Time</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
        if over: B.append("<h3 style='margin-top:1.25rem'>Not in the plan yet</h3><ul>" + "".join(f"<li>{e(x['what'])}, {mins(x['minutes'])}</li>" for x in over) + "</ul>")
    else: B.append('<p hidden><span id="progress"></span></p>')

    gone = [f for f in scan["files"] if f["verdict"] == "remove"]
    if gone or scan.get("unused_media"):
        B.append(f'<h2>Start here: files nobody links to</h2><p>These don\'t need fixing. They need to leave the course. Check first that you don\'t send students to them some other way, such as by email.</p><ul>' + "".join(f"<li>{e(f['path'])}</li>" for f in gone) + "".join(f"<li>{e(p)} (video or audio)</li>" for p in scan.get("unused_media", [])) + "</ul>")

    pages = sorted((i for i in scan["items"] if i["published"] and i["findings"]), key=lambda i: (min(ORDER[f["when"]] for f in i["findings"]), PLACE.get(i["place"], 5), i["title"]))
    if pages:
        B.append("<h2>Pages, quizzes and posts</h2><p>Open one to see what's wrong and copy the fix. To paste a whole page: edit it in Canvas, open the HTML editor (the <code>&lt;/&gt;</code> button), replace everything, switch back and look it over before you save.</p>")
        for i in pages:
            k, fx = min((f["when"] for f in i["findings"]), key=ORDER.get), fixes.get(i["key"], {})
            by = {}
            for f in i["findings"]: by.setdefault((f["title"], f["level"], f["wcag"]), []).append(f["detail"])
            inner = "<h4>What's wrong</h4><ul>" + "".join(f"<li><strong>{e(ti)}.</strong> {'; '.join(map(e, d[:6]))}{f' and {len(d) - 6} more' if len(d) > 6 else ''} <span class=soft>({LEVEL[l]}{', ' + w if w else ''})</span></li>" for (ti, l, w), d in by.items()) + "</ul>"
            if fx.get("held"): inner += f"<p class=note>The automatic fix was held back because {e(fx['held'])}. Fix this one by hand.</p>"
            elif fx.get("changes"):
                inner += f"<h4>{'What the fixed version changes' if fx['paste'] else 'Changes to make'}</h4><ul>"
                for n, c in enumerate(fx["changes"]):
                    m = re.match(r'^(Alt text for .*?): "(.*)"$', c, re.S); q = f'{tid(i["key"])}a{n}'
                    inner += f'<li>{e(m[1])}: <span id="{q}">{e(m[2])}</span> <button class="small" data-copy="{q}" aria-label="Copy the {e(m[1][0].lower() + m[1][1:])}">Copy</button></li>' if m else f"<li>{e(c)}</li>"
                inner += "</ul>"
                if fx["html"] and fx["paste"]: q = tid(i["key"]) + "h"; inner += f'<p><button data-copy="{q}">Copy the fixed page</button></p><details class="html"><summary><span>See the HTML</span></summary><pre id="{q}" tabindex="0" role="region" aria-label="Fixed HTML for {e(i["title"])}">{e(fx["html"])}</pre></details>'
                elif fx["html"]: inner += "<p class=soft>This came from a course export, so its picture and file links only work inside the export. Make these changes in the Canvas editor one at a time, or ask Claude to read the live page for a version you can paste.</p>"
            if fx.get("needs_answer"): inner += "<h4>Needs your answer</h4><ul>" + "".join(f"<li>{e(x)}</li>" for x in fx["needs_answer"]) + "</ul>"
            if fx.get("remaining") and fx.get("changes") and not fx.get("held"):
                inner += "<h4>Still needs a person</h4><ul>" + "".join(f"<li>{e(x['title'])}. {e(x['detail'])}</li>" for x in fx["remaining"][:8]) + "</ul>"
            B.append(f'<details><summary><h3>{e(i["title"])}</h3><span class="n">{s_(sum(f["count"] for f in i["findings"]), "finding")}</span><span>{e(i["type"])}{"" if i["place"] == i["type"] else ", " + e(i["place"].lower())}. <b class="tag {k}">{SAY[k]}</b></span></summary><div class="in">{inner}</div></details>')

    docs = [f for f in scan["files"] if f["verdict"] != "remove"]
    if docs:
        docs.sort(key=lambda f: (f["verdict"] in ("keep", "wait"), min([ORDER.get(x["when"], 3) for x in f["findings"]] or [4]), f["path"]))
        B.append('<h2>Files students open</h2><div class="scroll" tabindex="0" role="region" aria-label="Files"><table class="wide"><caption>Each file was opened and checked.</caption><thead><tr><th scope="col">File</th><th scope="col">What to do</th><th scope="col">What was found</th></tr></thead><tbody>' + "".join(
            f'<tr><th scope="row">{e(f["path"])}<br><span class="soft" style="font-weight:400">Used in: {e(", ".join(f["used_in"][:3]))}</span></th><td><strong>{VERB[f["verdict"]]}.</strong> {e(f["why"])}</td><td>{"<ul>" + "".join(f"<li>{e(x["title"])}. {e(x["detail"])}</li>" for x in f["findings"]) + "</ul>" if f["findings"] else "Nothing"}</td></tr>' for f in docs) + "</tbody></table></div>")
    if scan.get("unopened"):
        B.append("<h2>Linked files that weren't opened</h2><p>These were linked, but the files weren't in what was scanned. Check each one, or scan a full course export.</p><ul>" + "".join(f"<li>{e(u['text'])}, linked from {e(u['where'])}{' (on another website)' if u['elsewhere'] else ''}</li>" for u in scan["unopened"][:60]) + "</ul>")
    live = [m for m in scan["media"] if m["when"] in ORDER]
    if live:
        B.append('<h2>Video and audio</h2><p>Software can see that a clip is there. It can\'t tell if the captions are right. Automatic captions miss names and terms, so play each one and correct them. Audio with no picture needs a transcript. If the picture carries meaning that nobody says out loud, the video also needs audio description.</p><div class="scroll" tabindex="0" role="region" aria-label="Video and audio"><table><thead><tr><th scope="col">Clip</th><th scope="col">Where</th><th scope="col">Captions</th></tr></thead><tbody>' + "".join(f'<tr><th scope="row">{e(m["title"])}</th><td>{e(m["where"])}</td><td>{e(m["captions"][0].upper() + m["captions"][1:])}</td></tr>' for m in live) + "</tbody></table></div>")
    B.append("<h2>What this can't tell you</h2><p>Software finds only part of what can go wrong. A person still has to check:</p><ul>" + "".join(f"<li>{e(x)}</li>" for x in scan["not_checked"]) + "</ul><p>Finishing this list doesn't prove the course meets WCAG 2.1 AA, and it isn't legal advice. Your school's accessibility office decides what counts, including which deadline applies to you.</p>")
    B.append(f'<h2>Keep a record</h2><p id="record">{e(name)}: scanned {day(D.date.fromisoformat(scan["scanned"]))}. {t["first"]} to fix first, {t["next"]} to fix next, {t["later"]} later, {t["remove"]} unused files to remove. Estimated {mins(total)} of work.</p><p><button data-copy="record">Copy this with my progress</button></p>')
    tpl = (pathlib.Path(__file__).resolve().parent.parent / "assets/report-template.html").read_text(encoding="utf-8")
    vals = {"title": e(f"Accessibility work list: {name}"), "headline": e(head), "intro": "".join(intro), "strip": strip, "body": "\n".join(B), "storage_key": json.dumps("a11y-" + hashlib.sha1(name.encode()).hexdigest()[:8])}
    pathlib.Path(a.out).write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: vals[m[1]], tpl), encoding="utf-8")
    print(f"{a.out}: {len(T)} jobs, about {mins(total)}. " + (f"{mins(sum(x['minutes'] for x in over))} doesn't fit at {a.hours:g} hours a week" if over else f"Fits before {day(dl)} with the last two weeks free for a recheck"))


if __name__ == "__main__":
    main()
