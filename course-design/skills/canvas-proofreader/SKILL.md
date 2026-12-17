---
name: "canvas-proofreader"
description: Runs a Canvas course proofreading and QA sweep end to end: pulls everything students can reach (pages, syllabus, assignment/discussion/quiz text, quiz questions and feedback, rubric text, module and item titles), runs a deterministic precheck plus spelling/grammar, cross-page consistency, and code-verified math passes, and delivers one color-coded HTML report with copy-paste fixes, a send-upstream list for template errors, and a manual link checklist. Optional fix mode applies approved fixes. Use EVERY time the user mentions proofreading, reviewing, checking, QA-ing, or auditing a Canvas course, course pages, content, or shell, asks whether page content is accurate or consistent, asks for a list of the course's links, or gives a course ID with intent to review content rather than grade student work. For reviewing content only, not grading student work. Accessibility, alt text, captions and ADA questions go to canvas-accessibility. Design-quality reviews go to course-architect.
---

# Canvas Proofreader

Proofread a Canvas course the way a senior course designer would before the semester opens, only faster and without eye fatigue. A typo, a wrong point value, or a page that contradicts another page costs an instructor credibility with students, so the bar is: **everything a student can actually see or hear gets checked**, every finding is confirmed against the real HTML, and every finding comes with a fix ready to paste in.

The sweep and the report are read-only. Writing to Canvas happens only in **Fix mode** (end of this file), only after the user approves the batch, and never touches a publish setting.

## Dependencies

- **Code execution (bash/Python)** - required for the precheck, math verification, report build, and self-check. If unavailable, say so and stop.
- **Claude in Chrome** - used when the sandbox can't reach Canvas (see "Getting the data").
- **Optional:** `pyspellchecker` (`pip install --break-system-packages pyspellchecker`) for the spelling-candidate list. The run works without it; say so in the report header if it was missing.

## Scope: published AND student-visible

"Published" is not the same as "visible to students." The sweep computes real reachability:

1. A nav tab is student-visible when it exists, is not `hidden`, and its `visibility` is `public` or `members`.
2. An item is **student-visible** when it is published AND at least one holds: it is a published item in a published module (and the Modules tab is visible); its type's nav tab is visible; or it is the course front page.
3. **Unpublished drafts are excluded entirely.**
4. **Published-but-unreachable items get the same passes**, reported in their own section with a recommendation (place in a module / unpublish / leave), outside the headline counts.

What counts as student-facing text (all of it is in scope):
- page bodies, the syllabus, the front page
- assignment, discussion, announcement, and quiz descriptions, **including ungraded practice quizzes**
- **quiz questions, answer choices, and every feedback comment** (classic quizzes via `/quizzes/:id/questions`; New Quizzes via `/api/quiz/v1/.../items`)
- **rubric criteria, long descriptions, and rating text**
- **module names, SubHeaders, and item titles**
- **screen-reader-only text** (`.screenreader-only` spans): students using assistive tech hear it, so garbled hidden text is a real error

Graded discussions and quizzes surface twice in the API; check each once, under Assignments.

## Getting the data

**Route A - API from the sandbox.** Run `scripts/canvas_sweep.py COURSE_ID [--template-modules "Student Resources"]`. It reads `CANVAS_TOKEN` / `CANVAS_BASE_URL` from the environment or a `.env` / `.env.txt`, follows pagination, computes visibility, and writes `course_content_bundle.json` (with quiz questions, rubrics, titles, provenance, `all_page_urls` for link checks, and the external-link list).

