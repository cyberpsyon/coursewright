# Learning Experience Design: Scope, Tasks, Usability, Accessibility, QA

This file covers whether people can actually use what you build. Course-level design belongs to `hidoc-course-design.md`, and thinking demands to `cognitive-load-theory.md`. Evidence tags are defined in `hidoc-course-design.md`. Most advice here is [C] or [H]. When it conflicts with an [R] finding, the finding wins unless the situation is clearly outside its limits.

---

## §0 The stance

- **Remove useless difficulty, keep useful difficulty.** A good interface feels effortless. Good learning usually takes effort. Fix the confusing button; keep the hard problem.
- **Engaging isn't the same as effective** [C]. Judge each design choice by whether it helps people understand, perform, get access, or work alone.
- **You aren't the learner.** Test with people who resemble the real audience whenever you can.

---

## §1 Scope agreement

Even an internal request ("build us a certification bootcamp") needs one. Scale it to the job.

1. **What's the problem?** What evidence shows it? Who has talked to the people who do the work?
2. **Is teaching the fix?** A missing tool, a bad process, or unclear accountability won't be solved by a course. Keep asking why until you reach a cause, and say so briefly if training isn't the answer.
3. **What will success look like?** Agree on one or two measures: pass rate, lab completion, quality of a work sample, error rate.
4. **What's in scope?** Deliverables, owners, dates, review steps, and what gives way if the schedule slips.
5. **Who checks accuracy?** Name the subject expert and what they're approving.

Record it in `planning/course-plan.md`. The D1 intake and learner analysis (`hidoc-course-design.md` §1) supply most of the answers, so don't ask twice. Material scope changes go back for approval.

---

## §2 Task analysis and the content filter

### Break the task down [C]

| For each step | Record |
|---|---|
| Action | What the person does |
| Success | How they know it worked |
| Tools | What they use |
| Know-how | What they must know or be able to do first |
| Judgment | What they decide, and on what basis |
| Risk | Safety, security, privacy, or compliance concerns |
| **Failure** | **How people usually get this wrong** |

The failure row is the most useful. It feeds scenarios, misconception notes, lab checkpoints, and distractors. Interview more than one expert, and check what they say against current documentation.

For certification programs, analyze the job task as well as the exam task. Exam technique isn't a replacement for competence.

### Filter the content [H]

Keep an item only if learners need it to do the task, it supports an agreed measure, and it fits this audience. Move "nice to know" material to an optional reference instead of deleting it. Ask experts to define every acronym they use.

### Describe the learner by situation

Write one or two short profiles from evidence: prior knowledge, job context, constraints. "Help-desk technician, two years in, strong on Windows, new to Linux" is useful. Age and gender aren't.

Sketch the journey from sign-up to the weeks after the course. For each stage, note what learners are doing, where, with whom, and how they probably feel. Look for trouble spots: setup frustration before day 1, overload mid-course, nerves before the exam.

---

## §3 Usability heuristics for learning [H]

Based on Nielsen Norman Group's ten heuristics, applied to courses.

| Heuristic | In a course |
|---|---|
| Show system status | Progress, current location, and a visible response to every action |
| Match the real world | Job language, realistic cases, acronyms spelled out |
| Give control and exits | Back, undo, retry, reset. No dead ends |
| Be consistent | Same patterns, labels, and controls across modules and decks |
| Prevent errors | Constrain inputs and confirm destructive steps. Checklists catch slips (right intention, wrong action). Better explanations fix mistakes (wrong mental model) |
| Recognition over recall | Keep references in view. **Exception:** retrieval practice asks for recall on purpose |
| Flexibility | Guidance for beginners, shortcuts and skips for experts |
| Minimalism | Nothing that doesn't help the task |
| Recover from errors | Say what went wrong, why, and what to try next |
| Help | Short, task-based, next to where it's needed |

Assume something will fail. Make errors easy to notice and undo, and treat a learner's wrong answer as practice.

---

## §4 Accessibility

**Design target: WCAG 2.2 AA. Legal floor for U.S. public colleges: WCAG 2.1 AA [T].** The Department of Justice's ADA Title II rule adopts WCAG 2.1 AA for state and local government web content and mobile apps. An interim final rule published April 20, 2026 set compliance dates of **April 26, 2027** for entities with a population of 50,000 or more and **April 26, 2028** for smaller entities and special districts. Check ada.gov for later changes, and ask the institution which date and which state rules apply. Report 2.1 AA failures as compliance risks and 2.2-only issues as best practice. Never claim conformance without an evaluation.

