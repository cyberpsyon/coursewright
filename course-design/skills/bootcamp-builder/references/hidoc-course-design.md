# Course-Level Design with the HIDOC Steps

**Credit and scope.** HIDOC (High-Impact Design for Online Courses) is the model of Bethany Simunich, Andrea Gregg, and Penny Ralston-Berg. This file borrows only the eight publicly listed step names as an organizing frame. The guidance under each step is this skill's own, backed by the public sources at the end. It isn't a summary of their book, isn't endorsed by the authors, and **isn't a substitute for the book**. For the model itself, the authors' design documents, and their free introductory course, go to https://hidocmodel.com/.

**Evidence tags used in every reference file of this skill**

| Tag | Meaning |
|---|---|
| **[R]** | Research-supported: experimental or review evidence in a cited public source |
| **[C]** | Context-dependent: sound, but depends on learners, task, or medium |
| **[H]** | Practical heuristic: a starting point to adjust, with no claim of a proven threshold |
| **[T]** | Technical, legal, or format requirement |

Course-level advice in this file is [C] or [H] unless tagged otherwise.

**Role.** This file decides how learners, outcomes, structure, assessment, materials, tools, support, and improvement fit together. Other references supply depth inside each step (§11).

---

## §0 Keep design, development, and delivery separate

| Phase | Question it answers | Output in this skill |
|---|---|---|
| **Design** | What should learners be able to do, and what plan gets them there? | `course_design` block, alignment map, module layouts |
| **Development** | What do we need to build? | Presentations, notes, labs, prompts, question bank, pages |
| **Delivery** | How will the instructor teach and adjust? | Teaching calendar, drafted messages, revision roadmap |

- Start from outcomes and evidence, then choose content (backward design: results, then evidence, then learning experiences).
- Set existing materials aside until the design shows which ones are needed. Reuse what fits.
- Expect to loop back. A later step may change an earlier one; update the blueprint and regenerate the views.
- Hold development until the course-level view is coherent. The one exception is **standalone onboarding** (`module-design-and-learner-support.md` §6), which can ship first.

---

## §1 Step 1: Learner Analysis

Do this once, early, and store it in `planning/course-plan.md` under "Learners". Every other file reads from it.

**Course facts to record:** title and code, level, length and schedule, credit or contact hours, expected enrollment, required or elective, prerequisites, what learners take next, modality, platform. For certification programs, add exam code and version and any voucher arrangement.

**Learner questions, and what each answer changes:**

| Ask | If the answer is... | Then |
|---|---|---|
| What do they already know and do? | Mixed | Add a diagnostic, optional refreshers, and tiered practice |
| | Mostly experienced | Cut introductory scaffolding (`cognitive-load-theory.md` §6) |
| Which prerequisites are shaky? | Any | Pre-train terms and tools; add worked examples |
| What do they tend to get wrong? | Known patterns | Fill the `misconceptions` fields; write refutation items and lab checkpoints |
| Why are they here? | Job, credential, requirement, curiosity | Pick scenarios from that context; add a "why this matters" line to each module |
| What else does the course quietly demand? | Reading load, math, file handling, typing, English proficiency | List it. Teach it, support it, or remove the demand |
| What devices, bandwidth, and software do they have? | Varied or unknown | Avoid single-platform tools; offer downloadable and low-bandwidth versions |
| What limits their time? | Work, caregiving, time zones | Name the time zone; keep the workload honest; make review flexible |
| How well do they manage their own study? | New to independent or online study | Give a visible path, smaller deadlines, and reminders |
| What help is available locally? | Little | Build more support into the materials |

**Rules**
- Don't infer ability, access, or experience from demographics. Ask, and make sharing optional.
- Collect only what a design decision needs. Prefer anonymous or aggregated data, and keep sensitive details out of planning files.
- If the input includes student records, survey responses, or grades, tell the user to follow their institution's policy on student records before uploading, and work from de-identified data by default.

---

## §2 Step 2: Learning Outcomes

