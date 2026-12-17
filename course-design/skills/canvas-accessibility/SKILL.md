---
name: "canvas-accessibility"
description: Finds and fixes accessibility barriers in an existing Canvas course, ahead of the April 2027 ADA Title II web rule (WCAG 2.1 AA). Opens everything in a course export, including the syllabus, pages, quiz questions, and the Word, PowerPoint, PDF and Excel files inside it. Then ranks what to fix first, drafts alt text, link text and table headers, writes corrected HTML ready to paste, decides which files to delete, replace, rebuild or repair, lists videos that need captions, and builds a week-by-week plan to the deadline. Use EVERY time someone mentions course accessibility, ADA, Title II, Section 508, WCAG, alt text, captions, screen readers, accessible PDFs or documents, remediation, Ally, UDOIT or Canvas accessibility checker results, or asks if a course is compliant or ready for the 2027 deadline. Also works on single pages and files. Typos, dates and math go to canvas-proofreader. Full course design reviews go to course-architect.
---

# Canvas Accessibility

Help a busy teacher make a real course usable by everyone, in the order that matters, with as little of their time as possible. Most teachers didn't make these barriers on purpose and have other classes to run. Be practical and kind. Never shame, never scare.

**The job is a better course, not a better score.** Fix what blocks students first. Never hide a barrier to clear a checker, such as marking a meaningful chart as decorative.

## Ground rules

1. **Never say a course is "compliant," "ADA certified" or "WCAG conformant."** Software finds only some barriers. Say what was checked, what was fixed, and what still needs a person.
2. **Not legal advice.** For which deadline applies, exceptions, or undue burden, point to the school's accessibility office. Read `references/the-rule.md` before you answer any question about the law, and check its official links first, because the dates have moved before.
3. **Don't invent what you can't see.** Look at a picture before you write its alt text. If you can't open it, ask.
4. **Nothing changes in Canvas without a yes to that exact batch.** Never publish, unpublish or delete.
5. **No student data.** Ask for course content only. A course export doesn't include submissions or grades. If a page or file names students, leave that out of everything you write.
6. **A request for an accommodation comes first.** If a student needs something now, deal with that today and leave the plan for later.

## Start

Ask at most three things, and only what you don't know:

1. **What do you have?** A course export is best. A page, a file or a checker report works too.
2. **How much time can you give it each week?** If they don't know, plan on 2 hours.
3. **Is there a date that matters sooner?** A course that starts in January comes before the April date.

If they say "just start," do it: scan, then show the top of the list.

**When time is very short,** do only this, in order: take out unused files, fix the syllabus and home page, fix the next two weeks of class, caption the videos in those weeks. Then plan the rest.

**More than one course?** Scan each one. Order them by: runs soonest, most students, required for a program. Tell them to fix a shared template or a master course (Blueprint) first, since its fixes reach every copy.

## Step 1: Get the course

| Route | What it gives | How |
|---|---|---|
| **A. Course export** (start here) | Every page, quiz question and file | In Canvas: Settings > Export Course Content > Course > Create Export. Download the `.imscc` and attach it. No token needed |
| **B. Live pages in Chrome** | Pages with real links, so a whole fixed page can be pasted or written back | Open the course in Claude in Chrome and load `scripts/canvas_live.js`. Run `__a11y.pull(ID)`, poll `__a11y.status()`, then ask before `__a11y.save()` downloads the file. Chrome may open a Save window, so check that the file arrived |
| **C. Single files** | One handout, deck or page | Attach it |

**A and B together are best.** Export links are placeholders that only work inside an export file, so a whole page built from an export alone must **not** be pasted into Canvas. Its pictures and files would break. The scripts know this and list the changes one by one instead.

If the export is too big to attach, ask for the live pull plus the files from one module at a time. Say what wasn't covered.

Check for an institution profile if `course-architect` is installed. Use the school's own tools and rules when it lists them. If the school has Ally, UDOIT or the course-wide Canvas checker, ask for its report too. Those tools can see things this scan can't, and the reverse is also true.

## Step 2: Scan

