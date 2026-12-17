# Canonical Presentation Blueprint (format 1.0)

The blueprint is the **single authoritative source** of a program's instructional presentation content. PowerPoint and HTML are renderings of it. The coverage matrix, speaker notes document, question bank, and LMS manifest all refer to its stable IDs.

**Rules**
- Visual redesign during rendering is allowed. Changing facts, instructional meaning, objectives, assessment answers, or scope is **not**, unless approved and recorded in the blueprint first.
- Edit the blueprint first, then re-render. Never patch content only in the PPTX or HTML. That's how formats drift apart.
- Only include the fields a slide needs. Empty fields are noise.
- File: `planning/presentation-blueprint.json` (JSON preferred; YAML acceptable if the user asks). One file per course. For very large courses, one file per session, sharing `course` metadata.
- Validate with `scripts/check_blueprint.py` (unique IDs, valid references, objective coverage).
- A small, complete example that passes is in `examples/sample-blueprint.json`, with its question bank in `examples/sample-questions.json`.

## ID conventions (stable: never renumber after approval)

| Entity | Pattern | Example |
|---|---|---|
| Source objective | official ID, verbatim | `2.4` |
| Instructional objective | `IO-<source>-<letter>` or `IO-<n>` | `IO-2.4a` |
| Session/day | `D<nn>` or `S<nn>` | `D02` |
| Segment | `<session>-SG<nn>` | `D02-SG03` |
| Slide | `<segment>-SL<nn>` | `D02-SG03-SL04` |
| Assessment item | `Q-<session>-<nnn>` | `Q-D02-014` |
| Activity / lab | `ACT-<segment>-<n>` / `LAB-<session>-<n>` | `LAB-D02-1` |

To insert a slide after approval, use a suffix (`D02-SG03-SL04b`) rather than renumbering.

## Structure

```json
{
  "format": "presentation-blueprint/1.0",
  "course": {
    "id": "sample-security-bootcamp",
    "title": "Entry-Level Security Bootcamp",
    "version": "1.0.0",
    "language": "en",
    "audience": { "baseline": "mixed", "prerequisites": ["basic networking"], "notes": "" },
    "delivery": { "mode": "instructor-led", "platform": "canvas", "async_review": true },
    "accessibility_target": "WCAG 2.2 AA (legal floor WCAG 2.1 AA)",
    "design": { "system": "program-default", "brand": { "primary": "#1F4E79" } },
    "sources": [
      { "id": "SRC-1", "title": "Exam objectives document", "version": "exam code + objectives version", "type": "official-objectives" }
    ]
  },
  "source_objectives": [
    { "id": "2.4", "text": "[verbatim official wording]", "source": "SRC-1", "domain": "2.0" }
  ],
  "objectives": [
    {
      "id": "IO-2.4a",
      "source_ids": ["2.4"],
      "text": "Given log excerpts, determine which indicator suggests a brute-force attack and justify the conclusion.",
      "bloom": "analyze",
      "knowledge_type": "conceptual+procedural",
      "prerequisites": ["IO-1.2b"],
      "evidence": ["Q-D02-014", "LAB-D02-1"]
    }
  ],
  "analogy_registry": [
    {
      "id": "AN-01",
      "target_concept": "public-key encryption",
      "objective_ids": ["IO-3.1a"],
      "source_domain": "mailbox with a mail slot",
      "audience": "mixed; no crypto background",
      "description": "Anyone can drop a letter in your slot; only your key opens the box.",
      "mapping": [
        { "source": "mail slot", "target": "recipient's public key", "relation": "anyone can use it to deliver (encrypt)" },
        { "source": "mailbox key", "target": "recipient's private key", "relation": "only the owner can open (decrypt)" }
      ],
      "limitations": "Doesn't cover signing (use the seal analogy, AN-02); real systems use hybrid encryption.",
      "misconceptions": ["The public key always 'locks' in every operation"],
      "technical_explanation": "Encrypt with the recipient's public key; only the matching private key decrypts.",
      "callbacks": ["D03-SG02"],
      "transfer_activity": "Q-D02-021",
      "status": "active"
    }
  ],
  "sessions": [
    {
      "id": "D02",
      "title": "Day 2: Threats, Indicators, and Logs",
      "theme": "Recognizing attacks from evidence",
      "duration_min": 390,
      "deliverable": "presentations/day-02",
      "segments": [
        {
          "id": "D02-SG03",
          "title": "Reading authentication logs",
          "objective_ids": ["IO-2.4a"],
          "duration_min": 20,
          "load_plan": { "intrinsic_strategy": "pre-train log fields; worked example then faded", "risks": ["split attention between log and legend"] },
          "activities": [ { "id": "ACT-D02-SG03-1", "type": "guided-practice", "objective_ids": ["IO-2.4a"], "description": "" } ],
          "slides": [ ]
        }
      ]
    }
  ]
}
```

