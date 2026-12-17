# Build Mode: Design Workflow

The spine is eight iterative steps. The step names follow **HIDOC** (High-Impact Design for Online Courses, by Bethany Simunich, Andrea Gregg, and Penny Ralston-Berg); the guidance under each is this skill's own, drawn from backward design and the sources in `learning-science.md` §13. Later steps can revise earlier ones. For the authors' full model and free design documents, go to https://hidocmodel.com. A public overview: https://sc.edu/about/offices_and_divisions/cte/online_learning/online_course_design/

Everything accumulates in one design file, **`planning/presentation-blueprint.json`** (`handoff-contract.md`). Human-readable views are generated from it.

---

## Step 0. Intake and needs check

Infer what's already known from the request, uploads, and conversation. **Never ask for what's given.** Then ask in adaptive **rounds of 3**, recommended option first, highest-impact unknowns first, and stop when the essentials are settled (usually 3 to 5 rounds). Use AskUserQuestion when it's available; otherwise ask the same three questions in plain text. If the user wants speed, offer "use your recommended answers" and list the assumptions.

**Essentials before designing:** course identity (title, number, level, credit or contact hours, term length) · format · audience and prerequisites · mandated outcomes (`objectives-and-alignment.md` §4) · institution profile · who teaches it · scope of this build · constraints (textbook, publisher platform, required tools, labs, proctoring) · deliverables wanted.

**Question bank** (only what's still unknown):
- Delivery: format; term length; live sessions; proctoring; publisher platform; lab environment.
- Learners: first-year, dual-credit, working adults, mixed; common struggles; devices and connection; online experience.
- Outcomes: mandated? certification and exam version? program outcomes?
- Assessment: required exams; grading scheme; fixed weights; AI-use stance; integrity tools.
- Content: materials to reuse; open resources; chapters; license limits.
- Presence: instructor hours per week; response times; office hours; group work.
- Output: blueprint only, or also pages, syllabus, schedule, rubrics, LMS deployment.

**Needs check.** Ask what problem the course or redesign solves and what evidence shows it: pass and withdrawal rates, item analysis, student comments, repeated questions, earlier reviews. Name causes that teaching can't fix (scheduling, platform access, advising) instead of quietly designing around them.

**SME mode.** When the user is the instructional designer and a faculty member is the subject expert, use §8 for content questions. The user answers the process questions.

## Step 1. Learner analysis

Write down who takes the course, why, and what they bring. For each point add a **design implication**: "Many work full-time → due Sunday 11:59 p.m. with a Wednesday checkpoint." Collect no unnecessary personal data.

## Step 2. Learning outcomes

One sentence on what graduates of the course can do in the world → one to three essential questions (optional) → CLOs (`objectives-and-alignment.md`). Mandated outcomes are locked. Run the quality checks and fix each miss.

## Step 3. Course structure

Group by topic or week, ordered by what depends on what. Teach key terms early and bring big ideas back later. Default: a Start Here module, N content modules, a support module if the school's shell has one. Draft the course map now.

## Step 4. Assessments and activities

For each CLO, decide the final evidence first ("What would convince you?"), then the checks and practice that lead there (`assessment-and-feedback.md`). Plan early feedback by week 2, choices with shared criteria, and an AI-use line per assessment. Every activity practices an MLO.

## Step 5. Instructional materials

Reuse, then adapt, then create. Record for each: purpose, MLO, required or optional, minutes, license, accessibility status. Cut what serves no objective. Lectures: one topic, 3 to 10 minute segments [H], a task after each (decision D11).

## Step 6. Technology and tools

Learning purpose first. Prefer tools the institution supports and that connect to the LMS. Keep the list short. Practice each new tool before it counts. Link privacy and accessibility information for each outside tool.

## Step 7. Learner support

Home page, Start Here, syllabus, schedule, module overviews and wrap-ups, prompts, Q&A forum, intro activity (`page-patterns.md`). Break big projects into milestones and keep a steady weekly rhythm.

### Step 7.5. Walk-through before launch

Student View pass of Start Here plus one full module; link check; accessibility scan; one person new to the course reads a prompt and says what they'd do; compare timing with the workload estimate. Record fixes.

## Step 8. Continuous improvement

Two or three feedback questions per module, then a revision list sorted into fix now, before next run, and redesign. Look at pass rates, item results, page use, and comments together, and check your reading of them with the faculty member.

---

## §7 Format checks (CA-9.10)

| Format | The design must include |
|---|---|
| Online, asynchronous | Everything findable without the instructor; interaction plan; weekly rhythm; learner-paced media |
| Online, live | One place for times and links; captions and recordings; work before and after sessions; a make-up path; a camera policy that respects privacy |
| Hybrid | Which parts are on campus or online, tagged before, during, or after; online work isn't extra homework; equal support |
| HyFlex | Room, live-online, and asynchronous paths to the same evidence; an asynchronous version of each in-class activity |
| Web-enhanced | The LMS as the one source for materials, grades, and schedule; same standards for anything posted |

## §8 SME interview guide and intake form

**Before the meeting**, send a short form (a document artifact, or .docx if asked): course, purpose, scope, deadline, format · who takes it and where they struggle · how students get materials and what's required · where students will use the skills later · how the course will be judged · textbook, mandated outcomes, exams, tools, existing slides, and the SME's hours per week.

**Live conversation (45 to 60 minutes).** Roles (the designer brings process and the student's view; the SME brings content) → "A year from now, what can students do because of this course?" → turn "understand" into evidence → hardest ideas and common misconceptions → what works now and what doesn't → assessments they trust → materials they need versus keep from habit → how often they can realistically interact → agree on the next deliverable and date.

**Replies to common pushback:**
- *"Understanding is the goal."* → "Agreed. What would a student do that shows you they understand? Let's write that."
- *"Online has to be harder to be rigorous."* → "Let's make each task practice an objective, then check the hours against the credit-hour target."
- *"Students don't read objectives."* → "They will if every task points back to one."
- *"They need all fifty pages."* → "Let's mark what the assessment needs and make the rest optional depth."

End each meeting with a written recap: decisions, open questions, next deliverable.
