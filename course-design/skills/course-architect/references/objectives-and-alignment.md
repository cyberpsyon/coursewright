# Objectives and Alignment

## §1 The chain

```
Big vision → CLOs → MLOs → activities (practice) → assessments (evidence) → materials (preparation) → rubric criteria (standard)
```
Counts come from the institution profile. Generic: 3 to 9 CLOs, 2 to 5 MLOs per module. Every link is written in the course map. The objective's verb shows up again in the activity and the assessment. Materials exist only because an activity or assessment needs them.

## §2 Writing objectives

**Format.** Introduce once: "By the end of this course, you will be able to:" then a list. Each item has one observable verb, the content or skill, and a condition or standard when it sharpens the level.

**Quality checks (CA-2.1 to 2.5).**
- One observable verb. Not "understand, know, learn, appreciate, become familiar with."
- About what students do, not what the instructor covers.
- Clear to someone who hasn't taken the course. No unexplained jargon.
- A CLO is broad enough to be a major theme. An MLO is narrower and fits in its module.
- Says how well, when that matters ("with no more than two errors," "using APA 7").
- Fits the course level. Intro courses lean toward Remember through Apply with some Analyze; later and capstone courses reach Analyze through Create. Level limits the *final* demand, not scaffolded early work (decision D6).
- Not stacked. For "analyze, discuss, and evaluate," keep the highest one you assess.
- An objective isn't an activity. "Students will watch the video" describes a task, so it fails CA-2.1.

**Turning "understand" into evidence.** Ask: *"What would a student do that shows you they understand it?"* Then write that action.

| Vague | Observable |
|---|---|
| Understand the OSI model | Classify network problems by OSI layer using symptoms from a scenario |
| Know Excel | Build a spreadsheet with relative and absolute references that answers a business question |
| Appreciate cultural diversity | Compare two cultural perspectives on a workplace scenario and propose a response that addresses both |
| Learn APA | Format citations and references in APA 7 with no more than two minor errors |

**Verb bank (revised Bloom's).** Remember: define, list, identify, label, recall · Understand: explain, summarize, classify, interpret, paraphrase · Apply: use, demonstrate, solve, calculate, configure · Analyze: differentiate, organize, diagnose, troubleshoot, compare with criteria · Evaluate: critique, justify, recommend, defend · Create: design, construct, produce, plan, develop.
Some verbs change level with the task (compare, describe, discuss). Judge by what the assessment asks for.

**Knowledge type.** Tag each objective factual, conceptual, procedural, or metacognitive. Procedural ones need demonstration, practice, and performance. Conceptual ones need examples, non-examples, and transfer.

## §3 Proficiency scales and study-skill goals (optional, decision D4)

For standards-based grading or mastery paths, write three levels for a target MLO:

| Level | Meaning |
|---|---|
| Beyond | Uses the target in a new or harder situation |
| **At target** | **The MLO as written** |
| Approaching | Handles the simpler parts without major errors |

Goals about planning, monitoring, and motivation fit orientation modules, first-year courses, wrap-ups, and AI-literacy work. Make them observable too: "Set a weekly study goal and evaluate your progress against it using quiz results."

## §4 Mandated outcomes

1. Ask, or look up, whether a state catalog, accreditor, program, or certification sets the outcomes.
2. Find the current edition on the official site and record the edition and date. Many states publish a common course catalog or course numbering system with required outcomes; nursing, engineering, and business accreditors publish their own. Use only the official source.
3. Copy the outcomes **word for word** into `mandated_outcomes` and use them as the CLOs, or map the institution's CLOs to them. Don't reword them, even when a verb is weak. Write observable MLOs underneath and note "mandated; cannot change."
4. Keep program outcomes, core-curriculum goals, and certification objectives (with exam version) as separate lists with their own IDs.
5. If the lookup fails, ask before writing CLOs of your own.

## §5 MLOs

- Each one is tagged with the CLO it supports: "Compare frequency distributions… (CLO 2)."
- Together they cover every CLO, and every MLO maps to at least one.
- Achievable inside the module, with demand that grows across the course.
- Shown on the module overview page (CA-2.3), not only in the course map.
- IDs: `MLO 3.2` is module 3, objective 2. CLOs are `CLO 1`, `CLO 2`. Use the same IDs everywhere.

## §6 Course map

Use the institution's template when there is one. Otherwise use these columns, adapted from the course map template in *The Online Course Mapping Guide* (UC San Diego, CC BY 4.0, https://www.coursemapguide.com/):

| Module # and title | CLOs | MLOs (with CLO tags) | Assessments and rubrics (with MLO tags; "Not graded" if formative) | Activities: learner interaction (with MLO tags) | Materials (with MLO tags; "Optional" if none) |

Header: course, instructor, designer, date, version, program outcomes (optional), CLO list.

**Checks to run on any map** (automated by `scripts/validate_design.py`):
- Each CLO has at least one MLO and one summative assessment at its level.
- Each MLO has a CLO, a practice activity, and an assessment.
- Each assessment has an MLO, and practice comes before graded performance.
- Each required material has an MLO. Otherwise mark it optional or cut it.
- Nothing is tied to nothing.

## §7 Comments reviewers often make

"Several verbs in one objective." · "That's an activity, not an outcome." · "This MLO isn't tied to a CLO." · "The quiz tests recall, the objective says analyze." · "Objectives aren't on the overview page." · "The rubric grades formatting more than the skill." · "This CLO is narrow enough to be an MLO."
