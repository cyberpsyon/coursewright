#!/usr/bin/env python3
"""course-architect: student workload estimate per week (references/workload.md).

Input JSON:
{
  "credits": 3, "term_weeks": 16,            # or "target_hours_per_week": 9
  "weeks": [
    {"week": 1, "label": "Module 1",
     "tasks": [
       {"type": "read", "words": 6000, "purpose": "understand", "difficulty": "some"},
       {"type": "read", "pages": 30, "density": 750, "purpose": "understand", "difficulty": "many"},
       {"type": "video", "minutes": 24, "dense": false},
       {"type": "write", "pages": 2, "genre": "reflection|argument|research", "drafts": 1},
       {"type": "discussion", "replies": 2},
       {"type": "quiz", "items": 15},
       {"type": "homework", "problems": 20},
       {"type": "lab", "minutes": 90, "first_time": true},
       {"type": "other", "minutes": 30, "label": "project milestone"},
       {"type": "video"}                       # missing minutes -> listed as needs-input
     ]}
  ]
}
Usage: python3 -I workload.py inventory.json [--md out.md] [--json out.json]
"""
import argparse
import json

WPM = {"survey": {"none": 500, "some": 350, "many": 250},
       "understand": {"none": 250, "some": 180, "many": 130},
       "engage": {"none": 130, "some": 90, "many": 65}}
WRITE_MIN_PER_PAGE = {"reflection": 45, "narrative": 45, "argument": 90, "analysis": 90, "research": 180}


def task_minutes(t):
    ty = t.get("type")
    if ty == "read":
        words = t.get("words") or (t.get("pages", 0) * t.get("density", 600) if t.get("pages") else None)
        if not words:
            return None, "read: words or pages needed"
        return words / WPM[t.get("purpose", "understand")][t.get("difficulty", "some")], None
    if ty == "video":
        if not t.get("minutes"):
            return None, "video: minutes needed"
        return t["minutes"] * (2.0 if t.get("dense") else 1.5), None
    if ty == "write":
        if not t.get("pages"):
            return None, "write: pages needed"
        base = t["pages"] * WRITE_MIN_PER_PAGE.get(t.get("genre", "argument"), 90)
        return base * (1 + 0.75 * max(0, t.get("drafts", 1) - 1)), None
    if ty == "discussion":
        return 52.5 + 15 * t.get("replies", 2) + 17.5, None
    if ty == "quiz":
        return 1.25 * t.get("items", 10) + 10, None
    if ty == "homework":
        return 4 * t.get("problems", 10), None
    if ty == "lab":
        if not t.get("minutes"):
            return None, "lab: author estimate needed"
        return t["minutes"] * (1.5 if t.get("first_time", True) else 1.0), None
    if t.get("minutes"):
        return t["minutes"], None
    return None, f"{ty}: minutes needed"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inventory")
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args()
    inv = json.load(open(a.inventory, encoding="utf-8"))
    weeks_in_term = inv.get("term_weeks", 16)
    target = inv.get("target_hours_per_week") or inv.get("credits", 3) * 3 * (15 / weeks_in_term)
    rows, prev = [], None
    for w in inv["weeks"]:
        mat = app = 0.0
        missing = []
        for t in w.get("tasks", []):
            m, err = task_minutes(t)
            if err:
                missing.append(err + (f' ({t.get("label")})' if t.get("label") else ""))
                continue
            if t["type"] in ("read", "video"):
                mat += m
            else:
                app += m
        hrs = (mat + app) / 60
        flags = []
        if hrs > 1.15 * target:
            flags.append("overload")
        if hrs < 0.6 * target:
            flags.append("thin")
        if prev and prev > 0 and (hrs - prev) / prev > 0.4:
            flags.append("spike")
        share = mat / (mat + app) if mat + app else 0
        if mat + app and share > 0.5:
            flags.append("materials-heavy (>50%)")
        rows.append({"week": w.get("week"), "label": w.get("label", ""), "hours": round(hrs, 1), "materials_h": round(mat / 60, 1),
                     "apply_h": round(app / 60, 1), "pct_target": round(100 * hrs / target), "flags": flags, "needs_input": missing})
        prev = hrs
    res = {"target_hours_per_week": round(target, 1), "weeks": rows,
           "assumptions": "Rice CTE reading rates; video x1.5 (x2 dense); discussion 45-60 min + 15/reply + 15-20 reading peers; quiz 1.25 min/item + 10; homework 4 min/problem; labs x1.5 first time. Estimates only."}
    lines = [f"Target: {res['target_hours_per_week']} h/week", "", "| Week | Module | Est. hours | Materials | Apply | % of target | Flags | Needs input |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['week']} | {r['label']} | {r['hours']} | {r['materials_h']} | {r['apply_h']} | {r['pct_target']}% | {', '.join(r['flags']) or '—'} | {'; '.join(r['needs_input']) or '—'} |")
    lines += ["", "Assumptions: " + res["assumptions"]]
    md = "\n".join(lines)
    if a.md:
        open(a.md, "w", encoding="utf-8").write(md)
    if a.json:
        json.dump(res, open(a.json, "w", encoding="utf-8"), indent=1)
    print(md)


if __name__ == "__main__":
    main()