1. **Write a one- or two-sentence vision first.** What should learners still be able to do, on their own, a year later?
2. **Draft course learning outcomes (CLOs).** Test each one:
   - One observable verb, no "understand", "know", or "learn"
   - Readable by someone who hasn't taken the course
   - Big enough to be a course result, not the title of an assignment
   - Says how well, where the quality of performance matters
   - Realistic for the time available, at the intended cognitive level (`blooms-reference.md`)
3. **Keep the list short [H].** If there are more than about ten, some are probably module outcomes.
4. **Write module learning outcomes (MLOs) at Step 7 depth,** once module content is clear. Each MLO feeds at least one CLO. A module may cover only part of a CLO.

```text
Vision → CLOs → MLOs → instructional objectives (IOs) → activities → assessment evidence
```

**Keep imposed outcomes separate from yours.**
- *Institution, program, or accreditor outcomes:* copy verbatim into `mandated_outcomes`. If one can't be measured as written, write a measurable CLO that maps to it.
- *Certification exam objectives:* copy verbatim into `source_objectives` with the exam code and version. Don't turn every exam objective into a CLO. Map them through IOs and MLOs, so a short bootcamp may have a handful of CLOs sitting above dozens of exam objectives.
- Exam coverage lives in the coverage matrix. Course coherence lives in the alignment map.

---

## §3 Step 3: Course Structure

- **Order by dependency.** What's taught first should make the next thing possible (`cognitive-load-theory.md` §3).
- **Default: one instructional module per scheduled period.** Four days means four modules; eight weeks means eight. The instructor can override this. Record the reason in `lms.overrides`. If the rule would split one idea across two modules, raise it rather than forcing the fit.
- **Bookend the course.** Start Here comes before instruction. A closing module (exam preparation, capstone, or reflection) comes after it.
- **Keep every module's pattern the same,** so learners spend effort on content instead of navigation.
- **Short and long versions of one course [H]:** plan the longer one first, then cut. Deciding what to drop is easier than inventing filler.
- Draft the alignment map (§4) before building anything.

---

## §4 One blueprint, two views

Both views are generated from the `course_design` block (`presentation-blueprint.md`). Don't maintain them by hand.

**Course alignment map** (`planning/course-alignment-map.md`, from `scripts/check_blueprint.py --alignment-map`)

| Module | Duration | CLOs | MLOs | Assessments (S/F/D) | Learning activities | Instructional materials | Technology | Est. workload |
|---|---|---|---|---|---|---|---|---|

Read across for gaps inside a module and down for gaps in the course. Look for CLOs that are never assessed, activities or readings that serve no outcome, assessments harder than the practice before them, missing prerequisites, duplicated material, uneven workload, and modules with no chance for feedback.

**Module layouts** (`planning/module-layouts/`, one per module): ID, title, duration, CLOs, MLOs, introduction, materials with purpose and required or optional, activities, formative checks, summative work, technology, workload with assumptions, summary, next steps. Page rules are in `module-design-and-learner-support.md`.

**Not the same as the coverage matrix,** which tracks official objective → IO → slides, activities, and items.

---

## §5 Step 4: Assessments & Activities

Choose the evidence before the content.

| Type | Job | Design rule |
|---|---|---|
| **Diagnostic** | Shows what learners bring | Ungraded; results must change something |
| **Learning activity** | Practice with room to fail | Low or no stakes, retries, feedback per attempt |
| **Formative** | Tells learner and instructor where things stand | Return it while there's still time to use it |
| **Summative** | Shows whether a CLO was met | Same demand as the CLO, and practiced beforehand |

**Alignment rules**
- Every CLO has at least one summative assessment at its level. Every summative assessment serves at least one CLO.
- If no reasonable assessment exists for a CLO, rewrite the CLO. If a must-keep assignment matches no CLO, add or revise one, or drop the assignment.
- If you can't say what an activity prepares learners for, cut it.

**For certification programs:** summative evidence is usually a full-length practice exam plus performance tasks. The vendor's exam is outside the course. Formative evidence comes from daily checks and lab checkpoints, and diagnostics from Start Here.

**Authentic tasks.** Prefer work that resembles the job: diagnose a fault, respond to a case, justify a choice between options, write the memo or ticket the role requires. More than one answer may be defensible, so the criteria must say what makes an answer good.

