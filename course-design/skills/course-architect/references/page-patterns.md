# Canvas-Ready Page Patterns

Paste-ready, accessible HTML for the Canvas Rich Content Editor (HTML view). Rules for every page:
- Canvas renders the page title as `<h1>`; start page content at `<h2>`, never skip levels.
- No scripts, no layout tables, no color-only meaning; contrast ≥ 4.5:1 if you add color; descriptive link text; alt text on meaningful images (`alt=""` + `role="presentation"` for decorative).
- `[[BRACKETED]]` = placeholder to fill. **Never invent** policies, phone numbers, URLs, office hours, dates, or names; leave placeholders and list them in the delivery note.
- Voice: match the instructor's own style when they give a writing sample. Otherwise write in a warm, plain instructor voice with `[[INSTRUCTOR VOICE: personalize]]` markers on the welcome and intro text.
- Keep any layout or support module the institution's shell supplies, and follow the active institution profile (`profiles/`).

## P1 Home page (checks 1.1, 1.2, 8.1, 8.2)

A student should know within ten seconds that they're in the right place and what to click.

```html
<h2>[[COURSE CODE]]: [[COURSE TITLE]]</h2>
<p>[[One or two sentences on what students will be able to do by the end, in plain words.]]</p>
<p><strong>New here?</strong> Begin with <a href="[[START HERE URL]]">Start Here: your first hour</a>.</p>
<p><strong>Coming back?</strong> Pick up in <a href="[[CURRENT MODULE URL]]">this week's module</a>.</p>
<h2>Find it fast</h2>
<ul>
  <li><a href="[[SCHEDULE URL]]">Schedule with every due date</a></li>
  <li><a href="[[SYLLABUS URL]]">Syllabus and grading</a></li>
  <li><a href="[[SUPPORT URL]]">Get help: tech, tutoring, accessibility</a></li>
</ul>
<h2>Who's teaching</h2>
<p>[[NAME]], [[FORMAT]], [[TERM]]. Message me in the Canvas Inbox. I answer within [[24 to 48]] hours on weekdays.</p>
```

## P2 Start Here module (checks 1.1 to 1.9, 5.2, 7.1 to 7.3, 8.1)

Build it around the questions a new student has, in the order they come up. Merge pages when the course is small. Each answer covers part of OSCQR's Overview and Information section (standards 1 to 10) plus the technology basics (11 to 14).

| The student's question | What to put there |
|---|---|
| What is this course, and is it for me? | Purpose, course objectives, what to know already |
| What will a normal week look like? | Weekly rhythm, hours, how to take part, link to the schedule and course map |
| How will I be graded? | Weights, late work, how feedback arrives, where rubrics are |
| What do I need? | Books, device, software, skills, with free options and a tool practice run |
| What are the rules? | Conduct, integrity, AI use, privacy, links to school policies |
| Who are you, and who else is here? | Instructor welcome and interaction plan (P4), student introductions |
| What if I get stuck? | Tech help, tutoring, library, accessibility services, advising |
| Am I ready? | Short ungraded or low-point check, then a link to the first module |

The syllabus holds the rules. Start Here tells students what to do about them, so some overlap is fine.

## P3 "What this course is" page (checks 1.2, 1.5 to 1.7, 2.3)

```html
<h2>What you'll be able to do</h2>
<p>By the end of this course, you will be able to:</p>
<ol>
  <li>[[CLO 1]]</li>
  <li>[[CLO 2]]</li>
</ol>
<h2>A normal week</h2>
<p>New modules open on [[DAY]]. Plan on about [[N]] hours. Work is due [[DAY AND TIME]] [[TIME ZONE]].</p>
<h2>Before you begin</h2>
<ul>
  <li><strong>You should already know:</strong> [[PRIOR KNOWLEDGE]]</li>
  <li><strong>You'll need:</strong> [[DEVICE, BROWSER, SOFTWARE]]. Can't get one? [[LOAN OR LAB OPTION]]</li>
  <li><strong>You'll use these skills:</strong> [[SKILLS]]. Practice here: <a href="[[TUTORIAL URL]]">[[TUTORIAL NAME]]</a></li>
</ul>
<p>Next: <a href="[[NEXT PAGE URL]]">[[NEXT PAGE TITLE]]</a></p>
```

## P4 How I'll interact with you (RSI; checks 5.3, 3.5; OSCQR 38 to 40)

```html
<h2>How I'll interact with you</h2>
<ul>
  <li><strong>When you ask:</strong> I reply to messages within [[24 to 48]] hours on weekdays.</li>
  <li><strong>When you submit:</strong> graded work comes back with comments within [[N]] days.</li>
  <li><strong>Every week:</strong> I post an announcement on [[DAY]] and join the discussion to [[ROLE]].</li>
  <li><strong>If you want to talk:</strong> [[OFFICE HOURS AND LINK]].</li>
  <li><strong>If I haven't seen you:</strong> I'll reach out to check in.</li>
</ul>
```

## P5 Module opener (checks 1.1, 2.2, 2.3, 2.4, 4.2)

