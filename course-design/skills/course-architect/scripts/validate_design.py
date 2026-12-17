#!/usr/bin/env python3
"""course-architect: validate a design blueprint (presentation-blueprint/1.0 with course_design)
against course-architect rules and render the course map.

Checks: CLO/MLO counts (institution range), vague or stacked verbs, learner-centered phrasing,
MLO->CLO links, CLO->summative evidence at level, assessments->MLO, activities->MLO, materials
purpose, rubric levels (>=3 with descriptors), AI-use statement per assessment, module
intro/summary, Bloom progression, skeleton sessions for bootcamp-builder.

Usage:
  python3 -I validate_design.py planning/presentation-blueprint.json [--map planning/course-map.md]
Exit 1 on ERROR. Standard library only.
"""
import argparse
import json
import re
import sys

BLOOM = ["remember", "understand", "apply", "analyze", "evaluate", "create"]
VAGUE = re.compile(r"\b(understand|know|learn|appreciate|be aware of|become familiar with|grasp|comprehend|realize|internalize)\b", re.I)
INSTRUCTOR = re.compile(r"^(this (module|course|unit) (will )?(cover|introduce|present|explore)s?|students will be (introduced|exposed|shown)|introduce|cover)\b", re.I)
VERB_LIST = re.compile(r"\b(\w+),\s*(\w+),?\s*(and|or)\s+(\w+)\b")


