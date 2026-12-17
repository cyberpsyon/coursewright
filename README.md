<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/hero-mobile.svg">
  <img src="assets/hero.svg" alt="coursewright: fix, check and build Canvas courses. Three sheets are being edited: a file name is replaced with real alt text, a repeated word is struck out, and a vague objective is rewritten." width="100%">
</picture>
</p>

**coursewright** is a set of five free skills for [Claude](https://claude.ai), one for each of the jobs that come with running an online course: make it accessible, proofread it, review the design, turn slides into lessons, and build the next one.

A skill is a folder of instructions Claude follows. You add it once, then ask for what you want in plain words. Use one skill or all five.

[Which skill do I need?](#which-skill-do-i-need) · [Get started](#get-started) · [The skills](#the-skills) · [Set up your school's rules](docs/set-up-your-school.md) · [Privacy](#privacy-and-student-data)

## Which skill do I need?

| I want to... | Use | You get back |
|---|---|---|
| Make a course work for every student | [canvas-accessibility](#make-a-course-accessible) | A ranked work list, drafted fixes and a weekly plan |
| Catch errors before students do | [canvas-proofreader](#proofread-a-canvas-course) | A report with a fix for each error |
| Improve a course's design, or plan a new one | [course-architect](#review-a-course-or-design-one) | A design report, or a blueprint to approve |
| Update a slide deck | [slides-to-html](#turn-slides-into-an-interactive-lesson) | An interactive lesson page |
| Build a course or workshop | [bootcamp-builder](#build-a-new-course-or-bootcamp) | Slides, notes, labs and question banks |

## How they work together

**For a course you already teach:**

<p>
<picture>
  <source media="(max-width: 600px)" srcset="assets/flow-mobile.svg">
  <img src="assets/flow.svg" alt="Three steps for a course you already teach. 1: open it up with canvas-accessibility. 2: proofread it with canvas-proofreader. 3: improve it with course-architect. Short on time? Do step 1 now and the rest later." width="100%">
</picture>
</p>

**For a new course:** plan it with `course-architect`, build it with `bootcamp-builder`, then proofread it. The first two share one blueprint file, so what you decide in the plan carries through to the slides and pages. `slides-to-html` fits in anywhere you have a deck.

## Get started

**In the Claude app** (web or desktop)

1. Download a skill's zip from the list below. Don't unzip it.
2. In Claude, open **Plugins** in the sidebar, choose **Add**, then **Upload plugin**, and pick the zip. If your sidebar says **Customize**, go to **Skills**, choose **+**, then **Create skill**, then **Upload a skill**.
3. Start a new chat and ask for what you need. To give Claude a whole course, export it from Canvas first (**Settings**, then **Export Course Content**) and attach the file.

Skills need code execution turned on in Claude's settings. Anthropic's [help page](https://support.claude.com/en/articles/12512180-using-skills-in-claude) has the current steps, and your Team or Enterprise admin may control uploads.

**In Claude Code**, this installs all 5:

```
/plugin marketplace add cyberpsyon/coursewright
/plugin install course-design@coursewright
```

## The skills

### Make a course accessible

<a href="course-design/skills/canvas-accessibility"><img src="assets/canvas-accessibility.svg" alt="canvas-accessibility" width="100%"></a>

**canvas-accessibility**: finds what keeps students out of a course you already teach, ranks it, and writes the fixes. Opens the Word, PowerPoint, PDF and Excel files too, then plans the work around your deadline and your hours.

- Checks the syllabus, pages, quiz questions and the files inside the export
- Drafts alt text, link text and table headers for you to approve, then writes the corrected page
- Sorts files into delete, replace, turn into a page, or repair
- Builds a weekly plan around the hours you have, and tells you if it won't fit

**Try:** *"I have two hours a week. What should I fix first?"*

[Read the skill](course-design/skills/canvas-accessibility) · [Download the zip](downloads/canvas-accessibility.zip) · [Open the sample output](examples/sample-accessibility-report.html)

<a href="examples/sample-accessibility-report.html"><img src="assets/output-accessibility.png" alt="Sample accessibility work list for a made-up environmental science course: 14 jobs to do first, about 3.4 hours of work, a chart of the weeks until the deadline, and a weekly plan with checkboxes." width="100%"></a>

### Proofread a Canvas course

<a href="course-design/skills/canvas-proofreader"><img src="assets/canvas-proofreader.svg" alt="canvas-proofreader" width="100%"></a>

**canvas-proofreader**: reads everything students can see in a Canvas course and finds typos, wrong dates, mismatched points and bad math. Each finding comes with a fix to paste in.

- Checks pages, quizzes, rubrics, feedback and even screen-reader text
- Verifies worked math with code
- Sorts out errors that came from a shared template, so they can be fixed once at the source

**Try:** *"Proofread my Canvas course before it opens Monday."*

[Read the skill](course-design/skills/canvas-proofreader) · [Download the zip](downloads/canvas-proofreader.zip) · [Open the sample output](examples/sample-proofreading-report.html)

<a href="examples/sample-proofreading-report.html"><img src="assets/output-proofreading.png" alt="Sample proofreading report listing a doubled word, a wrong host count, a points mismatch and a wrong weekday, each with a fix to copy." width="100%"></a>

### Review a course, or design one

<a href="course-design/skills/course-architect"><img src="assets/course-architect.svg" alt="course-architect" width="100%"></a>

**course-architect**: reviews a course, or designs one from scratch. Checks it against OSCQR and Quality Matters standard numbers, workload and learning science, then hands you a report with fixes.

- Works from a Canvas course, a course export, or a few documents
- Reviews are read-only. Fixes go in only after you approve each batch
- Gives an estimate, not a Quality Matters or OSCQR certification

**Try:** *"Check these module objectives and fix the weak ones."*

[Read the skill](course-design/skills/course-architect) · [Download the zip](downloads/course-architect.zip) · [Open the sample output](examples/sample-course-review.html)

<a href="examples/sample-course-review.html"><img src="assets/output-course-review.png" alt="Sample review report for a made-up networking course: 89 of 101 points, 19 of 22 essential standards met, and a table of priority fixes." width="100%"></a>

### Turn slides into an interactive lesson

<a href="course-design/skills/slides-to-html"><img src="assets/slides-to-html.svg" alt="slides-to-html" width="100%"></a>

**slides-to-html**: turns a slide deck into an interactive lesson page for self-paced review and live teaching. A good replacement for a deck that can't be repaired.

- Adds knowledge checks, simulations and branching scenarios where they help
- Includes three visual styles, and you can add your own brand colors
- Strips speaker notes from the student copy

**Try:** *"Turn this PowerPoint into an interactive lesson."*

[Read the skill](course-design/skills/slides-to-html) · [Download the zip](downloads/slides-to-html.zip) · [Open the sample output](examples/sample-interactive-lesson.html)

<a href="examples/sample-interactive-lesson.html"><img src="assets/output-interactive-lesson.png" alt="Opening screen of a sample interactive lesson titled Who really sent this email?" width="100%"></a>

### Build a new course or bootcamp

<a href="course-design/skills/bootcamp-builder"><img src="assets/bootcamp-builder.svg" alt="bootcamp-builder" width="100%"></a>

**bootcamp-builder**: plans and builds full courses, bootcamps and workshops from exam objectives, a syllabus, or just a topic. Makes the blueprint, slides, speaker notes, labs and question banks, and checks their accessibility before hand-off.

- Starts from a blueprint you approve, so nothing gets built on a guess
- Tracks every objective to a slide, an activity and a question
- Makes PowerPoint, interactive HTML, or both

**Try:** *"Plan a four-day workshop on spreadsheet basics for new staff."*

[Read the skill](course-design/skills/bootcamp-builder) · [Download the zip](downloads/bootcamp-builder.zip)

To open a sample, download the HTML file and double-click it.

## About the U.S. accessibility rule

A Justice Department rule says the web content of public colleges and schools has to meet a standard called WCAG 2.1 AA. Course pages and the files in them count. Public entities with a total population of 50,000 or more have until April 26, 2027. Smaller ones and special district governments have until April 26, 2028. Population isn't enrollment, so ask your accessibility office which date is yours, and check [ada.gov](https://www.ada.gov/title-ii-web-rule/) because the dates have moved before.

[The rule in plain words](course-design/skills/canvas-accessibility/references/the-rule.md) covers old files, archives, publisher sites and other things people get wrong.

## What these can't do

- **They can't make a course "compliant."** Software finds only some barriers. Caption accuracy, alt text quality and keyboard use need a person, and the skill gives you a [20-minute check](course-design/skills/canvas-accessibility/references/human-checks.md) for that.
- **They aren't legal advice.** Your accessibility office decides which date and which exceptions apply.
- **They can't fix a publisher's site.** They help you find the problem and tell the right people.
- **They make mistakes.** Read every fix before you use it. Nothing changes in Canvas unless you say yes.

## Privacy and student data

- Follow your school's policy on student records before you share anything with an AI tool. These skills ask for course content only. A Canvas course export doesn't include submissions or grades.
- Nothing here contains real students, courses or school documents. The samples are made up.
- Skills that read Canvas use your own sign-in or token, and they never print the token.

## Sources and limits

The skills rest on research and standards anyone can look up, and each reference file lists its links. A few notes:

- **WCAG** and its tutorials are from the [W3C](https://www.w3.org/WAI/). The scripts check some of WCAG 2.1 AA, not all of it.
- **OSCQR** is © SUNY Online, shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [oscqr.suny.edu](https://oscqr.suny.edu/).
- **Quality Matters** standards are copyrighted. This project cites them by number only and links to [QM's public list](https://www.qualitymatters.org/sites/default/files/PDFs/StandardsfromtheQMHigherEducationRubric.pdf). It isn't connected to or endorsed by QM.
- **HIDOC** is a course design model by Bethany Simunich, Andrea Gregg and Penny Ralston-Berg. The skills use its public step names. For the real thing, go to [hidocmodel.com](https://hidocmodel.com/).

Full credits are in [docs/credits.md](docs/credits.md).

## Make it yours

- Tell the skills your school's rules with the [institution template](docs/set-up-your-school.md).
- Found a problem or have an idea? Open an issue, or see [CONTRIBUTING.md](CONTRIBUTING.md).
- What changed and when: [CHANGELOG.md](CHANGELOG.md).

Made by Ben Mickens, [CyberPsyon](https://cyberpsyon.com). Free to use, change and share under the [MIT License](LICENSE). This is an independent project, not an Anthropic product. Canvas is a trademark of Instructure, which isn't connected to this project.