## Slide object

```json
{
  "id": "D02-SG03-SL04",
  "objective_ids": ["IO-2.4a"],
  "title": "Spot the brute-force pattern",
  "purpose": "Learners see the indicator (many failures, one account, short interval) before practicing.",
  "type": "worked-example",
  "anchor": {
    "points": ["Many failed logins", "Same account", "Seconds apart"],
    "body": null,
    "code": { "language": "text", "content": "[log excerpt]", "highlight_by_step": [[2,3],[4,5,6]] }
  },
  "terms": [ { "term": "Indicator of compromise (IoC)", "definition": "Observable evidence that suggests a system may have been attacked." } ],
  "visual": {
    "kind": "code",
    "description": "Log excerpt; failures highlighted progressively",
    "signal": "highlight current lines",
    "alt": "Authentication log showing 40 failed logins for user admin within 90 seconds from one IP address, followed by a success."
  },
  "reveal": [
    { "step": 1, "show": "log lines 2-3 highlighted", "say": "Point at the timestamps" },
    { "step": 2, "show": "lines 4-6 highlighted + callout 'same account'" },
    { "step": 3, "show": "callout: conclusion + justification" }
  ],
  "interaction": null,
  "notes": {
    "script": "[speaker notes in spoken register]",
    "transition": "Now you try one with a twist.",
    "watch_for": "Learners call any failed login an attack; stress the pattern (volume + interval + target)."
  },
  "presenter_cues": ["Pause for prediction before step 3"],
  "learner_companion": "Short learner-facing explanation for asynchronous review (not the speaker notes).",
  "accessibility": { "long_description": null, "reading_order": ["title", "code", "callouts"] },
  "misconceptions": ["A single failed login is an indicator"],
  "duration_min": 3,
  "sources": ["SRC-1:2.4"],
  "visibility": { "instructor_only": ["notes", "presenter_cues"] }
}
```

### Optional `explanation` object (only for slides where explanation design matters)

```json
"explanation": {
  "strategy": "analogy",
  "prior_knowledge": "Learners know what a mailbox and a key are; they know encryption hides content.",
  "analogy_id": "AN-01",
  "self_explanation_prompts": [ { "prompt": "Why can't someone with your public key read your mail?", "model_answer": "Decryption needs the private key, which never leaves the owner." } ],
  "corrective_feedback": "If learners say the public key decrypts: contrast encrypt (recipient's public) vs sign (sender's private).",
  "transfer": "Q-D02-021",
  "interactive_representation": "Side-by-side mailbox | key diagram; corresponding parts highlighted together per step; mailbox panel removed at the end."
}
```

`strategy` is one of: plain-language, analogy, concrete-example, non-example, comparison, visual, worked-example, causal, self-explanation, elaborative-interrogation, predict-observe-explain, teach-back, authentic-scenario (one or more; one well-chosen strategy is usually enough). Analogy mapping and limits live in the registry entry, not repeated per slide. Anticipated misconceptions use the existing `misconceptions` field. See `conceptual-explanations-and-analogies.md`.

### Field reference

