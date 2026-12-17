# Design File and Handoff Contract (course-architect → bootcamp-builder)

course-architect stores every Build/Revise design in **one file**: `planning/presentation-blueprint.json`, using bootcamp-builder's **presentation-blueprint/1.0** format, so bootcamp-builder can pick it up and go straight to production (slides, labs, HTML lessons, Canvas deployment) without redoing design. Human-readable views (course map, module layouts, syllabus draft, pages) are generated from it; edit the JSON first, then regenerate.

## What course-architect fills

```json
{
  "format": "presentation-blueprint/1.0",
  "course": {
    "id": "intro-computing-sp27", "title": "Introduction to Computing", "version": "0.1.0", "language": "en",
    "audience": { "baseline": "beginners", "prerequisites": [], "notes": "dual-credit + working adults" },
    "delivery": { "mode": "online-async", "platform": "canvas", "async_review": true },
    "accessibility_target": "WCAG 2.2 AA (legal floor WCAG 2.1 AA)",
    "sources": [ { "id": "SRC-1", "title": "[state or program] learning outcomes", "version": "2025", "type": "mandated-outcomes" } ]
  },
  "source_objectives": [],
  "objectives": [],
  "sessions": [ { "id": "W01", "title": "Week 1: Hardware", "theme": "", "duration_min": 540, "segments": [] } ],
  "course_design": {
    "key_details": { "modality": "online asynchronous", "length": "16 weeks", "credits_or_hours": "3 credits", "prerequisites": "none" },
    "learner_analysis": "planning/learner-analysis.md",
    "vision": "…", "transfer_goals": ["…"], "essential_questions": ["…"],
    "mandated_outcomes": [ { "id": "MAND-1", "text": "[verbatim]", "source": "[catalog, edition]" } ],
    "clos": [ { "id": "CLO-1", "text": "…", "bloom": "apply", "knowledge": "procedural", "maps_mandated": ["MAND-1"] } ],
    "modules": [ {
      "id": "M01", "session_id": "W01", "title": "Module 1: Hardware", "duration": "1 week", "dates": "Jan 20–26",
      "intro": "…", "why": "…",
      "mlos": [ { "id": "MLO-1.1", "text": "…", "clo_ids": ["CLO-1"], "bloom": "understand", "scale": { "4": "…", "3": "(the MLO)", "2": "…" } } ],
      "materials": [ { "id": "MAT-M01-1", "title": "…", "required": true, "use": "independent", "purpose": "…", "mlo_ids": ["MLO-1.1"], "source": "OER", "license": "CC BY 4.0", "minutes": 40, "accessibility": "captioned" } ],
      "activities": [ { "id": "ACT-M01-1", "type": "discussion", "title": "…", "mlo_ids": ["MLO-1.1"], "graded": false, "interaction": ["learner-learner", "instructor"], "minutes": 75 } ],
      "technology": [ { "name": "…", "role": "subject|delivery", "support": "institutional", "alternative": "…", "privacy_url": "[[URL]]", "accessibility_url": "[[URL]]" } ],
      "workload": { "contact_h": 0, "independent_h": 8.5, "assumptions": "see planning/workload.md" },
      "summary": "…", "next_steps": "…", "pages": ["course-site/M01/overview.html", "course-site/M01/wrap-up.html"]
    } ],
    "assessments": [ {
      "id": "SUM-1", "type": "summative", "title": "…", "module_id": "M01", "clo_ids": ["CLO-1"], "mlo_ids": ["MLO-1.1"], "bloom": "apply",
      "points": 100, "weight_group": "Projects", "rubric": "RUB-1", "ai_use": "support-with-disclosure", "prompt": "course-site/M01/sum-1.html"
    } ],
    "rubrics": [ { "id": "RUB-1", "title": "…", "criteria": [ { "name": "…", "mlo_ids": ["MLO-1.1"], "points": 100, "levels": [ { "label": "Strong", "points": 100, "descriptor": "…" }, { "label": "Getting there", "points": 70, "descriptor": "…" }, { "label": "Not yet", "points": 40, "descriptor": "…" } ] } ] } ]
  },
  "course_architect": {
    "version": "1.0", "profile": "generic", "status": "draft|approved", "approved_at": null,
    "institution_rules": { "clo_range": [3, 9], "mlo_range": [2, 5] },
    "standards_tags": { "SUM-1": ["QM 3.1", "QM 3.3", "OSCQR 45", "OSCQR 46"] },
    "research_notes": [ "D2: chunking justified by CLT segmenting, not Miller's 7±2" ],
    "deliverables": [ "planning/course-map.md", "planning/syllabus-draft.md", "course-site/…" ],
    "open_placeholders": [ "[[OFFICE HOURS]]", "[[TECH SUPPORT URL]]" ]
  }
}
```

**Rules that keep bootcamp-builder's `check_blueprint.py` happy** (tested):
- One skeleton `sessions[]` entry per instructional module, `segments: []`, and `course_design.modules[].session_id` pointing to it. Use `W01…` for weeks, `D01…` for bootcamp days.
- Mandated institutional outcomes go in `course_design.mandated_outcomes` only. Put **certification exam objectives** (CompTIA, AWS, Microsoft) in `source_objectives` only when the build is heading to bootcamp-builder for production; bootcamp-builder then writes the instructional objectives (IOs) that cover them.
- Every CLO needs ≥1 summative assessment with `bloom` at or above the CLO level; every MLO ≥1 CLO; every required material a `purpose` and `mlo_ids`.
- Extra keys (`activities`, `rubrics`, `course_architect`, `dates`, `why`, `scale`) are ignored by the checker and read by bootcamp-builder as design context.
- A "no presentation listed" warning for each session is expected until bootcamp-builder renders decks.

## Handoff steps

1. course-architect finishes Build (or Revise) and the user approves the blueprint → set `course_architect.status = "approved"` and `approved_at`.
2. Run `scripts/validate_design.py planning/presentation-blueprint.json` (course-architect rules) and, if bootcamp-builder is installed, its `check_blueprint.py` (format rules). Fix errors.
3. Tell the user: "Design approved. bootcamp-builder can produce slides/labs/HTML from `planning/presentation-blueprint.json`." If they say go, invoke bootcamp-builder with the file path; it skips its Phase 1 and starts at Phase 2 (Start Here, module layouts, presentation blueprint, notes, assessments).
4. Changes discovered during production flow back into the same file; course-architect can re-run Assess on the produced course later.
