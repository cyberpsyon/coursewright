# Changelog

## 1.1.2 (December 2026)

**canvas-accessibility**, after the first test on a live course
- Read 205 pages, posts, assignments and quiz items from a live Canvas course with nothing skipped, and found two quiz pictures whose alt text was only a file name.
- No longer mistakes formulas, email lines and YouTube help pages for headings or videos.
- Leaves alone anything marked as reviewed in UDOIT.
- Tells you to check for a Save window instead of saying a file was saved.
- Writing fixes back to a live course is still tested on a pretend Canvas only.

## 1.1.1 (December 2026)

- README and artwork rewritten around all five skills.
- The scripts now say what to do when a Python library is installed but hidden by the `-I` flag. The automated tests use their own Python, so they no longer fail for the same reason.

## 1.1.0 (December 2026)

Refocused on Canvas courses.

**canvas-accessibility** (new)
- Scans a course export, including the syllabus, quiz questions, and the Word, PowerPoint, PDF and Excel files inside it.
- Ranks findings, drafts fixes for you to approve, and builds a weekly plan back from the deadline.
- Reads live pages in your own Canvas tab, and can write approved fixes back. Scanning is tested on a made-up course and on the sample exports in Canvas's public code. Reading and writing live pages is tested on a pretend Canvas only, not yet on a live one.

**The other four**
- course-architect now reads the syllabus in a course export. It used to skip it.
- bootcamp-builder checks the accessibility of what it makes before handing it over.
- slides-to-html knows how to replace a deck that failed an accessibility check.
- canvas-proofreader sends accessibility problems to the new skill.

**Removed**
- The grading, study, writing and career skills. This project is about courses now.

## 1.0.0 (December 2026)

First public version.

**course-architect**
- The estimate now needs 86 of 101 points to pass, and adjusts when a check doesn't apply. It used to pass at 85.
- Checks rewritten in plain original wording, built on OSCQR. Quality Matters is cited by number.
- New institution template, so any school can add its own rules and launch checklist.
- Research notes rewritten with public links.

**bootcamp-builder**
- References rewritten as original guidance with public links.
- The blueprint checker catches more mistakes, gives fewer false alarms, and no longer crashes on bad files.
- Added a sample blueprint you can run.

**canvas-proofreader**
- Report colors now meet the 4.5:1 contrast minimum, and the red and yellow markers show up correctly.
- Added a path for people without Canvas access in the browser.

**slides-to-html**
- Neutral starting theme you can swap for your own brand.