**Choice.** Offer options in topic, format, or audience when the format isn't the skill being measured. Every option needs the same outcome, similar effort, and the same criteria.

**Integrity.** Design first: authentic prompts, process evidence, item banks, clear rules on AI use. Then follow institution and vendor policy. Never weaken exam security.

**Interaction.** Check that each module has the interaction its outcomes need: with content, with peers, with the instructor. For credit-bearing U.S. distance education, **regular and substantive interaction** is part of the federal definition in 34 CFR 600.2 [T]: instructor engagement on a predictable schedule, using at least two listed kinds of activity (such as direct instruction, feedback on coursework, or answering content questions). Flag it and ask the institution how it's documented. Non-credit programs usually fall outside it, so confirm rather than assume.

---

## §6 Step 5: Instructional Materials

- **Work back from the assessment.** Required material is what learners need to do the task well. Everything else is optional or cut.
- **Find, then select, then make.** Name the job the material must do, look for open, library, vendor, or existing sources, and create only what's missing.
- **Screen each candidate:** accurate and current · on target for an MLO · right length · reachable without a needless account or fee · accessible · represents varied people and contexts · licensed for this use.
- **Record for each item:** purpose, MLOs, required or optional, when it's used, source, license (`materials[]` in the blueprint).
- **Check accessibility before you build around an item:** captions, transcripts, alt text, real headings, tagged tables, contrast (`learning-experience-design.md` §4).
- **Say why learners need it** and what they'll do with it next. A bare list of links isn't a lesson.

**Recorded or live topical lectures:** one topic each, a stated goal, a few key points, visuals that carry meaning, a planned pause for learners to do something, and a script in the notes. Short, separate pieces are easier to revisit and replace. See `mayer-principles.md`.

---

## §7 Step 6: Technology & Tools

- **Start with the learning need,** then ask which tool meets it with the least setup.
- **Prefer institution-supported tools.** They usually come with a help desk and a privacy and accessibility review. Confirm that rather than assuming it.
- **Check each tool for:** purpose, accessibility, device and browser coverage, reliability, learning curve, support, cost to learners, data collected, and a fallback.
- **Add few new tools,** and give each a short demonstration plus an ungraded practice run before it counts.
- **Separate subject technology from delivery technology.** If the tool is what's being taught, time spent learning it belongs in the objectives. If it only delivers content, its learning curve is overhead to minimize.
- **Interactive HTML** must earn its place by supporting an objective, and it must be tested where learners will open it (`canvas-deployment.md`).
- **Discussion boards** work when there's something to work out: a case, a disagreement, a peer review, a Q&A thread. "Everyone post an answer to the same question" rarely does.

---

## §8 Step 7: Online Learning Support

Support is designed in, not added after complaints. In a room, learners can read the instructor's tone, copy a neighbor, or ask in passing. On a page, whatever isn't written doesn't exist.

From any page, a learner should be able to answer: Where do I start? What will I be able to do? Why does it matter? What exactly do I do, by when? How will it be judged? Where do I get help? What's next?

Implementation is in **`module-design-and-learner-support.md`**.

---

## §9 Step 8: Continuous Improvement

**Before launch, check four things**
1. *Can the instructor run it?* Put grading, feedback, and messages on the teaching calendar. If it doesn't fit, shrink the plan.
2. *Can learners finish it?* Estimate workload and look for spikes.
3. *Does it vary?* Activities and materials should differ for a reason, without adding tools.
4. *Is it still aligned?* Regenerate the alignment map.

**Workload**
- For U.S. credit courses, 34 CFR 600.2 describes a credit hour as roughly one hour of instruction plus at least two hours of other student work each week for about 15 weeks, or an equivalent amount [T]. A 3-credit course therefore lands near nine hours a week. Institutions set their own definition, so ask.
- Give learners more time for doing than for reading and watching [H].
- In bootcamps, contact time dominates. Report contact and independent hours separately, with assumptions.

**Pacing arc [H]:** more structure, shorter tasks, and faster feedback early; more independence, choice, and integration late.

