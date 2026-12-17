# Module Pages, Start Here, and Prompts

How to build modules, the Start Here area, and instructions for activities and labs. Evidence tags are defined in `hidoc-course-design.md`; most of this is [C] or [H]. Canvas mechanics are in `canvas-deployment.md`.

**Test for every page:** could someone who missed the live session work out where to start, what to do, why, how, by when, how it's judged, where to get help, and what's next, without asking?

---

## §1 Standard module

1. **Overview:** introduction, outcomes, path
2. **Materials:** in order of use, each with context
3. **Activities and labs**
4. **Formative check**
5. **Assessment,** if the module has one
6. **Summary and next steps**

Use the same order and names in every module. Combine pages when that saves clicks. Don't create a page to fill a slot.

## §2 Overview

- **An opening worth reading:** a case, question, or problem this module will help solve. A few sentences.
- **Why it matters** and how it builds on what came before.
- **MLOs,** and the CLOs they serve (say so if coverage is partial).
- **What to do,** as actions: *Read · Watch · Explore · Practice · Complete · Review*. Use only the ones that apply.
- **Timing:** session times or deadlines with the time zone, plus estimated effort and the assumption behind it.

Keep it short. Most people skim.

## §3 Materials

For each item, say what it is, why it's here, what to look for, whether it's required, how long it takes, and what it prepares learners to do. Use descriptive links, accessible formats (`learning-experience-design.md` §4), and recorded licenses. In instructor-led programs, tag items before, during, after, or independent (`hidoc-course-design.md` §13).

## §4 Activities

Write them so learners can finish alone if the format requires it. Use the prompt framework in §7. Labs also follow `cognitive-load-theory.md` §8.

## §5 Summary and next steps

- The essential ideas, tied to the MLOs
- One chance to recall or reflect ("Explain X in two sentences")
- Any misconception that came up
- The link to the next module
- **Specific next actions:** "Before Day 3, finish the practice set and bring two questions."

Don't add new content here.

---

## §6 Start Here

Every substantial course needs one obvious beginning. Choose the parts that fit, and combine related ones.

| Part | Job | Note |
|---|---|---|
| Welcome | Purpose and tone | Video is nice but **never blocks launch** |
| Instructor introduction | A real person teaches this | Only details the instructor gives you |
| Orientation | How the course works | Short screencast or annotated screenshots; how to use any interactive presentations |
| Outcomes | What they'll be able to do | CLOs from the blueprint |
| Schedule | When things happen | Time zone stated |
| Expectations | What participation means | Both sides: learner and instructor |
| Getting help | Content, tech, access, and student services | Response times |
| Technology | Accounts, software, setup | Include an ungraded setup check |
| Policies or syllabus | Rules that apply | Only if provided or requested. Non-credit programs often don't need a syllabus |
| Certification overview | Exam facts, vouchers | Only from the vendor's current pages |
| Diagnostic | Starting knowledge | Ungraded; must lead to something |
| Readiness survey | Experience, goals, worries, access, how you can help | Short, and optional where sensitive. Collect nothing you won't use |
| Introductions | Community | When it serves the course |
| Getting started checklist | First actions, in order | Often the most useful page |

**Invent nothing.** No made-up policies, contacts, dates, office hours, or requirements. Use visible placeholders such as `[INSTRUCTOR TO CONFIRM: office hours]` and list them in your report.

**Survey responses can be student records.** Follow the institution's policy before uploading them, and de-identify by default.

### Standalone onboarding mode

For launching onboarding before the rest exists ("build only Start Here for these three shells"):

1. Gather course-level facts from the user, the program config, or existing blueprints. Ask only for what's missing.
2. Build Start Here.
3. Prepare a home page that leads to it.
4. Create shells for later modules **only if asked**, named by the convention and **unpublished**.
5. Check the learner's view.
6. Get explicit authorization before publishing anything.
7. Record what's left in `reports/build-state.json` and the deployment manifest.

Presentations and assessments don't need to exist yet. For several courses, put shared pages in `program-config.json` and keep outcomes, exam facts, and schedules per course.

---

## §7 Prompt framework for activities and assessments

Built on the purpose, task, and criteria structure of the Transparency in Learning and Teaching (TILT) project. Include only what the task needs. Short tasks get short prompts.

| Element | Content |
|---|---|
| Title | Name and ID |
| **Purpose** | Why do this, which outcomes it serves, where the skill is used later |
| Before you start | Prior knowledge and steps |
| Resources | Materials and tools, linked |
| **Task** | Numbered steps when order matters |
| Deliverable | Exactly what to produce |
| Submission | Where, format, file name |
| **Criteria** | Checklist or rubric. For major work, describe at least three levels of quality |
| AI use | One clear line: not allowed · allowed for support, with disclosure · encouraged, with disclosure · the AI's output is the thing to critique. Follow institution policy |
| Options | Choice of topic or format where the format isn't being measured, with the same criteria (UDL) |
| Time | Estimate and assumption |
| Example | A sample with permission, de-identified |
| Common mistakes | What you'd warn people about in class |
| Help | Where to ask |
| Due | Date, time, time zone |
| Feedback | What kind, and when |

**For labs, add:** environment needs · starting state · safety and authorization limits (for example, scan only the lab range) · expected result per step · verification · checkpoints · how to reset.

**Clarity check:** after reading only the prompt, would a newcomer know what to do, why, how it's judged, and how to submit? Have someone outside the project read it, or read it cold yourself. Anything you'd have said aloud has to be on the page.

---

## §8 Schedule, scaffold, remind

- Spread due dates. Keep small checks frequent and big work late.
- Split large assessments into stages that get feedback.
- Plan reminders for what you'd mention in class (`course-delivery-and-improvement.md` §1).
- Use the learner analysis to add optional review, extension work, and Q&A time where they're needed.
- After a dense session, ask "What's still unclear?" and answer it next time.

## Public sources

- TILT, transparent assignment design: University of Vermont https://www.uvm.edu/ctl/transparent-assignment-design-tilt · Ohio State https://teaching.resources.osu.edu/examples/using-transparent-assignment · checklist by Mary-Ann Winkelmes https://www.montclair.edu/faculty-excellence/wp-content/uploads/sites/195/2020/01/Checklist-for-Designing-a-Transparent-Assignment-copy.pdf
- Online learning support step, University of South Carolina: https://sc.edu/about/offices_and_divisions/cte/online_learning/online_course_design/online_course_design_online_learning_support/index.php
- CAST, *UDL Guidelines 3.0*: https://udlguidelines.cast.org
