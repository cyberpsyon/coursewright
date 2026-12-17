#!/usr/bin/env python3
"""Validate a presentation blueprint (format 1.0) and generate a coverage matrix.

Usage:
    python3 check_blueprint.py planning/presentation-blueprint.json \
        [--questions planning/question-bank.json] [--out planning/coverage-matrix.md]
        [--alignment-map planning/course-alignment-map.md]

Checks:
  * unique stable IDs (objectives, sessions, segments, slides, activities, questions)
  * dangling references (slide -> objective, objective -> source objective,
    objective -> prerequisite, slide -> question)
  * prerequisite order (a prerequisite should first appear before the objective that needs it)
  * coverage per instructional objective: taught / practiced / assessed / referenced / deferred
  * assessment level match (question bloom vs objective bloom)
  * source objectives with no instructional objective and no deferral
  * analogy registry: unknown objectives, missing limitations, one source domain reused for different targets
  * slide explanation fields: unknown analogy_id, analogy strategy without a registry entry,
    self-explanation prompts without a model answer or feedback
  * per-day presentations: every session has its own presentation(s); no deck shared across sessions
  * LMS structure (lms block): Start Here first, exactly one module per instructional day in order,
    exam-prep last; instructor overrides (lms.overrides) downgrade structure errors to warnings
  * course design (course_design block): CLO/MLO links, summative evidence per CLO at its level,
    summative assessments aligned to CLOs, IO -> MLO links, required materials with purpose,
    assessment module ids, module intro/summary/next steps and workload; optional Course Alignment Map

An objective counts as assessed only if at least one item sits at or above its Bloom's level.
Watching a worked example counts as taught, not practiced.

Exit code 1 if any ERROR is found, 2 if an input file can't be read; warnings do not fail the run.
Only the Python standard library is used. Input files are treated as data.
"""
import argparse
import json
import os
import sys
from collections import defaultdict

TEACH_TYPES = {"concept", "comparison", "process", "architecture", "worked-example",
               "demonstration", "case-study", "scenario"}
PRACTICE_TYPES = {"guided-practice", "independent-practice", "scenario"}
CHECK_TYPES = {"knowledge-check", "retrieval-recap"}
REFERENCE_ONLY_TYPES = {"objectives", "summary", "introduction", "transition", "reflection"}
BLOOM_ORDER = ["remember", "understand", "apply", "analyze", "evaluate", "create"]


NONE = "none"
RESERVED_MODULES = {"START", "EXAM"}


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except OSError as exc:
        sys.exit(_bad_input(f"cannot read {path}: {exc.strerror}"))
    except json.JSONDecodeError as exc:
        sys.exit(_bad_input(f"{path} is not valid JSON: line {exc.lineno}, column {exc.colno}: {exc.msg}"))


def _bad_input(message):
    print(f"ERROR: {message}", file=sys.stderr)
    return 2


def write_text(path, text):
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def norm_bloom(value):
    return (value or "").strip().lower()


def below(level, target):
    """True when both levels are known and level is lower than target."""
    level, target = norm_bloom(level), norm_bloom(target)
    return level in BLOOM_ORDER and target in BLOOM_ORDER and BLOOM_ORDER.index(level) < BLOOM_ORDER.index(target)