```html
<h2>The question this week</h2>
<p>[[A real problem or question this module helps students answer.]]</p>
<h2>What you'll be able to do</h2>
<ul>
  <li>[[MLO 3.1]] (CLO [[n]])</li>
  <li>[[MLO 3.2]] (CLO [[n]])</li>
</ul>
<h2>Your plan</h2>
<table>
  <caption>Module [[N]] work in order, with time and due dates</caption>
  <thead><tr><th scope="col">Step</th><th scope="col">How it helps</th><th scope="col">Time</th><th scope="col">Due</th></tr></thead>
  <tbody>
    <tr><th scope="row">[[Learn: reading or video]]</th><td>[[Gives you the method for the practice set. MLO 3.1]]</td><td>[[min]]</td><td>[[day]]</td></tr>
    <tr><th scope="row">[[Practice: activity]]</th><td>[[Try it with feedback before it counts. MLO 3.2]]</td><td>[[min]]</td><td>[[day]]</td></tr>
    <tr><th scope="row">[[Show it: assessment, points]]</th><td>[[Shows you can do both. MLO 3.1, 3.2]]</td><td>[[min]]</td><td>[[day, time]]</td></tr>
  </tbody>
</table>
<p>Start with <a href="[[FIRST ITEM URL]]">[[FIRST ITEM]]</a>.</p>
```

## P6 Teaching page (checks 4.1, 4.2, 8.2, 8.3)

One idea per page. Open with an example, then name the idea, then let students use it.

```html
<p>[[A short concrete case or worked example.]]</p>
<h2>[[The idea, stated as a full sentence]]</h2>
<p>[[Explanation. Aim for under 300 words before the next heading.]]</p>
<figure>
  <img src="[[IMAGE URL]]" alt="[[What the image shows and why it matters here]]">
  <figcaption>[[Caption, source, license]]</figcaption>
</figure>
<h2>Try one</h2>
<p>[[A quick problem or prediction.]]</p>
<details><summary>Check your answer</summary><p>[[Answer and the reason.]]</p></details>
<p>You'll use this in [[ACTIVITY]] (MLO [[x.y]]).</p>
```

## P7 Module closer (checks 1.2, 2.2)

```html
<h2>Can you do this now?</h2>
<p>Answer from memory, then check.</p>
<ol>
  <li>[[Question on MLO 3.1]]</li>
  <li>[[Question on MLO 3.2]]</li>
</ol>
<details><summary>Answers</summary><p>[[Answers, with the page to revisit for each]]</p></details>
<h2>Still shaky?</h2>
<p>Go back to [[PAGE]], or ask in the <a href="[[Q&A URL]]">course Q&amp;A</a>.</p>
<h2>Where this goes next</h2>
<p>[[How the next module uses this one.]]</p>
```

## P8 Assignment prompt (TILT; checks 2.4, 3.3, 3.6)

Purpose, task, and criteria come from the public TILT framework (https://teaching.resources.osu.edu/examples/using-transparent-assignment).

```html
<h2>Purpose</h2>
<p>[[What students practice, and where they'd use it outside class.]] This shows MLO [[x.y]].</p>
<h2>Task</h2>
<ol><li>[[Step 1]]</li><li>[[Step 2]]</li><li>[[Step 3]]</li></ol>
<p><strong>Turn in:</strong> [[PRODUCT, LENGTH, FILE TYPE]] by [[DATE AND TIME]] [[TIME ZONE]]. Worth [[N]] points. Plan on about [[N]] hours.</p>
<h2>Criteria</h2>
<p>[[One sentence on what strong work does.]] The full rubric is below. Read it before you start.</p>
<h2>Using AI</h2>
<p>[[One of the four statements in assessment-and-feedback.md §5]]</p>
<h2>Questions</h2>
<p>Ask in the <a href="[[Q&A URL]]">course Q&amp;A</a> or message me.</p>
```

## P9 Discussion prompt (checks 5.2, 5.4)

Prompt asks students to apply, compare, critique, decide, or solve (not "share your opinion"). Include: purpose + MLO; the scenario or question; initial post (due day, length, what it must include); replies (how many, due day, what a quality reply adds: new evidence, a question, an application); how it's graded; how the instructor participates.

## P10 Syllabus outline (checks 1.2–1.7, 3.2, 3.6, 5.3, 6.4, 7.1–7.4)

Course information (title, number, section, modality, prerequisites, description, CLOs; mandated outcomes verbatim) · instructor information (contact, preferred method, response time, office hours) · course structure (modules, weekly rhythm, workload hours, participation rules for the modality) · requirements (major assignments with weights) · grading (scale, weights, late work, feedback timeline) · policies (attendance/participation, drop, integrity, AI use, netiquette, privacy, recording) · technology and materials (textbook/OER, tools, skills, privacy and accessibility links per tool) · support (tech, tutoring, library, accessibility services, advising, counseling, basic needs) · schedule link · institutional policies link. If the institution uses a syllabus tool or template, draft the content blocks to paste into it.

## P11 Course schedule (checks 2.4, 8.1)

Table by module/week: Module & dates · MLOs · readings/materials · activities · assessments (low-/high-stakes labels) · due dates. Same rhythm every week; holidays, census date, and last day to withdraw marked; one table, linked from Start Here.

## P12 Rubric in Canvas

Build in Canvas Rubrics (≥3 levels, descriptor in each cell, criteria tagged with MLO), attach to the assignment/discussion/quiz, "use for grading," visible to students.