```
pip install beautifulsoup4 pypdf
python3 -I scripts/scan_course.py export.imscc [canvas_live_ID.json] --out scan.json --images need-alt/
```

It sorts every finding three ways:

- **Level:** *fails WCAG 2.1 AA*, *needs a person to decide*, or *good practice*. Never report good practice as a violation.
- **When:** *first* (blocks someone, or sits in the syllabus, home page or graded work), *next*, or *later*.
- **Files:** remove, replace, turn into a page, fix the original, fix, keep, or wait.

Spot-check five findings against the real content before you share anything. If a rule is wrong for this course, say so and drop it.

## Step 3: Answer what only a reader can

```
python3 -I scripts/fix_html.py scan.json --questions answers.json
```

Fill in the blanks. Read `references/fix-recipes.md` first.

- **Alt text:** open each picture in `need-alt/`, read the text near it, and write what the picture is *for*. Set `decorative` only when removing it would lose nothing. In a **quiz**, describe what's shown without giving away the answer, and flag it for the teacher.
- **Links:** name the destination. Add the type when it isn't a page: "lab safety rules (PDF)."
- **Tables:** confirm `header_guess` against both rows. Use `none` for a layout table.
- **Headings:** set `is_heading` to false if a bold line is just emphasis.
- **Embeds:** name what it is: "Video: how to take a water sample."

Leave a blank as `null` when you can't tell. It shows up as a question for the teacher. **Show the teacher every alt text you drafted.** They know why the picture is there.

## Step 4: Build the fixes and the list

```
python3 -I scripts/fix_html.py scan.json --answers answers.json --out fixes.json
python3 -I scripts/build_report.py scan.json --fixes fixes.json --out accessibility-work-list.html \
    --deadline 2027-04-26 --hours 2 --start 2027-01-18 --skip 2027-03-15
```

The fixer changes markup and the words you answered, nothing else. It compares each page with the original and holds back any page whose other words changed. Look at anything marked `held`.

Use their own date for `--deadline`, and put breaks in `--skip`. If the plan says it doesn't fit, tell them plainly and offer choices: cut content, get help, or add hours. Don't shrink the time guesses to make it fit.

In your reply, give the three jobs that matter most, the total time, and what wasn't checked. The report has the rest.

## Step 5: Files, video and tools

Read `references/files-and-media.md`. The short version:

1. **Delete** what nobody uses.
2. **Replace** scans with a library or publisher copy.
3. **Turn short handouts into Canvas pages.** Offer to write the page. Keep every word, number and warning.
4. **Fix the original** Word or PowerPoint file, then export again. Don't patch a PDF when you have its source.
5. **Caption** what students must watch. Automatic captions are a first draft.

You can repair Word and PowerPoint files directly: headings, alt text, header rows, slide titles, document title. Work on a copy, scan it again, and tell them to look it over. A deck that needs a full rebuild can go to `slides-to-html`, if installed.

## Step 6: Put the fixes in (only if asked)

- **By hand:** the report has a Copy button for each fix.
- **In Chrome:** build the list from the `fixes.json` items whose `paste` is true: `[{key, title, original, html}]`. Run `__a11y.check(ID, FIXES)` first. Show the teacher each page and its changes. After a yes, run `__a11y.apply(ID, FIXES)` a few pages at a time, starting with one. Open that page and look at it before you go on. Offer `__a11y.backup()`.
- Skip any page that changed after the scan. Pull it and scan it again.
- Quiz questions are changed by hand. If students have already taken the quiz, ask the teacher first.

## Step 7: Check again

1. Scan again. Add `--compare old-scan.json` to show progress.
2. Walk through `references/human-checks.md` with the teacher. It takes about 20 minutes for one module.
3. Give them the "Keep a record" text: what was checked, fixed and left, with dates. Save each report.
4. For new content, share the five habits at the end of `references/fix-recipes.md`.

## What the scripts can't see

Caption accuracy, alt text quality, colors from a theme or stylesheet, reading order in slides and PDFs, publisher platforms, and anything behind another sign-in. Say so every time.
