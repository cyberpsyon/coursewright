# Bloom's Taxonomy, Alignment, and Assessment

Use during D2 (outcomes), D4 and V5 (assessment), and V6 (alignment). It covers the thinking each outcome demands at every layer (`hidoc-course-design.md` §2) and the items that measure it. The framework is the 2001 revision of Bloom's taxonomy. Evidence tags are defined in `hidoc-course-design.md`.

## Core rule: the task sets the level, not the verb

Decide what learners will actually do in their heads, then pick a verb that says so honestly.

- "Explain how symmetric and asymmetric encryption differ" is Understand.
- "Identify the cause from this set of symptoms" sounds like Remember, but it's diagnosis: **Analyze**.
- "Configure a firewall rule" by a known procedure is **Apply**, even if someone labels it Analyze.
- "Select the best storage class for this pattern and justify it" is **Evaluate**, even though "select" can be lower.

## Levels (verbs are hints, not proof)

| Level | The learner can... | Typical verbs |
|---|---|---|
| Remember | Retrieve facts and terms | define, list, name, recall, state |
| Understand | Explain, classify, compare, summarize, infer | explain, describe, classify, compare, interpret |
| Apply | Use a procedure in a situation | configure, calculate, solve, carry out, use |
| Analyze | Find parts, relationships, and causes | diagnose, troubleshoot, differentiate, correlate, examine |
| Evaluate | Judge against criteria | justify, recommend, critique, prioritize, defend |
| Create | Build something new and coherent | design, compose, develop, plan, propose |

**Rewrite verbs nobody can observe:** understand, know, learn, be aware of, be familiar with, appreciate. Ask what a learner would do to prove it.

**Type of knowledge** [C]. The revised taxonomy also sorts knowledge as factual, conceptual, procedural, or metacognitive. Use it to pick evidence: procedures need performance; concepts need explanation, sorting, or transfer.

## Four layers per objective (keep them separate)

| Layer | Example |
|---|---|
| **Source objective:** official ID and wording, verbatim | `2.4` *[text from the official exam objectives]* |
| **Instructional objective (IO):** observable, in your words, stable ID | `IO-2.4a` Given log excerpts, decide which indicator suggests a brute-force attack and justify it |
| **Intended demand** | Analyze; conceptual and procedural |
| **Evidence** | Scenario item with a log excerpt; lab with three log sets |

One source objective can produce several IOs at different levels. Its wording doesn't prove what the exam's items look like. Check the vendor's published exam description.

## Check the spread

After leveling, compare the set with what the job, exam, or next course really asks.
- If the target is application but the objectives sit at recall, say so. Learners can pass the quizzes and still fail at the task. Propose higher-level IOs beside the originals.
- If it's an awareness session, it doesn't need Create.
- **Don't cut lower levels just because they're lower.** Later work often depends on them (`cognitive-load-theory.md` §3).

## Assessment design

### Format doesn't set the level [C]

| Belief | Reality |
|---|---|
| Multiple choice only tests recall | A good stem with a log, chart, or case can test Apply, Analyze, and some Evaluate |
| A scenario means higher-order thinking | If the answer is a memorized definition, it's still Remember |
| Hands-on means Analyze | Following click-by-click steps isn't analysis. Reasoning about what's happening is |
| Discussion means Evaluate | "Discuss what a firewall is" is Understand at best |

Choose the format that gives the best evidence within your time and grading limits.

### The alignment chain

```text
Objective → explanation → activity → assessment → feedback
```

Each link must match the one before it in content **and** demand. If learners only rehearse recall and then face a case, the activity link is broken.

### Writing items (with `learning-experience-design.md` §5)

- **Original items only.** No exam dumps, copied vendor items, or "remembered" live questions.
- **One objective per item,** at its intended level, with the ID recorded.
- **A clear question in the stem.** No tricks, double negatives, or filler story.
- **Distractors from real errors,** parallel in length and grammar.
- **One defensible best answer.** If two experts could argue, rewrite it.
- **A rationale** for the key and for each important distractor.
- **A technical check.** Redo calculations and re-check facts against current documentation.
- **A label:** practice, formative, summative, or diagnostic. Keep keys out of learner files.
- **A version tag** for certification items. Recheck them when the vendor updates the exam.

### Question bank fields

`id` · `instructional_objective_id` · `source_objective_id` · `bloom_level` · `knowledge_type` · `purpose` (practice/formative/summative/diagnostic) · `format` · `stem` · `options[]` · `key` · `rationale` · `distractor_notes{}` · `session` · `segment` · `interleaved_from` · `sources[]`

### Explanation and transfer items

"Which explanation is wrong, and why?", "What changes if...?", and problems in unfamiliar settings give strong evidence above recall. Self-explanation prompts need a model answer or feedback. See `conceptual-explanations-and-analogies.md` §2 and §8.

## Coverage statuses (used in the coverage matrix)

- **Taught:** explained in a segment with slides and notes
- **Practiced:** learners do it, with feedback. Watching an example doesn't count
- **Assessed:** at least one item at the intended demand
- **Referenced:** only mentioned. **Not** coverage
- **Deferred:** cut on purpose, with the reason and where it could go

Report the combination, such as `taught+practiced+assessed`.

## Public sources

- Vanderbilt University Center for Teaching, *Bloom's Taxonomy*: https://cft.vanderbilt.edu/guides-sub-pages/blooms-taxonomy/
- Iowa State University CELT, *Revised Bloom's Taxonomy* (with the knowledge dimension): https://www.celt.iastate.edu/teaching/effective-practice/revised-blooms-taxonomy/
- Vanderbilt, *Writing Good Multiple Choice Test Questions*: https://cft.vanderbilt.edu/guides-sub-pages/writing-good-multiple-choice-test-questions/
- University of Waterloo, *Designing Multiple-Choice Questions*: https://uwaterloo.ca/centre-for-teaching-excellence/teaching-resources/teaching-tips/developing-assignments/assignment-design/designing-multiple-choice-questions