def table_row(*cells):
    """One markdown table row; pipes and line breaks inside cells are made safe."""
    return "| " + " | ".join(" ".join(str(c).split()).replace("|", "\\|") for c in cells) + " |"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("blueprint")
    ap.add_argument("--questions", help="question bank JSON: a list of items or {\"items\": [...]}")
    ap.add_argument("--out", help="write the coverage matrix markdown here")
    ap.add_argument("--alignment-map", help="write the Course Alignment Map markdown here")
    args = ap.parse_args()

    errors, warnings = [], []
    bp = load(args.blueprint)
    if not isinstance(bp, dict):
        sys.exit(_bad_input("the blueprint must be a JSON object"))
    if not str(bp.get("format", "")).startswith("presentation-blueprint/1"):
        warnings.append(f"format is {bp.get('format')!r}; expected presentation-blueprint/1.x")

    questions = []
    if args.questions:
        qb = load(args.questions)
        questions = qb.get("items", []) if isinstance(qb, dict) else qb

    seen = {}

    def register(kind, ident):
        if not ident:
            errors.append(f"{kind} without id")
            return
        if ident in seen:
            errors.append(f"duplicate id {ident!r} ({kind}; first seen as {seen[ident]})")
        else:
            seen[ident] = kind

    source_ids = set()
    for so in bp.get("source_objectives", []):
        register("source objective", so.get("id"))
        source_ids.add(so.get("id"))

    objectives = {}
    for ob in bp.get("objectives", []):
        register("objective", ob.get("id"))
        objectives[ob.get("id")] = ob
        for sid in ob.get("source_ids", []):
            if sid not in source_ids:
                errors.append(f"objective {ob.get('id')} references unknown source objective {sid!r}")
        if not ob.get("bloom"):
            warnings.append(f"objective {ob.get('id')} has no bloom level")

    analogies = {}
    domains = defaultdict(set)
    for an in bp.get("analogy_registry", []):
        aid = an.get("id")
        if not aid:
            warnings.append(f"analogy registry entry for {an.get('target_concept') or an.get('concept')!r} has no id")
            continue
        register("analogy", aid)
        analogies[aid] = an
        for oid in an.get("objective_ids", []):
            if oid not in objectives:
                errors.append(f"analogy {aid} references unknown objective {oid!r}")
        if not an.get("limitations"):
            warnings.append(f"analogy {aid} has no stated limitations")
        if not an.get("mapping"):
            warnings.append(f"analogy {aid} has no explicit source-to-target mapping")
        if an.get("source_domain"):
            domains[an["source_domain"].strip().lower()].add((an.get("target_concept") or "").strip().lower())
    for dom, targets in domains.items():
        if len(targets) > 1:
            warnings.append(f"source domain {dom!r} is used for different targets {sorted(targets)}; check for registry collisions")

    for ob in objectives.values():
        for pre in ob.get("prerequisites", []):
            if pre not in objectives:
                errors.append(f"objective {ob.get('id')} lists unknown prerequisite {pre!r}")

    q_by_id = {}
    for q in questions:
        register("question", q.get("id"))
        q_by_id[q.get("id")] = q
        oid = q.get("instructional_objective_id")
        if oid not in objectives:
            errors.append(f"question {q.get('id')} maps to unknown objective {oid!r}")
        if not q.get("rationale"):
            warnings.append(f"question {q.get('id')} has no rationale")

    # walk sessions in order
    order = 0
    first_seen = {}
    rows = defaultdict(lambda: {"sessions": set(), "segments": set(), "slides": [],
                                "activities": set(), "questions": set(), "status": set()})
    for sess in bp.get("sessions", []):
        register("session", sess.get("id"))
        for seg in sess.get("segments", []):
            register("segment", seg.get("id"))
            for oid in seg.get("objective_ids", []):
                if oid not in objectives:
                    errors.append(f"segment {seg.get('id')} references unknown objective {oid!r}")
            for act in seg.get("activities", []):
                register("activity", act.get("id"))
                for oid in act.get("objective_ids", seg.get("objective_ids", [])):
                    if oid in objectives:
                        rows[oid]["activities"].add(act.get("id"))
                        rows[oid]["status"].add("practiced")
                    elif "objective_ids" in act:
                        errors.append(f"activity {act.get('id')} references unknown objective {oid!r}")
            slides = seg.get("slides", [])
            if not slides:
                warnings.append(f"segment {seg.get('id')} has no slides")
            for sl in slides:
                register("slide", sl.get("id"))
                order += 1
                stype = sl.get("type", "")
                if stype in TEACH_TYPES and not sl.get("objective_ids"):
                    warnings.append(f"slide {sl.get('id')} is a {stype} slide with no objective")
                if not sl.get("title"):
                    warnings.append(f"slide {sl.get('id')} has no title")
                vis = sl.get("visual") or {}
                if vis and vis.get("kind") not in (None, "none") and not vis.get("alt") \
                        and not (sl.get("accessibility") or {}).get("long_description"):
                    warnings.append(f"slide {sl.get('id')} has a {vis.get('kind')} visual but no alt/long description")
                ex = sl.get("explanation") or {}
                if ex:
                    strategies = ex.get("strategy") or []
                    strategies = [strategies] if isinstance(strategies, str) else strategies
                    if ex.get("analogy_id") and ex["analogy_id"] not in analogies:
                        errors.append(f"slide {sl.get('id')} references unknown analogy {ex['analogy_id']!r}")
                    if "analogy" in strategies and not ex.get("analogy_id"):
                        warnings.append(f"slide {sl.get('id')} uses an analogy without a registry entry (analogy_id)")
                    for pr in ex.get("self_explanation_prompts", []):
                        if isinstance(pr, str) or not (pr.get("model_answer") or pr.get("feedback")):
                            warnings.append(f"slide {sl.get('id')} has a self-explanation prompt without a model answer or feedback")
                for qid in sl.get("question_ids", []):
                    if questions and qid not in q_by_id:
                        errors.append(f"slide {sl.get('id')} references unknown question {qid!r}")
                for oid in sl.get("objective_ids", []):
                    if oid not in objectives:
                        errors.append(f"slide {sl.get('id')} references unknown objective {oid!r}")
                        continue
                    r = rows[oid]
                    r["sessions"].add(sess.get("id"))
                    r["segments"].add(seg.get("id"))
                    r["slides"].append(sl.get("id"))
                    if stype in TEACH_TYPES:
                        r["status"].add("taught")
                        first_seen.setdefault(oid, order)
                    if stype in PRACTICE_TYPES or (sl.get("interaction") or {}).get("learner_action") in {"practice", "apply", "manipulate", "predict"}:
                        r["status"].add("practiced")
                    if stype in CHECK_TYPES:
                        r["status"].add("checked")
                    if stype in REFERENCE_ONLY_TYPES:
                        r["status"].add("referenced")

    for q in questions:
        oid = q.get("instructional_objective_id")
        if oid in objectives:
            rows[oid]["questions"].add(q.get("id"))
            rows[oid]["status"].add("assessed-below" if below(q.get("bloom_level"), objectives[oid].get("bloom")) else "assessed")
            qb_level, ob_level = norm_bloom(q.get("bloom_level")), norm_bloom(objectives[oid].get("bloom"))
            if qb_level and ob_level and qb_level != ob_level:
                if below(qb_level, ob_level):
                    warnings.append(f"question {q.get('id')} assesses {qb_level} but {oid} targets {ob_level} (below intended demand)")
                else:
                    warnings.append(f"question {q.get('id')} level {qb_level} differs from {oid} ({ob_level})")
    for ob in objectives.values():
        for ev in ob.get("evidence", []):
            if ev.startswith("Q-") and questions and ev not in q_by_id:
                warnings.append(f"objective {ob.get('id')} evidence {ev} not found in question bank")
            if ev.startswith(("ACT-", "LAB-")) and ev not in seen:
                warnings.append(f"objective {ob.get('id')} evidence {ev} is not an activity in any segment")

    # per-day presentations
    sessions = bp.get("sessions", [])
    deck_owner = {}
    for sess in sessions:
        decks = sess.get("presentations") or ([sess["deliverable"]] if sess.get("deliverable") else [])
        if not decks:
            warnings.append(f"session {sess.get('id')} has no presentation listed (deliverable/presentations)")
        for d in decks:
            if d in deck_owner and deck_owner[d] != sess.get("id"):
                errors.append(f"presentation {d!r} is shared by sessions {deck_owner[d]} and {sess.get('id')}; generate separate per-day presentations")
            deck_owner[d] = sess.get("id")

    # LMS module structure
    lms = bp.get("lms")
    if lms:
        overridden = bool(lms.get("overrides"))
        struct_issue = warnings.append if overridden else errors.append
        if overridden:
            warnings.append(f"LMS structure overrides recorded: {[o.get('what') for o in lms['overrides']]}")
        if lms.get("structure", "day-per-module") == "day-per-module":
            mods = lms.get("modules", [])
            types = [m.get("type") for m in mods]
            session_ids = [x.get("id") for x in sessions]
            day_mods = [m for m in mods if m.get("type") in ("day", "week", "session", "instructional")]
            mapped = [m.get("session_id") for m in day_mods]
            for sid in session_ids:
                c = mapped.count(sid)
                if c != 1:
                    struct_issue(f"session {sid} maps to {c} LMS instructional modules (expected exactly 1)")
            for m in day_mods:
                if m.get("session_id") not in session_ids:
                    struct_issue(f"day module {m.get('id')} maps to unknown session {m.get('session_id')!r}")
            if [x for x in mapped if x in session_ids] != [x for x in session_ids if x in mapped]:
                struct_issue("day modules are not in instructional-day order")
            if "start-here" not in types:
                struct_issue("no Start Here module")
            elif types[0] != "start-here":
                struct_issue("Start Here is not the first module")
            certified = any(src.get("type") == "official-objectives" for src in bp.get("course", {}).get("sources", [])) or bp.get("course", {}).get("certification")
            if "exam-prep" in types and types[-1] != "exam-prep":
                struct_issue("the exam-prep module is not last")
            if certified and "exam-prep" not in types and "concluding" not in types:
                warnings.append("certification program without an exam-prep module")
            pattern = lms.get("naming", "Day {n} | {theme}")
            if "{n}" in pattern:
                prefix = pattern.split("{n}")[0]
                for n, m in enumerate(day_mods, start=1):
                    if not str(m.get("title", "")).startswith(f"{prefix}{n}"):
                        warnings.append(f"module {m.get('id')} title {m.get('title')!r} doesn't follow the naming pattern {pattern!r}")

    # course design
    cd = bp.get("course_design")
    amap_lines = []
    if cd:
        mandated = {m.get("id") for m in cd.get("mandated_outcomes", [])}
        clos = {}
        for c in cd.get("clos", []):
            register("CLO", c.get("id"))
            clos[c.get("id")] = c
            for mid in c.get("maps_mandated", []):
                if mid not in mandated:
                    errors.append(f"{c.get('id')} maps to unknown mandated outcome {mid!r}")
        if not clos:
            errors.append("course_design has no CLOs")
        if len(clos) > 10:
            warnings.append(f"{len(clos)} CLOs; some may really be module-level outcomes")
        session_ids = {x.get("id") for x in sessions}
        mlos, clo_has_mlo, mlo_has_io = {}, defaultdict(list), defaultdict(list)
        for m in cd.get("modules", []):
            register("design module", m.get("id"))
            if m.get("session_id") and m["session_id"] not in session_ids:
                errors.append(f"design module {m.get('id')} references unknown session {m['session_id']!r}")
            for part in ("intro", "summary", "next_steps"):
                if not m.get(part):
                    warnings.append(f"module {m.get('id')} has no {part.replace('_', ' ')}")
            if not m.get("workload"):
                warnings.append(f"module {m.get('id')} has no workload estimate")
            elif not isinstance(m["workload"], dict):
                warnings.append(f"module {m.get('id')} workload should be an object with contact_h, independent_h, and assumptions")
            elif not m["workload"].get("assumptions"):
                warnings.append(f"module {m.get('id')} workload has no stated assumptions")
            if not m.get("mlos"):
                warnings.append(f"module {m.get('id')} has no MLOs")
            for mlo in m.get("mlos", []):
                register("MLO", mlo.get("id"))
                mlos[mlo.get("id")] = (m.get("id"), mlo)
                if not mlo.get("clo_ids"):
                    errors.append(f"{mlo.get('id')} is not linked to any CLO")
                for cid in mlo.get("clo_ids", []):
                    if cid not in clos:
                        errors.append(f"{mlo.get('id')} references unknown CLO {cid!r}")
                    else:
                        clo_has_mlo[cid].append(mlo.get("id"))
            for mat in m.get("materials", []):
                if mat.get("required", True) and not (mat.get("purpose") and mat.get("mlo_ids")):
                    warnings.append(f"required material {mat.get('id') or mat.get('title')} in {m.get('id')} lacks a purpose or MLO link (overstuffing risk)")
        # second pass: a material may support an MLO from any module, earlier or later
        for m in cd.get("modules", []):
            for mat in m.get("materials", []):
                for mid in mat.get("mlo_ids", []):
                    if mid not in mlos:
                        errors.append(f"material {mat.get('id')} references unknown MLO {mid!r}")
        for cid in clos:
            if not clo_has_mlo.get(cid):
                errors.append(f"{cid} has no module learning outcome supporting it")
        for oid, ob in objectives.items():
            for mid in ob.get("mlo_ids", []):
                if mid not in mlos:
                    errors.append(f"objective {oid} references unknown MLO {mid!r}")
                else:
                    mlo_has_io[mid].append(oid)
        if any(ob.get("mlo_ids") for ob in objectives.values()):
            for mid in mlos:
                if not mlo_has_io.get(mid):
                    warnings.append(f"{mid} has no instructional objective beneath it")
        summ_by_clo = defaultdict(list)
        assess_by_module = defaultdict(list)
        for a in cd.get("assessments", []):
            register("assessment", a.get("id"))
            if a.get("type") not in ("summative", "formative", "diagnostic"):
                errors.append(f"assessment {a.get('id')} type must be summative, formative, or diagnostic")
            assess_by_module[a.get("module_id")].append(a)
            if a.get("module_id") not in RESERVED_MODULES | {m.get("id") for m in cd.get("modules", [])}:
                errors.append(f"assessment {a.get('id')} has unknown module_id {a.get('module_id')!r}")
            if not a.get("clo_ids"):
                (errors.append if a.get("type") == "summative" else warnings.append)(f"assessment {a.get('id')} is not aligned to any CLO")
            for cid in a.get("clo_ids", []):
                if cid not in clos:
                    errors.append(f"assessment {a.get('id')} references unknown CLO {cid!r}")
                elif a.get("type") == "summative":
                    summ_by_clo[cid].append(a)
            for qid in a.get("question_ids", []):
                if questions and qid not in q_by_id:
                    errors.append(f"assessment {a.get('id')} references unknown question {qid!r}")
        for cid, c in clos.items():
            if not summ_by_clo.get(cid):
                errors.append(f"{cid} has no summative assessment")
            else:
                cl = norm_bloom(c.get("bloom"))
                leveled = [x.get("bloom") for x in summ_by_clo[cid] if x.get("bloom")]
                if leveled and all(below(x, cl) for x in leveled):
                    warnings.append(f"{cid} ({cl}) is only assessed summatively below its intended level")

        # Course Alignment Map (macro view)
        sess_by_id = {x.get("id"): x for x in sessions}
        amap_lines = ["| Module | Duration | CLOs | MLOs | Assessments (S/F/D) | Learning activities | Instructional materials | Technology | Est. workload |",
                      "|---|---|---|---|---|---|---|---|---|"]

        def fmt_assess(lst):
            return "; ".join(f"{(a.get('type') or '?')[0].upper()}: {a.get('title') or a.get('id')}" for a in lst) or NONE

        if assess_by_module.get("START"):
            amap_lines.append(table_row("Start Here", NONE, NONE, NONE, fmt_assess(assess_by_module["START"]), NONE, NONE, NONE, NONE))
        for m in cd.get("modules", []):
            sess = sess_by_id.get(m.get("session_id"), {})
            acts = [act for seg in sess.get("segments", []) for act in seg.get("activities", [])]
            acts = acts or m.get("activities", [])  # a design handed over before segments exist
            m_clos = sorted({cid for mlo in m.get("mlos", []) for cid in mlo.get("clo_ids", [])})
            mats = [f"{x.get('title')}{'' if x.get('required', True) else ' (optional)'}" for x in m.get("materials", [])]
            tech = [f"{t.get('name')} [{t.get('role', '?')}]" for t in m.get("technology", [])]
            wl = m.get("workload") or {}
            if isinstance(wl, dict):
                wl = f"{wl.get('contact_h', '?')} h contact + {wl.get('independent_h', '?')} h independent" if wl else NONE
            amap_lines.append(table_row(
                m.get("title") or m.get("id"), m.get("duration", NONE), ", ".join(m_clos) or NONE,
                ", ".join(str(x.get("id")) for x in m.get("mlos", [])) or NONE, fmt_assess(assess_by_module.get(m.get("id"), [])),
                ", ".join(f"{x.get('id')} ({x.get('type') or 'activity'})" for x in acts) or NONE,
                "; ".join(mats) or NONE, "; ".join(tech) or NONE, wl))
        if assess_by_module.get("EXAM"):
            amap_lines.append(table_row("Exam preparation / concluding", NONE, NONE, NONE, fmt_assess(assess_by_module["EXAM"]), NONE, NONE, NONE, NONE))
        amap_lines += ["", "**CLOs**", ""] + [f"- {cid} ({c.get('bloom', '?')}): {c.get('text', '').rstrip('.')}. MLOs: {', '.join(clo_has_mlo.get(cid, [])) or 'NONE'}; summative: {', '.join(a.get('id') for a in summ_by_clo.get(cid, [])) or 'NONE'}" for cid, c in clos.items()]

    # prerequisite order
    for oid, ob in objectives.items():
        for pre in ob.get("prerequisites", []):
            if pre in first_seen and oid in first_seen and first_seen[pre] > first_seen[oid]:
                warnings.append(f"prerequisite {pre} is first taught after {oid}")

    # coverage verdicts
    lines = ["| Source objective ID | Instructional objective ID | Bloom's level | Session | Segment | Slide IDs | Learning activity | Assessment IDs | Coverage status |",
             "|---|---|---|---|---|---|---|---|---|"]
    covered_sources = set()
    for oid, ob in objectives.items():
        r = rows[oid]
        status = r["status"]
        if ob.get("status") == "deferred":
            verdict = f"deferred ({ob.get('deferred_reason', 'reason missing')})"
            if not ob.get("deferred_reason"):
                errors.append(f"objective {oid} is deferred without deferred_reason")
        else:
            parts = [p for p in ("taught", "practiced", "assessed") if p in status]
            if "assessed-below" in status and "assessed" not in status:
                parts.append("assessed below intended level")
            verdict = "+".join(parts) if parts else ("referenced" if status else "ORPHAN")
            if not parts:
                errors.append(f"objective {oid} is {'only referenced' if status else 'not covered anywhere'}")
            else:
                if "taught" not in status:
                    errors.append(f"objective {oid} is never taught on a content slide")
                if args.questions and not status & {"assessed", "assessed-below"}:
                    errors.append(f"objective {oid} has no assessment item")
                if "practiced" not in status:
                    warnings.append(f"objective {oid} has no practice activity")
        covered_sources.update(ob.get("source_ids", []))
        lines.append(table_row(
            ", ".join(ob.get("source_ids", [])) or NONE, oid, ob.get("bloom") or "?",
            ", ".join(sorted(r["sessions"])) or NONE, ", ".join(sorted(r["segments"])) or NONE,
            ", ".join(r["slides"]) or NONE, ", ".join(sorted(r["activities"])) or NONE,
            ", ".join(sorted(r["questions"])) or NONE, verdict))

    deferred_sources = {so.get("id"): so for so in bp.get("source_objectives", []) if so.get("status") == "deferred"}
    for sid in sorted(source_ids - covered_sources):
        if sid in deferred_sources:
            if not deferred_sources[sid].get("deferred_reason"):
                errors.append(f"source objective {sid} is deferred without deferred_reason")
            lines.append(table_row(sid, *[NONE] * 7, f"deferred ({deferred_sources[sid].get('deferred_reason', 'reason missing')})"))
        else:
            errors.append(f"source objective {sid} has no instructional objective and is not deferred")
            lines.append(table_row(sid, *[NONE] * 7, "ORPHAN"))

    matrix = "\n".join(lines) + "\n"
    if args.out:
        write_text(args.out, "# Coverage matrix\n\n" + matrix)
    else:
        print(matrix)

    if args.alignment_map:
        if amap_lines:
            flags = [w for w in warnings + errors if any(k in w for k in ("CLO", "MLO", "material", "assessment", "workload", "module"))]
            text = "# Course Alignment Map (generated from the blueprint)\n\n" + "\n".join(amap_lines) + "\n"
            if flags:
                text += "\n## Alignment flags\n\n" + "\n".join(f"- {f}" for f in flags) + "\n"
            write_text(args.alignment_map, text)
        else:
            warnings.append("--alignment-map requested but the blueprint has no course_design block")

    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)", file=sys.stderr)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