**After launch,** collect feedback and performance evidence and keep a revision roadmap (`course-delivery-and-improvement.md` §4-5). A passed checklist shows the course is ready. It doesn't show that people learned.

---

## §10 Presence: Community of Inquiry

The Community of Inquiry framework (Garrison, Anderson & Archer) describes three overlapping kinds of presence. Plan an opportunity for each where the course calls for it.

| Presence | In plain terms | Ways to design for it |
|---|---|---|
| **Teaching** | Someone is organizing, guiding, and explaining | Clear structure, welcome, demonstrations, purposeful announcements, useful feedback, a Q&A channel with stated response times |
| **Cognitive** | Learners are working out meaning | Real problems, guided inquiry, decisions to justify, reflection, transfer tasks |
| **Social** | Learners come across as real people to each other | Introductions, paired troubleshooting, peer explanation, shared problem solving. Skip forced group work when it serves no outcome |

Clear structure plus regular dialogue helps remote learners feel less alone [H]. Match the amount of independence to how ready learners are for it.

**Planned presence isn't delivered presence.** The design makes room; the instructor still has to show up. **Never present AI-written text, automated feedback, or scheduled posts as personal, in-the-moment interaction.** Label automated feedback as automated.

---

## §11 Which file owns what

| Reference | Owns |
|---|---|
| This file | Course-level decisions, alignment, module organization, course QA |
| `blooms-reference.md` | Cognitive demand, item writing, coverage statuses |
| `cognitive-load-theory.md` | Sequencing, scaffolding, worked examples, labs |
| `mayer-principles.md` | Words, pictures, narration, slide design |
| `conceptual-explanations-and-analogies.md` | Explanation strategy, analogies, misconceptions, transfer |
| `learning-experience-design.md` | Scope, task analysis, usability, accessibility, experience QA |
| `session-design.md` | Pacing within a day or session |
| `module-design-and-learner-support.md` | Module pages, Start Here, prompts |
| `course-delivery-and-improvement.md` | Teaching calendar, feedback, revision |
| `presentation-blueprint.md` | The structured spec and stable IDs |
| `canvas-deployment.md` | Canvas implementation |
| `course-architect` (sibling skill) | QM/OSCQR-based reviews and revisions; approved design blueprints |
| `slides-to-html` (sibling skill) | Interactive HTML rendering |
| `canvas-proofreader` (sibling skill) | Spelling, consistency, and math checks on a finished Canvas course |

Single sources: learner analysis (course plan) · outcomes and IDs (blueprint) · accessibility target (course metadata) · course QA (§12).

---

## §12 Consolidated course-level QA

Mark each item pass or fail with evidence. Tags list related standard numbers: Quality Matters (QM) Higher Education Rubric, 7th ed., and OSCQR 4.0 (SUNY Online, CC BY 4.0). The wording is this skill's, not either rubric's.

**Alignment**
- [ ] Every CLO has supporting materials and a summative assessment at its level. *(QM 3.1, 4.1 · OSCQR 9, 45)*
- [ ] Every MLO feeds a CLO, and every CLO has MLOs under it. *(QM 2.2 · OSCQR 9)*
- [ ] Every activity and required material names the outcome it serves. *(QM 2.4, 4.2, 5.1 · OSCQR 19, 29)*
- [ ] Learners practice at the assessed level before it counts. *(QM 3.4, 5.1 · OSCQR 47)*
- [ ] No gaps, duplicates, or overstuffed modules.

**Organization**
- [ ] A new learner can find the starting point from the home page alone. *(QM 1.1 · OSCQR 1)*
- [ ] Order follows dependencies; names and layout repeat across modules. *(QM 1.2, 8.1 · OSCQR 2, 16)*
- [ ] Required and optional items are labeled. *(QM 4.2, 8.1 · OSCQR 16)*
- [ ] Each module opens with context and closes with a next action.