| Principle | What to do |
|---|---|
| **Perceivable** | Alt text that gives the purpose of an image (for test images, don't give away the answer) · captions and transcripts · enough contrast · never color alone · handouts available in advance |
| **Operable** | Real headings · descriptive links · everything works by keyboard, with visible focus · no needless time limits · a click alternative to dragging · targets big enough to hit · breaks in live sessions |
| **Understandable** | Plain language · abbreviations defined · page language set · help in the same place on every page · don't ask for the same information twice |
| **Robust** | Proper titles and markup · tested with assistive technology and more than one browser · usable offline or on a weak connection where possible |

**Build it right the first time.** For anything you make now: real heading and list styles in Word, a title on every slide, alt text as each picture goes in, a header row on every table, a document title, Canvas pages before PDFs, and captions planned in the video schedule. If a PDF is needed, export it from the fixed original with tags on.

Also plan for situations anyone can be in: a noisy room, a seat at the back, a small screen. HTML details are in the `slides-to-html` accessibility reference.

**Universal Design for Learning (CAST, UDL Guidelines 3.0)** [C]: offer more than one way to engage, to take in information, and to show learning, wherever the format isn't the skill being measured.

---

## §5 Assessment usability

Ask of every item: *how does this show the objective was met?* A flawed item measures test-taking skill.

**Multiple choice** [H]
- Ask a real question that makes sense before the options are read. Avoid "Which of the following is true?"
- Don't let grammar, repeated words, or extra detail give the key away. The longest option shouldn't be the right one.
- Keep options parallel and plausible.

**Scenarios** [C]
- Put the learner in the role: "You're the on-call technician..." Skip the cast of characters.
- Include only details that matter to the decision.
- Show consequences where that's realistic, and explain why, not only right or wrong.
- Draw branches from the failure row in §2.
- Good sources: troubleshooting, trade-offs, priorities under pressure, difficult conversations, policy judgment calls.

Keep the three purposes apart: **practice** (no stakes, rich feedback), **formative** (informs the next step), **summative** (certifies achievement).

---

## §6 Experience QA

Review the real product in its real setting, not the source files. Each line is pass or fail.

- **Content:** expert-checked, current, ordered, makes sense to a newcomer, completion time stated
- **Language:** plain, consistent terms, no typos, acronyms defined, links work
- **Audio and video:** clear sound, accurate captions, working controls
- **Visual:** readable at projection and zoom, aligned, nothing cut off, images licensed
- **Navigation:** learners always know where they are and can always move on or back
- **Interactivity:** every control works by mouse and keyboard, nothing depends on hover, feedback explains
- **Assessment:** scoring is right, feedback teaches, application objectives have application tasks
- **Technology:** tested in more than one browser and at phone width; LMS tracking confirmed if you claim it
- **Accessibility and inclusion:** the four principles pass; people and examples are varied and respectful

**Who reviews what:** peers use the full list. Stakeholders confirm accuracy, terms, and point of view. Act first on feedback that affects learning or access, and treat taste as optional.

---

## §7 A wider view of the experience [H]

- Look at what happens before and after the sessions, not only during them.
- Plan for feelings, especially nerves before an exam and frustration during setup.
- Give each day something concrete to do, time to reflect, the idea behind it, and a chance to use it.
- Activity must involve thinking. Clicking isn't thinking.
- For awareness and behavior programs, ask two extra questions: will people see why this matters, and what will they do differently on Monday? Still write assessable objectives as observable actions.
- Choose examples most of the group will recognize. Don't assume home ownership, a particular sport, travel, or one country's systems (`conceptual-explanations-and-analogies.md` §5).
- After delivery, ask learners what they can now do, using described answer choices instead of bare 1-to-5 ratings.

## Public sources

- Nielsen Norman Group, *10 Usability Heuristics*: https://www.nngroup.com/articles/ten-usability-heuristics/ and on slips and mistakes: https://www.nngroup.com/articles/slips/ · https://www.nngroup.com/articles/user-mistakes/?lm=slips&pt=article
- W3C, *Web Content Accessibility Guidelines 2.2*: https://www.w3.org/TR/WCAG22/
- U.S. Department of Justice, ADA Title II web rule: https://www.ada.gov/title-ii-web-rule/ · extension notice: https://www.federalregister.gov/documents/2026/04/20/2026-07663/extension-of-compliance-dates-for-nondiscrimination-on-the-basis-of-disability-accessibility-of-web
- CAST, *UDL Guidelines 3.0*: https://udlguidelines.cast.org
- Vanderbilt, *Writing Good Multiple Choice Test Questions*: https://cft.vanderbilt.edu/guides-sub-pages/writing-good-multiple-choice-test-questions/
