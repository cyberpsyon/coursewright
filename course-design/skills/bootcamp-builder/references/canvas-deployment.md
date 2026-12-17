# Canvas Preparation and Deployment (optional)

Load this **only** when the platform is Canvas and the user asks for Canvas preparation or deployment. Nothing else in this skill needs Canvas.

**How to reach Canvas**
- Preferred: the user's own signed-in browser through a browser tool (for example Claude in Chrome). Load that tool's skill or instructions first, and follow its rules. Don't ask for an API token.
- **No browser tool?** Build the pages and files locally, then give the user an ordered list: what to create, what to paste, what to upload, and what to check. Say plainly that nothing was deployed or tested in Canvas.

## Interactive HTML and the Canvas editor [T]

**Don't assume an interactive HTML lesson can be pasted into a Canvas page.** The Rich Content Editor keeps only allowlisted elements, attributes, and styles. Scripts are stripped. Never try to get around that.

- Check the current allowlist before relying on a tag. Instructure links to it from the instructor guide on the HTML view in the Rich Content Editor (see sources).
- Instructure removed the HTML input view from the editor in May 2026. It may or may not be back in the user's instance, so **confirm the HTML view exists** before planning any paste-in HTML. If it's missing, build pages with the standard editor.
- Uploading an HTML file doesn't mean it runs. Behavior depends on how the institution serves files. **Test it there.**

## Workflow

1. **Confirm authorization.** Get the exact course name or URL. Work only in that shell. If you land in another course, stop.
2. **Look before touching.** Record current modules, pages, files, and publish states in `reports/deployment-manifest.md`. Note names that match what you plan to create.
3. **Plan the structure** from the blueprint's `lms` block, using the default below. Get approval in collaborative mode. Record overrides in `lms.overrides` and the manifest.
4. **Pilot one interactive lesson** before uploading the rest. Test each delivery method in the real course: Do scripts run? Do keyboard navigation and reveals work? Does full screen work? Is it usable at phone width and with a keyboard alone? Check in Student View.
5. **Choose the method that worked:**

   | Method | Note |
   |---|---|
   | HTML file opened in its own tab | It may download instead of opening |
   | HTML file in an iframe on a page | Scripts or full screen may be blocked |
   | Approved external host, linked or embedded | **Only** with authorization to put materials there |
   | Existing approved external tool | Only if the institution already allows it |
   | Downloadable file | The fallback that always works |
   | Canvas-native companion page | Objectives, key explanations, diagrams with alt text, practice. **Provide one anyway** for access and low bandwidth |

   Never leave a broken embed in front of learners.
6. **Build** only the agreed modules, pages, and links. Create quizzes only if asked. Knowledge checks inside a local HTML file **don't record Canvas grades**; say so in the manifest.
7. **Verify** links, order, publish states, dates, and file permissions. Go through every module in Student View.
8. **Stop before publishing.** Leave new items unpublished and list exactly what would go live. Publish only when the user explicitly says to, and name what's being published.

## Default structure

One instructional module per scheduled period (`hidoc-course-design.md` §3), with pages built from `module-design-and-learner-support.md`. Example for a multi-day certification bootcamp:

```text
Start Here
    Welcome and Orientation
    Learning Outcomes
    Schedule and Expectations
    Technology and Getting Help
    Certification Exam Overview        (vendor's current official facts only)
    Diagnostic                         (ungraded)
    Readiness Survey                   (short)
    Getting Started Checklist

Day 1 | Theme
    Module Overview                    (why it matters, MLOs, path)
    Presentation(s)                    (each with a one-line context note)
    Activities and Labs                (full prompts)
    Knowledge Check                    (with feedback)
    Summary and Next Steps
Day 2 | Theme ...                      (same structure)

Certification Exam Preparation
    Exam Objectives and Study Guide
    Cumulative Practice
    Optional Extras                    (labeled optional)
```

Longer courses follow the same pattern (`Week N | Theme`). Combine pages when it saves clicks, and don't create empty ones. If the course has no certification exam, close with a concluding module instead.

**Consistency:** one naming pattern everywhere, the same item order and headers in every module, required and optional labeled, a context line on every resource, and any prerequisites applied the same way throughout.

**Onboarding only** (`module-design-and-learner-support.md` §6): build Start Here and the home page. Create later shells only on request, and leave them unpublished.

## Structural QA

Check in the course and in Student View. Record results in the manifest.
- [ ] Start Here is first; exam preparation or the concluding module is last.
- [ ] One module per period, in order, unless an override is recorded.
- [ ] Each module has its overview, presentations, activities, check, and summary as planned, in the standard order.
- [ ] The home page leads to Start Here, and its checklist works end to end.
- [ ] No placeholder or invented fact is visible to learners.
- [ ] Each presentation belongs to its day; no whole-program deck.
- [ ] Names follow the pattern exactly.
- [ ] Every link opens the right thing; Next and Previous follow the intended path.
- [ ] Publish states and dates match what was authorized.

## Know which visibility you're changing

| Setting | Controls |
|---|---|
| Course publish state | Whether students can enter at all |
| Module publish state | The module and its items |
| Item publish state | One page, quiz, or assignment |
| File permissions | The Files area, which can differ from the module |
| Availability dates | Time-based access, separate from publishing |

## Safety rules

- Change only authorized shells.
- Stay out of submissions, grades, and personal records. Content deployment doesn't need them.
- Never change enrollments.
- Never delete or overwrite existing content without explicit authorization.
- Don't bypass institutional restrictions or security settings.
- Don't put restricted material on outside hosts.
- Never type or reveal credentials. The user signs in.
- **Resuming:** read the manifest and `build-state.json` first, match items by name and ID, and update instead of duplicating.

## Manifest (`reports/deployment-manifest.md`)

Course name and URL · authorization note · structure and any override with reason · before-snapshot · pilot results by method · chosen method and why · items created or changed (module, item, type, publish state, dates) · files uploaded · Student View results · known limits · what was **not** done.

## Public sources

- Instructure Community, instructor guide to the HTML view in the Rich Content Editor, with a link to the HTML Editor Allowlist: https://community.canvaslms.com/docs/DOC-1819
- Instructure Community, May 2026 release note on removing HTML input from the editor: https://community.instructure.com/en/discussion/comment/1258765