**Support**
- [ ] Communication norms, technology needs, and help channels are posted, with nothing invented. *(QM 1.3-1.6, 7.1-7.4 · OSCQR 5, 6, 11, 13)*
- [ ] Prompts pass the clarity check in `module-design-and-learner-support.md` §7. *(QM 2.4, 3.3 · OSCQR 19, 46)*
- [ ] Materials, tools, and interactions meet the accessibility target. *(QM 8.2-8.7 · OSCQR 15, 34-37; WCAG 2.1 AA floor, 2.2 AA target)*
- [ ] First useful feedback arrives early. *(QM 3.5, 5.3 · OSCQR 38, 47)*

**Teaching and learning experience**
- [ ] Teaching and cognitive presence are planned, and social presence where it helps. *(QM 1.8, 1.9, 5.2, 5.3 · OSCQR 38-43)*
- [ ] Learner workload is estimated with assumptions, and the instructor's workload fits the calendar.
- [ ] Learners apply something in every module.
- [ ] Nobody is disadvantaged by how they attend (§13).

**Improvement**
- [ ] Short feedback instruments and an instructor reflection are planned. *(OSCQR 50)*
- [ ] A revision roadmap exists, and effectiveness claims cite evidence.

**Stress tests [H].** Ask what happens if:
1. A learner's only device is a phone, a Chromebook, or an old laptop.
2. The main tool or lab goes down on the day it's needed.
3. A learner can't get the lab supplies, license, or software.
4. Two learners choose different project options. Is the effort similar, and are they judged the same way?
5. A key link dies, or a license doesn't cover this use.
6. The topic is distressing or personal for someone in the group.
7. A learner fails the first check. Does the feedback say what to do next, and can they reach a person?
8. One member of a group disappears.
9. Someone attends remotely, watches later, or misses a day. Do they get everything that was said aloud?

**Not a certification.** Passing doesn't mean QM certification, an OSCQR review, accreditation, or legal compliance. Never say it does. For a scored review, hand off to `course-architect`.

---

## §13 Modalities

Alignment, accessibility, and support don't change with format. These do:

| Modality | Adapt |
|---|---|
| In person, including bootcamps | Use the LMS for what learners need before, during, and after. Don't rebuild the whole session online, but fully write up anything assigned for independent work |
| Online, live | Plan breakouts and pauses; record and post written key points; don't require cameras without a reason |
| Online, asynchronous | Write full learner-facing explanations with captions; give a strong path; schedule instructor presence |
| Hybrid | Decide what each setting does best, and make the online part real work |
| HyFlex or dual-mode | Give every mode the same instructions, announcements, and materials, including what's said in the room |
| Self-paced | Feedback on every check, clear completion criteria, no reliance on a live instructor |

If learners may shift between formats, design the asynchronous version first [H]. It forces you to write down what would otherwise only be said.

For instructor-led courses with an LMS, tag each item `before`, `during`, `after`, or `independent`.

---

## Public sources

- HIDOC, authors' site, design documents, and free introductory course: https://hidocmodel.com/
- HIDOC step names, University of South Carolina Center for Teaching Excellence: https://sc.edu/about/offices_and_divisions/cte/online_learning/online_course_design/
- HIDOC steps and book citation, Quality Matters conference handout (Simunich, Gregg & Ralston-Berg, 2024): https://qualitymatters.org/sites/default/files/presentations/Handout_HIDOC_and_AI.pdf
- Backward design, Washington State University: https://teach.wsu.edu/resources/teaching-toolkit/backward-design/ and Ohio State University: https://teaching.resources.osu.edu/teaching-topics/using-backward-design-plan-your
- Community of Inquiry, Athabasca University: https://coi.athabascau.ca/ and University at Buffalo: https://www.buffalo.edu/catt/teach/develop/teach/learning-environments/community-of-inquiry.html
- Credit hour, distance education, and regular and substantive interaction, 34 CFR 600.2: https://www.ecfr.gov/current/title-34/subtitle-B/chapter-VI/part-600/subpart-A/section-600.2
- QM Higher Education Rubric standards, 7th ed. (© Quality Matters): https://www.qualitymatters.org/sites/default/files/PDFs/StandardsfromtheQMHigherEducationRubric.pdf
- OSCQR 4.0 (SUNY Online, CC BY 4.0): https://oscqr.suny.edu/get-oscqr/