**Route B - the user's signed-in Chrome (the usual case in the Claude app, where the sandbox can't reach Canvas).** Load `scripts/canvas_sweep_browser.js` into a tab on the course's Canvas domain with the browser tool that runs JavaScript (`javascript_tool` in Claude in Chrome; paste the file contents), then:
1. `__sweep.start(COURSE_ID, {templateModules: ["Student Resources"]})` - returns immediately.
2. Poll `__sweep.status()` every ~20 s until `done`. (One call times out around 45 s, so never `await` a full sweep.)
3. `__sweep.summary()` - print the counts and skipped types.
4. Ask the user before `__sweep.download()`. It saves `course_content_bundle_<id>.json` to their Downloads folder. Then bring the file into the workspace (folder access if it's connected, or ask them to attach it) and continue with the Python steps exactly as in Route A.

**Route C - no browser and no token.** Ask for the pages as files: a course export, or page text pasted in. Run the same passes on what you get and name the coverage limits in the header.

If the download route is refused, fall back to reading in the browser: inject text into a `<pre>` and read it with `get_page_text` in ~44K-character chunks. Notes from real runs: tool output is blocked when it contains `?`, `=`, or `&` (query strings, math) - replace them with placeholders (`‹Q› ‹EQ› ‹AMP›`) before printing and restore after; Canvas throttles with 403 "Rate Limit Exceeded" around 30-40 quick requests - space requests ~150 ms and retry with backoff; if a tab stops answering, open a fresh one.

**Provenance.** Ask (or infer from module names) which modules came from an institutional template - often "Student Resources" or a college-wide orientation module. Pass them as template modules. Items created in the same minute as the template's placeholder items are also template-origin.

**Token safety is absolute.** The token is never hardcoded, printed, echoed, or written to any file; the sweep redacts it from errors. If it is missing or rejected, say which variable to set - never ask the user to paste it into chat.

A content type that errors is recorded in `skipped` and named in the report header. A partial sweep that says what it skipped beats a run that dies.

## The passes

### Pass 0 - deterministic precheck (run first, always)

`python3 -I scripts/precheck.py course_content_bundle.json --outdir proofread_work` writes:
- `precheck.json` - machine findings with item, verbatim quote, rule, tier, and `confirm_in_html`
- `corpus_NN.txt` - structure-aware reading chunks (table cells joined with ` | `, list items as `- `, images as `[img alt: ...]`, hidden text as `[sr-only: ...]`, `[TEMPLATE]` and `[PUBLISHED BUT UNREACHABLE]` tags on headers)
- `repeats.json` - long paragraphs that repeat across items, with every location

What the precheck catches by rule:
- template leftovers: "Note to Instructor", "Add definition here", "Duplicate as many", bracketed placeholders, `{{vars}}`, "TBD", pasted "(Links to an external site.)", placeholder titles ending in "- Title"
- mechanical errors: doubled words, a space before punctuation, stray leading `;` `.` `,` in cells and lines, missing space after a sentence, unbalanced parentheses, ellipsis-joined sentences
- objective agreement: "MLO 1.1 and 1.3" needs "MLOs"; "(MLOs 2.1)" needs "MLO"
- a/an slips (acronyms are left to the reader)
- spelling candidates: dictionary misses, excluding words used 3+ times course-wide (course jargon)
- cross-item consistency:
  - "worth N points" vs `points_possible`
  - "Expect seven items" / "eight-question check" vs the quiz's `question_count`
  - stated due dates vs `due_at` in the course time zone
  - weekday-date mismatches ("Monday, January 24, 2027")
  - internal links to missing or unpublished pages and assignments
  - "Module N Content: X" references that match no real title
  - identifiers written two ways (ABCD 1234.001 vs 1234-001)
- accessibility-adjacent (gray, informational): image-only or empty headings, heading jumps, H1 in content, generic embed titles ("embedded content"), missing or file-name alt text. These are a courtesy, not an accessibility review. If any turn up, say so in one line and offer `canvas-accessibility` (if installed), which checks the files too and writes the fixes

Precheck hits are leads, not verdicts. **Every finding with `confirm_in_html: true` must be checked against the raw HTML before it reaches the report** (see "Confirm before reporting").

### Pass 1 - spelling, grammar, and clarity (the read)

Read every corpus chunk in full. Two tiers, reported separately:

- **Errors (red)**: definite misspellings, grammar mistakes, wrong punctuation, broken sentences, visible markup or placeholder text, misspelled names of people, companies, and products, garbled sentences, missing currency symbols on amounts, wrong pronouns for the audience ("their default browser" on a student page).
- **Clarity flags (yellow)**: things that parse but will confuse or mislead a student, including:
  - ambiguous referents
  - steps out of order
  - **internal contradictions**: a policy page promising "upon submission" scores when the quiz says the instructor scores short answers; a page saying AI guidance lives on a page that has none; a feedback rubric described as Met/Not Yet when the rubrics use 0-4; "before the knowledge check" in a module that has none
  - lists that don't match the real module contents
  - duplicated or conflicting instructions on one page

  Flag sparingly. Three sharp clarity flags help; fifteen nitpicks train people to ignore the section.

Leave style choices alone: Oxford commas, contractions, "email" vs "e-mail", tone, playful asides. Course voice is the instructor's call. Treat code, commands, and LaTeX as opaque in this pass.

**Facts about the instructor are different.** When two pages disagree about the instructor (years of experience, titles, office hours, contact details), or a page contradicts something the user has told you, flag it yellow with the reason. That is consistency, not fact-checking.

**Repeats:** a `[repeat Rn]` marker means the paragraph was already read at its first location. Any finding in it is a pattern - list every location from `repeats.json`. Lists, table rows, and short lines are never collapsed, so a list that "looks short" really is short.

### Pass 2 - math verification

Wherever an item shows a worked example, a computation, a formula applied to numbers, a percentage split, a stated numeric answer, or weights that should sum (grade categories, hours), verify it in code (sympy or plain arithmetic) - never by eye. A verified-wrong computation is red, with the computation as the reason line. Ambiguous or image-only math is gray. Report the count of math checks that passed in the header, so a clean math result is visible rather than silent.

This is NOT a general fact-check. Do not web-search prose claims or editorialize about outdated content. Loose phrasing like "make sure everything's accurate" describes this sweep; only an explicit "fact-check the claims too" turns fact-checking on, scoped as the user says. The header always says prose facts were not verified.

**Links are listed, never probed.** The manual checklist is the only link feature. Internal links (same course) ARE checked deterministically against the bundle in Pass 0, because that needs no network.

## Confirm before reporting

Text extraction lies in predictable ways: table cells run together, dedupe hides lines, icons vanish, hidden spans appear. Before a red or yellow finding enters the report:

1. **Find the quote in the item's raw HTML** (bundle body, or a fresh GET). If the quote spans tags, look at the HTML around it.
2. **Decide what the student sees:** an `aria-hidden` icon between words ("Select the [icon] if you wish") is visible to sighted students but silent to screen readers - the fix is adding words, not deleting a "missing word"; text in a `.screenreader-only` span is heard but not seen.
3. **Drop it if the extraction caused it** (a two-cell row, a line hidden by dedupe, a list item that does exist).
4. **Write the fix against the real structure:** note when a fix crosses tags (e.g., `click <strong>To</strong> to send`) so Fix mode can apply it.

If a finding can't be confirmed (the item failed to load, the text lives in an image), it goes gray, not red.

## Severity and fixes

Every finding gets: **where** (item + short verbatim quote, Ctrl-F-able in the Canvas editor), **what** (one specific line), **the fix** (ready-to-paste text in a copy box), and **origin** (course or template). Red = fix this. Yellow = judgment call. Gray = needs human review or is accessibility-adjacent. Clean items get a green summary row and no section.

## The HTML report

One self-contained file built from `assets/report-template.html` (inline CSS/JS, no external assets). Structure, in order:

1. **Header**:
   - course name and ID, run date
   - counts of student-visible items, quiz questions, and rubrics checked
   - red / yellow / gray totals
   - math checks run and passed
   - skipped types, and whether spelling candidates ran
   - scope line: published and student-visible only; drafts excluded; prose facts not verified; external links not checked
2. **"Published, but students can't reach it"** - when any, with recommendations and full findings, excluded from the headline counts.
3. **"Patterns worth a batch fix"** - each recurring error with its exact search strings, every location with hit counts, and the fix.
4. **"Send upstream: template errors"** - every finding on a template-origin item, grouped by page, plus a copy box holding a short, friendly plain-text note the user can send to the template owner (often the online learning or instructional design team): what page, what's wrong, the corrected text. Template errors reach every course built from that shell, so one upstream fix beats fixing it in each course.
5. **Summary table** - one row per student-visible item: name, type, origin, spelling/grammar, math, consistency, clarity, and a status pill. Rows with findings link to their sections.
6. **One section per item with findings**, in Canvas course order. Math findings show the verifying computation.
7. **Manual link checklist** - always last. One row per unique external link with a checkbox, the URL (`target="_blank"`), and where it appears; grouped by domain; live "checked X of N" counter; checkbox state in `localStorage` (try/catch, keyed per course, Reset button). It lists and tracks; it never claims a status.

Also write `fixes.json` next to the report: one entry per red and yellow finding with item type, item id/slug, the quote, the fix, and whether the fix crosses tags. Fix mode reads it.

Palette: headers `#1F3A5F`; green `#E6F4EA` / `#1E6B3C`; yellow `#FFF4D6` / `#7A5200`; red `#FDECEA` / `#A3261B`; gray `#F3F3F3` / `#595959`. All text pairs pass 4.5:1, and every status also has a word, never color alone. Compact beats pretty: people work through this with Canvas open in the next tab.

## Final self-check - before saying it's done

Run these with code, not by eye:

1. **Coverage reconciles**: every student-visible item, quiz-question set, and rubric appears in the summary; every published-but-unreachable item has its section; every row with findings has a section.
2. **Counts reconcile**: header totals equal the summary rows; each row equals its section.
3. **Every red/yellow finding was confirmed in HTML** this session (track a `confirmed` flag per finding; zero unconfirmed in red/yellow).
4. **Math re-runs**: re-execute every computation; all match what the report claims.
5. **Report renders clean**: well-formed HTML, no external assets, no leftover `{{...}}` or `‹...›` markers.
6. **Link checklist reconciles**: each external URL appears exactly once; checkbox count matches the total; no status language.
7. **Nothing leaked**: zero hits for the token value and `Bearer` in every file created. Delete the bundle, corpus, and staged copies after the checks pass (keep the report and `fixes.json`), and say so.

## Fix mode (optional, only when asked)

When the user says to apply the fixes, apply them carefully:

1. **Show the batch first** unless they already approved "apply the report's fixes." List what will change by item, and hold back:
   - fixes that need information you don't have (a missing contact, a page that doesn't exist, a policy decision)
   - any yellow whose fix rewrites the instructor's voice beyond the quoted words
2. **Back up first**: save every body you will touch (the browser's `localStorage`, keyed by course and date, or a local JSON).
3. **Dry run**: apply each fix to the HTML in memory by editing **text nodes**, never by regex over raw HTML, and report hit counts per fix. Zero hits means the text crosses tags: inspect that spot and write a structural edit for it (e.g., replace a `<h4>` with an `<h3>` keeping attributes; remove the `<p>` holding a placeholder; change the text node before a `<strong>` and after it). More hits than expected means stop and narrow the match.
4. **Apply** with PUT (pages: `wiki_page[body]`; assignments: `assignment[description]`; classic quiz descriptions: `quiz[description]`; graded discussions: the discussion topic's `message`). Never send `published`, and confirm the response still shows the original publish state.
5. **Verify**: re-fetch, re-run the precheck, and search every original quote - zero remaining. Report what changed, what was held back and why, and where the backups are.

Never delete content to "fix" it without saying so; never publish or unpublish; never edit an item the user didn't approve.

## Scope

One course per run. Read-only sweep, report, and `fixes.json`, plus Fix mode on request. No gradebook or student data (if a page shows student names, leave them out of the report), no external link probing, no analytics. A working proofreader beats a gold-plated one.