def lvl(b):
    b = (b or "").lower().strip()
    return BLOOM.index(b) if b in BLOOM else -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blueprint")
    ap.add_argument("--map")
    a = ap.parse_args()
    bp = json.load(open(a.blueprint, encoding="utf-8"))
    cd = bp.get("course_design") or {}
    ca = bp.get("course_architect") or {}
    rules = ca.get("institution_rules") or {}
    clo_rng = rules.get("clo_range", [3, 9])
    mlo_rng = rules.get("mlo_range", [2, 5])
    E, W = [], []

    clos = cd.get("clos", [])
    mand = {m["id"] for m in cd.get("mandated_outcomes", [])}
    if not (clo_rng[0] <= len(clos) <= clo_rng[1]) and not mand:
        W.append(f"{len(clos)} CLOs; institution range is {clo_rng[0]}-{clo_rng[1]}")
    clo_ids = {c["id"] for c in clos}
    for c in clos:
        locked = bool(set(c.get("maps_mandated", [])) & mand) and c.get("text") in {m["text"] for m in cd.get("mandated_outcomes", [])}
        txt = c.get("text", "")
        if VAGUE.search(txt):
            (W if locked else E).append(f'{c["id"]} uses a non-measurable verb: "{txt[:80]}"' + (" (mandated; cannot change, scaffold with MLOs)" if locked else ""))
        if VERB_LIST.search(txt) and not locked:
            W.append(f'{c["id"]} may stack several verbs: "{txt[:80]}"')
        if lvl(c.get("bloom")) < 0:
            W.append(f'{c["id"]} has no Bloom level')

    mods = cd.get("modules", [])
    sessions = {s["id"] for s in bp.get("sessions", [])}
    mlo_index, covered_clos = {}, set()
    prev_max = -1
    for m in mods:
        mlos = m.get("mlos", [])
        if not (mlo_rng[0] <= len(mlos) <= mlo_rng[1]):
            W.append(f'{m["id"]} has {len(mlos)} MLOs (range {mlo_rng[0]}-{mlo_rng[1]})')
        if m.get("session_id") and m["session_id"] not in sessions:
            E.append(f'{m["id"]} session_id {m["session_id"]} has no skeleton session (bootcamp-builder handoff)')
        for x in mlos:
            mlo_index[x["id"]] = x
            if not x.get("clo_ids"):
                E.append(f'{x["id"]} is not mapped to a CLO')
            for cid in x.get("clo_ids", []):
                if cid not in clo_ids:
                    E.append(f'{x["id"]} maps to unknown {cid}')
                covered_clos.add(cid)
            t = x.get("text", "")
            if VAGUE.search(t):
                E.append(f'{x["id"]} uses a non-measurable verb: "{t[:80]}"')
            if INSTRUCTOR.search(t):
                E.append(f'{x["id"]} is instructor-centered: "{t[:80]}"')
            if VERB_LIST.search(t):
                W.append(f'{x["id"]} may stack several verbs: "{t[:80]}"')
        levels = [lvl(x.get("bloom")) for x in mlos if lvl(x.get("bloom")) >= 0]
        if levels and prev_max >= 0 and max(levels) < prev_max - 2:
            W.append(f'{m["id"]} peaks at {BLOOM[max(levels)]}, well below earlier modules (check progression)')
        if levels:
            prev_max = max(prev_max, max(levels))
        for k in ("intro", "summary", "next_steps"):
            if not m.get(k):
                W.append(f'{m["id"]} missing {k}')
        for mat in m.get("materials", []):
            if mat.get("required") and (not mat.get("purpose") or not mat.get("mlo_ids")):
                E.append(f'{mat.get("id")} required material lacks purpose or MLO link')
        acts = m.get("activities", [])
        if not acts:
            W.append(f'{m["id"]} has no learning activities listed')
        for act in acts:
            if not act.get("mlo_ids"):
                E.append(f'{act.get("id")} activity not tied to an MLO')
        practiced = {i for act in acts for i in act.get("mlo_ids", [])}
        for x in mlos:
            if x["id"] not in practiced:
                W.append(f'{x["id"]} has no practice activity in {m["id"]}')
    for cid in clo_ids - covered_clos:
        E.append(f"{cid} has no MLO")

    assess = cd.get("assessments", [])
    rubrics = {r["id"]: r for r in cd.get("rubrics", [])}
    assessed_mlos = set()
    for c in clos:
        sums = [s for s in assess if s.get("type") == "summative" and c["id"] in s.get("clo_ids", [])]
        if not sums:
            E.append(f'{c["id"]} has no summative assessment')
        elif lvl(c.get("bloom")) >= 0 and max(lvl(s.get("bloom")) for s in sums) < lvl(c["bloom"]):
            E.append(f'{c["id"]} ({c["bloom"]}) has no summative evidence at its level')
    for s in assess:
        assessed_mlos |= set(s.get("mlo_ids", []))
        if s.get("type") in ("summative", "formative") and not s.get("mlo_ids"):
            W.append(f'{s["id"]} not tagged with MLOs')
        if s.get("type") == "summative" and not s.get("ai_use"):
            W.append(f'{s["id"]} has no AI-use statement')
        if s.get("type") == "summative" and s.get("rubric") is None and "quiz" not in (s.get("title", "") + s.get("format", "")).lower():
            W.append(f'{s["id"]} has no rubric')
        r = rubrics.get(s.get("rubric"))
        if s.get("rubric") and not r:
            E.append(f'{s["id"]} references unknown rubric {s["rubric"]}')
        if r:
            for crit in r.get("criteria", []):
                lv = crit.get("levels", [])
                if len(lv) < 3:
                    E.append(f'{r["id"]} criterion "{crit.get("name")}" has {len(lv)} levels (need >=3)')
                if any(not (l.get("descriptor") or "").strip() for l in lv):
                    E.append(f'{r["id"]} criterion "{crit.get("name")}" has a level without a descriptor')
            tot = sum(c.get("points", 0) for c in r.get("criteria", []))
            if s.get("points") and tot and abs(tot - s["points"]) > 0.01:
                W.append(f'{r["id"]} criteria total {tot} != {s["id"]} points {s["points"]}')
    for mid in mlo_index:
        if mid not in assessed_mlos:
            W.append(f"{mid} is not measured by any assessment")

    if a.map:
        L = [f'# Course Map: {bp.get("course", {}).get("title", "")}', "", "**Course Learning Outcomes**", ""]
        L += [f'- {c["id"]} ({c.get("bloom", "?")}): {c["text"]}' for c in clos]
        L += ["", "| Module # and Title | CLOs | MLOs | Assessments and Rubrics | Activities: Learner Interaction & Engagement | Instructional Materials |", "|---|---|---|---|---|---|"]
        for m in mods:
            mlo_ids = [x["id"] for x in m.get("mlos", [])]
            mclos = sorted({c for x in m.get("mlos", []) for c in x.get("clo_ids", [])})
            mlos_txt = "<br>".join(f'{x["id"]} {x["text"]} ({", ".join(x.get("clo_ids", []))})' for x in m.get("mlos", []))
            as_txt = "<br>".join(f'{s["title"]} ({s.get("points", "")} pts; {rubrics.get(s.get("rubric"), {}).get("title", "Not graded" if s.get("type") == "formative" else "rubric: —")}; {", ".join(s.get("mlo_ids", []))})' for s in assess if s.get("module_id") == m["id"])
            act_txt = "<br>".join(f'{x["title"]} ({", ".join(x.get("mlo_ids", []))})' for x in m.get("activities", []))
            mat_txt = "<br>".join(f'{x["title"]} ({", ".join(x.get("mlo_ids", [])) or ("Supplemental" if not x.get("required") else "—")})' for x in m.get("materials", []))
            L.append(f'| {m["title"]} | {", ".join(mclos)} | {mlos_txt} | {as_txt or "—"} | {act_txt or "—"} | {mat_txt or "—"} |')
        open(a.map, "w", encoding="utf-8").write("\n".join(L) + "\n")

    for e in E:
        print("ERROR:", e)
    for w in W:
        print("WARNING:", w)
    print(f"{len(E)} error(s), {len(W)} warning(s)")
    sys.exit(1 if E else 0)


if __name__ == "__main__":
    main()