| Field | Required? | Notes |
|---|---|---|
| `id`, `title`, `type` | yes | Stable ID; type from the list below |
| `objective_ids` | yes for content slides | Empty only for pure transitions/intro |
| `purpose` | recommended | One sentence: what this slide must accomplish. Drives redesign decisions in HTML |
| `anchor` | yes | Learner-facing content: `points` (short phrases), `body` (full sentences where precision needs them), `code`, `table` |
| `terms` | when introducing vocabulary | Enables pre-training, glossary, consistent terminology |
| `visual` | when a visual carries meaning | `kind` from `mayer-principles.md` §7; `alt` required if it carries information |
| `reveal` | when pacing helps | Ordered steps; accumulative by default; mark `"replace": true` only for deliberate retrieval |
| `interaction` | only when it serves the objective | See below |
| `notes` | yes for instructor builds | `script`, `transition`, `watch_for` |
| `learner_companion` | required for async/review delivery when notes contain essential explanation | Written for the learner |
| `misconceptions`, `duration_min`, `sources`, `presenter_cues`, `accessibility` | as relevant | |
| `explanation` | only where explanation design matters | Strategy, prior knowledge, `analogy_id`, self-explanation prompts with model answers, corrective feedback, transfer item, interactive representation |
| `visibility.instructor_only` | yes if any instructor content | Renderers **exclude** these fields from student builds entirely |

### Slide types

`introduction` · `objectives` · `retrieval-recap` · `concept` · `comparison` · `process` · `architecture` · `worked-example` · `demonstration` · `case-study` · `scenario` · `guided-practice` · `independent-practice` · `knowledge-check` · `reflection` · `summary` · `transition`

### Interaction object

```json
{
  "pattern": "adjustable-parameter",
  "learner_action": "manipulate",
  "objective_ids": ["IO-1.4c"],
  "spec": "Slider for CIDR prefix /24 to /30 updates mask, block size, usable hosts for 192.168.10.77",
  "simplifications": "Excludes /31 and /32 special cases",
  "feedback": "Values update live; text states the relationship",
  "static_fallback": "Table of /24 to /30 values",
  "answer_visibility": "learner"
}
```

`pattern` matches slides-to-html's interaction library (progressive-reveal, interactive-diagram, step-through, comparison-toggle, adjustable-parameter, prediction, scenario-branching, classification, worked-example-reveal, completion, knowledge-check, expandable-explanation). `learner_action` is one of observe, predict, compare, manipulate, explain, practice, retrieve, apply. `answer_visibility` is `learner` (formative feedback included) or `instructor` (answers excluded from the student build).

Knowledge-check slides reference question-bank items (`"question_ids": ["Q-D02-014"]`) rather than duplicating them. The renderer pulls stem, options, key, and rationale from the bank.

## Course design (`course_design` block)

One source for outcomes and modules (`hidoc-course-design.md` §2-4). The course alignment map and the module layouts are **generated from it**, not maintained by hand. Edit here, then regenerate.

```json
"course_design": {
  "key_details": { "modality": "instructor-led + Canvas", "length": "4 days x 6.5 h", "credits_or_hours": "26 contact h",
                   "prerequisites": "basic hardware, operating system, and networking knowledge", "certification": "exam code + version" },
  "learner_analysis": "planning/course-plan.md#learners",
  "vision": "Graduates can secure, monitor, and respond like an entry-level security analyst and sit the exam with confidence.",
  "mandated_outcomes": [ { "id": "MAND-1", "text": "[verbatim institutional outcome]", "source": "program" } ],
  "clos": [
    { "id": "CLO-1", "text": "Analyze indicators of common attacks and select appropriate mitigations.", "bloom": "analyze", "maps_mandated": ["MAND-1"] }
  ],
  "modules": [
    {
      "id": "M01", "session_id": "D01", "title": "Day 1 | Threats and Vulnerabilities", "duration": "6.5 h",
      "intro": "Short, engaging scenario-based introduction.",
      "mlos": [ { "id": "MLO-1.1", "text": "Classify malware types from observed symptoms.", "clo_ids": ["CLO-1"], "bloom": "analyze" } ],
      "materials": [
        { "id": "MAT-D01-1", "title": "Day 1 presentation", "required": true, "use": "during",
          "purpose": "Explains attack categories used in LAB-D01-1", "mlo_ids": ["MLO-1.1"], "source": "created", "license": "own" }
      ],
      "technology": [ { "name": "Lab VMs", "role": "subject", "support": "institutional", "alternative": "screenshots + log files" } ],
      "workload": { "contact_h": 6.5, "independent_h": 1.5, "assumptions": "practice set of 20 items at about 1.5 min each, plus review" },
      "summary": "Key points; one retrieval prompt.", "next_steps": "Before Day 2: complete the practice set."
    }
  ],
  "assessments": [
    { "id": "DIAG-1", "type": "diagnostic", "title": "Start Here pre-assessment", "module_id": "START", "clo_ids": ["CLO-1"] },
    { "id": "FORM-D01", "type": "formative", "title": "Day 1 knowledge check", "module_id": "M01", "clo_ids": ["CLO-1"], "question_ids": ["Q-D01-001"] },
    { "id": "SUM-1", "type": "summative", "title": "Full-length practice exam", "module_id": "EXAM", "clo_ids": ["CLO-1"], "bloom": "analyze" }
  ]
}
```

Linking rules:
- `objectives[]` (instructional objectives) gain `"mlo_ids": [...]`, giving the chain official objective → IO → MLO → CLO.
- Each `course_design.modules[].session_id` matches one session (one instructional module per period by default). `START` and `EXAM` are reserved module IDs for Start Here and for exam prep or concluding resources. Any other `module_id` on an assessment must match a module.
- Every CLO needs at least one summative assessment at its level. Every MLO maps to at least one CLO. Every required material has a `purpose` and `mlo_ids`.
- Segment `activities[]` stay where they are. The alignment map pulls them per session. If a module has no segments yet (for example, a design fresh from `course-architect`), the map uses `modules[].activities` instead.

## LMS structure (`lms` block, when an LMS is selected)

```json
"lms": {
  "platform": "canvas",
  "structure": "day-per-module",
  "modules": [
    { "id": "M00", "type": "start-here", "title": "Start Here" },
    { "id": "M01", "type": "day", "session_id": "D01", "title": "Day 1 | Networking Foundations",
      "items": ["overview+objectives", "presentation:presentations/day-01.html", "activity:LAB-D01-1", "resource:port-reference", "knowledge-check:Q-D01-001..010"] },
    { "id": "M02", "type": "day", "session_id": "D02", "title": "Day 2 | Addressing and Subnetting" },
    { "id": "M99", "type": "exam-prep", "title": "Certification Exam Preparation" }
  ],
  "naming": "Day {n} | {theme}",
  "item_order": ["overview+objectives", "presentation", "activity", "resource", "knowledge-check"],
  "overrides": []
}
```

Defaults: `structure: "day-per-module"` (exactly one instructional module, type `day`, `week`, or `session`, per session, in session order), a `start-here` module first, an `exam-prep` module last when a certification is targeted. A session's `presentations` list may hold several decks (`["presentations/day-02a.html", "presentations/day-02b.html"]`); `deliverable` (single path) remains valid. Instructor overrides go in `overrides` as `{ "what": "...", "reason": "..." }`; `check_blueprint.py` then reports instead of failing.

## Program config (several related courses)

`program-config.json` holds shared settings that each course inherits: audience defaults, delivery, `design.system` and tokens, accessibility target, presentation format, deliverable set, operating mode. A course blueprint overrides only what differs (`"inherits": "program-config.json"`).

## Rendering contract

- **PowerPoint:** one slide per blueprint slide unless reveal steps are better as builds (use animations or build slides as the tool supports). Put `notes.script` plus `transition` and `watch_for` in the slide notes. Embed the slide ID in the notes footer (`[D02-SG03-SL04]`) for traceability.
- **HTML:** pass the blueprint to slides-to-html (see the input contract in that skill). It may split one blueprint slide into several scenes (`D02-SG03-SL04.1`, `.2`). This is recorded in its conversion report.
- **Both:** render from the same blueprint version. Record `course.version` in both outputs.
